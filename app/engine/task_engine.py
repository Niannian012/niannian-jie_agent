"""简单任务系统 - 番茄钟、提醒、高考倒计时"""
import time
import logging
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import Optional

logger = logging.getLogger(__name__)

# 2026年高考日期（6月7日-8日）
GAOKAO_START = datetime(2026, 6, 7)


@dataclass
class Task:
    """单个任务"""
    id: str
    type: str          # "reminder" | "pomodoro" | "countdown"
    title: str
    status: str = "pending"   # pending | running | done | cancelled
    duration: int = 0         # 番茄钟时长（分钟）
    started_at: float = 0     # 开始时间戳
    created_at: float = field(default_factory=time.time)


class TaskEngine:
    """任务引擎 - 管理提醒、番茄钟、倒计时"""

    def __init__(self):
        self.tasks: list[Task] = []
        self._id_counter = 0
        logger.info("任务引擎初始化")

    def _next_id(self) -> str:
        self._id_counter += 1
        return f"task_{self._id_counter}"

    # ===== 番茄钟 =====
    def start_pomodoro(self, title: str = "专注学习", minutes: int = 25) -> Task:
        """开始一个番茄钟"""
        task = Task(
            id=self._next_id(),
            type="pomodoro",
            title=title,
            status="running",
            duration=minutes,
            started_at=time.time(),
        )
        self.tasks.append(task)
        logger.info(f"番茄钟开始: {title} ({minutes}分钟)")
        return task

    def check_pomodoro(self, task_id: str) -> Optional[dict]:
        """检查番茄钟是否完成"""
        task = next((t for t in self.tasks if t.id == task_id), None)
        if not task or task.type != "pomodoro":
            return None

        elapsed = time.time() - task.started_at
        remaining = max(0, task.duration * 60 - elapsed)

        if remaining <= 0 and task.status == "running":
            task.status = "done"
            logger.info(f"番茄钟完成: {task.title}")

        return {
            "task_id": task.id,
            "title": task.title,
            "duration": task.duration,
            "elapsed_seconds": int(elapsed),
            "remaining_seconds": int(remaining),
            "status": task.status,
        }

    # ===== 提醒 =====
    def create_reminder(self, title: str) -> Task:
        """创建提醒"""
        task = Task(id=self._next_id(), type="reminder", title=title)
        self.tasks.append(task)
        return task

    # ===== 高考倒计时 =====
    def gaokao_countdown(self) -> dict:
        """返回高考倒计时信息"""
        now = datetime.now()
        delta = GAOKAO_START - now
        days = delta.days
        hours = delta.seconds // 3600

        if days < 0:
            days_after = abs(days)
            return {
                "status": "past",
                "message": f"高考已过去 {days_after} 天",
                "days": days_after,
            }
        elif days == 0:
            return {
                "status": "today",
                "message": "今天就是高考！小吴加油！",
                "days": 0,
            }
        else:
            return {
                "status": "upcoming",
                "days": days,
                "hours": hours,
                "message": f"距离高考还有 {days} 天",
                "date": GAOKAO_START.strftime("%Y年%m月%d日"),
            }

    # ===== 时间上下文 =====
    def get_time_context(self) -> str:
        """生成时间上下文文本，注入到系统提示词"""
        now = datetime.now()

        # 日期信息
        weekday_map = {0: "星期一", 1: "星期二", 2: "星期三", 3: "星期四", 4: "星期五", 5: "星期六", 6: "星期日"}
        weekday = weekday_map[now.weekday()]
        date_str = now.strftime("%Y年%m月%d日")
        time_str = now.strftime("%H:%M")

        # 时段判断
        hour = now.hour
        if 5 <= hour < 9:
            period = "清晨"
            period_note = "小吴可能刚起床，可以问候早安，提醒她吃早餐"
        elif 9 <= hour < 12:
            period = "上午"
            period_note = "学习黄金时间，小吴可能在复习，可以问问她在学什么"
        elif 12 <= hour < 14:
            period = "中午"
            period_note = "午餐时间，提醒小吴好好吃饭休息一下"
        elif 14 <= hour < 17:
            period = "下午"
            period_note = "下午学习时间，小吴可能有点困，给她打打气"
        elif 17 <= hour < 19:
            period = "傍晚"
            period_note = "该吃晚饭了，可以问问小吴今天学了什么"
        elif 19 <= hour < 22:
            period = "晚上"
            period_note = "晚间复习时间，但也别太累"
        elif 22 <= hour < 24:
            period = "深夜"
            period_note = "该休息了！如果小吴还在聊天，提醒她早点睡觉，明天才有精神学习"
        else:
            period = "凌晨"
            period_note = "很晚了！小吴应该睡觉了，如果她还在，温柔地催她休息"

        # 高考倒计时
        gk = self.gaokao_countdown()

        context = f"""现在是 {date_str} {weekday} {time_str}，{period}。
{period_note}
高考倒计时：{gk['message']}。

根据当前时间，自然地调整你的语气和话题。比如该吃饭时关心她吃了没，深夜时催她休息。不要生硬地报时间，而是自然地融入对话。"""

        return context

    # ===== 获取所有任务 =====
    def get_all_tasks(self) -> list[dict]:
        """获取所有任务状态"""
        result = []
        for t in self.tasks:
            info = {
                "id": t.id,
                "type": t.type,
                "title": t.title,
                "status": t.status,
                "duration": t.duration,
                "created_at": t.created_at,
            }
            if t.type == "pomodoro" and t.status == "running":
                elapsed = time.time() - t.started_at
                info["remaining_seconds"] = max(0, t.duration * 60 - elapsed)
                info["elapsed_seconds"] = int(elapsed)
            result.append(info)
        return result

    def complete_task(self, task_id: str) -> bool:
        """完成任务"""
        task = next((t for t in self.tasks if t.id == task_id), None)
        if task:
            task.status = "done"
            return True
        return False
