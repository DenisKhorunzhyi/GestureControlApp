import os
from datetime import datetime
from sqlalchemy import create_engine, String, Float, DateTime, ForeignKey, Boolean, JSON, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
DATABASE_URL=os.getenv("DATABASE_URL","sqlite:///./gesturecontrol.db")
engine=create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal=sessionmaker(engine,expire_on_commit=False)
class Base(DeclarativeBase): pass
class RecognitionSession(Base):
    __tablename__="recognition_sessions"
    id: Mapped[int]=mapped_column(primary_key=True); started_at: Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow); ended_at: Mapped[datetime|None]=mapped_column(DateTime,nullable=True)
    mode: Mapped[str]=mapped_column(String(20),default="baseline"); model_version: Mapped[str|None]=mapped_column(String(80),nullable=True); camera_label: Mapped[str|None]=mapped_column(String(200),nullable=True); avg_fps: Mapped[float]=mapped_column(Float,default=0); avg_latency_ms: Mapped[float]=mapped_column(Float,default=0)
class RecognitionEvent(Base):
    __tablename__="recognition_events"
    id: Mapped[int]=mapped_column(primary_key=True); session_id: Mapped[int]=mapped_column(ForeignKey("recognition_sessions.id")); timestamp: Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow); gesture: Mapped[str]=mapped_column(String(30)); confidence: Mapped[float]=mapped_column(Float); latency_ms: Mapped[float]=mapped_column(Float)
class ModelRegistry(Base):
    __tablename__="model_registry"
    id: Mapped[int]=mapped_column(primary_key=True); name: Mapped[str]=mapped_column(String(100)); version: Mapped[str]=mapped_column(String(80)); format: Mapped[str]=mapped_column(String(20),default="onnx"); path: Mapped[str]=mapped_column(String(300)); metrics_json: Mapped[dict]=mapped_column(JSON,default=dict); labels_json: Mapped[list]=mapped_column(JSON,default=list); active: Mapped[bool]=mapped_column(Boolean,default=False); created_at: Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
class AppSetting(Base):
    __tablename__="app_settings"
    key: Mapped[str]=mapped_column(String(100),primary_key=True); value_json: Mapped[dict]=mapped_column(JSON); updated_at: Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow,onupdate=datetime.utcnow)
def init_db(): Base.metadata.create_all(engine)

class ExperimentRun(Base):
    __tablename__="experiment_runs"
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(120),default="Gesture benchmark")
    started_at: Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
    ended_at: Mapped[datetime|None]=mapped_column(DateTime,nullable=True)
    protocol_json: Mapped[list]=mapped_column(JSON,default=list)
    results_json: Mapped[dict]=mapped_column(JSON,default=dict)

class ExperimentAttempt(Base):
    __tablename__="experiment_attempts"
    id: Mapped[int]=mapped_column(primary_key=True)
    experiment_id: Mapped[int]=mapped_column(ForeignKey("experiment_runs.id"))
    expected: Mapped[str]=mapped_column(String(30))
    predicted: Mapped[str]=mapped_column(String(30))
    confidence: Mapped[float]=mapped_column(Float,default=0)
    latency_ms: Mapped[float]=mapped_column(Float,default=0)
    created_at: Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
