"""
Pydantic Schemas for Request/Response Validation
"""
from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional, List
from datetime import datetime


# User Schemas
class UserCreate(BaseModel):
    """Schema for user registration"""
    email: EmailStr
    password: str


# Auth Schemas
class Token(BaseModel):
    """Schema for JWT token response"""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Schema for token payload data"""
    email: Optional[str] = None
    user_id: Optional[int] = None


# Project Schemas
class ProjectCreate(BaseModel):
    """Schema for creating a new project"""
    title: str
    doc_type: str  # "docx" or "pptx"
    topic_prompt: Optional[str] = None
    sections: List[str]  # List of section titles


class ProjectOut(BaseModel):
    """Schema for project response"""
    id: int
    title: str
    doc_type: str
    topic_prompt: Optional[str] = None
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ProjectDetailResponse(BaseModel):
    """Schema for project detail with sections"""
    id: int
    title: str
    doc_type: str
    topic_prompt: Optional[str] = None
    sections: List["SectionOut"]
    
    model_config = ConfigDict(from_attributes=True)


# Section Schemas
class SectionOut(BaseModel):
    """Schema for section response"""
    id: int
    index: int
    title: str
    generated_text: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


# Revision Schemas
class RevisionOut(BaseModel):
    """Schema for revision response"""
    id: int
    content: str
    prompt_used: str
    action_type: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Comment Schemas
class CommentCreate(BaseModel):
    """Schema for creating a comment"""
    text: str


# Refinement Schemas
class RefineContentRequest(BaseModel):
    """Schema for refining section content"""
    section_id: int
    refinement_prompt: str


# Update forward references for Pydantic v2
ProjectDetailResponse.model_rebuild()

