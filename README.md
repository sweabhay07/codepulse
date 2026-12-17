# CodePulse

A Flask + SQLite web application for tracking DSA problem-solving progress, daily streaks, analytics, and a curated A2Z LeetCode sheet.

## Features
- **Authentication**: Register, login, and session-based user isolation.
- **Problem Log**: Add, search, filter (topic, difficulty, revision), flag for review, and delete solved problems.
- **Daily Goal & Streak Tracking**: Track today's count against a customizable daily goal and consecutive coding streak.
- **A2Z DSA Sheet**: Curated 43-problem LeetCode roadmap grouped by topic with auto-sync to Overview and Analytics.
- **Analytics**: Topic distribution bar chart, difficulty breakdown doughnut chart, and platform stats powered by Chart.js.
- **Dark UI**: Clean matte-black theme built with Bootstrap 5 and custom CSS.

## Tech Stack
- Python, Flask, SQLite, Werkzeug
- HTML (Jinja2), CSS, Bootstrap 5, Chart.js

## Setup & Run Locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app run --debug --port 5001
```
Open `[http://127.0.0.1:5001](http://127.0.0.1:5001)` in your browser.
