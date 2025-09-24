# crud.py
from sqlalchemy.orm import Session
from models import Alert, Team, User
from schemas import AlertCreate
from datetime import datetime

def create_alert(db: Session, alert_in: AlertCreate):
    a = Alert(
        title=alert_in.title,
        message=alert_in.message,
        severity=alert_in.severity,
        delivery_type=alert_in.delivery_type,
        start_time=alert_in.start_time or datetime.utcnow(),
        expiry_time=alert_in.expiry_time,
        reminder_enabled=alert_in.reminder_enabled,
        is_org_wide=alert_in.is_org_wide
    )
    if alert_in.team_ids:
        teams = db.query(Team).filter(Team.id.in_(alert_in.team_ids)).all()
        a.teams = teams
    if alert_in.user_ids:
        users = db.query(User).filter(User.id.in_(alert_in.user_ids)).all()
        a.users = users
    db.add(a)
    db.commit()
    db.refresh(a)
    return a

def list_alerts(db: Session, severity=None):
    q = db.query(Alert)
    if severity:
        q = q.filter(Alert.severity == severity)
    return q.all()
