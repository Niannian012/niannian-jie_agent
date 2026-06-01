"""Flask 应用工厂"""
import atexit
import logging
from flask import Flask
from .routes.pages import pages_bp
from .routes.chat import chat_bp
from .engine.llm_client import LLMClient
from .engine.emotion_engine import EmotionEngine
from .engine.tts_engine import TTSEngine
from .engine.task_engine import TaskEngine
from .engine.computer_agent import ComputerAgent
from .engine.search_engine import SearchEngine
from .memory.conversation import ConversationMemory


def create_app(config_class=None):
    """创建 Flask 应用"""
    app = Flask(__name__)

    if config_class is None:
        from config import Config
        config_class = Config
    app.config.from_object(config_class)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # 初始化核心组件
    llm_client = LLMClient(
        base_url=app.config["LLM_BASE_URL"],
        api_key=app.config["LLM_API_KEY"],
        model=app.config["LLM_MODEL"],
    )
    emotion_engine = EmotionEngine(llm_client)
    conversation_memory = ConversationMemory(
        max_turns=app.config["MAX_HISTORY_TURNS"],
        save_dir=app.config["DATA_DIR"] + "/conversations",
    )
    tts_engine = TTSEngine(
        backend=app.config["TTS_BACKEND"],
        config={
            "fish_api_key": app.config["FISH_AUDIO_API_KEY"],
            "fish_voice_id": app.config["FISH_AUDIO_VOICE_ID"],
            "fish_base_url": app.config["FISH_AUDIO_BASE_URL"],
        },
    )
    task_engine = TaskEngine()
    computer_agent = ComputerAgent()
    search_engine = SearchEngine()

    # ===== 加载长期记忆 =====
    memory_summary = conversation_memory.load_all_memories()
    if memory_summary:
        logging.getLogger(__name__).info(
            f"长期记忆已加载: {len(conversation_memory.memory_summary)} 字符"
        )
    else:
        logging.getLogger(__name__).info("没有历史记忆，开始全新的对话")

    # 注入
    app.config["llm_client"] = llm_client
    app.config["emotion_engine"] = emotion_engine
    app.config["conversation_memory"] = conversation_memory
    app.config["tts_engine"] = tts_engine
    app.config["task_engine"] = task_engine
    app.config["computer_agent"] = computer_agent
    app.config["search_engine"] = search_engine

    # 退出时保存记忆
    def save_on_exit():
        if conversation_memory.messages:
            conversation_memory.save_to_disk()
            logging.getLogger(__name__).info("退出时已保存记忆")

    atexit.register(save_on_exit)

    # 蓝图
    app.register_blueprint(pages_bp)
    app.register_blueprint(chat_bp)

    logging.getLogger(__name__).info("念念姐启动完成 - 陪伴小吴 ✨")

    return app
