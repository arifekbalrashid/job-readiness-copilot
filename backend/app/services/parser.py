import PyPDF2
import docx
import re
from typing import Dict, List

class DocumentParser:
    
    # Common tech skills database
    SKILLS_DATABASE = {
        "languages": ["python", "javascript", "java", "c++", "go", "rust", "typescript", "ruby", "php", "c#", "swift", "kotlin"],
        "frameworks": ["react", "angular", "vue", "django", "flask", "fastapi", "spring", "express", "nodejs", "next.js", "laravel"],
        "databases": ["postgresql", "mysql", "mongodb", "redis", "elasticsearch", "dynamodb", "cassandra", "sqlite"],
        "cloud": ["aws", "azure", "gcp", "docker", "kubernetes", "terraform", "jenkins", "circleci"],
        "tools": ["git", "github", "gitlab", "jira", "linux", "bash", "nginx", "apache"],
        "concepts": ["rest api", "graphql", "microservices", "system design", "agile", "ci/cd", "tdd", "devops", "machine learning", "ai"]
    }
    
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error reading PDF: {e}")
        return text
    
    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """Extract text from DOCX file"""
        text = ""
        try:
            doc = docx.Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            print(f"Error reading DOCX: {e}")
        return text
    
    @staticmethod
    def extract_skills(text: str) -> Dict[str, List[str]]:
        """Extract skills from text using keyword matching"""
        text_lower = text.lower()
        found_skills = {}
        
        for category, skills in DocumentParser.SKILLS_DATABASE.items():
            found = []
            for skill in skills:
                # Look for whole word matches
                pattern = r'\b' + re.escape(skill) + r'\b'
                if re.search(pattern, text_lower):
                    found.append(skill)
            if found:
                found_skills[category] = found
        
        return found_skills
    
    @staticmethod
    def extract_years_of_experience(text: str) -> float:
        """Extract total years of experience"""
        patterns = [
            r'(\d+)\+?\s*years?\s*of\s*experience',
            r'experience[:\s]+(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*experience',
        ]
        
        years = []
        for pattern in patterns:
            matches = re.findall(pattern, text.lower())
            years.extend([int(m) for m in matches])
        
        return max(years) if years else 0
    
    @staticmethod
    def parse_resume(text: str) -> Dict:
        """Parse resume and extract structured data"""
        skills = DocumentParser.extract_skills(text)
        years_exp = DocumentParser.extract_years_of_experience(text)
        
        # Extract email
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        emails = re.findall(email_pattern, text)
        
        return {
            "skills": skills,
            "years_experience": years_exp,
            "email": emails[0] if emails else None,
            "raw_text_length": len(text)
        }
    
    @staticmethod
    def parse_job_description(text: str) -> Dict:
        """Parse job description and extract requirements"""
        skills = DocumentParser.extract_skills(text)
        years_exp = DocumentParser.extract_years_of_experience(text)
        
        # Extract seniority level
        text_lower = text.lower()
        level = "mid"
        if "senior" in text_lower or "sr." in text_lower:
            level = "senior"
        elif "junior" in text_lower or "entry" in text_lower:
            level = "junior"
        elif "lead" in text_lower or "principal" in text_lower or "staff" in text_lower:
            level = "lead"
        
        return {
            "required_skills": skills,
            "years_experience_required": years_exp,
            "level": level
        } 