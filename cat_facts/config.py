import os
from dotenv import load_dotenv

load_dotenv()

class CatFactsConfig:
    CAT_API_URL = os.getenv("CAT_API_URL", "https://catfact.ninja")
    CACHE_TTL = 300  # 5 minutes
    MAX_FACT_LENGTH = 1000

config = CatFactsConfig()