# FoodRescue AI — Working Full Stack Demo

This is a local educational prototype, not a production food redistribution platform. No AI matching is implemented yet.

## Run on Windows

1. Install Python 3 and VS Code.
2. Open this folder in VS Code.
3. In Terminal run: `py -m pip install -r requirements.txt`
4. Run: `py app.py`
5. Open http://127.0.0.1:5000 in your browser.

The `foodrescue.db` SQLite database is automatically created on the first run. You can post food, see listings and request food. Contacts are stored in the local database but not shown publicly.

**Limitations:** No authentication, no notifications, no actual AI, no food-safety verification, and no pickup coordination workflow. Use fictitious information for demos. Never expose this debug server to the internet. For real food distribution, add identity verification, food safety checks, privacy protections, and secure access control.
