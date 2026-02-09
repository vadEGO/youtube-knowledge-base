"""Database models for storing YouTube video transcripts and metadata."""
from sqlalchemy import create_engine, Column, String, DateTime, Text, Integer, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from config.config import settings

Base = declarative_base()


class VideoTranscript(Base):
    """Model for storing YouTube video transcripts and metadata."""
    __tablename__ = "video_transcripts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    video_id = Column(String(20), unique=True, nullable=False, index=True)
    video_url = Column(String(500), nullable=False)
    channel_name = Column(String(255), nullable=True)
    channel_id = Column(String(100), nullable=True)
    video_title = Column(String(500), nullable=True)
    video_description = Column(Text, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    view_count = Column(Integer, nullable=True)
    like_count = Column(Integer, nullable=True)
    published_at = Column(DateTime, nullable=True)
    transcript_text = Column(Text, nullable=False)
    transcript_json = Column(Text, nullable=True)  # Store raw transcript data as JSON
    summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    file_path = Column(String(500), nullable=True)  # Path to saved transcript file


# Create database engine and session
engine = create_engine(f"sqlite:///{settings.database_path}", echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize the database by creating all tables."""
    Base.metadata.create_all(engine)
    return engine


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
