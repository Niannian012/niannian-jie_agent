# 🌸 念念姐 (NianNian Jie) — AI Desktop Companion

> 一个有情绪、有记忆、能联网搜索、能写文件到你桌面的 AI 虚拟伴侣。  
> 专为即将高考的小吴打造，也适合任何想要一个桌面 AI 伙伴的人。

## ✨ 功能

- **💬 自然对话** — 念念姐通情达理、善解人意，是你说心里话的人
- **🎭 情绪系统** — 6 维情绪向量（开心/难过/生气/惊讶/害羞/平静），根据对话内容自动变化
- **🧠 长期记忆** — 每次启动自动加载历史对话，记得你们聊过什么
- **🌐 联网搜索** — `/search 查询` 真实搜索网页，基于最新信息回答
- **💾 桌面文件操作** — 写作文/文案一键保存到桌面，整理文件（铁律：不删不改，自动备份）
- **🍅 番茄钟** — 25 分钟专注计时，到点提醒
- **🎯 高考倒计时** — 实时显示距高考天数，自动调整话题
- **🎵 8-bit 音效** — 不同情绪不同提示音，纯代码合成，零文件
- **🐾 桌面宠物** — 透明浮动窗口，点头像弹出聊天，可拖拽到任意位置
- **🤝 不说假话** — 不知道就说不知道，不编造，不糊弄

## 🚀 快速开始

### 1. 安装
```bash
git clone https://github.com/yourname/niannian-jie.git
cd niannian-jie
pip install -r requirements.txt
```

### 2. 配置
```bash
cp .env.example .env
# 编辑 .env 填入你的 DeepSeek API Key（或其他 OpenAI 兼容 API）
```

### 3. 启动
```bash
# 方式1：一键启动
双击 start.bat（Windows）

# 方式2：手动
python run.py       # 启动后端
python pet.py       # 启动桌宠
```

浏览器打开 `http://127.0.0.1:5000`

## 🏗️ 架构

```
nianianagent/
├── run.py                    # Flask 服务入口
├── pet.py                    # 桌面宠物窗口（pywebview）
├── start.bat                 # 一键启动脚本
├── config.py                 # 配置管理
├── app/
│   ├── engine/
│   │   ├── llm_client.py     # LLM 对话（OpenAI 兼容）
│   │   ├── emotion_engine.py # 情绪引擎
│   │   ├── emotion_state.py  # 6维情绪向量
│   │   ├── tts_engine.py     # TTS 引擎（Edge TTS）
│   │   ├── task_engine.py    # 任务系统（番茄钟/倒计时）
│   │   ├── computer_agent.py # 电脑操作代理（安全读写）
│   │   └── search_engine.py  # 联网搜索（DuckDuckGo）
│   ├── memory/
│   │   └── conversation.py   # 长期记忆 + 持久化
│   ├── routes/
│   │   ├── chat.py           # API 路由
│   │   └── pages.py          # 页面路由
│   ├── templates/            # HTML 模板
│   └── static/               # JS/CSS/图片/模型
└── data/
    └── conversations/        # 长期记忆存储
```

## 🛠️ 技术栈

| 组件 | 技术 |
|------|------|
| 后端 | Python + Flask |
| LLM | DeepSeek / OpenAI 兼容 API |
| 桌面窗口 | pywebview + HTML/CSS/JS |
| 搜索 | DuckDuckGo（免费，无需 Key） |
| 音效 | Web Audio API（纯代码合成） |
| 记忆 | JSON 文件持久化 |

## 🔧 自定义

- **换 LLM**：编辑 `.env`，支持 DeepSeek / OpenAI / Ollama / 任何兼容 API
- **换形象**：把 6 张情绪图放到 `app/static/images/emotions/`
- **换人设**：编辑 `app/engine/llm_client.py` 中的 `COMPANION_SYSTEM_PROMPT`
- **换 TTS**：`.env` 中 `TTS_BACKEND` 可切换 `edge`（免费）/ `fish`（声音克隆）

## 🎨 桌面宠物

```
     ┌─────────────┐
     │ 小吴要加油哦~ │  ← 气泡
     └──────┬──────┘
        ┌───┴───┐
        │  😊   │  ← 动态头像（随情绪变化）
        └───────┘
     念念姐 · 开心
     💬  ❤️  ✕        ← 聊天/比心/关闭
```

- 拖拽到任意位置
- 始终置顶
- 点头像打开聊天
- 新消息自动气泡 + 音效

## 🌐 联网搜索

```
小吴: /search 2026高考作文题目预测
念念姐: [真实搜索网页...] → 整理出4大方向 + 备考建议 + 万能素材
```

## 💾 桌面文件操作

念念姐写好作文 → 点击消息下方 `💾 保存` → 存到 `桌面/NianNianJie/`  
每次写入自动备份到 `backups/`，**永不删除文件**。

## 📄 License

MIT — 自由使用、修改、分发。

## 🙏 致谢

- [DeepSeek](https://deepseek.com) — LLM API
- [pywebview](https://pywebview.flowrl.com) — 桌面窗口
- [pixi.js + pixi-live2d-display](https://github.com/guansss/pixi-live2d-display) — Live2D 渲染
- [DuckDuckGo](https://duckduckgo.com) — 免费搜索
- Microsoft Edge TTS — 免费语音合成

---

> 念念姐是小吴最好的姐姐和朋友。高考加油 💕
