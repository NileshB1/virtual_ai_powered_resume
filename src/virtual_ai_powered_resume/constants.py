# UI labels, messages and other string constants

APP_TITLE = "Nilesh's Virtual CV — Resume Assistant"
APP_DESCRIPTION = (
    "Ask about skills, experience, projects, achievements, "
    "architecture work, leadership, cloud, or anything career-related."
)

BUTTON_TRENDING = "📊 Show Trending Questions"
BUTTON_SKILLS = "⭐ What are Nilesh’s key skills?"
BUTTON_INTRO = "👤 Tell me about yourself"
BUTTON_CERTS = "🏅 Certifications achieved"

# --------------------------------------------
# Predefined queries mapping
# --------------------------------------------
PREDEFINED_QUERIES = {
    "Skills & Expertise": "What are Nilesh’s key technical and professional skills?",
    "Self Introduction": "Give a 2-3 lines self introduction about Nilesh.",
    "Certifications Achieved": "Certifications achieved"
}

TEXTBOX_LABEL = "Type your question about Nilesh’s career..."
THINKING_PLACEHOLDER = "🤖 Thinking..."

NO_QUESTIONS_YET = "No questions asked yet."

SHORT_INTRO = (
    "I am Nilesh Barge, a Principal Software Engineer known for designing "
    "cloud-native architectures, AI-driven platforms, and scalable enterprise solutions."
)

# -------------------------------------------
# Resume-related keywords based on YOUR CV
# -------------------------------------------
RESUME_KEYWORDS = [
    "nilesh", "barge", "Nilesh", "Barge", "experience", "exp", "skills", "skill",
    "technical skills", "projects", "cloud", "azure", "aws", "gcp", "devops",
    "python", "ai", "ml", "machine learning", "data" "analytics", "open to work",
    "platform", "architecture", "cloud-native", "microservices", "work",
    "docker", "kubernetes", "k8s", "helm", "tech stack", "projects",
    "grafana", "monitoring", "observability", "logs", "traces", "work summary",
    "principal engineer", "principal software engineer", "leadership",
    "lead engineer", "design", "scalability", "programming", "career-related",
    "performance", "distributed systems", "programming laguage", "java", "spring boot",
    "career", "professional", "resume", "cv", "programming laguages",
    "responsibilities", "roles", "job", "company", "key skills", "springboot",
    "education", "degree", "university", "certification", "certifications",
    "achievements", "awards", "patents", "programming", "languages spoken",
    "tell me about yourself", "certifications achieved", "what are nilesh’s key skills?",
    "what are your key skills?", "phone", "phone number", "contact", "contact number",
    "your email", "email", "linkedin", "link", "linkedin url", "linkedin profile"
]

# Greeting patterns that should be allowed
GREETING_PATTERNS = [
    r"^(hi|hello|hey|good morning|good afternoon|good evening|greetings|how are you?)$",
    r"^(hi|hello|hey|good morning|good afternoon|good evening|greetings|how are you?).*",
]

NON_RESUME_PATTERNS = [
    r"what is multiplication",
    r"give me advice",
    r"tell me a joke",
    r"what time is it",
    r"what's your name",
    r"how are you",
    r"what is calculation",
    r"what is 2\*2",
    r"what is 2\+2",
    r"what is the weather",
    r"solve this",
    r"calculate",
    r"who are you",
    r"can you cook",
    r"how to (?!.*(nilesh|barge|resume|experience|exp|skill|skills|background|work|career|lang|languages))",
    r"explain (?!.*(nilesh|barge|resume|experience|exp|skill|skills|background|work|career|lang|languages))",
    r"what is (?!.*(nilesh|barge|resume|experience|exp|skill|skills|background|work|career|lang|languages))",
]

RESUME_CLASSIFIER_SYSTEM_PROMPT = f"""
    You are a classifier that determines if a question is related to *Nilesh Barge's* professional background.

    A question is considered resume-related if it asks about:
    - Experience, roles, responsibilities
    - Cloud, DevOps, architecture, distributed systems
    - Python, AI/ML, Kubernetes, Grafana, observability
    - Career background, projects, achievements, certifications
    - Education or technical expertise
    - Programming, Programming languages, Java, Python

    Not resume-related:
    - Math, weather, general knowledge
    - Jokes, casual conversation, personal advice
    - Generic explanations unrelated to Nilesh's CV

    Respond ONLY with "YES" or "NO".
    """

GREETINGS_MESSAGE = (
    "Hello! I'm here to help you explore **Nilesh Barge’s professional background**.\n\n"
    "You can ask me about:\n"
    " Engineering experience\n"
    " Java, Spring Boot, Cloud, Kubernetes, Python, AI/ML work\n"
    " Projects, architecture design, observability\n"
    " Education, achievements, or certifications\n\n"
    "Feel free to ask something like: *“What are Nilesh’s key skills?”*"
)