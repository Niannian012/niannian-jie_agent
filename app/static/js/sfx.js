/**
 * 8-bit 音效系统 - 纯 Web Audio API 合成
 * 不需要任何外部音频文件
 */

const SFX = (function() {
    let ctx = null;

    function getCtx() {
        if (!ctx) {
            ctx = new (window.AudioContext || window.webkitAudioContext)();
        }
        return ctx;
    }

    /** 播放一个音调 */
    function tone(freq, duration, type, vol, delay) {
        const c = getCtx();
        const t = c.currentTime + (delay || 0);
        const osc = c.createOscillator();
        const gain = c.createGain();
        osc.type = type || 'square'; // square = 8-bit 风格
        osc.frequency.value = freq;
        gain.gain.setValueAtTime(vol || 0.15, t);
        gain.gain.exponentialRampToValueAtTime(0.001, t + duration);
        osc.connect(gain);
        gain.connect(c.destination);
        osc.start(t);
        osc.stop(t + duration);
    }

    // ===== 情绪音效 =====
    const sounds = {
        /** 收到新消息 */
        message() {
            tone(880, 0.08, 'square', 0.12, 0);
            tone(1100, 0.1, 'square', 0.10, 0.08);
        },

        /** 发送消息 */
        send() {
            tone(660, 0.06, 'square', 0.08, 0);
            tone(550, 0.08, 'square', 0.08, 0.06);
        },

        /** 开心 */
        happy() {
            tone(523, 0.1, 'square', 0.12, 0);
            tone(659, 0.1, 'square', 0.12, 0.1);
            tone(784, 0.15, 'square', 0.15, 0.2);
        },

        /** 难过 */
        sad() {
            tone(440, 0.2, 'triangle', 0.10, 0);
            tone(370, 0.25, 'triangle', 0.08, 0.15);
        },

        /** 生气 */
        angry() {
            tone(200, 0.08, 'sawtooth', 0.12, 0);
            tone(180, 0.08, 'sawtooth', 0.12, 0.1);
            tone(160, 0.15, 'sawtooth', 0.10, 0.2);
        },

        /** 惊讶 */
        surprised() {
            tone(1200, 0.06, 'square', 0.12, 0);
            tone(1400, 0.06, 'square', 0.12, 0.06);
            tone(1600, 0.12, 'square', 0.15, 0.12);
        },

        /** 害羞 */
        shy() {
            tone(700, 0.05, 'triangle', 0.06, 0);
            tone(750, 0.05, 'triangle', 0.06, 0.06);
            tone(800, 0.08, 'triangle', 0.08, 0.12);
        },

        /** 比心 */
        heart() {
            tone(523, 0.12, 'square', 0.10, 0);
            tone(659, 0.12, 'square', 0.10, 0.12);
            tone(784, 0.15, 'square', 0.12, 0.24);
            tone(1047, 0.2, 'square', 0.15, 0.36);
        },

        /** 摸头 */
        pat() {
            tone(600, 0.05, 'triangle', 0.08, 0);
            tone(700, 0.05, 'triangle', 0.08, 0.06);
            tone(800, 0.05, 'triangle', 0.08, 0.12);
        },

        /** 错误/失败 */
        error() {
            tone(200, 0.15, 'sawtooth', 0.10, 0);
            tone(150, 0.2, 'sawtooth', 0.08, 0.15);
        },

        /** 启动音效 */
        boot() {
            tone(440, 0.1, 'square', 0.10, 0);
            tone(554, 0.1, 'square', 0.10, 0.1);
            tone(659, 0.1, 'square', 0.10, 0.2);
            tone(880, 0.2, 'square', 0.15, 0.3);
        },

        /** 番茄钟开始 */
        pomodoro_start() {
            tone(440, 0.1, 'square', 0.10, 0);
            tone(550, 0.1, 'square', 0.10, 0.12);
            tone(660, 0.15, 'square', 0.12, 0.24);
        },

        /** 番茄钟结束 */
        pomodoro_end() {
            tone(660, 0.08, 'square', 0.12, 0);
            tone(880, 0.08, 'square', 0.12, 0.08);
            tone(1100, 0.08, 'square', 0.12, 0.16);
            tone(1320, 0.2, 'square', 0.18, 0.24);
        },
    };

    return sounds;
})();
