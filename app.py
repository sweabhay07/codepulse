import os
import sqlite3
from datetime import date, timedelta
from functools import wraps

from flask import Flask, flash, g, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "codepulse-dev-secret-key-2026")
DB_PATH = "codepulse.db"

TOPICS = [
    "Arrays & Hashing",
    "Two Pointers",
    "Sliding Window",
    "Stack & Queue",
    "Binary Search",
    "Linked List",
    "Trees",
    "Heap / Priority Queue",
    "Backtracking",
    "Graphs",
    "Dynamic Programming",
    "Greedy",
    "Bit Manipulation",
    "Math & Geometry",
]

PLATFORMS = [
    "LeetCode",
    "GeeksforGeeks",
    "Codeforces",
    "CodeChef",
    "HackerRank",
    "Coding Ninjas",
    "Other",
]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            hash TEXT NOT NULL,
            daily_goal INTEGER NOT NULL DEFAULT 3,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS problems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            platform TEXT NOT NULL,
            topic TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            time_minutes INTEGER NOT NULL DEFAULT 0,
            notes TEXT,
            needs_revision INTEGER NOT NULL DEFAULT 0,
            solved_date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sheet_problems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            topic TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            leetcode_url TEXT NOT NULL UNIQUE,
            step_order INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_sheet_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            sheet_problem_id INTEGER NOT NULL,
            is_solved INTEGER NOT NULL DEFAULT 1,
            solved_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, sheet_problem_id),
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (sheet_problem_id) REFERENCES sheet_problems(id)
        )
    """)
    conn.commit()
    conn.close()


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function


def calculate_streak(db, user_id):
    rows = db.execute(
        "SELECT DISTINCT solved_date FROM problems WHERE user_id = ? ORDER BY solved_date DESC",
        (user_id,),
    ).fetchall()
    if not rows:
        return 0

    solved_dates = {r["solved_date"] for r in rows}
    today = date.today()

    if today.isoformat() in solved_dates:
        current = today
    elif (today - timedelta(days=1)).isoformat() in solved_dates:
        current = today - timedelta(days=1)
    else:
        return 0

    streak = 0
    while current.isoformat() in solved_dates:
        streak += 1
        current -= timedelta(days=1)
    return streak


@app.route("/")
@login_required
def index():
    db = get_db()
    user_id = session["user_id"]

    user = db.execute(
        "SELECT id, username, daily_goal FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()

    search_query = request.args.get("q", "").strip()
    topic_filter = request.args.get("topic", "").strip()
    diff_filter = request.args.get("difficulty", "").strip()
    rev_filter = request.args.get("revision", "").strip()

    query = "SELECT * FROM problems WHERE user_id = ?"
    params = [user_id]

    if search_query:
        query += " AND (title LIKE ? OR notes LIKE ?)"
        like_q = f"%{search_query}%"
        params.extend([like_q, like_q])
    if topic_filter:
        query += " AND topic = ?"
        params.append(topic_filter)
    if diff_filter:
        query += " AND difficulty = ?"
        params.append(diff_filter)
    if rev_filter == "1":
        query += " AND needs_revision = 1"

    query += " ORDER BY solved_date DESC, id DESC"
    problems = db.execute(query, params).fetchall()

    stats = db.execute("""
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN difficulty = 'Easy' THEN 1 ELSE 0 END) AS easy_count,
            SUM(CASE WHEN difficulty = 'Medium' THEN 1 ELSE 0 END) AS medium_count,
            SUM(CASE WHEN difficulty = 'Hard' THEN 1 ELSE 0 END) AS hard_count,
            SUM(CASE WHEN needs_revision = 1 THEN 1 ELSE 0 END) AS revision_count,
            COALESCE(SUM(time_minutes), 0) AS total_minutes
        FROM problems
        WHERE user_id = ?
    """, (user_id,)).fetchone()

    today_str = date.today().isoformat()
    today_count = db.execute(
        "SELECT COUNT(*) FROM problems WHERE user_id = ? AND solved_date = ?",
        (user_id, today_str),
    ).fetchone()[0]

    streak = calculate_streak(db, user_id)

    return render_template(
        "index.html",
        user=user,
        problems=problems,
        stats=stats,
        today_count=today_count,
        streak=streak,
        topics=TOPICS,
        search_query=search_query,
        topic_filter=topic_filter,
        diff_filter=diff_filter,
        rev_filter=rev_filter,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please enter both username and password.", "danger")
            return redirect("/login")

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()

        if user is None or not check_password_hash(user["hash"], password):
            flash("Invalid username or password.", "danger")
            return redirect("/login")

        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return redirect("/")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        if not username or not password or not confirmation:
            flash("All fields are required.", "danger")
            return redirect("/register")

        if password != confirmation:
            flash("Passwords do not match.", "danger")
            return redirect("/register")

        db = get_db()
        try:
            cur = db.execute(
                "INSERT INTO users (username, hash) VALUES (?, ?)",
                (username, generate_password_hash(password)),
            )
            db.commit()
        except sqlite3.IntegrityError:
            flash("Username is already taken.", "danger")
            return redirect("/register")

        session["user_id"] = cur.lastrowid
        session["username"] = username
        flash("Welcome to CodePulse!", "success")
        return redirect("/")

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        platform = request.form.get("platform", "LeetCode").strip()
        topic = request.form.get("topic", "Arrays & Hashing").strip()
        difficulty = request.form.get("difficulty", "Medium").strip()
        time_minutes = request.form.get("time_minutes", "0").strip()
        solved_date = request.form.get("solved_date", date.today().isoformat()).strip()
        notes = request.form.get("notes", "").strip()
        needs_revision = 1 if request.form.get("needs_revision") else 0

        if not title:
            flash("Problem title is required.", "danger")
            return redirect("/add")

        try:
            time_minutes = max(0, int(time_minutes))
        except ValueError:
            time_minutes = 0

        if not solved_date:
            solved_date = date.today().isoformat()

        db = get_db()
        db.execute("""
            INSERT INTO problems
                (user_id, title, platform, topic, difficulty, time_minutes, notes, needs_revision, solved_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session["user_id"], title, platform, topic, difficulty,
            time_minutes, notes, needs_revision, solved_date
        ))
        db.commit()
        flash("Problem logged successfully.", "success")
        return redirect("/")

    return render_template(
        "add.html",
        platforms=PLATFORMS,
        topics=TOPICS,
        today=date.today().isoformat(),
    )


