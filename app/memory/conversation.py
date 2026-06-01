"""对话记忆 - 长期记忆 + 会话持久化"""
import json
import os
import glob
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ConversationMemory:
    """管理对话历史，支持长期记忆持久化"""

    def __init__(self, max_turns: int = 20, save_dir: str = None):
        self.max_turns = max_turns
        self.save_dir = save_dir
        self.messages: list[dict] = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.memory_summary = ""  # 长期记忆摘要

    def add(self, role: str, content: str):
        """添加一条消息并自动保存"""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
        })
        self._trim()
        # 每 4 条消息自动保存一次
        if len(self.messages) % 4 == 0:
            self.save_to_disk()

    def _trim(self):
        max_messages = self.max_turns * 2
        if len(self.messages) > max_messages:
            self.messages = self.messages[-max_messages:]

    def get_context(self) -> list[dict]:
        return [{"role": m["role"], "content": m["content"]} for m in self.messages]

    def get_history(self) -> list[dict]:
        return self.messages

    def clear(self):
        self.messages = []
        logger.info("对话历史已清空")

    # ===== 持久化 =====

    def save_to_disk(self, session_id: str = None):
        """保存当前会话到磁盘"""
        if not self.save_dir:
            return
        os.makedirs(self.save_dir, exist_ok=True)
        sid = session_id or self.session_id
        path = os.path.join(self.save_dir, f"{sid}.json")
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump({
                    "session_id": sid,
                    "saved_at": datetime.now().isoformat(),
                    "messages": self.messages,
                }, f, ensure_ascii=False, indent=2)
            logger.debug(f"对话已保存: {path} ({len(self.messages)} 条)")
        except Exception as e:
            logger.error(f"保存失败: {e}")

    def load_session(self, session_id: str):
        """加载指定会话"""
        if not self.save_dir:
            return False
        path = os.path.join(self.save_dir, f"{session_id}.json")
        if not os.path.exists(path):
            return False
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.messages = data.get("messages", [])
                self.session_id = data.get("session_id", session_id)
            logger.info(f"会话已加载: {path} ({len(self.messages)} 条)")
            return True
        except Exception as e:
            logger.error(f"加载失败: {e}")
            return False

    # ===== 长期记忆 =====

    def load_all_memories(self) -> str:
        """
        加载所有历史会话，构建长期记忆上下文。
        在应用启动时调用一次。
        """
        if not self.save_dir:
            return ""

        os.makedirs(self.save_dir, exist_ok=True)
        files = sorted(glob.glob(os.path.join(self.save_dir, "*.json")))

        if not files:
            logger.info("没有找到历史记忆，这是小吴和念念姐的第一次对话")
            self.memory_summary = "这是你们第一次对话。"
            return self.memory_summary

        all_messages = []
        for fpath in files:
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    msgs = data.get("messages", [])
                    # 取每个会话的最后 10 条
                    recent = msgs[-10:] if len(msgs) > 10 else msgs
                    all_messages.extend(recent)
            except Exception as e:
                logger.warning(f"读取记忆文件失败: {fpath} - {e}")

        # 取最近的 40 条消息作为记忆
        all_messages = all_messages[-40:]

        if not all_messages:
            self.memory_summary = ""
            return ""

        # 构建记忆摘要
        memory_lines = ["以下是念念姐和小吴之前的对话回忆（按时间从旧到新）：", ""]
        for m in all_messages:
            role_name = "小吴" if m["role"] == "user" else "念念姐"
            # 截断过长消息
            content = m["content"][:120] + "..." if len(m["content"]) > 120 else m["content"]
            ts = m.get("timestamp", "")[:16]
            memory_lines.append(f"[{ts}] {role_name}: {content}")

        self.memory_summary = "\n".join(memory_lines)
        logger.info(f"长期记忆加载完成: {len(files)} 个会话, {len(all_messages)} 条消息")
        return self.memory_summary

    def get_memory_context(self) -> str:
        """获取长期记忆上下文（用于注入系统提示词）"""
        if not self.memory_summary:
            return ""
        return f"""\n【你和 小吴 的过往回忆】
{self.memory_summary}

请在对话中自然地运用这些回忆。比如她提到之前说过的事，你可以说"我记得你上次说过..."。但不要刻意炫耀你的记忆力，要自然地融入对话。\n"""
