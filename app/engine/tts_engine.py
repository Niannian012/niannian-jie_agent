"""TTS 语音引擎 - 自然语音合成 + 声音克隆"""
import io, re, json, logging, asyncio, tempfile, os
from typing import Optional

logger = logging.getLogger(__name__)

# 使用 zh-CN-XiaochenNeural — 温暖自然的女声
VOICE_NAME = "zh-CN-XiaoxiaoNeural"

# 情绪 → 语速微调（非常轻微，保持自然）
EMOTION_RATE = {
    "happy": "+5%",
    "sad": "-8%",
    "angry": "+3%",
    "surprised": "+8%",
    "shy": "-5%",
    "neutral": "+0%",
}


class TTSEngine:
    """TTS 引擎 - Edge TTS (免费) / Fish Audio (声音克隆)"""

    def __init__(self, backend: str = "edge", config: dict = None):
        self.backend = backend
        self.config = config or {}
        logger.info(f"TTS引擎: backend={backend}, voice={VOICE_NAME}")

    def synthesize(self, text: str, emotion: str = "neutral") -> Optional[bytes]:
        """合成语音，返回 MP3 音频"""
        clean = self._clean_text(text)
        if not clean.strip():
            return None

        if self.backend == "edge":
            return asyncio.run(self._edge_tts(clean, emotion))
        elif self.backend == "fish":
            return self._fish_tts(clean, emotion)
        else:
            return None

    def _clean_text(self, text: str) -> str:
        """移除 emoji/markdown，保留中文和标点"""
        cleaned = []
        for ch in text:
            cp = ord(ch)
            if (32 <= cp <= 126) or \
               (0x4E00 <= cp <= 0x9FFF) or \
               (0x3400 <= cp <= 0x4DBF) or \
               (0x3000 <= cp <= 0x303F) or \
               (0xFF00 <= cp <= 0xFFEF) or \
               (0x2000 <= cp <= 0x206F) or \
               ch in '，。！？、；：""''（）【】《》…—～·':
                cleaned.append(ch)
        clean = ''.join(cleaned)
        clean = re.sub(r'[*_~`#]', '', clean)
        return clean.strip()

    # ===== Edge TTS (免费自然女声) =====
    async def _edge_tts(self, text: str, emotion: str) -> Optional[bytes]:
        """使用 edge_tts Python API"""
        try:
            import edge_tts

            rate = EMOTION_RATE.get(emotion, "+0%")

            # 直接用文本 + voice + rate 参数，不折腾 SSML
            communicate = edge_tts.Communicate(text, VOICE_NAME, rate=rate)

            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                tmp_path = tmp.name

            await communicate.save(tmp_path)

            with open(tmp_path, "rb") as f:
                audio_data = f.read()
            os.unlink(tmp_path)

            logger.debug(f"TTS: {len(audio_data)} bytes, emotion={emotion}")
            return audio_data

        except Exception as e:
            logger.error(f"TTS失败: {e}")
            return None

    # ===== Fish Audio (声音克隆) =====
    def _fish_tts(self, text: str, emotion: str) -> Optional[bytes]:
        """Fish Audio 声音克隆 TTS"""
        import urllib.request

        api_key = self.config.get("fish_api_key", "")
        voice_id = self.config.get("fish_voice_id", "")
        base_url = self.config.get("fish_base_url", "https://api.fish.audio/v1")

        if not api_key or not voice_id:
            return None

        try:
            payload = json.dumps({
                "text": text,
                "reference_id": voice_id,
                "format": "mp3",
            }).encode("utf-8")

            req = urllib.request.Request(
                f"{base_url}/tts",
                data=payload,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except Exception as e:
            logger.error(f"Fish TTS失败: {e}")
            return None