@app.route("/toggle_revision/<int:problem_id>", methods=["POST"])
@login_required
def toggle_revision(problem_id):
    db = get_db()
    row = db.execute(
        "SELECT needs_revision FROM problems WHERE id = ? AND user_id = ?",
        (problem_id, session["user_id"]),
    ).fetchone()
    if row:
        new_val = 0 if row["needs_revision"] else 1
        db.execute(
            "UPDATE problems SET needs_revision = ? WHERE id = ? AND user_id = ?",
            (new_val, problem_id, session["user_id"]),
        )
        db.commit()
    return redirect("/")


@app.route("/delete/<int:problem_id>", methods=["POST"])
@login_required
def delete(problem_id):
    db = get_db()
    db.execute(
        "DELETE FROM problems WHERE id = ? AND user_id = ?",
        (problem_id, session["user_id"]),
    )
    db.commit()
    flash("Entry deleted.", "info")
    return redirect("/")


@app.route("/goal", methods=["POST"])
@login_required
def update_goal():
    try:
        goal = max(1, min(50, int(request.form.get("daily_goal", 3))))
    except ValueError:
        goal = 3

    db = get_db()
    db.execute(
        "UPDATE users SET daily_goal = ? WHERE id = ?",
        (goal, session["user_id"]),
    )
    db.commit()
    flash(f"Daily goal updated to {goal} problems.", "success")
    return redirect("/")


