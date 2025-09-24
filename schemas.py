# schemas.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from models import SeverityEnum, DeliveryTypeEnum

class AlertCreate(BaseModel):
    title: str
    message: str
    severity: SeverityEnum
    delivery_type: DeliveryTypeEnum = DeliveryTypeEnum.INAPP
    start_time: Optional[datetime] = None
    expiry_time: Optional[datetime] = None
    reminder_enabled: Optional[bool] = True
    is_org_wide: Optional[bool] = False
    team_ids: Optional[List[int]] = []
    user_ids: Optional[List[int]] = []

class AlertOut(BaseModel):
    id: int
    title: str
    message: str

    class Config:
        orm_mode = True

class SnoozeRequest(BaseModel):
    pass
