/**
 * 念念姐桌宠 v2 - 美女形象 + 粒子特效
 */

const petContainer = document.getElementById('petContainer');
const petAvatar = document.getElementById('petAvatar');
const avatarArt = document.getElementById('avatarArt');
const petName = document.getElementById('petName');
const speechBubble = document.getElementById('speechBubble');
const avatarWrapper = document.getElementById('avatarWrapper');
const avatarInner = document.getElementById('avatarInner');
const glowRing = document.getElementById('glowRing');
const particlesEl = document.getElementById('particles');
const chatBtn = document.getElementById('chatBtn');
const heartBtn = document.getElementById('heartBtn');
const closeBtn = document.getElementById('closeBtn');

let currentEmotion = 'neutral';
let lastReply = '';
let bubbleTimer = null;

// ===== 按钮 =====
chatBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    if (window.pywebview) window.pywebview.api.open_chat();
    else window.open('/', '_blank');
});

heartBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    // 比心动画
    petContainer.classList.add('heartbeat');
    spawnHearts(8);
    setTimeout(() => petContainer.classList.remove('heartbeat'), 2000);
});

closeBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    if (window.pywebview) window.pywebview.api.close_pet();
    else window.close();
});

// 点头像 → 聊天
avatarWrapper.addEventListener('click', () => {
    if (window.pywebview) window.pywebview.api.open_chat();
    else window.open('/', '_blank');
});

// 双击 → 刷新 + 撒花
avatarWrapper.addEventListener('dblclick', () => {
    wiggle();
    spawnParticles(6);
    pollEmotion();
});

// ===== 情绪轮询 =====
async function pollEmotion() {
    try {
        const resp = await fetch('/api/emotion');
        const data = await resp.json();
        updatePet(data);

        // 获取最新回复
        const histResp = await fetch('/api/history');
        const histData = await histResp.json();
        const msgs = histData.messages || [];
        const last = [...msgs].reverse().find(m => m.role === 'assistant');
        if (last && last.content !== lastReply) {
            lastReply = last.content;
            showBubble(lastReply);
            spawnParticles(3);
        }
    } catch(e) {}
}

function updatePet(emotion) {
    const { dominant, dominant_label, image_url } = emotion;

    if (dominant !== currentEmotion) {
        currentEmotion = dominant;
        wiggle();
        spawnParticles(4);
    }

    petName.textContent = `念念姐 · ${dominant_label}`;

    // 情绪颜色
    const colors = {
        happy:'#ff6b81', sad:'#6b8cff', angry:'#ff6b6b',
        surprised:'#ffb347', shy:'#ff9ff3', neutral:'#a29bfe',
    };
    const color = colors[dominant] || '#a29bfe';
    petName.style.color = color;

    // 光晕
    const glowClasses = {
        happy:'pink', sad:'blue', angry:'red',
        surprised:'amber', shy:'purple', neutral:'muted',
    };
    glowRing.className = 'glow-ring ' + (glowClasses[dominant] || 'muted');

    // 头像边框颜色
    avatarInner.style.boxShadow = `
        0 4px 20px ${color}33,
        0 8px 40px ${color}18,
        inset 0 1px 0 rgba(255,255,255,0.4)
    `;

    // 更新图片
    const url = image_url + '?t=' + Date.now();
    const img = new Image();
    img.onload = () => {
        petAvatar.src = url;
        petAvatar.style.display = '';
        avatarArt.style.display = 'none';
    };
    img.onerror = () => {
        petAvatar.style.display = 'none';
        avatarArt.style.display = 'flex';
    };
    img.src = url;
}

// ===== 气泡 =====
function showBubble(text) {
    const short = text.length > 28 ? text.slice(0, 25) + '...' : text;
    speechBubble.textContent = short;
    speechBubble.classList.add('show');
    clearTimeout(bubbleTimer);
    bubbleTimer = setTimeout(() => speechBubble.classList.remove('show'), 5000);
}

// ===== 粒子系统 =====
const PARTICLE_EMOJIS = ['💕', '✨', '🌸', '💖', '🩷', '💗', '🌟', '♡', '•'];

function spawnParticles(count) {
    for (let i = 0; i < count; i++) {
        setTimeout(() => {
            const p = document.createElement('span');
            p.className = 'particle';
            p.textContent = PARTICLE_EMOJIS[Math.floor(Math.random() * PARTICLE_EMOJIS.length)];
            p.style.left = (30 + Math.random() * 60) + '%';
            p.style.bottom = '20px';
            p.style.fontSize = (10 + Math.random() * 14) + 'px';
            p.style.animationDuration = (2.5 + Math.random() * 3) + 's';
            p.style.animationDelay = '0s';
            particlesEl.appendChild(p);
            setTimeout(() => p.remove(), 4000);
        }, i * 80);
    }
}

function spawnHearts(count) {
    const hearts = ['💕', '💖', '💗', '❤️', '🩷', '💝'];
    for (let i = 0; i < count; i++) {
        setTimeout(() => {
            const h = document.createElement('span');
            h.className = 'particle';
            h.textContent = hearts[Math.floor(Math.random() * hearts.length)];
            h.style.left = (20 + Math.random() * 60) + '%';
            h.style.bottom = '40px';
            h.style.fontSize = (14 + Math.random() * 20) + 'px';
            h.style.animationDuration = (3 + Math.random() * 3) + 's';
            particlesEl.appendChild(h);
            setTimeout(() => h.remove(), 5000);
        }, i * 100);
    }
}

// ===== 动画 =====
function wiggle() {
    petContainer.classList.add('wiggling');
    setTimeout(() => petContainer.classList.remove('wiggling'), 700);
}

// 心跳（比心按钮触发）
heartBtn.addEventListener('click', () => {
    petContainer.classList.add('heartbeat');
    setTimeout(() => petContainer.classList.remove('heartbeat'), 2000);
});

// ===== 呼吸光点 =====
function addSparkleDots() {
    const positions = [
        { top: '15%', left: '20%' },
        { top: '25%', left: '75%' },
        { top: '50%', left: '12%' },
        { top: '55%', left: '80%' },
    ];
    positions.forEach(pos => {
        const dot = document.createElement('div');
        dot.className = 'sparkle-dot';
        dot.style.top = pos.top;
        dot.style.left = pos.left;
        dot.style.animationDelay = (Math.random() * 1.5) + 's';
        dot.style.animationDuration = (1.2 + Math.random() * 1.8) + 's';
        avatarWrapper.appendChild(dot);
    });
}

// ===== 启动 =====
pollEmotion();
setInterval(pollEmotion, 8000);
addSparkleDots();

// 随机小动作
setInterval(() => {
    if (Math.random() > 0.65) {
        wiggle();
        if (Math.random() > 0.6) spawnParticles(2);
    }
}, 20000);

// 随机飘粒子
setInterval(() => {
    if (Math.random() > 0.7) spawnParticles(1);
}, 12000);

console.log('🌸 念念姐桌宠已就绪');
