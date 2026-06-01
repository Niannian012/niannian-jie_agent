"""应用配置"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """基础配置"""
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")

    # ===== LLM 配置 =====
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
    LLM_API_KEY = os.getenv("LLM_API_KEY", "sk-...")
    LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")

    # ===== TTS 配置 =====
    # 后端: "edge" (免费微软TTS) 或 "fish" (Fish Audio声音克隆)
    TTS_BACKEND = os.getenv("TTS_BACKEND", "edge")

    # Fish Audio 声音克隆配置（TTS_BACKEND=fish 时需要）
    FISH_AUDIO_API_KEY = os.getenv("FISH_AUDIO_API_KEY", "")
    FISH_AUDIO_VOICE_ID = os.getenv("FISH_AUDIO_VOICE_ID", "")
    FISH_AUDIO_BASE_URL = os.getenv("FISH_AUDIO_BASE_URL", "https://api.fish.audio/v1")

    # ===== 记忆配置 =====
    MAX_HISTORY_TURNS = 20

    # ===== 情绪配置 =====
    EMOTION_DECAY_RATE = 0.03

    # ===== 数据目录 =====
    DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
