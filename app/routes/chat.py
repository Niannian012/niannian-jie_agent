"""聊天 API + 任务系统 + 长期记忆"""
import logging
import atexit
from flask import Blueprint, request, jsonify, current_app, Response

chat_bp = Blueprint("chat", __name__, url_prefix="/api")

logger = logging.getLogger(__name__)


# 应用退出时保存记忆
def _save_memory_on_exit():
    try:
        from flask import current_app
        memory = current_app.config.get("conversation_memory")
        if memory and memory.messages:
            memory.save_to_disk()
            logger.info("应用退出，记忆已保存")
    except Exception:
        pass


@chat_bp.route("/chat", methods=["POST"])
def send_message():
    """发送消息并获取念念姐回复（含思考延迟）"""
    data = request.get_json(silent=True)
    if not data or "message" not in data:
        return jsonify({"error": "请提供 message 字段"}), 400

    user_message = data["message"].strip()
    if not user_message:
        return jsonify({"error": "消息不能为空"}), 400

    emotion_engine = current_app.config["emotion_engine"]
    llm_client = current_app.config["llm_client"]
    memory = current_app.config["conversation_memory"]
    task_engine = current_app.config["task_engine"]

    # Step 1: 检测是否联网搜索
    search_context = ""
    msg_lower = user_message.lower()
    if user_message.startswith('/search ') or user_message.startswith('/s '):
        query = user_message.split(' ', 1)[1] if ' ' in user_message else user_message
        search_engine = current_app.config["search_engine"]
        results = search_engine.search(query, max_results=5)
        if results:
            search_context = '\n'.join([
                f'[联网搜索结果] 小吴搜索了「{query}」，以下是结果：', '',
                *[f'{i}. {r["title"]}\n   {r["body"][:200]}\n   链接: {r["href"]}' for i, r in enumerate(results, 1)],
                '', '请基于这些搜索结果回答小吴。注明信息来源，不确定的内容要说明。'
            ])
            user_message = query  # 用搜索词作为消息
            logger.info(f"搜索: {query} -> {len(results)} 条结果")

    # Step 2: 分析情绪
    logger.info(f"小吴: {user_message[:60]}...")
    emotion_result = emotion_engine.analyze_and_update(user_message)
    logger.info(f"念念姐情绪: {emotion_result['dominant_label']}")

    # Step 3: 存用户消息
    memory.add("user", user_message)

    # Step 4: 时间 + 记忆上下文
    time_context = task_engine.get_time_context()
    memory_context = memory.get_memory_context()

    # Step 5: 生成回复（注入搜索结果）
    reply = llm_client.chat(
        messages=memory.get_context(),
        emotion_label=emotion_result["dominant_label"],
        time_context=time_context,
        memory_context=memory_context + ('\n' + search_context if search_context else ''),
    )
    logger.info(f"念念姐: {reply[:80]}...")

    # Step 5: 存回复
    memory.add("assistant", reply)

    return jsonify({
        "reply": reply,
        "emotion": emotion_result,
        "tts_available": True,
    })


@chat_bp.route("/tts", methods=["POST"])
def synthesize_tts():
    """TTS 语音合成"""
    data = request.get_json(silent=True)
    if not data or "text" not in data:
        return jsonify({"error": "请提供 text 字段"}), 400

    text = data["text"].strip()
    emotion = data.get("emotion", "neutral")

    tts_engine = current_app.config["tts_engine"]
    audio_data = tts_engine.synthesize(text, emotion)

    if audio_data is None:
        return jsonify({"error": "TTS 合成失败"}), 500

    return Response(audio_data, mimetype="audio/mpeg")


@chat_bp.route("/emotion", methods=["GET"])
def get_emotion():
    """查询当前情绪"""
    emotion_engine = current_app.config["emotion_engine"]
    return jsonify(emotion_engine.get_current_state())


@chat_bp.route("/history", methods=["GET"])
def get_history():
    """获取对话历史"""
    memory = current_app.config["conversation_memory"]
    return jsonify({"messages": memory.get_history()})


@chat_bp.route("/history", methods=["DELETE"])
def clear_history():
    """清空对话（保留长期记忆文件）"""
    memory = current_app.config["conversation_memory"]
    memory.clear()
    current_app.config["emotion_engine"].reset()
    return jsonify({"status": "cleared"})


@chat_bp.route("/memory", methods=["GET"])
def get_memory():
    """查看长期记忆"""
    memory = current_app.config["conversation_memory"]
    return jsonify({
        "session_id": memory.session_id,
        "memory_context": memory.get_memory_context(),
        "message_count": len(memory.messages),
    })


# ===== 任务系统 =====

@chat_bp.route("/tasks", methods=["GET"])
def get_tasks():
    task_engine = current_app.config["task_engine"]
    gk = task_engine.gaokao_countdown()
    return jsonify({"tasks": task_engine.get_all_tasks(), "gaokao": gk})


