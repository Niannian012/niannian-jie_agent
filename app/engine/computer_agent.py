"""电脑助手 - 安全的电脑操作代理
规则：
1. 永不删除任何文件
2. 写入前自动备份
3. 危险操作必须小吴确认
"""
import os
import shutil
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

# 默认工作目录
DEFAULT_WORKSPACE = str(Path.home() / "Desktop" / "NianNianJie")

# 禁止操作的目录（系统关键目录）
FORBIDDEN_PATHS = [
    "C:\\Windows", "C:\\Program Files", "C:\\Program Files (x86)",
    "/System", "/etc", "/bin", "/usr",
]


class ComputerAgent:
    """安全的电脑操作代理"""

    def __init__(self, workspace: str = None):
        self.workspace = workspace or DEFAULT_WORKSPACE
        self.pending_actions = {}  # 等待确认的操作
        self._ensure_workspace()
        logger.info(f"电脑助手初始化: workspace={self.workspace}")

    def _ensure_workspace(self):
        """确保工作目录存在"""
        os.makedirs(self.workspace, exist_ok=True)
        os.makedirs(os.path.join(self.workspace, "backups"), exist_ok=True)

    def _is_safe_path(self, path: str) -> bool:
        """检查路径是否安全"""
        abs_path = os.path.abspath(path)
        for forbidden in FORBIDDEN_PATHS:
            if abs_path.lower().startswith(forbidden.lower()):
                return False
        return True

    def _backup(self, filepath: str) -> str:
        """备份文件到 backups 目录"""
        if not os.path.exists(filepath):
            return None
        backup_dir = os.path.join(self.workspace, "backups")
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        fname = os.path.basename(filepath)
        backup_path = os.path.join(backup_dir, f"{ts}_{fname}")
        shutil.copy2(filepath, backup_path)
        logger.info(f"已备份: {filepath} -> {backup_path}")
        return backup_path

    # ===== 安全操作 =====

    def list_files(self, path: str = None) -> dict:
        """列出目录内容（只读，安全）"""
        target = path or self.workspace
        target = os.path.abspath(target)

        if not os.path.exists(target):
            return {"ok": False, "error": f"路径不存在: {target}"}

        try:
            items = []
            for name in os.listdir(target):
                full = os.path.join(target, name)
                is_dir = os.path.isdir(full)
                size = os.path.getsize(full) if not is_dir else 0
                mtime = datetime.fromtimestamp(os.path.getmtime(full)).strftime("%Y-%m-%d %H:%M")
                items.append({
                    "name": name,
                    "type": "folder" if is_dir else "file",
                    "size": size,
                    "modified": mtime,
                })
            # 排序：文件夹在前，按名字排序
            items.sort(key=lambda x: (x["type"] != "folder", x["name"].lower()))
            return {"ok": True, "path": target, "count": len(items), "items": items[:50]}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def read_file(self, path: str) -> dict:
        """读取文件内容（只读，安全）"""
        path = os.path.abspath(path)
        if not os.path.exists(path):
            return {"ok": False, "error": f"文件不存在: {path}"}
        if not self._is_safe_path(path):
            return {"ok": False, "error": "安全限制：禁止读取系统文件"}

        try:
            # 只读文本文件
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            # 限制返回 100KB
            if len(content) > 102400:
                content = content[:102400] + "\n...(文件过大，已截断)"
            return {"ok": True, "path": path, "content": content, "size": len(content)}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def write_file(self, path: str, content: str, confirm: bool = False) -> dict:
        """
        写入文件（需要确认，自动备份）
        - path: 文件路径（默认保存在 workspace）
        - content: 文件内容
        - confirm: 是否已确认
        """
        # 默认保存到 workspace
        if not os.path.isabs(path):
            path = os.path.join(self.workspace, path)
        path = os.path.abspath(path)

        if not self._is_safe_path(path):
            return {"ok": False, "error": "安全限制：禁止写入系统目录"}

        if not confirm:
            action_id = f"write_{datetime.now().strftime('%H%M%S')}"
            self.pending_actions[action_id] = {
                "type": "write",
                "path": path,
                "content": content,
                "preview": content[:500] + ("..." if len(content) > 500 else ""),
            }
            return {
                "ok": False,
                "need_confirm": True,
                "action_id": action_id,
                "message": f"即将写入: {os.path.basename(path)}\n内容预览:\n{content[:300]}...\n\n请确认此操作。",
            }

        # 执行写入
        backup_path = None
        try:
            # 1. 备份旧文件
            if os.path.exists(path):
                backup_path = self._backup(path)

            # 2. 确保目录存在
            os.makedirs(os.path.dirname(path), exist_ok=True)

            # 3. 写入
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)

            # 4. 清理待确认
            self.pending_actions = {k: v for k, v in self.pending_actions.items()
                                   if v.get("path") != path}

            logger.info(f"文件已写入: {path} ({len(content)} 字符)")
            return {
                "ok": True,
                "path": path,
                "size": len(content),
                "backup": backup_path,
                "message": f"文件已保存: {os.path.basename(path)}",
            }
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def create_folder(self, path: str) -> dict:
        """创建文件夹（安全）"""
        if not os.path.isabs(path):
            path = os.path.join(self.workspace, path)
        path = os.path.abspath(path)

        if not self._is_safe_path(path):
            return {"ok": False, "error": "安全限制"}

        try:
            os.makedirs(path, exist_ok=True)
            return {"ok": True, "path": path, "message": f"文件夹已创建: {os.path.basename(path)}"}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def organize_files(self, path: str = None, pattern: str = None) -> dict:
        """整理文件：按类型分类到文件夹（需要确认）"""
        target = path or self.workspace
        if not os.path.exists(target):
            return {"ok": False, "error": "路径不存在"}

        files = [f for f in os.listdir(target)
                if os.path.isfile(os.path.join(target, f))]
        plan = {}
        for f in files:
            ext = os.path.splitext(f)[1].lower() or "other"
            if ext not in plan:
                plan[ext] = []
            plan[ext].append(f)

        action_id = f"organize_{datetime.now().strftime('%H%M%S')}"
        self.pending_actions[action_id] = {
            "type": "organize",
            "path": target,
            "plan": plan,
        }

        categories = "\n".join([f"  {ext}: {len(fs)} 个文件" for ext, fs in plan.items()])
        return {
            "ok": False,
            "need_confirm": True,
            "action_id": action_id,
            "message": f"整理计划:\n{categories}\n\n将创建文件夹并移动文件（不删除任何内容）。确认执行？",
        }

    def execute_organize(self, action_id: str) -> dict:
        """执行整理操作"""
        action = self.pending_actions.pop(action_id, None)
        if not action or action["type"] != "organize":
            return {"ok": False, "error": "无效的操作ID"}

        path = action["path"]
        plan = action["plan"]
        moved = 0
        for ext, files in plan.items():
            folder = os.path.join(path, ext.lstrip("."))
            os.makedirs(folder, exist_ok=True)
            for f in files:
                src = os.path.join(path, f)
                dst = os.path.join(folder, f)
                # 备份
                if os.path.exists(dst):
                    self._backup(dst)
                shutil.move(src, dst)
                moved += 1

        return {"ok": True, "message": f"已整理 {moved} 个文件", "moved": moved}

    def confirm_action(self, action_id: str) -> dict:
        """确认并执行待定操作"""
        action = self.pending_actions.get(action_id)
        if not action:
            return {"ok": False, "error": "没有待确认的操作，可能已过期"}

        if action["type"] == "write":
            return self.write_file(action["path"], action["content"], confirm=True)
        elif action["type"] == "organize":
            return self.execute_organize(action_id)
        else:
            return {"ok": False, "error": f"未知操作类型: {action['type']}"}

    def cancel_action(self, action_id: str) -> dict:
        """取消待定操作"""
        if action_id in self.pending_actions:
            del self.pending_actions[action_id]
            return {"ok": True, "message": "操作已取消"}
        return {"ok": False, "error": "没有待确认的操作"}

    def get_workspace_info(self) -> dict:
        """获取工作区信息"""
        return {
            "workspace": self.workspace,
            "exists": os.path.exists(self.workspace),
            "backup_count": len(os.listdir(os.path.join(self.workspace, "backups")))
                if os.path.exists(os.path.join(self.workspace, "backups")) else 0,
            "pending_actions": len(self.pending_actions),
        }
