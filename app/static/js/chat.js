/**
 * 念念姐虚拟分身 - 聊天 + 8bit音效 + 任务系统
 */

// ===== DOM =====
const chatMessages = document.getElementById('chatMessages');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const clearBtn = document.getElementById('clearBtn');
const memoryBtn = document.getElementById('memoryBtn');
const ttsToggleBtn = document.getElementById('ttsToggleBtn');
const pomodoroBtn = document.getElementById('pomodoroBtn');
const remindBtn = document.getElementById('remindBtn');
const emotionImage = document.getElementById('emotionImage');
const emotionLabel = document.getElementById('emotionLabel');
const emotionFallback = document.getElementById('emotionFallback');
const fallbackEmoji = document.getElementById('fallbackEmoji');
const fallbackText = document.getElementById('fallbackText');
const gaokaoCountdown = document.getElementById('gaokaoCountdown');
const gkDays = document.getElementById('gkDays');
const gkSub = document.getElementById('gkSub');
const activeTasks = document.getElementById('activeTasks');

const EMOTION_EMOJI = {
    happy:'😊', sad:'😢', angry:'😠', surprised:'😲', shy:'😳', neutral:'😌',
};

// ===== 状态 =====
let isProcessing = false;
let activePomodoroId = null;
let pomodoroInterval = null;

// ===== 初始化 =====
document.addEventListener('DOMContentLoaded', () => {
    messageInput.focus();
    loadGaokaoCountdown();
    loadTasks();
});

// ===== 音效控制 =====
let sfxEnabled = true;

ttsToggleBtn.addEventListener('click', () => {
    sfxEnabled = !sfxEnabled;
    ttsToggleBtn.textContent = sfxEnabled ? '🎵 音效' : '🔇 静音';
    ttsToggleBtn.classList.toggle('active', sfxEnabled);
});

function playSFX(fn) {
    if (sfxEnabled && SFX && SFX[fn]) SFX[fn]();
}

// ===== 聊天 =====
sendBtn.addEventListener('click', sendMessage);
messageInput.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
});
clearBtn.addEventListener('click', clearHistory);

async function sendMessage() {
    if (isProcessing) return;
    const message = messageInput.value.trim();
    if (!message) return;

    appendMessage('user', message);
    messageInput.value = '';
    messageInput.focus();

    const typingEl = showTyping();
    setProcessing(true);

    try {
        const resp = await fetch('/api/chat', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({message}),
        });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.error);

        typingEl.remove();
        const msgEl = appendMessage('assistant', data.reply);
        updateEmotion(data.emotion);
        addSaveButton(msgEl, data.reply);

        // 8-bit 音效（根据情绪）
        playSFX(data.emotion.dominant);
        playSFX('message');

    } catch (e) {
        typingEl.remove();
        appendMessage('assistant', '唔...网络好像不太好，等下再试试哦~');
        console.error(e);
    } finally {
        setProcessing(false);
    }
}

// ===== 保存按钮 =====
function addSaveButton(msgEl, content) {
    const div = document.createElement('div');
    const btn = document.createElement('button');
    btn.className = 'msg-speak-btn';
    btn.textContent = '💾 保存';
    btn.title = '保存到桌面';
    btn.addEventListener('click', async e => {
        e.stopPropagation();
        btn.textContent = '⏳ 保存中...';
        try {
            const fname = prompt('文件名:', '念念姐_' + new Date().toISOString().slice(0,10) + '.txt');
            if (!fname) { btn.textContent = '💾 保存'; return; }
            const resp = await fetch('/api/computer/write', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({path: fname, content: content}),
            });
            const data = await resp.json();
            if (data.need_confirm) {
                const resp2 = await fetch('/api/computer/confirm', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({action_id: data.action_id}),
                });
                const data2 = await resp2.json();
                if (data2.ok) {
                    btn.textContent = '✅ 已保存';
                    appendSystemMsg('💾 已保存到桌面 NianNianJie/' + fname);
                } else {
                    btn.textContent = '❌ 失败';
                    appendSystemMsg('保存失败: ' + (data2.error || data2.message));
                }
            }
        } catch(e) {
            btn.textContent = '❌ 失败';
            console.error(e);
        }
        setTimeout(() => { btn.textContent = '💾 保存'; }, 3000);
    });
    div.appendChild(btn);
    msgEl.appendChild(div);
}

