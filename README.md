# Alerting & Notification Platform - MVP

## Setup
1. Create and activate venv:
   - `python -m venv venv`
   - `source venv/bin/activate` (mac/linux) or `.\venv\Scripts\activate` (Windows)

2. Install:
   - `pip install -r requirements.txt`

3. Seed sample data:
   - `python seed_data.py`

4. Run server:
   - `uvicorn main:app --reload`
   - Open: `http://127.0.0.1:8000/docs`

## Demo flow
- Create alert (POST /admin/alerts)
- Trigger reminders (POST /admin/trigger_reminders)
- Fetch user alerts (GET /users/{user_id}/alerts)
- Snooze or mark read using respective endpoints
