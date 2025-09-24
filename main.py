# main.py
from fastapi import FastAPI, Depends
from database import Base, engine, get_db
import models, crud, schemas
from sqlalchemy.orm import Session
from services.notification_service import send_reminders_once
from datetime import date

# create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Alerting & Notification Platform - MVP")

# Admin endpoints
@app.post("/admin/alerts")
def create_alert(alert_in: schemas.AlertCreate, db: Session = Depends(get_db)):
    a = crud.create_alert(db, alert_in)
    return {"id": a.id, "title": a.title}

@app.get("/admin/alerts")
def list_alerts(severity: str = None, db: Session = Depends(get_db)):
    alerts = crud.list_alerts(db, severity)
    return alerts

# User endpoints
@app.get("/users/{user_id}/alerts")
def get_user_alerts(user_id: int, db: Session = Depends(get_db)):
    now = __import__("datetime").datetime.utcnow()
    alerts = db.query(models.Alert).all()
    user_alerts = []
    user = db.query(models.User).get(user_id)
    for a in alerts:
        started = (a.start_time is None) or (a.start_time <= now)
        not_expired = (a.expiry_time is None) or (a.expiry_time >= now)
        if not (started and not_expired):
            continue
        is_visible = False
        if a.is_org_wide:
            is_visible = True
        if any(u.id == user_id for u in a.users):
            is_visible = True
        for t in a.teams:
            if user and t.id == user.team_id:
                is_visible = True
        if is_visible:
            pref = db.query(models.UserAlertPreference).filter_by(alert_id=a.id, user_id=user_id).first()
            last_delivery = db.query(models.NotificationDelivery).filter_by(alert_id=a.id, user_id=user_id).order_by(models.NotificationDelivery.sent_at.desc()).first()
            user_alerts.append({
                "alert": {"id": a.id, "title": a.title, "message": a.message, "severity": a.severity.value},
                "last_delivery": last_delivery.sent_at.isoformat() if last_delivery else None,
                "snoozed_today": (pref.snoozed_date == date.today()) if pref and pref.snoozed_date else False
            })
    return user_alerts

@app.post("/users/{user_id}/alerts/{alert_id}/snooze")
def snooze_alert(user_id: int, alert_id: int, db: Session = Depends(get_db)):
    pref = db.query(models.UserAlertPreference).filter_by(alert_id=alert_id, user_id=user_id).first()
    if not pref:
        pref = models.UserAlertPreference(alert_id=alert_id, user_id=user_id)
    pref.snoozed_date = date.today()
    db.add(pref)
    db.commit()
    return {"status": "snoozed", "alert_id": alert_id, "user_id": user_id}

@app.post("/users/{user_id}/alerts/{alert_id}/read")
def mark_read(user_id: int, alert_id: int, db: Session = Depends(get_db)):
    nd = db.query(models.NotificationDelivery).filter_by(alert_id=alert_id, user_id=user_id).order_by(models.NotificationDelivery.sent_at.desc()).first()
    if not nd:
        nd = models.NotificationDelivery(alert_id=alert_id, user_id=user_id, sent_at=__import__("datetime").datetime.utcnow(), read=True)
        db.add(nd)
    else:
        nd.read = True
    db.commit()
    return {"status": "read", "alert_id": alert_id, "user_id": user_id}

# Trigger reminders manually (useful for demo)
@app.post("/admin/trigger_reminders")
def trigger_reminders():
    send_reminders_once()
    return {"status": "reminders_triggered"}
