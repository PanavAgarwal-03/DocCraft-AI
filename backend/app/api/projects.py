"""
Projects API Endpoints

Project management and AI content generation routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List

from fastapi.responses import Response

from app.db import get_db
from app import schemas, models
from app.api.auth import get_current_user
from app.llm_adapter import LLMAdapter
from app.doc_assembler import DocumentAssembler

router = APIRouter()


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: schemas.ProjectCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Create a new project with sections
    
    Creates a Project row and associated Section rows based on the sections list.
    For docx: sections are document sections
    For pptx: sections are slide titles
    """
    # Validate doc_type
    if project_data.doc_type not in ["docx", "pptx"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="doc_type must be 'docx' or 'pptx'"
        )
    
    # Convert doc_type string to enum
    doc_type_enum = models.DocumentType.DOCX if project_data.doc_type == "docx" else models.DocumentType.PPTX
    
    # Create project
    new_project = models.Project(
        user_id=current_user.id,
        title=project_data.title,
        doc_type=doc_type_enum,
        topic_prompt=project_data.topic_prompt
    )
    db.add(new_project)
    db.flush()  # Flush to get project.id
    
    # Create sections
    for index, section_title in enumerate(project_data.sections):
        section = models.Section(
            project_id=new_project.id,
            index=index,
            title=section_title,
            generated_text=""  # Start with empty string
        )
        db.add(section)
    
    db.commit()
    db.refresh(new_project)
    
    return {"project_id": new_project.id}


@router.get("/", response_model=List[schemas.ProjectOut])
async def list_projects(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    List all projects for the current user
    """
    stmt = select(models.Project).where(models.Project.user_id == current_user.id)
    projects = db.execute(stmt).scalars().all()
    return projects


@router.get("/{project_id}", response_model=schemas.ProjectDetailResponse)
async def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Get a single project with all sections
    
    Returns project details including all associated sections.
    Only the project owner can access.
    """
    stmt = select(models.Project).where(models.Project.id == project_id)
    project = db.execute(stmt).scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Check ownership
    if project.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this project"
        )
    
    # Load sections
    sections_stmt = select(models.Section).where(
        models.Section.project_id == project_id
    ).order_by(models.Section.index)
    sections = db.execute(sections_stmt).scalars().all()
    
    # Convert doc_type enum to string
    doc_type_str = project.doc_type.value
    
    # Construct response - sections will be serialized by SectionOut schema
    return schemas.ProjectDetailResponse(
        id=project.id,
        title=project.title,
        doc_type=doc_type_str,
        topic_prompt=project.topic_prompt,
        sections=sections
    )


@router.post("/{project_id}/generate", response_model=dict)
async def generate_content(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Generate initial AI content for all sections/slides
    
    For each section in the project, generates AI content using the LLM adapter
    and saves it to the section. Creates a Revision record for each generation.
    """
    # Get project
    stmt = select(models.Project).where(models.Project.id == project_id)
    project = db.execute(stmt).scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Check ownership
    if project.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this project"
        )
    
    # Get all sections ordered by index
    sections_stmt = select(models.Section).where(
        models.Section.project_id == project_id
    ).order_by(models.Section.index)
    sections = db.execute(sections_stmt).scalars().all()
    
    if not sections:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Project has no sections to generate content for"
        )
    
    # Initialize LLM adapter
    llm = LLMAdapter()
    
    # Generate content for each section
    for section in sections:
        # Build prompt
        topic_context = project.topic_prompt or "the topic"
        prompt = (
            f"Write a well-structured section titled '{section.title}' about '{topic_context}'. "
            f"Focus on clarity, actionable insights, and a professional tone. Length: 150-200 words."
        )
        
        # Generate content using LLM adapter
        context = {
            "project": project.title,
            "section": section.title
        }
        generated_text = llm.generate_for_section(prompt, context)
        
        # Update section with generated text
        section.generated_text = generated_text
        
        # Create revision record
        revision = models.Revision(
            section_id=section.id,
            content=generated_text,
            prompt_used=prompt,
            action_type=models.ActionType.INITIAL,
            feedback=None
        )
        db.add(revision)
    
    db.commit()
    
    return {"status": "generated"}


@router.post("/sections/{section_id}/refine", response_model=dict)
async def refine_section(
    section_id: int,
    refine_data: schemas.RefineContentRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Refine content for a specific section
    
    Takes existing section content and refines it based on the refinement prompt.
    Creates a new Revision record with action_type="refine".
    """
    # Get section
    stmt = select(models.Section).where(models.Section.id == section_id)
    section = db.execute(stmt).scalar_one_or_none()
    
    if not section:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Section not found"
        )
    
    # Get project to check ownership
    project_stmt = select(models.Project).where(models.Project.id == section.project_id)
    project = db.execute(project_stmt).scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Check ownership
    if project.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this project"
        )
    
    if not section.generated_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Section has no content to refine"
        )
    
    # Initialize LLM adapter
    llm = LLMAdapter()
    
    # Refine content
    refined_text = llm.refine_content(section.generated_text, refine_data.refinement_prompt)
    
    # Update section with refined text
    section.generated_text = refined_text
    
    # Create revision record
    revision = models.Revision(
        section_id=section.id,
        content=refined_text,
        prompt_used=refine_data.refinement_prompt,
        action_type=models.ActionType.REFINE,
        feedback=None
    )
    db.add(revision)
    db.commit()
    
    return {"status": "refined", "content": refined_text}


@router.get("/{project_id}/export")
async def export_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Export project to .docx or .pptx format
    
    Returns the document file for download.
    """
    # Get project
    stmt = select(models.Project).where(models.Project.id == project_id)
    project = db.execute(stmt).scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Check ownership
    if project.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this project"
        )
    
    # Get all sections ordered by index
    sections_stmt = select(models.Section).where(
        models.Section.project_id == project_id
    ).order_by(models.Section.index)
    sections = db.execute(sections_stmt).scalars().all()
    
    if not sections:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Project has no sections to export"
        )
    
    # Prepare project data
    project_data = {
        "title": project.title,
        "description": project.topic_prompt or "",
    }
    
    # Prepare sections data
    sections_data = [
        {
            "title": section.title,
            "content": section.generated_text or "",
            "order_index": section.index
        }
        for section in sections
    ]
    
    # Initialize document assembler
    assembler = DocumentAssembler()
    
    # Export based on document type
    if project.doc_type == models.DocumentType.DOCX:
        file_bytes = assembler.export_to_docx(project_data, sections_data)
        filename = f"{project.title.replace(' ', '_')}.docx"
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    else:  # PPTX
        file_bytes = assembler.export_to_pptx(project_data, sections_data)
        filename = f"{project.title.replace(' ', '_')}.pptx"
        media_type = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    
    return Response(
        content=file_bytes,
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

