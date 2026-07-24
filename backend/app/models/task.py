from sqlalchemy import Column, String, DateTime, Float, Integer, Text, JSON
import uuid
from datetime import datetime
from app.db.postgres import Base

class Task(Base):
    __tablename__ = "tasks"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(100), nullable=True)
    raw_input = Column(Text, nullable=False)
    intent_json = Column(JSON, nullable=True)
    status = Column(String(20), default="pending")
    total_cost_usd = Column(Float, default=0.0)
    total_tokens = Column(Integer, default=0)
    total_latency_ms = Column(Integer, default=0)
    result = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    dag_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

class Execution(Base):
    __tablename__ = "executions"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = Column(String(36), nullable=False, index=True)
    skill_name = Column(String(100), nullable=False)
    model_used = Column(String(100), nullable=True)
    status = Column(String(20), default="pending")
    tokens_in = Column(Integer, default=0)
    tokens_out = Column(Integer, default=0)
    cost_usd = Column(Float, default=0.0)
    latency_ms = Column(Integer, default=0)
    parallel_group = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)