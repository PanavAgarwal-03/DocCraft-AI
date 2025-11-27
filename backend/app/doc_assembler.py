"""
Document Assembler - Export documents to .docx or .pptx formats
"""
from typing import List, Dict
from docx import Document as DocxDocument
from pptx import Presentation
from app.core.config import settings

class DocumentAssembler:
    """Assemble and export documents in various formats"""
    
    def export_to_docx(self, project_data: Dict, sections: List[Dict]) -> bytes:
        """
        Export project to Word document (.docx)
        
        Args:
            project_data: Project metadata (title, description, etc.)
            sections: List of section dictionaries with title and content
            
        Returns:
            Bytes of the generated .docx file
        """
        doc = DocxDocument()
        
        # Add title
        doc.add_heading(project_data.get("title", "Untitled Project"), 0)
        
        # Add description if available
        if project_data.get("description"):
            doc.add_paragraph(project_data["description"])
        
        # Add sections
        for section in sorted(sections, key=lambda x: x.get("order_index", 0)):
            doc.add_heading(section.get("title", "Untitled Section"), level=1)
            content = section.get("content", "")
            if content:
                # Split content into paragraphs for better formatting
                paragraphs = content.split('\n\n')
                for para in paragraphs:
                    if para.strip():
                        doc.add_paragraph(para.strip())
        
        # Save to bytes
        from io import BytesIO
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.read()
    
    def export_to_pptx(self, project_data: Dict, sections: List[Dict]) -> bytes:
        """
        Export project to PowerPoint presentation (.pptx)
        
        Args:
            project_data: Project metadata (title, description, etc.)
            sections: List of section dictionaries with title and content
            
        Returns:
            Bytes of the generated .pptx file
        """
        prs = Presentation()
        
        # Title slide
        title_slide_layout = prs.slide_layouts[0]
        slide = prs.slides.add_slide(title_slide_layout)
        title = slide.shapes.title
        subtitle = slide.placeholders[1]
        
        title.text = project_data.get("title", "Untitled Project")
        subtitle.text = project_data.get("description", "")
        
        # Content slides
        for section in sorted(sections, key=lambda x: x.get("order_index", 0)):
            bullet_slide_layout = prs.slide_layouts[1]
            slide = prs.slides.add_slide(bullet_slide_layout)
            shapes = slide.shapes
            
            title_shape = shapes.title
            body_shape = shapes.placeholders[1]
            
            title_shape.text = section.get("title", "Untitled Section")
            tf = body_shape.text_frame
            content = section.get("content", "")
            if content:
                # Clear default text and add content
                tf.clear()
                p = tf.paragraphs[0]
                p.text = content
                p.level = 0
        
        # Save to bytes
        from io import BytesIO
        buffer = BytesIO()
        prs.save(buffer)
        buffer.seek(0)
        return buffer.read()