// ===== 任务系统 =====

// 高考倒计时
async function loadGaokaoCountdown() {
    try {
        const resp = await fetch('/api/tasks');
        const data = await resp.json();
        if (data.gaokao) {
            gkDays.textContent = data.gaokao.days > 0 ? data.gaokao.days : '今天!';
            gkSub.textContent = data.gaokao.days > 0 ? '天' : '🎉 加油!';
        }
    } catch(e) { console.warn('Countdown load fail'); }
}

// 番茄钟
pomodoroBtn.addEventListener('click', async () => {
    if (activePomodoroId) {
        // 停止当前番茄钟
        stopPomodoro();
        return;
    }
    try {
        const resp = await fetch('/api/tasks/pomodoro', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({title: '专注学习', minutes: 25}),
        });
        const data = await resp.json();
        activePomodoroId = data.task_id;
        pomodoroBtn.textContent = '⏹ 停止';
        pomodoroBtn.classList.add('running');
        startPomodoroPolling();
        appendSystemMsg(`🍅 番茄钟开始！专注 ${data.duration} 分钟~`);
    } catch(e) { console.error(e); }
});

function startPomodoroPolling() {
    if (pomodoroInterval) clearInterval(pomodoroInterval);
    pomodoroInterval = setInterval(async () => {
        if (!activePomodoroId) { clearInterval(pomodoroInterval); return; }
        try {
            const resp = await fetch(`/api/tasks/pomodoro/${activePomodoroId}`);
            const data = await resp.json();
            if (data.status === 'done') {
                appendSystemMsg('🎉 番茄钟完成！小吴好棒~ 休息一下吧');
                stopPomodoro();
                // 创建休息提醒
                fetch('/api/tasks/reminder', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({title: '休息5分钟，起来走走~'}),
                });
            }
            updateActiveTasks();
        } catch(e) {}
    }, 5000);
}

function stopPomodoro() {
    activePomodoroId = null;
    if (pomodoroInterval) clearInterval(pomodoroInterval);
    pomodoroBtn.textContent = '🍅 番茄钟';
    pomodoroBtn.classList.remove('running');
}

// 提醒
remindBtn.addEventListener('click', async () => {
    try {
        await fetch('/api/tasks/reminder', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({title: '念念姐提醒你：起来活动一下，喝口水~'}),
        });
        appendSystemMsg('💤 已添加休息提醒~');
        loadTasks();
    } catch(e) {}
});

// 加载任务列表
async function loadTasks() {
    try {
        const resp = await fetch('/api/tasks');
        const data = await resp.json();
        updateActiveTasksDOM(data.tasks || []);
    } catch(e) {}
}

function updateActiveTasks() { loadTasks(); }

function updateActiveTasksDOM(tasks) {
    const active = tasks.filter(t => t.status === 'running' || t.status === 'pending');
    if (!active.length) {
        activeTasks.innerHTML = '';
        return;
    }
    activeTasks.innerHTML = active.map(t => {
        if (t.type === 'pomodoro' && t.status === 'running') {
            const rem = Math.ceil((t.remaining_seconds || 0) / 60);
            return `<div class="task-item pomodoro">🍅 ${t.title} · ${rem}分钟</div>`;
        }
        return `<div class="task-item reminder">💤 ${t.title}</div>`;
    }).join('');
}

function appendSystemMsg(text) {
    const div = document.createElement('div');
    div.className = 'message system-msg';
    div.textContent = text;
    chatMessages.appendChild(div);
    scrollToBottom();
}

