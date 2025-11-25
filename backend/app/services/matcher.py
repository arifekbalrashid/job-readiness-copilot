from typing import Dict, List, Tuple

class SkillMatcher:
    
    @staticmethod
    def calculate_skill_overlap(resume_skills: Dict, jd_skills: Dict) -> Tuple[List, List, float]:
        """Calculate overlap between resume and JD skills"""
        
        # Flatten skill lists
        resume_all = []
        for skills in resume_skills.values():
            resume_all.extend(skills)
        
        jd_all = []
        for skills in jd_skills.values():
            jd_all.extend(skills)
        
        resume_set = set(resume_all)
        jd_set = set(jd_all)
        
        matched = list(resume_set.intersection(jd_set))
        missing = list(jd_set - resume_set)
        
        # Calculate overlap percentage
        overlap = len(matched) / len(jd_set) if jd_set else 0
        
        return matched, missing, overlap
    
    @staticmethod
    def calculate_readiness_score(
        resume_data: Dict,
        jd_data: Dict,
        matched_skills: List,
        missing_skills: List
    ) -> int:
        """Calculate overall readiness score (0-100)"""
        
        # Skill match score (0-70 points)
        resume_all_skills = sum(len(v) for v in resume_data.get("skills", {}).values())
        jd_all_skills = sum(len(v) for v in jd_data.get("required_skills", {}).values())
        
        if jd_all_skills > 0:
            skill_score = (len(matched_skills) / jd_all_skills) * 70
        else:
            skill_score = 50
        
        # Experience match score (0-20 points)
        resume_exp = resume_data.get("years_experience", 0)
        required_exp = jd_data.get("years_experience_required", 0)
        
        if required_exp > 0:
            exp_ratio = min(resume_exp / required_exp, 1.0)
            exp_score = exp_ratio * 20
        else:
            exp_score = 15
        
        # Bonus points (0-10)
        bonus = 10 if resume_exp >= required_exp else 5
        
        total_score = int(skill_score + exp_score + bonus)
        return min(total_score, 100)
    
    @staticmethod
    def generate_analysis(resume_data: Dict, jd_data: Dict) -> Dict:
        """Generate complete analysis"""
        
        matched_skills, missing_skills, overlap = SkillMatcher.calculate_skill_overlap(
            resume_data.get("skills", {}),
            jd_data.get("required_skills", {})
        )
        
        readiness_score = SkillMatcher.calculate_readiness_score(
            resume_data, jd_data, matched_skills, missing_skills
        )
        
        # Generate recommendations
        recommendations = []
        if len(missing_skills) > 0:
            recommendations.append(f"Focus on learning: {', '.join(missing_skills[:3])}")
        if resume_data.get("years_experience", 0) < jd_data.get("years_experience_required", 0):
            recommendations.append("Build projects to demonstrate experience")
        if readiness_score < 70:
            recommendations.append("Consider similar roles with lower requirements while building skills")
        else:
            recommendations.append("You're well-prepared! Start applying and practicing interviews")
        
        # Strengths and weaknesses
        strengths = [f"Proficient in {skill}" for skill in matched_skills[:5]]
        if not strengths:
            strengths = ["Review your resume to highlight relevant experience"]
            
        weaknesses = [f"Missing {skill}" for skill in missing_skills[:5]]
        if not weaknesses:
            weaknesses = ["No major skill gaps identified"]
        
        return {
            "readiness_score": readiness_score,
            "matched_skills": [
                {
                    "name": skill,
                    "proficiency": "intermediate",
                    "confidence": 0.8
                } for skill in matched_skills
            ],
            "missing_skills": [
                {
                    "name": skill,
                    "category": "technical",
                    "priority": "high" if i < 3 else "medium",
                    "reason": f"Required for the role"
                } for i, skill in enumerate(missing_skills)
            ],
            "strengths": strengths,
            "weaknesses": weaknesses,
            "recommendations": recommendations
        }