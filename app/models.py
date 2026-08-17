from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from .database import Base

class WorkOrder(Base):
    __tablename__ = 'workorders'
    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    work_date = Column(String(20), nullable=False)
    arrival_time = Column(String(10), default='')
    employee = Column(String(120), nullable=False)
    assistant = Column(String(120), default='')
    opdrachtgever = Column(String(120), default='')
    customer_name = Column(String(160), default='')
    work_address = Column(String(220), nullable=False)
    city = Column(String(120), default='')
    phone = Column(String(80), default='')
    email = Column(String(160), default='')
    description = Column(Text, nullable=False)
    duration_minutes = Column(Integer, nullable=False, default=30)
    emergency_hours = Column(String(20), default='0')
    materials_json = Column(Text, default='[]')
    notes = Column(Text, default='')
    work_done = Column(Boolean, default=True)
    payment_method = Column(String(40), default='')
    signature_data = Column(Text, default='')
