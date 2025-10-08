from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker,relationship
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional
import os 


Base = declarative_base()
# Checked
class User(Base):
    __tablename__ = 'users'

    user_id        = Column(Integer, primary_key = True)
    email          = Column(String(255), unique=True, nullable=False)
    user_name      = Column(String(255), nullable=False, unique=True)
    First_name     = Column(String(50),  nullable=False)      
    Last_name      = Column(String(50),  nullable=False)
    role           = Column(String(20),  nullable=False)       
    password_hash  = Column(Text,        nullable=False)

    created_at     = Column(DateTime, server_default=func.now())
    updated_at     = Column(DateTime,server_default=func.now(), onupdate=func.now())

    # ---------------- Relations -----------------
    teacher_profile = relationship("TeacherProfile", back_populates="user", cascade="all, delete-orphan", passive_deletes=True, uselist=False)        
    student_profile = relationship("StudentProfile", back_populates="user", cascade="all, delete-orphan", passive_deletes=True, uselist=False)
    dsar_request    = relationship("DSARRequest"   , back_populates="user", cascade="all, delete-orphan", passive_deletes=True)

# Checked
class TeacherProfile(Base):
    __tablename__= "teacher_profiles"

    teacher_id = Column(Integer, primary_key=True)
    user_id    = Column(Integer, ForeignKey('users.user_id',ondelete="CASCADE"),nullable=False)    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime,server_default=func.now(), onupdate=func.now())

    #-------------Relations --------------
    user             = relationship("User", back_populates = "teacher_profile")
    files            = relationship("File", back_populates = "teacher"        ,cascade="all, delete-orphan", passive_deletes=True)
    interaction_logs = relationship("InteractionLog", back_populates="teacher",cascade="all, delete-orphan", passive_deletes=True)
    courses          = relationship("course_info", back_populates="teacher"   ,cascade="all, delete-orphan", passive_deletes=True)
# Checked
class StudentProfile(Base):
    __tablename__="student_profiles"

    student_id = Column(Integer,primary_key=True, nullable=False)
    user_id    = Column(Integer,ForeignKey('users.user_id',ondelete="CASCADE"),nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime,server_default=func.now(), onupdate=func.now())

    # -----------Relations-------------------
    user             = relationship("User", back_populates="student_profile")
    interaction_logs = relationship("InteractionLog",back_populates="student")
    quizzes          = relationship("Quiz",back_populates="student")
    course           = relationship("course_info", back_populates="students") 
    score            = relationship("Scores",back_populates="student")

# Checked
class course_info(Base):
    __tablename__ = "course_info"

    course_id  = Column(Integer, primary_key=True)
    teacher_id = Column(Integer, ForeignKey("teacher_profiles.teacher_id",ondelete="CASCADE"))  
    student_id = Column(Integer, ForeignKey("student_profiles.student_id",ondelete="CASCADE"))
    topic      = Column(String(50),nullable=False)
    start_time = Column(DateTime,nullable=False)
    end_time   = Column(DateTime,nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # -----------Relations-------------------
    teacher  = relationship("TeacherProfile", back_populates="courses")   
    students = relationship("StudentProfile", back_populates="course") 
    sessions = relationship("Session", back_populates="course", cascade="all, delete-orphan", passive_deletes=True) 

# Checked
class Session(Base):
    __tablename__ ="sessions"

    session_id = Column(Integer, primary_key=True)
    course_id  = Column(Integer, ForeignKey('course_info.course_id',ondelete="CASCADE"), nullable=False)
    start_time = Column(DateTime, nullable =False)
    end_time   = Column(DateTime)

    # --------Relation-------------------
    course           = relationship("course_info", back_populates="sessions")
    interaction_logs = relationship("InteractionLog",back_populates="session", cascade="all, delete-orphan", passive_deletes=True)
    quizzes          = relationship ("Quiz",back_populates="session",          cascade="all, delete-orphan", passive_deletes=True)
# Checked
class InteractionLog(Base):
    __tablename__ = 'interaction_logs'
    
    log_id     = Column(Integer, primary_key=True)

    session_id         = Column(Integer, ForeignKey('sessions.session_id',        ondelete="CASCADE"),nullable=False)
    student_id         = Column(Integer, ForeignKey('student_profiles.student_id',ondelete="CASCADE"),nullable=False)
    teacher_id         = Column(Integer, ForeignKey('teacher_profiles.teacher_id',ondelete="CASCADE"),nullable=False)
    transcription_text = Column(Text, nullable=False)
    timestamp          = Column(DateTime, server_default=func.now())
    
    # --------Relation-------------------
    session = relationship("Session", back_populates="interaction_logs")
    student = relationship("StudentProfile", back_populates="interaction_logs")
    teacher = relationship("TeacherProfile", back_populates="interaction_logs")
# Checked    
class Scores (Base):
    __tablename__ = "scores"
    score_id   = Column(Integer, primary_key=True) 
    quiz_id    = Column(Integer,ForeignKey("quizzes.quiz_id",ondelete="CASCADE"),            nullable=False)
    student_id = Column(Integer,ForeignKey("student_profiles.student_id",ondelete="CASCADE"),nullable=False)
    score      = Column(Float)

    # --------Relation-------------------
    student = relationship("StudentProfile",back_populates="score")
    quizzes = relationship("Quiz",back_populates="score")
# Checked
class Quiz(Base):
    __tablename__ = 'quizzes'
    
    quiz_id    = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey('sessions.session_id',        ondelete="CASCADE"), nullable=False)
    student_id = Column(Integer, ForeignKey('student_profiles.student_id',ondelete="CASCADE"), nullable=False)
    quiz_data  = Column(String(1024),nullable=False)
    
    # --------Relation-------------------
    session = relationship("Session", back_populates="quizzes")
    student = relationship("StudentProfile", back_populates="quizzes")
    score   = relationship("Scores",back_populates="quizzes", cascade="all, delete-orphan", passive_deletes=True)

