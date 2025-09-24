# models.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Table, ForeignKey, Text, Date
from sqlalchemy.orm import relationship
from database import Base
import enum
from datetime import datetime

class SeverityEnum(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

class DeliveryTypeEnum(str, enum.Enum):
    INAPP = "inapp"
    EMAIL = "email"
    SMS = "sms"

# Many-to-many link tables
alert_teams = Table(
    "alert_teams", Base.metadata,
    Column("alert_id", Integer, ForeignKey("alerts.id")),
    Column("team_id", Integer, ForeignKey("teams.id"))
)
alert_users = Table(
    "alert_users", Base.metadata,
    Column("alert_id", Integer, ForeignKey("alerts.id")),
    Column("user_id", Integer, ForeignKey("users.id"))
)

class Team(Base):
    __tablename__ = "teams"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    users = relationship("User", back_populates="team")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)
    team = relationship("Team", back_populates="users")

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    message = Column(Text)
    severity = Column(Enum(SeverityEnum), default=SeverityEnum.INFO)
    delivery_type = Column(Enum(DeliveryTypeEnum), default=DeliveryTypeEnum.INAPP)
    start_time = Column(DateTime, default=datetime.utcnow)
    expiry_time = Column(DateTime, nullable=True)
    reminder_enabled = Column(Boolean, default=True)
    is_org_wide = Column(Boolean, default=False)

    teams = relationship("Team", secondary=alert_teams, backref="alerts")
    users = relationship("User", secondary=alert_users, backref="alerts")

class NotificationDelivery(Base):
    __tablename__ = "notification_deliveries"
    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(Integer, ForeignKey("alerts.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    sent_at = Column(DateTime, default=datetime.utcnow)
    read = Column(Boolean, default=False)

class UserAlertPreference(Base):
    __tablename__ = "user_alert_preferences"
    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(Integer, ForeignKey("alerts.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    snoozed_date = Column(Date, nullable=True)  # date when snoozed (snooze applies for that date)
