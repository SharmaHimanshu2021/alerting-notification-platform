# services/notification_service.py
from datetime import datetime, timedelta, date
from models import Alert, User, NotificationDelivery, UserAlertPreference
from database import SessionLocal
from sqlalchemy import desc

REMINDER_HOURS = 2

def get_audience_users(db, alert: Alert):
    users = set()
    if alert.is_org_wide:
        all_users = db.query(User).all()
        users.update(all_users)
    for t in alert.teams:
        for u in t.users:
            users.add(u)
    for u in alert.users:
        users.add(u)
    return list(users)

def send_reminders_once():
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        alerts = db.query(Alert).filter(Alert.reminder_enabled == True).all()
        for alert in alerts:
            started = (alert.start_time is None) or (alert.start_time <= now)
            not_expired = (alert.expiry_time is None) or (alert.expiry_time >= now)
            if not (started and not_expired):
                continue
            users = get_audience_users(db, alert)
            for user in users:
                pref = db.query(UserAlertPreference).filter_by(alert_id=alert.id, user_id=user.id).first()
                if pref and pref.snoozed_date == date.today():
                    continue
                last = db.query(NotificationDelivery).filter_by(alert_id=alert.id, user_id=user.id).order_by(desc(NotificationDelivery.sent_at)).first()
                if last is None:
                    should_send = True
                else:
                    should_send = (now - last.sent_at) >= timedelta(hours=REMINDER_HOURS)
                if should_send:
                    nd = NotificationDelivery(alert_id=alert.id, user_id=user.id, sent_at=now)
                    db.add(nd)
        db.commit()
    finally:
        db.close()