# Checked
class DSARRequest(Base):
    __tablename__ = 'dsar_requests'
    
    request_id   = Column(Integer, primary_key=True)
    user_id      = Column(Integer, ForeignKey('users.user_id',ondelete="CASCADE"), nullable=False)
    request_type = Column(String(50))
    status       = Column(String(20), default='pending')
    requested_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime)
    admin_id     = Column(Integer)
    
    # --------Relation-------------------
    user = relationship("User", back_populates="dsar_request")
# Checked
class File(Base):
    __tablename__ = 'file'
    
    id            = Column(Integer, primary_key=True)
    teacher_id    = Column(Integer, ForeignKey('teacher_profiles.teacher_id',ondelete="CASCADE"))
    original_name = Column(String)
    mime_type     = Column(String)
    storage_path  = Column(String)
    size_bytes    = Column(Integer)
    status        = Column(String, default='pending')
    uploaded_at   = Column(DateTime, server_default=func.now())
    checksum      = Column(String)
    
    # --------Relation-------------------(the file can have many metadata, assets, parsers, parser runs, but only one document)
    teacher     = relationship ("TeacherProfile", back_populates="files")
    Fmetadata   = relationship("FileMetadata", back_populates="file",           cascade="all, delete-orphan", passive_deletes=True)
    document    = relationship ("Document", back_populates="file", uselist=False, cascade="all, delete-orphan", passive_deletes=True)
    parsers     = relationship ("Parser", back_populates="file")
    parser_runs = relationship ("ParserRun", back_populates="file")
    ERROR       = relationship("ErrorLog",back_populates="file")
# Checked
class FileMetadata(Base):
    __tablename__ = 'file_metadata'
    
    id         = Column(Integer, primary_key=True)
    file_id    = Column(Integer, ForeignKey('file.id'), nullable=False)
    key        = Column(String)
    value      = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    
    # --------Relation-------------------
    file = relationship("File", back_populates="Fmetadata")

# Checked
class Document(Base):
    __tablename__ = 'document'
    
    id         = Column(Integer, primary_key=True)
    file_id    = Column(Integer, ForeignKey('file.id'), nullable=False)
    language   = Column(String)
    created_at = Column(DateTime, server_default=func.now())
    
    # --------Relation-------------------
    file = relationship("File", back_populates="document")
   # tags = relationship("Tag", back_populates="document")

# Checked
class Parser(Base):
    __tablename__ = 'parser'
    
    id          = Column(Integer, primary_key=True)
    file_id     = Column(Integer, ForeignKey('file.id'), nullable=False)
    parser_name = Column(String)
    config_json = Column(Text)
    status      = Column(String, default='idle')
    created_at  = Column(DateTime, server_default=func.now())
    
    # --------Relation-------------------
    file = relationship("File", back_populates="parsers")
    runs = relationship("ParserRun", back_populates="parser")
# Checked
class ParserRun(Base):
    __tablename__ = 'parser_run'
    
    id          = Column(Integer, primary_key=True)
    parser_id   = Column(Integer, ForeignKey('parser.id'), nullable=False)
    file_id     = Column(Integer, ForeignKey('file.id'), nullable=False)
    started_at  = Column(DateTime, server_default=func.now())
    finished_at = Column(DateTime)
    status      = Column(String, default='started')
    
    # --------Relation-------------------
    parser     = relationship("Parser", back_populates="runs")
    file       = relationship("File", back_populates="parser_runs")
# Checked
class ErrorLog(Base):
    __tablename__ = 'error_log'
    
    id            = Column(Integer, primary_key=True)
    file_id       = Column(Integer, ForeignKey('file.id'), nullable=False)
    stage         = Column(String)
    message       = Column(Text)
    #created_at    = Column(DateTime, server_default=func.now())
    #parser_run_id = Column(Integer, ForeignKey('parser_run.id'), nullable=False)
    
    # --------Relation-------------------
    file = relationship("File",back_populates="ERROR")