@chat_bp.route("/tasks/pomodoro", methods=["POST"])
def start_pomodoro():
    data = request.get_json(silent=True) or {}
    title = data.get("title", "专注学习")
    minutes = int(data.get("minutes", 25))
    task_engine = current_app.config["task_engine"]
    task = task_engine.start_pomodoro(title=title, minutes=minutes)
    return jsonify({
        "task_id": task.id, "title": task.title,
        "duration": task.duration, "status": task.status,
        "message": f"开始 {minutes} 分钟番茄钟: {title}",
    })


@chat_bp.route("/tasks/pomodoro/<task_id>", methods=["GET"])
def check_pomodoro(task_id):
    task_engine = current_app.config["task_engine"]
    result = task_engine.check_pomodoro(task_id)
    if result is None:
        return jsonify({"error": "任务不存在"}), 404
    return jsonify(result)


@chat_bp.route("/tasks/<task_id>/done", methods=["POST"])
def complete_task(task_id):
    task_engine = current_app.config["task_engine"]
    ok = task_engine.complete_task(task_id)
    return jsonify({"status": "done" if ok else "not_found"})


@chat_bp.route("/tasks/reminder", methods=["POST"])
def create_reminder():
    data = request.get_json(silent=True)
    if not data or "title" not in data:
        return jsonify({"error": "请提供 title"}), 400
    task_engine = current_app.config["task_engine"]
    task = task_engine.create_reminder(data["title"])
    return jsonify({"task_id": task.id, "title": task.title})


# ===== 搜索 API =====

@chat_bp.route("/search", methods=["POST"])
def web_search():
    """联网搜索"""
    data = request.get_json(silent=True) or {}
    query = data.get("query", "").strip()
    if not query:
        return jsonify({"ok": False, "error": "请提供 query"}), 400

    engine = current_app.config["search_engine"]
    results = engine.search(query, max_results=5)
    return jsonify({"ok": True, "query": query, "results": results})


@chat_bp.route("/time", methods=["GET"])
def get_time_info():
    task_engine = current_app.config["task_engine"]
    return jsonify({
        "context": task_engine.get_time_context(),
        "gaokao": task_engine.gaokao_countdown(),
    })


# ===== 电脑助手 API =====

@chat_bp.route("/computer/list", methods=["GET"])
def computer_list():
    """列出工作区文件"""
    agent = current_app.config["computer_agent"]
    path = request.args.get("path", None)
    return jsonify(agent.list_files(path))


@chat_bp.route("/computer/read", methods=["POST"])
def computer_read():
    """读取文件（只读，安全）"""
    data = request.get_json(silent=True) or {}
    path = data.get("path", "")
    if not path:
        return jsonify({"ok": False, "error": "请提供 path"}), 400
    agent = current_app.config["computer_agent"]
    return jsonify(agent.read_file(path))


@chat_bp.route("/computer/write", methods=["POST"])
def computer_write():
    """写入文件（需要确认）"""
    data = request.get_json(silent=True) or {}
    path = data.get("path", "")
    content = data.get("content", "")
    confirm = data.get("confirm", False)

    if not path or not content:
        return jsonify({"ok": False, "error": "请提供 path 和 content"}), 400

    agent = current_app.config["computer_agent"]
    return jsonify(agent.write_file(path, content, confirm))


@chat_bp.route("/computer/confirm", methods=["POST"])
def computer_confirm():
    """确认执行待定操作"""
    data = request.get_json(silent=True) or {}
    action_id = data.get("action_id", "")
    agent = current_app.config["computer_agent"]
    return jsonify(agent.confirm_action(action_id))


@chat_bp.route("/computer/cancel", methods=["POST"])
def computer_cancel():
    """取消待定操作"""
    data = request.get_json(silent=True) or {}
    action_id = data.get("action_id", "")
    agent = current_app.config["computer_agent"]
    return jsonify(agent.cancel_action(action_id))


@chat_bp.route("/computer/organize", methods=["POST"])
def computer_organize():
    """整理文件（需要确认）"""
    data = request.get_json(silent=True) or {}
    path = data.get("path", None)
    agent = current_app.config["computer_agent"]
    return jsonify(agent.organize_files(path))


@chat_bp.route("/computer/workspace", methods=["GET"])
def computer_workspace():
    """查看工作区信息"""
    agent = current_app.config["computer_agent"]
    return jsonify(agent.get_workspace_info())


# ===== 记忆查看 API（增强版）=====

@chat_bp.route("/memory/view", methods=["GET"])
def memory_view():
    """查看完整长期记忆（人类可读格式）"""
    memory = current_app.config["conversation_memory"]
    import glob, os

    memories = []
    save_dir = memory.save_dir
    if save_dir and os.path.exists(save_dir):
        for fpath in sorted(glob.glob(os.path.join(save_dir, "*.json"))):
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                msgs = data.get("messages", [])
                memories.append({
                    "session_id": data.get("session_id", os.path.basename(fpath)),
                    "saved_at": data.get("saved_at", ""),
                    "message_count": len(msgs),
                    "preview": [{"role": m["role"], "content": m["content"][:200]} for m in msgs[-6:]],
                })
            except Exception:
                pass

    return jsonify({
        "current_session": memory.session_id,
        "current_messages": len(memory.messages),
        "memory_context": memory.get_memory_context(),
        "past_sessions": memories,
        "total_sessions": len(memories),
    })


