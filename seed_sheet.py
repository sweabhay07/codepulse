import sqlite3

DB_PATH = "codepulse.db"

SHEET_PROBLEMS = [
    ("Two Sum", "Arrays", "Easy", "https://leetcode.com/problems/two-sum/", 1),
    ("Best Time to Buy and Sell Stock", "Arrays", "Easy", "https://leetcode.com/problems/best-time-to-buy-and-sell-stock/", 2),
    ("Majority Element", "Arrays", "Easy", "https://leetcode.com/problems/majority-element/", 3),
    ("Maximum Subarray (Kadane's)", "Arrays", "Medium", "https://leetcode.com/problems/maximum-subarray/", 4),
    ("Sort Colors (Dutch National Flag)", "Arrays", "Medium", "https://leetcode.com/problems/sort-colors/", 5),
    ("Longest Consecutive Sequence", "Arrays", "Medium", "https://leetcode.com/problems/longest-consecutive-sequence/", 6),
    ("Merge Intervals", "Arrays", "Medium", "https://leetcode.com/problems/merge-intervals/", 7),
    ("Subarray Sum Equals K", "Arrays", "Medium", "https://leetcode.com/problems/subarray-sum-equals-k/", 8),
    ("Binary Search", "Binary Search", "Easy", "https://leetcode.com/problems/binary-search/", 9),
    ("Search Insert Position", "Binary Search", "Easy", "https://leetcode.com/problems/search-insert-position/", 10),
    ("Find First and Last Position", "Binary Search", "Medium", "https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/", 11),
    ("Search in Rotated Sorted Array", "Binary Search", "Medium", "https://leetcode.com/problems/search-in-rotated-sorted-array/", 12),
    ("Find Minimum in Rotated Sorted Array", "Binary Search", "Medium", "https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/", 13),
    ("Koko Eating Bananas", "Binary Search", "Medium", "https://leetcode.com/problems/koko-eating-bananas/", 14),
    ("Valid Anagram", "Strings & Sliding Window", "Easy", "https://leetcode.com/problems/valid-anagram/", 15),
    ("Longest Common Prefix", "Strings & Sliding Window", "Easy", "https://leetcode.com/problems/longest-common-prefix/", 16),
    ("Longest Substring Without Repeating Characters", "Strings & Sliding Window", "Medium", "https://leetcode.com/problems/longest-substring-without-repeating-characters/", 17),
    ("Longest Repeating Character Replacement", "Strings & Sliding Window", "Medium", "https://leetcode.com/problems/longest-repeating-character-replacement/", 18),
    ("Minimum Window Substring", "Strings & Sliding Window", "Hard", "https://leetcode.com/problems/minimum-window-substring/", 19),
    ("Reverse Linked List", "Linked List", "Easy", "https://leetcode.com/problems/reverse-linked-list/", 20),
    ("Middle of the Linked List", "Linked List", "Easy", "https://leetcode.com/problems/middle-of-the-linked-list/", 21),
    ("Linked List Cycle", "Linked List", "Easy", "https://leetcode.com/problems/linked-list-cycle/", 22),
    ("Merge Two Sorted Lists", "Linked List", "Easy", "https://leetcode.com/problems/merge-two-sorted-lists/", 23),
    ("Remove Nth Node From End of List", "Linked List", "Medium", "https://leetcode.com/problems/remove-nth-node-from-end-of-list/", 24),
    ("Valid Parentheses", "Stack & Queue", "Easy", "https://leetcode.com/problems/valid-parentheses/", 25),
    ("Min Stack", "Stack & Queue", "Medium", "https://leetcode.com/problems/min-stack/", 26),
    ("Next Greater Element I", "Stack & Queue", "Easy", "https://leetcode.com/problems/next-greater-element-i/", 27),
    ("Daily Temperatures", "Stack & Queue", "Medium", "https://leetcode.com/problems/daily-temperatures/", 28),
    ("Largest Rectangle in Histogram", "Stack & Queue", "Hard", "https://leetcode.com/problems/largest-rectangle-in-histogram/", 29),
    ("Invert Binary Tree", "Trees", "Easy", "https://leetcode.com/problems/invert-binary-tree/", 30),
    ("Maximum Depth of Binary Tree", "Trees", "Easy", "https://leetcode.com/problems/maximum-depth-of-binary-tree/", 31),
    ("Diameter of Binary Tree", "Trees", "Easy", "https://leetcode.com/problems/diameter-of-binary-tree/", 32),
    ("Binary Tree Level Order Traversal", "Trees", "Medium", "https://leetcode.com/problems/binary-tree-level-order-traversal/", 33),
    ("Lowest Common Ancestor of a BST", "Trees", "Medium", "https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/", 34),
    ("Number of Islands", "Graphs", "Medium", "https://leetcode.com/problems/number-of-islands/", 35),
    ("Flood Fill", "Graphs", "Easy", "https://leetcode.com/problems/flood-fill/", 36),
    ("Rotting Oranges", "Graphs", "Medium", "https://leetcode.com/problems/rotting-oranges/", 37),
    ("Course Schedule", "Graphs", "Medium", "https://leetcode.com/problems/course-schedule/", 38),
    ("Climbing Stairs", "Dynamic Programming", "Easy", "https://leetcode.com/problems/climbing-stairs/", 39),
    ("House Robber", "Dynamic Programming", "Medium", "https://leetcode.com/problems/house-robber/", 40),
    ("Coin Change", "Dynamic Programming", "Medium", "https://leetcode.com/problems/coin-change/", 41),
    ("Longest Increasing Subsequence", "Dynamic Programming", "Medium", "https://leetcode.com/problems/longest-increasing-subsequence/", 42),
    ("Longest Common Subsequence", "Dynamic Programming", "Medium", "https://leetcode.com/problems/longest-common-subsequence/", 43),
]

def seed():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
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
    for title, topic, diff, url, order in SHEET_PROBLEMS:
        cur.execute("""
            INSERT OR IGNORE INTO sheet_problems (title, topic, difficulty, leetcode_url, step_order)
            VALUES (?, ?, ?, ?, ?)
        """, (title, topic, diff, url, order))
    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM sheet_problems").fetchone()[0]
    conn.close()
    print(f"Done! {total} LeetCode problems ready in codepulse.db")

if __name__ == "__main__":
    seed()
