from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
import datetime
from app.database import Base

class Person(Base):
    __tablename__ = "persons"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, index=True, nullable=True)
    phone = Column(String, index=True, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    source_records = relationship("SourceRecord", back_populates="person")
    audio_submissions = relationship("AudioSubmission", back_populates="person")

class SourceRecord(Base):
    __tablename__ = "source_records"

    id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("persons.id"))
    source_name = Column(String)
    source_record_id = Column(String, nullable=True)  # Row number or source ID
    raw_data = Column(Text)  # Store JSON representation of the raw row
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    person = relationship("Person", back_populates="source_records")

class AudioSubmission(Base):
    __tablename__ = "audio_submissions"

    id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("persons.id"))
    file_path = Column(String)
    original_filename = Column(String)
    
    # Extracted Metadata
    duration_seconds = Column(Float, nullable=True)
    sample_rate_khz = Column(Float, nullable=True)
    bitrate_kbps = Column(Float, nullable=True)
    loudness_db = Column(Float, nullable=True)
    quality_score = Column(Float, nullable=True)
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    person = relationship("Person", back_populates="audio_submissions")
