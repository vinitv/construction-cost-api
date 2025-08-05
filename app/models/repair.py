"""Database models for repairs."""

from sqlalchemy import Column, Integer, String, Float, Boolean, Text
from app.database.connection import Base

class Repair(Base):
    """Repair database model."""
    __tablename__ = "repairs"

    id = Column(Integer, primary_key=True, index=True)
    repair_type = Column(String(100), unique=True, index=True, nullable=False)
    category = Column(String(50), nullable=False)
    base_cost_low = Column(Integer, nullable=False)
    base_cost_high = Column(Integer, nullable=False)
    base_cost_avg = Column(Integer, nullable=False)
    labor_hours_min = Column(Integer, nullable=False)
    labor_hours_max = Column(Integer, nullable=False)
    materials_percent = Column(Float, nullable=False)
    urgency_level = Column(String(20), nullable=False)
    description = Column(Text, nullable=False)
    permit_required = Column(Boolean, default=False)

    def __repr__(self):
        return f"<Repair(repair_type='{self.repair_type}', category='{self.category}')>"