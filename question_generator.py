import random

# --- Predefined datasets ---
JAVA_FULLSTACK_QUESTIONS = {
    "easy": [
        "What is a class in Java?",
        "Explain the difference between JDK, JRE, and JVM.",
        "What is inheritance in OOP?",
    ],
    "medium": [
        "Explain multithreading in Java with an example.",
        "What are Servlets in Java?",
        "What is Spring Boot and why is it used?",
    ],
    "hard": [
        "How does garbage collection work internally in Java?",
        "Explain microservices architecture using Spring Boot.",
        "What are design patterns you used in Java projects?",
    ],
}

MERN_STACK_QUESTIONS = {
    "easy": [
        "What is React? Why is it popular?",
        "Explain the difference between Node.js and traditional servers.",
        "What is MongoDB?",
    ],
    "medium": [
        "How does the virtual DOM work in React?",
        "Explain middleware in Express.js.",
        "How do you structure a MERN stack project?",
    ],
    "hard": [
        "How do you optimize MongoDB queries?",
        "Explain server-side rendering in React.",
        "How would you design a secure MERN stack authentication system?",
    ],
}

MEAN_STACK_QUESTIONS = {
    "easy": [
        "What does MEAN stand for?",
        "Explain the role of Angular in MEAN stack.",
        "What is MongoDB used for?",
    ],
    "medium": [
        "How do Angular services work?",
        "Explain routing in Angular.",
        "How does Express handle requests?",
    ],
    "hard": [
        "Explain dependency injection in Angular with an example.",
        "How would you scale a MEAN stack app for millions of users?",
        "What are Angular reactive forms?",
    ],
}

DOTNET_STACK_QUESTIONS = {
    "easy": [
        "What is .NET framework?",
        "Explain the difference between C# and Java.",
        "What is ASP.NET MVC?",
    ],
    "medium": [
        "What is Entity Framework in .NET?",
        "How do you handle authentication in ASP.NET Core?",
        "Explain middleware in .NET Core.",
    ],
    "hard": [
        "What are microservices in .NET?",
        "Explain dependency injection in ASP.NET Core.",
        "How do you handle performance optimization in .NET?",
    ],
}

DATA_SCIENCE_QUESTIONS = {
    "easy": [
        "What is supervised learning?",
        "What is the difference between classification and regression?",
        "Explain overfitting in ML.",
    ],
    "medium": [
        "What is PCA and why is it used?",
        "Explain confusion matrix in ML.",
        "What is cross-validation?",
    ],
    "hard": [
        "Explain Gradient Boosting vs Random Forest.",
        "How does backpropagation work in neural networks?",
        "What is reinforcement learning?",
    ],
}

AI_QUESTIONS = {
    "easy": [
        "What is Artificial Intelligence?",
        "What is the difference between AI and Machine Learning?",
        "Give examples of AI in daily life.",
    ],
    "medium": [
        "What is Natural Language Processing?",
        "Explain CNNs and their applications.",
        "What is the Turing Test?",
    ],
    "hard": [
        "How do transformers work in NLP?",
        "Explain attention mechanism in detail.",
        "What are ethical concerns in AI?",
    ],
}


# 🔑 FIXED: keys now match your app.py `tech_labels`
QUESTION_BANK = {
    "java_fullstack_react": JAVA_FULLSTACK_QUESTIONS,
    "mern_stack": MERN_STACK_QUESTIONS,
    "mean_stack": MEAN_STACK_QUESTIONS,
    "dotnet_stack": DOTNET_STACK_QUESTIONS,
    "data_science": DATA_SCIENCE_QUESTIONS,
    "artificial_intelligence": AI_QUESTIONS,
}


def generate_question_batch(subject: str, plan: dict):
    """
    Generate a batch of structured questions.
    - subject: track name (e.g., "java_fullstack_react")
    - plan: dict with counts per difficulty (e.g., {"easy": 4, "medium": 4, "hard": 2})
    Returns: list of dicts with question, topic, difficulty, key_points, hints
    """
    subject = subject.lower().replace(" ", "_")
    if subject not in QUESTION_BANK:
        return [{
            "question": "Invalid subject",
            "topic": subject,
            "difficulty": "N/A",
            "key_points": [],
            "hints": []
        }]

    result = []
    for difficulty, count in plan.items():
        if difficulty not in QUESTION_BANK[subject]:
            continue
        pool = QUESTION_BANK[subject][difficulty]
        selected = random.sample(pool, min(count, len(pool)))

        for q in selected:
            result.append({
                "question": q,
                "topic": subject,
                "difficulty": difficulty,
                "key_points": [],   # placeholder for evaluation
                "hints": []         # optional hints
            })

    return result
