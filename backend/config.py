import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./real_estate.db")
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
