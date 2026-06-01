"""情绪状态向量 - 连续情绪模型"""
import time
from dataclasses import dataclass, field

# 六种情绪维度
EMOTIONS = ["happy", "sad", "angry", "surprised", "shy", "neutral"]

# 情绪中文标签
EMOTION_LABELS = {
    "happy": "开心",
    "sad": "难过",
    "angry": "生气",
    "surprised": "惊讶",
    "shy": "害羞",
    "neutral": "平静",
}


@dataclass
class EmotionVector:
    """
    情绪强度向量，每个维度 0.0 ~ 1.0。
    主导情绪 = 强度最高的维度。
    带时间衰减，自然回归平静。
    """
    intensities: dict[str, float] = field(default_factory=lambda: {
        "happy": 0.0,
        "sad": 0.0,
        "angry": 0.0,
        "surprised": 0.0,
        "shy": 0.0,
        "neutral": 1.0,
    })
    last_updated: float = field(default_factory=time.time)

    def dominant_emotion(self) -> str:
        """返回当前主导情绪"""
        return max(self.intensities, key=self.intensities.get)

    def dominant_label(self) -> str:
        """返回主导情绪的中文名"""
        return EMOTION_LABELS.get(self.dominant_emotion(), "平静")

    def apply_decay(self, decay_rate: float = 0.03):
        """
        时间衰减：非平静维度逐渐减弱，平静逐渐恢复。
        每 10 秒衰减一次。
        """
        now = time.time()
        elapsed = now - self.last_updated
        steps = int(elapsed / 10)

        for _ in range(steps):
            for key in self.intensities:
                if key == "neutral":
                    continue
                self.intensities[key] *= (1 - decay_rate)
            # 平静填补空缺
            gap = 1.0 - sum(v for k, v in self.intensities.items() if k != "neutral")
            self.intensities["neutral"] = max(0.0, min(1.0, gap))

        self.last_updated = now

    def shift(self, emotion: str, delta: float):
        """
        调整某个情绪维度的强度。
        delta 为正增强，为负减弱。自动钳制到 [0, 1]。
        从 neutral 中扣减以保证总和不超过 1。
        """
        if emotion == "neutral":
            return

        old = self.intensities[emotion]
        self.intensities[emotion] = min(1.0, max(0.0, old + delta))
        diff = self.intensities[emotion] - old
        self.intensities["neutral"] = max(0.0, self.intensities["neutral"] - diff)

    def to_dict(self) -> dict:
        """序列化为字典"""
        return {
            "dominant": self.dominant_emotion(),
            "dominant_label": self.dominant_label(),
            "intensities": self.intensities,
            "image_url": f"/static/images/emotions/{self.dominant_emotion()}.png",
        }
