import os
import json
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()

class LearningPlanner:
    
    def __init__(self):
        self.api_provider = os.getenv("LLM_PROVIDER", "groq")
        
        if self.api_provider == "groq":
            try:
                from groq import Groq
                self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
                self.model = "llama-3.1-70b-versatile"
            except Exception as e:
                print(f"Groq initialization failed: {e}. Falling back to template mode.")
                self.api_provider = "template"
        
        elif self.api_provider == "gemini":
            try:
                import google.generativeai as genai
                genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
                self.client = genai.GenerativeModel('gemini-pro')
            except Exception as e:
                print(f"Gemini initialization failed: {e}. Falling back to template mode.")
                self.api_provider = "template"
    
    def generate_learning_plan(
        self,
        missing_skills: list,
        matched_skills: list,
        target_role: str,
        hours_per_week: int = 15,
        weeks: int = 8
    ) -> Dict:
        """Generate personalized learning plan"""
        
        prompt = self._build_prompt(missing_skills, matched_skills, target_role, hours_per_week, weeks)
        
        try:
            if self.api_provider == "groq":
                return self._generate_with_groq(prompt)
            elif self.api_provider == "gemini":
                return self._generate_with_gemini(prompt)
            else:
                return self._generate_fallback_plan(missing_skills, hours_per_week, weeks)
        except Exception as e:
            print(f"LLM generation failed: {e}")
            return self._generate_fallback_plan(missing_skills, hours_per_week, weeks)
    
    def _build_prompt(self, missing_skills, matched_skills, target_role, hours_per_week, weeks):
        """Build the prompt for LLM"""
        
        missing_skill_names = [
            s.get('name', s) if isinstance(s, dict) else s 
            for s in missing_skills[:10]
        ]
        matched_skill_names = [
            s.get('name', s) if isinstance(s, dict) else s 
            for s in matched_skills[:10]
        ]
        
        return f"""You are an expert career coach. Create a detailed learning plan in JSON format.

**Target Role:** {target_role}
**Time Available:** {hours_per_week} hours/week for {weeks} weeks
**Current Skills:** {', '.join(matched_skill_names) if matched_skill_names else 'None'}
**Skills to Learn:** {', '.join(missing_skill_names) if missing_skill_names else 'General skills'}

Return ONLY valid JSON with this structure:

{{
  "timeline": {{
    "total_weeks": {weeks},
    "hours_per_week": {hours_per_week}
  }},
  "learning_modules": [
    {{
      "title": "Master [Skill]",
      "skill": "skill_name",
      "priority": "high",
      "estimated_hours": 25,
      "topics": [
        {{
          "name": "Topic name",
          "hours": 8,
          "resources": [{{"title": "Resource", "url": "https://...", "type": "course"}}],
          "practice": "Exercise description"
        }}
      ]
    }}
  ],
  "projects": [
    {{
      "title": "Project name",
      "description": "Description",
      "skills_covered": ["skill1"],
      "estimated_hours": 30,
      "milestones": ["Setup", "Build", "Deploy"]
    }}
  ],
  "weekly_tasks": [
    {{
      "week": 1,
      "tasks": [
        {{
          "title": "Task",
          "category": "skill_building",
          "skill_tag": "Skill",
          "estimated_hours": 5,
          "priority": 2,
          "description": "Description"
        }}
      ]
    }}
  ]
}}

Focus on top 3 missing skills. Use free resources."""

    def _generate_with_groq(self, prompt: str) -> Dict:
        """Generate with Groq"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a career coach. Output only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=2500,
        )
        
        response_text = response.choices[0].message.content.strip()
        response_text = response_text.replace('```json', '').replace('```', '').strip()
        
        return json.loads(response_text)
    
    def _generate_with_gemini(self, prompt: str) -> Dict:
        """Generate with Gemini"""
        response = self.client.generate_content(prompt)
        response_text = response.text.strip()
        response_text = response_text.replace('```json', '').replace('```', '').strip()
        
        return json.loads(response_text)
    
    def _generate_fallback_plan(self, missing_skills: list, hours_per_week: int, weeks: int) -> Dict:
        """Template-based fallback plan"""
        
        top_skills = []
        for skill in missing_skills[:3]:
            if isinstance(skill, dict):
                top_skills.append(skill.get('name', 'Unknown'))
            else:
                top_skills.append(skill)
        
        if not top_skills:
            top_skills = ["Problem Solving", "System Design", "Coding Practice"]
        
        weekly_tasks = []
        for week in range(1, weeks + 1):
            skill_idx = (week - 1) % len(top_skills)
            skill = top_skills[skill_idx]
            
            weekly_tasks.append({
                "week": week,
                "tasks": [
                    {
                        "title": f"Study {skill} fundamentals - Week {week}",
                        "category": "skill_building",
                        "skill_tag": skill,
                        "estimated_hours": hours_per_week * 0.6,
                        "priority": 2,
                        "description": f"Learn {skill} through online resources"
                    },
                    {
                        "title": f"Practice {skill} - Week {week}",
                        "category": "project",
                        "skill_tag": skill,
                        "estimated_hours": hours_per_week * 0.4,
                        "priority": 2,
                        "description": f"Build projects using {skill}"
                    }
                ]
            })
        
        return {
            "timeline": {
                "total_weeks": weeks,
                "hours_per_week": hours_per_week
            },
            "learning_modules": [
                {
                    "title": f"Master {skill}",
                    "skill": skill,
                    "priority": "high" if i == 0 else "medium",
                    "estimated_hours": 30,
                    "topics": [
                        {
                            "name": f"{skill} Fundamentals",
                            "hours": 15,
                            "resources": [
                                {
                                    "title": f"{skill} Tutorial",
                                    "url": f"https://www.youtube.com/results?search_query={skill.replace(' ', '+')}+tutorial",
                                    "type": "video"
                                },
                                {
                                    "title": f"{skill} Documentation",
                                    "url": f"https://www.google.com/search?q={skill.replace(' ', '+')}+documentation",
                                    "type": "documentation"
                                }
                            ],
                            "practice": f"Build a simple project using {skill}"
                        },
                        {
                            "name": f"Advanced {skill}",
                            "hours": 15,
                            "resources": [
                                {
                                    "title": f"{skill} Advanced Course",
                                    "url": f"https://www.coursera.org/search?query={skill.replace(' ', '+')}",
                                    "type": "course"
                                }
                            ],
                            "practice": f"Build production-ready application with {skill}"
                        }
                    ]
                } for i, skill in enumerate(top_skills)
            ],
            "projects": [
                {
                    "title": f"Full Application with {top_skills[0]}",
                    "description": f"Build a complete application demonstrating {top_skills[0]}",
                    "skills_covered": top_skills,
                    "estimated_hours": 40,
                    "milestones": [
                        "Project setup",
                        "Core features",
                        "Advanced functionality",
                        "Testing",
                        "Deployment"
                    ]
                }
            ],
            "weekly_tasks": weekly_tasks
        }