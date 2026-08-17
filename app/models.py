from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from datetime import datetime
from .database import Base

class EmployeeTariff(Base):
    __tablename__ = "employee_tariffs"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), unique=True, nullable=False, index=True)
    first_30 = Column(Float, default=0)
    per_15 = Column(Float, default=0)
    emergency_hour = Column(Float, default=0)
    active = Column(Boolean, default=True)

class WorkOrder(Base):
    __tablename__ = "workorders"
    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    work_date = Column(String(20), nullable=False)
    arrival_time = Column(String(10), default="")
    employee = Column(String(120), nullable=False)
    assistant = Column(String(120), default="")
    client = Column(String(200), default="")
    bon_number = Column(String(80), default="")
    customer_name = Column(String(200), default="")
    address = Column(String(250), default="")
    phone = Column(String(80), default="")
    email = Column(String(200), default="")
    work_description = Column(Text, default="")
    materials_description = Column(Text, default="")
    total_minutes = Column(Integer, default=30)
    materials_amount = Column(Float, default=0)
    emergency_hours = Column(Float, default=0)
    work_ready = Column(Boolean, default=True)
    payment_method = Column(String(40), default="")
    signature_data = Column(Text, default="")
    first_30_rate = Column(Float, default=0)
    per_15_rate = Column(Float, default=0)
    emergency_hour_rate = Column(Float, default=0)
    labor_amount = Column(Float, default=0)
    emergency_amount = Column(Float, default=0)
    total_amount = Column(Float, default=0)
