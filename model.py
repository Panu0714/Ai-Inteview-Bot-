import random

def score_candidate(answers):
    """
    ML-like scoring: 
    - technical = avg relevance from NLP
    - soft skills = random baseline (or later train with dataset)
    """
    technical_score = sum(answers) / len(answers)
    soft_skill_score = random.randint(60, 90)  # placeholder
    final_score = (technical_score * 0.7) + (soft_skill_score * 0.3)
    return {
        "technical": round(technical_score, 2),
        "soft_skills": soft_skill_score,
        "final": round(final_score, 2)
    }
