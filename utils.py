# utils.py
import re
from collections import Counter

# 🔑 Match keys exactly with QUESTION_BANK
tech_labels = {
    "Java Full Stack (React)": "java_fullstack_react",
    "MERN Stack": "mern_stack",
    "MEAN Stack": "mean_stack",
    ".NET Full Stack": "dotnet_stack",
    "Data Science": "data_science",
    "Artificial Intelligence": "artificial_intelligence",
}

def difficulty_plan(total: int):
    """
    Split questions: ~40% easy, 40% medium, 20% hard.
    """
    easy = round(total * 0.4)
    medium = round(total * 0.4)
    hard = max(1, total - easy - medium)
    return {"easy": easy, "medium": medium, "hard": hard}

def safe_filename(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", name).strip("_").lower()

def summarize_interview(candidate: dict, answers: list) -> dict:
    counts = Counter([a["difficulty"] for a in answers])
    avg_score = sum(a["score"] for a in answers) / max(1, len(answers))
    soft_scores = [a["soft"]["soft_score"] for a in answers if a.get("soft")]
    soft_avg = sum(soft_scores) / max(1, len(soft_scores)) if soft_scores else 5.0
    return {
        "candidate": candidate,
        "counts": {
            "easy": counts.get("easy", 0),
            "medium": counts.get("medium", 0),
            "hard": counts.get("hard", 0),
            "total": len(answers)
        },
        "technical_score": round(avg_score, 2),
        "soft_skills_score": round(soft_avg, 2),
    }
