# evaluation_model.py
from typing import List, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer, util
from transformers import pipeline

# Embedding model (fast, ~80MB)
_embed = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Sentiment for soft-skill signal (polarity as proxy for confidence/clarity)
_sentiment = pipeline("sentiment-analysis")

def _cosine_sim(a, b) -> float:
    return util.cos_sim(a, b).item()

def evaluate_answer(candidate_answer: str, ideal_points: List[str]) -> Tuple[float, str]:
    """
    Score 0-10 using cosine similarity between candidate answer and joined key points.
    """
    candidate_answer = (candidate_answer or "").strip()
    if not candidate_answer:
        return 0.0, "No answer provided."

    target_text = " ; ".join(ideal_points) if ideal_points else ""
    emb_c = _embed.encode(candidate_answer, convert_to_tensor=True)
    emb_t = _embed.encode(target_text, convert_to_tensor=True)

    sim = _cosine_sim(emb_c, emb_t)
    # Map [-1,1] → [0,10] with mild curve; MiniLM sims usually in [0, 0.8]
    sim_clamped = max(0.0, min(1.0, (sim + 1.0) / 2.0))
    score = round(10.0 * (0.6 * sim_clamped + 0.4 * min(1.0, len(candidate_answer.split()) / 80.0)), 2)

    # Feedback buckets
    if score >= 8.0:
        fb = "Strong, covers key points with clarity."
    elif score >= 6.0:
        fb = "Decent answer; add more specifics and examples."
    elif score >= 4.0:
        fb = "Partial; missing several essentials."
    else:
        fb = "Weak; revisit fundamentals for this topic."

    return float(score), fb

def analyze_soft_skills(text: str) -> dict:
    """
    Heuristic: sentiment + verbosity + filler count → 0-10.
    """
    clean = (text or "").strip()
    if not clean:
        return {"soft_score": 2.0, "notes": "No response; cannot assess."}

    # Sentiment confidence
    s = _sentiment(clean[:512])[0]  # {'label': 'POSITIVE', 'score': 0.99}
    sent_score = s["score"]
    if s["label"] == "NEGATIVE":
        sent_score = 1 - sent_score

    # Verbosity (optimal ~80-160 words)
    words = clean.split()
    n = len(words)
    if n < 30:
        verb = 0.4
    elif n <= 160:
        verb = 1.0
    else:
        verb = max(0.4, 1.6 - n / 160.0)

    # Filler penalty
    fillers = ["um", "uh", "like", "you know", "kind of", "sort of", "basically"]
    filler_count = sum(clean.lower().count(f) for f in fillers)
    filler_pen = max(0.0, 1.0 - 0.1 * filler_count)

    soft = 10.0 * (0.5 * sent_score + 0.3 * verb + 0.2 * filler_pen)
    soft = round(min(10.0, max(0.0, soft)), 2)

    notes = []
    notes.append("Positive, confident tone." if sent_score >= 0.6 else "Tone uncertain or neutral.")
    notes.append("Good level of detail." if verb >= 0.9 else "Too brief; add depth.")
    if filler_count > 2:
        notes.append("Reduce filler words for clarity.")

    return {"soft_score": soft, "notes": " ".join(notes)}
