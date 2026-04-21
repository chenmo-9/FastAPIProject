# 验证环境快照：
# Python 3.12.x

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# =========================
# Base Path
# =========================

BASE_DIR = Path(__file__).resolve().parent

# =========================
# Environment Config
# =========================

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))

APP_DEBUG = os.getenv("APP_DEBUG", "true").lower() == "true"

# =========================
# Knowledge Base / RAG Config
# =========================

KNOWLEDGE_FILE = BASE_DIR / "knowledge.txt"
CHROMA_DIR = BASE_DIR / "chroma_db"
CHROMA_COLLECTION_NAME = "rag_demo"

TOP_K = 3
CHUNK_SIZE = 100
CHUNK_OVERLAP = 20

# =========================
# Cache Strategy Config
# =========================

WEATHER_CACHE_TTL = 60
USER_INFO_CACHE_TTL = 300