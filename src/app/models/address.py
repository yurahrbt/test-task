from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from app.core.db import Base


class Address(Base):
    
    __tablename__ = "addresses"
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    name = Column(String(255))
    address_line1 = Column(String(255))
    address_line2 = Column(String(255))
    city_locality = Column(String(100))
    state_province = Column(String(100))
    postal_code = Column(String(20))
    country_code = Column(String(2))
    address_residential_indicator = Column(String(20))
    
    recognition_score = Column(Float)
    original_text = Column(Text)
    
    def __repr__(self):
        return f"<Address(id={self.id}, address_line1={self.address_line1}, city={self.city_locality})>"

