import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
SECRET_KEY = os.getenv("SECRET_KEY", "nexus-interview-secret-2024")
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

MAX_QUESTIONS = 12
CODE_CHALLENGE_AT = [4]
BEHAVIORAL_AT = [7]
