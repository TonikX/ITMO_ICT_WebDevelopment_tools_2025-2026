import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "Hackathon Management System"
    
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-default-key-for-lab")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
    
    DATABASE_URL: str = os.getenv("DATABASE_URL")

settings = Settings()