"""
SQLAlchemy Database Models
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db import Base
import enum


class DocumentType(str, enum.Enum):
    """Document type enumeration"""
    DOCX = "docx"
    PPTX = "pptx"


class ActionType(str, enum.Enum):
    """Revision action type enumeration"""
    INITIAL = "initial"
    REFINE = "refine"


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    
    # Relationships
    projects = relationship("Project", back_populates="user")
    comments = relationship("Comment", back_populates="user")


class Project(Base):
    """Project model"""
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    doc_type = Column(Enum(DocumentType), nullable=False)
    topic_prompt = Column(Text)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="projects")
    sections = relationship("Section", back_populates="project", cascade="all, delete-orphan")


class Section(Base):
    """Section model"""
    __tablename__ = "sections"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    index = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    generated_text = Column(Text)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    
    # Relationships
    project = relationship("Project", back_populates="sections")
    revisions = relationship("Revision", back_populates="section", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="section", cascade="all, delete-orphan")


class Revision(Base):
    """Revision model"""
    __tablename__ = "revisions"
    
    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False)
    content = Column(Text, nullable=False)
    prompt_used = Column(Text, nullable=False)
    action_type = Column(Enum(ActionType), nullable=False)
    feedback = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    
    # Relationships
    section = relationship("Section", back_populates="revisions")


class Comment(Base):
    """Comment model"""
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    
    # Relationships
    section = relationship("Section", back_populates="comments")
    user = relationship("User", back_populates="comments")

