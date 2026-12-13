from typing import Dict, List, Optional
from pydantic import BaseModel


class ResumeUploadResponse(BaseModel):
    filename: str
    cloudinary_url: str
    extracted_text_preview: str


class ContactInfo(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    location: Optional[str] = None


class ProjectItem(BaseModel):
    name: str
    description: str = ""
    duration: Optional[str] = None
    tech_stack: List[str] = []
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    link: Optional[str] = None
    bullets: List[str] = []


class ExperienceItem(BaseModel):
    role: str
    organization: str
    duration: Optional[str] = None
    location: Optional[str] = None
    bullets: List[str] = []


class EducationItem(BaseModel):
    institution: str
    degree: str
    duration: Optional[str] = None
    location: Optional[str] = None
    cgpa_or_score: Optional[str] = None


class ExtracurricularItem(BaseModel):
    activity: str
    role: Optional[str] = None
    duration: Optional[str] = None
    description: str = ""
    bullets: List[str] = []


class StructuredResumeResponse(BaseModel):
    filename: str
    cloudinary_url: str
    extracted_text: str
    contact: Optional[ContactInfo] = None
    skills: List[str] = []
    skill_categories: Dict[str, List[str]] = {}
    projects: List[ProjectItem] = []
    experience: List[ExperienceItem] = []
    education: List[EducationItem] = []
    coursework: List[str] = []
    achievements: List[str] = []
    extracurriculars: List[ExtracurricularItem] = []


class ResumeRecordResponse(BaseModel):
    filename: str
    cloudinary_url: Optional[str]
    extracted_text: str
    structured_data: dict
    uploaded_at: str

    class Config:
        from_attributes = True