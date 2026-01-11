from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text
from app.core.db import Base


class Log(Base):
    
    __tablename__ = "logs"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    level = Column(String(20), nullable=False, index=True)  # DEBUG, INFO, WARNING, ERROR
    logger_name = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    module = Column(String(200))
    function = Column(String(200))
    line_number = Column(Integer)
    exception_type = Column(String(200))
    exception_message = Column(Text)
    stack_trace = Column(Text)
    
    def __repr__(self):
        return f"<Log(id={self.id}, level={self.level}, timestamp={self.timestamp})>"