// ===== UI =====
function updateEmotion(emotion) {
    const {dominant, dominant_label, image_url} = emotion;
    emotionLabel.textContent = `念念姐 · ${dominant_label}`;

    const url = image_url + '?t=' + Date.now();
    const img = new Image();
    img.onload = () => {
        emotionImage.src = url;
        emotionImage.style.display = '';
        emotionFallback.style.display = 'none';
    };
    img.onerror = () => {
        emotionImage.style.display = 'none';
        emotionFallback.style.display = 'flex';
        fallbackEmoji.textContent = EMOTION_EMOJI[dominant] || '😌';
        fallbackText.textContent = dominant_label;
    };
    img.src = url;

    const wrapper = document.querySelector('.companion-image-wrapper');
    const colors = {
        happy:'#ff6b81', sad:'#6b8cff', angry:'#ff6b6b',
        surprised:'#ffb347', shy:'#ff9ff3', neutral:'#a29bfe',
    };
    const color = colors[dominant] || '#a29bfe';
    wrapper.style.boxShadow = `0 4px 16px ${color}22, 0 8px 32px ${color}14, 0 0 0 1px ${color}10`;
}

function appendMessage(role, content) {
    const div = document.createElement('div');
    div.className = `message ${role}-msg`;
    div.innerHTML = role === 'user'
        ? `<div class="msg-sender">小吴</div><div>${escapeHtml(content)}</div>`
        : `<div class="msg-sender">念念姐</div><div>${escapeHtml(content)}</div>`;
    chatMessages.appendChild(div);
    scrollToBottom();
    return div;
}

function showTyping() {
    const div = document.createElement('div');
    div.className = 'message assistant-msg thinking-msg';
    div.innerHTML = `<div class="msg-sender">念念姐</div>
        <div class="thinking-text">正在思考...</div>
        <div class="typing-indicator"><span></span><span></span><span></span></div>`;
    chatMessages.appendChild(div);
    scrollToBottom();
    return div;
}

async function clearHistory() {
    if (isProcessing) return;
    stopPomodoro();
    try {
        await fetch('/api/history', {method: 'DELETE'});
        chatMessages.innerHTML = '<div class="message system-msg">重新开始啦~ 小吴，念念姐一直都在哦 ❤️</div>';
        emotionImage.src = '/static/images/emotions/neutral.png';
        emotionLabel.textContent = '念念姐 · 平静';
        emotionImage.style.display = '';
        emotionFallback.style.display = 'none';
        document.querySelector('.companion-image-wrapper').style.boxShadow =
            '0 4px 16px rgba(255,107,129,0.12), 0 8px 32px rgba(255,107,129,0.08), 0 0 0 1px rgba(255,107,129,0.06)';
        messageInput.focus();
    } catch(e) { console.error(e); }
}

// ===== 工具 =====
function setProcessing(v) {
    isProcessing = v;
    sendBtn.disabled = v;
    messageInput.disabled = v;
    if (!v) messageInput.focus();
}
function scrollToBottom() { chatMessages.scrollTop = chatMessages.scrollHeight; }
function escapeHtml(t) { const d = document.createElement('div'); d.textContent = t; return d.innerHTML; }

// ===== 记忆面板 =====
memoryBtn.addEventListener('click', async () => {
    try {
        const r = await fetch('/api/memory/view');
        const d = await r.json();
        let html = '<b>🧠 念念姐的记忆</b><br><br>';
        html += `<b>当前会话:</b> ${d.current_messages} 条消息<br>`;
        html += `<b>历史会话:</b> ${d.total_sessions} 个<br><br>`;
        if (d.past_sessions.length > 0) {
            html += '<b>最近对话:</b><br>';
            d.past_sessions.slice(-2).forEach(s => {
                html += `--- ${s.session_id} (${s.message_count}条) ---<br>`;
                (s.preview||[]).forEach(m => {
                    const who = m.role==='user'?'小吴':'念念姐';
                    html += `${who}: ${escapeHtml(m.content).slice(0,60)}...<br>`;
                });
            });
        }
        appendSystemMsg(html);
    } catch(e) { console.error(e); }
});

// 定时刷新高考倒计时
setInterval(loadGaokaoCountdown, 60000);
setInterval(loadTasks, 30000);
