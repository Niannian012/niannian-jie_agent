"""情绪引擎 - 管理情绪状态并响应消息"""
import logging
from .emotion_state import EmotionVector
from .llm_client import LLMClient

logger = logging.getLogger(__name__)


class EmotionEngine:
    """情绪引擎：分析用户消息 → 更新情绪向量 → 返回情绪状态"""

    def __init__(self, llm_client: LLMClient):
        self.state = EmotionVector()
        self.llm = llm_client
        logger.info("情绪引擎初始化完成")

    def analyze_and_update(self, user_message: str) -> dict:
        """
        分析用户消息并更新情绪状态。
        返回当前情绪的快照（包含图片 URL）。
        """
        # 1. 时间衰减
        self.state.apply_decay()

        # 2. LLM 情绪分类
        deltas = self.llm.classify_emotion(user_message, self.state.intensities)

        # 3. 应用 delta
        for emotion, delta in deltas.items():
            if emotion in self.state.intensities:
                self.state.shift(emotion, delta)

        logger.debug(
            f"情绪更新: dominant={self.state.dominant_emotion()}, "
            f"intensities={self.state.intensities}"
        )

        # 4. 返回状态快照
        return self.state.to_dict()

    def get_current_state(self) -> dict:
        """获取当前情绪状态（会先应用衰减）"""
        self.state.apply_decay()
        return self.state.to_dict()

    def reset(self):
        """重置情绪到初始状态"""
        self.state = EmotionVector()
        logger.info("情绪状态已重置")
