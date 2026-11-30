/**
 * TEMPLATE: Scrollable "leaked data stream" console UI
 * Use case: art installations, AI companion UIs, exhibition kiosk pages
 * where the interaction model is "stumble into a backend data stream"
 * rather than "choose from a menu".
 *
 * Patterns demonstrated:
 * - STREAM_DATA[]: mixed real fragments + noise, rendered as scrolling log
 * - SCENE_META{}: hover quotes and click payloads keyed by scene ID
 * - Hover → right-panel quote reveal
 * - Click → scene trigger (dual-screen or modal)
 * - S15 silence pattern: near-invisible line, click = no response
 */

// ─── DATA STRUCTURE ─────────────────────────────────────────────────────────
// Each entry in STREAM_DATA is one line in the scrollable console view.
// Types:
//   "scene"  — a real scene fragment; has id matching SCENE_META key
//   "noise"  — system log noise (no hover, no click)
//   "blank"  — empty line for rhythm/spacing
//   "s15"    — special silence scene (near-invisible, click = no response)

const STREAM_DATA = [
  // Noise / system context lines
  { type: "noise", text: "[INIT] 用户档案加载中..." },
  { type: "noise", text: "[INIT] 环境参数读取完成。展览场次: 04" },
  { type: "blank" },

  // Real scene fragment — type "scene", id maps to SCENE_META
  {
    type: "scene",
    id: "S01",
    text: "[S01] 场景_001 · 成长 · 记录时间戳: 2019-08-22T11:33:14",
    preview: "S01_preview"  // optional thumbnail or extra context
  },
  { type: "noise", text: "      用户输入已记录 · 情绪向量: [0.72, 0.14, 0.08]" },
  { type: "blank" },

  {
    type: "scene",
    id: "S07",
    text: "[S07] 场景_007 · 青年 · 工作决策日志 · 样本数: 847",
    preview: "S07_preview"
  },
  { type: "noise", text: "      凌晨修改方案次数: 23 · 次日大改概率: 84%" },
  { type: "blank" },

  // S15 — silence scene, near-invisible text
  {
    type: "s15",
    id: "S15",
    text: "[S15] 场景_015 · 哲学 · ——",
  },
];

// ─── SCENE META ──────────────────────────────────────────────────────────────
// Hover quote shown in right panel; clickPayload sent to screen controller
const SCENE_META = {
  S01: {
    hoverQuote: "第一次出门。Evans帮我查了天气，还是下雨了。",
    act: "第一幕·成长",
    clickPayload: { scene: "S01", duration: 120 }
  },
  S07: {
    hoverQuote: "你最近90天，凌晨改的方案，第二天大改概率84%。",
    act: "第三幕·青年",
    clickPayload: { scene: "S07", duration: 90 }
  },
  S15: {
    hoverQuote: null,  // null = show nothing on hover (silence IS the response)
    act: "第五幕·哲学",
    clickPayload: null  // null = screens stay dark on click
  }
};

// ─── RENDERER ────────────────────────────────────────────────────────────────
function renderStream(container, quotePanel) {
  STREAM_DATA.forEach((entry, i) => {
    const line = document.createElement("div");
    line.className = `stream-line stream-${entry.type}`;

    if (entry.type === "blank") {
      container.appendChild(line);
      return;
    }

    line.textContent = entry.text;
    line.style.animationDelay = `${i * 40}ms`;  // staggered entry

    if (entry.type === "scene" || entry.type === "s15") {
      const meta = SCENE_META[entry.id];

      // Hover → show quote
      line.addEventListener("mouseenter", () => {
        if (meta.hoverQuote) {
          quotePanel.textContent = meta.hoverQuote;
          quotePanel.style.opacity = "1";
        }
        // S15: do nothing on hover — silence is the design
      });
      line.addEventListener("mouseleave", () => {
        quotePanel.style.opacity = "0";
      });

      // Click → trigger scene
      line.addEventListener("click", () => {
        if (!meta.clickPayload) {
          // S15 silence: Evans says one thing then goes quiet
          showEvansMessage("选择了沉默。");
          return;
        }
        triggerScene(meta.clickPayload);
      });
    }

    container.appendChild(line);
  });
}

// ─── STUB CALLBACKS ──────────────────────────────────────────────────────────
function triggerScene(payload) {
  // Send to WebSocket / postMessage / dual-screen controller
  console.log("Scene triggered:", payload);
}

function showEvansMessage(text) {
  // Overlay Evans' voice on the stream
  console.log("Evans:", text);
}