@app.route("/analytics")
@login_required
def analytics():
    db = get_db()
    user_id = session["user_id"]

    topic_rows = db.execute("""
        SELECT topic, COUNT(*) AS count
        FROM problems
        WHERE user_id = ?
        GROUP BY topic
        ORDER BY count DESC
    """, (user_id,)).fetchall()

    diff_rows = db.execute("""
        SELECT difficulty, COUNT(*) AS count
        FROM problems
        WHERE user_id = ?
        GROUP BY difficulty
    """, (user_id,)).fetchall()

    diff_map = {"Easy": 0, "Medium": 0, "Hard": 0}
    for r in diff_rows:
        if r["difficulty"] in diff_map:
            diff_map[r["difficulty"]] = r["count"]

    platform_rows = db.execute("""
        SELECT platform, COUNT(*) AS count
        FROM problems
        WHERE user_id = ?
        GROUP BY platform
        ORDER BY count DESC
    """, (user_id,)).fetchall()

    return render_template(
        "analytics.html",
        topic_labels=[r["topic"] for r in topic_rows],
        topic_counts=[r["count"] for r in topic_rows],
        diff_labels=list(diff_map.keys()),
        diff_counts=list(diff_map.values()),
        platform_rows=platform_rows,
    )


@app.route("/sheet")
@login_required
def sheet():
    db = get_db()
    rows = db.execute("""
        SELECT sp.id, sp.title, sp.topic, sp.difficulty, sp.leetcode_url, sp.step_order,
               CASE WHEN usp.is_solved = 1 THEN 1 ELSE 0 END AS is_solved
        FROM sheet_problems sp
        LEFT JOIN user_sheet_progress usp
            ON sp.id = usp.sheet_problem_id AND usp.user_id = ?
        ORDER BY sp.step_order ASC
    """, (session["user_id"],)).fetchall()

    grouped = {}
    total = len(rows)
    solved_total = 0

    for r in rows:
        t = r["topic"]
        if t not in grouped:
            grouped[t] = {"items": [], "solved": 0, "total": 0}
        grouped[t]["items"].append(r)
        grouped[t]["total"] += 1
        if r["is_solved"]:
            grouped[t]["solved"] += 1
            solved_total += 1

    pct = round((solved_total / total) * 100) if total else 0
    return render_template(
        "sheet.html",
        grouped=grouped,
        total=total,
        solved_total=solved_total,
        pct=pct,
    )


@app.route("/sheet/toggle/<int:problem_id>", methods=["POST"])
@login_required
def toggle_sheet(problem_id):
    db = get_db()
    user_id = session["user_id"]
    prob = db.execute(
        "SELECT title, topic, difficulty FROM sheet_problems WHERE id = ?",
        (problem_id,),
    ).fetchone()

    existing = db.execute("""
        SELECT id FROM user_sheet_progress
        WHERE user_id = ? AND sheet_problem_id = ?
    """, (user_id, problem_id)).fetchone()

    if existing:
        db.execute("DELETE FROM user_sheet_progress WHERE id = ?", (existing["id"],))
        if prob:
            db.execute("""
                DELETE FROM problems
                WHERE user_id = ? AND title = ? AND platform = 'LeetCode' AND notes = 'From A2Z Sheet'
            """, (user_id, prob["title"]))
    else:
        db.execute("""
            INSERT INTO user_sheet_progress (user_id, sheet_problem_id, is_solved)
            VALUES (?, ?, 1)
        """, (user_id, problem_id))
        if prob:
            db.execute("""
                INSERT INTO problems
                    (user_id, title, platform, topic, difficulty, time_minutes, notes, needs_revision, solved_date)
                VALUES (?, ?, 'LeetCode', ?, ?, 0, 'From A2Z Sheet', 0, ?)
            """, (user_id, prob["title"], prob["topic"], prob["difficulty"], date.today().isoformat()))

    db.commit()
    return redirect("/sheet")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
