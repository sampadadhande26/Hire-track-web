import os
from PyPDF2 import PdfReader
from docx import Document
from django.conf import settings


class ResumeParserService:
    def __init__(self, resume):
        self.resume = resume

    def extract_text(self):
        file_path = self.resume.file.path
        ext = self.resume.file_type.lower()
        if ext == 'pdf':
            return self._extract_pdf_text(file_path)
        elif ext == 'docx':
            return self._extract_docx_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")

    def _extract_pdf_text(self, file_path):
        text_parts = []
        reader = PdfReader(file_path)
        for page in reader.pages:
            text_parts.append(page.extract_text() or '')
        return "\n".join(text_parts)

    def _extract_docx_text(self, file_path):
        doc = Document(file_path)
        text_parts = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells]
                text_parts.append(" | ".join(row_text))
        return "\n".join(text_parts)


class AIAnalysisService:
    """AI analysis service - works with or without OpenAI API key"""
    
    def __init__(self, resume):
        self.resume = resume

    def analyze(self):
        """Analyze resume - with or without AI API key"""
        text = self.resume.extracted_text
        if not text:
            raise ValueError("No extracted text available")
        
        # Basic extraction without AI - extract what we can from text
        user = self.resume.user
        
        # Try to find basic info using pattern matching
        import re
        
        # Find email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+', text)
        email = email_match.group(0) if email_match else None
        
        # Find phone
        phone_match = re.search(r'[\d\s\-\(\)]{10,}', text)
        phone = phone_match.group(0).strip() if phone_match else None
        
        # Create basic parsed data without AI
        from .models import ParsedResumeData
        parsed_record = ParsedResumeData.objects.create(
            resume=self.resume,
            full_name=None,
            email=email,
            phone=phone,
            current_designation=None,
            total_experience=None,
            skills_data={},
            education_data=[],
            experience_data=[],
            internship_data=[],
            certification_data=[],
            project_data=[],
            raw_ai_resonse="Basic extraction without AI - API key not configured",
        )
        
        # Do basic skill extraction
        self._basic_skill_extraction(user, text)
        
        return parsed_record

    def _basic_skill_extraction(self, user, text):
        """Extract basic skills from resume text without AI"""
        import re
        
        # Common tech skills to look for
        tech_skills = [
            'python', 'javascript', 'java', 'c++', 'c#', 'html', 'css',
            'sql', 'mysql', 'postgresql', 'mongodb', 'aws', 'docker',
            'git', 'jenkins', 'jenkins', 'jenkins', 'ci/cd',
            'excel', 'powerpoint', 'word', 'project management'
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in tech_skills:
            if skill in text_lower:
                found_skills.append(skill)
                # Create skill entry
                TechnicalSkill.objects.get_or_create(
                    user=user,
                    name=skill,
                    category='programming_languages',
                    defaults={
                        'proficiency_level': 'beginner', 
                        'years_of_experience': 0,
                        'is_extracted': True
                    }
                )
        
        # Basic education detection
        edu_keywords = ['bachelor', 'master', 'phd', 'degree', 'university', 'college']
        for kw in edu_keywords:
            if kw in text_lower:
                pass  # Basic detection - full education parsing requires AI