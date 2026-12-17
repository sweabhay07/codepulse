# CodePulse
#### Video Demo: https://youtu.be/pKWn6wsUbOk
#### Description:

CodePulse is a full-stack web application built with Python, Flask, SQLite, HTML/Jinja2, Bootstrap 5, and Chart.js to help programmers consistently track their Data Structures and Algorithms (DSA) practice. Preparing for technical interviews often involves juggling spreadsheets, LeetCode tabs, and disconnected notes. CodePulse unifies these workflows into a single matte-black dashboard featuring user authentication, manual problem logging, a curated A2Z DSA sheet with automatic database synchronization, daily goal and streak tracking, and visual analytics.

When a user registers and logs in, all of their solved problems, sheet progress, and streak calculations are isolated to their account using session-based authentication. The Overview page displays total problems solved, today's progress against a configurable daily goal, the user's consecutive-day coding streak, and a searchable, filterable log of problems. Users can filter by topic, difficulty, or revision flag, mark entries for later review, and delete items directly from the table.

A core feature of CodePulse is the curated A2Z DSA Sheet, which organizes essential LeetCode problems by topic. When a user checks off a problem on the sheet, the application updates the sheet status and automatically syncs that problem into the main problems table so that Overview counts, daily streaks, and Analytics charts immediately reflect the new progress without requiring duplicate manual entry.

The Analytics page uses Chart.js to visualize problem-solving patterns across topics, difficulty levels (Easy, Medium, Hard), and platforms. This helps users identify weak areas—for instance, noticing heavy practice in Arrays while neglecting Dynamic Programming or Graphs—and adjust their study plan accordingly.

## File Structure

- **`app.py`**: The core Flask backend containing application configuration, session management, database helper functions, authentication routes (`/login`, `/register`, `/logout`), and feature routes for the Overview dashboard (`/`), manual logging (`/add`), A2Z DSA Sheet (`/sheet`), toggle/sync endpoints, revision flagging, deletion, and Analytics (`/analytics`). It also handles streak calculation logic and aggregates SQL queries for Chart.js.
- **`schema.sql`**: Defines the relational SQLite database schema, including tables for users, logged problems, and curated sheet items/user progress, ensuring clean foreign-key relationships and per-user data isolation.
- **`seed_sheet.py`**: A standalone setup script that populates the database with the curated A2Z LeetCode roadmap (grouped by topic and difficulty) so new installations immediately have a ready-to-use sheet.
- **`requirements.txt`**: Lists the Python dependencies (`Flask` and `Werkzeug`) needed to run the application locally in a virtual environment.
- **`static/styles.css`**: Custom CSS implementing the matte-black dark theme, subtle borders, typography refinements, progress bars, and responsive layout adjustments layered on top of Bootstrap 5.
- **`templates/layout.html`**: The base Jinja2 template providing the shared navigation bar, flash message container, dark-mode styling, Bootstrap 5 imports, and layout shell inherited by all other pages.
- **`templates/login.html` & `templates/register.html`**: Clean authentication pages allowing users to create an account or sign in securely with hashed passwords managed via Werkzeug.
- **`templates/index.html`**: The Overview dashboard showing KPI cards (Total Solved, Today vs. Daily Goal, Current Streak), search and filter controls, and the interactive problem log table.
- **`templates/add.html`**: A dedicated form for manually logging solved problems with fields for title, platform, topic, difficulty, time spent, notes, and a "needs revision" toggle.
- **`templates/sheet.html`**: The A2Z DSA Sheet interface displaying an overall progress bar and collapsible topic-grouped problem lists with live checkbox syncing.
- **`templates/analytics.html`**: Renders interactive Chart.js visualizations, including a topic distribution bar chart, difficulty doughnut chart, and platform breakdown.

## Design Choices

1. **SQLite over a heavier DBMS**: Because CodePulse is designed as a lightweight, self-contained personal tracker, SQLite provides zero-configuration persistence with full relational querying and fast local reads/writes.
2. **Flask & Server-Side Jinja2 Templates**: Choosing Flask with Jinja2 kept the architecture simple, maintainable, and aligned with CS50's web track—avoiding unnecessary frontend build complexity while still supporting dynamic interactivity via fetch requests and Chart.js.
3. **Auto-Syncing the A2Z Sheet**: Rather than keeping the sheet and problem log separate, toggling a checkbox on the sheet writes to the main `problems` table automatically. This guarantees a single source of truth for streaks, daily goals, and analytics charts.
4. **Matte-Black UI**: A restrained dark interface with muted borders and high-contrast accent bars reduces eye strain during long late-night study sessions.
