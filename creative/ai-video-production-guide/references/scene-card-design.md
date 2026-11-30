# Evans 幕间标题卡设计规范（Scene Card Overlays）

定稿于 2026-06，用于 Evans 宣传片幕间分割动画。
录制产物：12个 `yuva420p` WebM，每个约 100–200KB，共 ~1.5MB。

---

## 视觉规格

- 尺寸：1920×1080，横屏
- 背景：`#060608`（不是纯黑 #000000，略带蓝调增加质感）
- 时长：4s（动画入场 ~1.3s + 停留 ~2.7s）
- 格式：VP9 yuva420p（真透明通道）

---

## 布局三栏

| 区域 | 内容 | 宽度 |
|------|------|------|
| 左栏 | 渐变竖线 + SCENE 0N（竖排，极小字，letter-spacing 0.35em） | 12% |
| 中栏 | 功能分类标签 → 大标题（font-weight:200, 96px）→ 斜体引号副标题 → hairline分割线 → meta标签行 | 50% |
| 右栏 | 毛玻璃卡片（场景说明 + 功能胶囊标签），右下角 EVANS · AI 水印 | 35% |

## 颜色语意

| 颜色 | 值 | 场景类型 |
|------|----|---------|
| 绿色 | `#30D158` | 归家/收手/传承/完成 |
| 蓝色 | `#0A84FF` | 深夜/口述/智能决策/主动辅助 |
| 橙色 | `#FF9F0A` | 保护/沉默/诈骗识别/跌倒检测 |

---

## 12个场景数据（Evans宣传片 v3）

```js
const scenes = [
  {
    id: '01', color: '#30D158', category: '序章',
    title: '机器人送水', subtitle: '「清晨，家里多了一个不说话的角色。」',
    desc: '老人起床，小型机器人递来水杯，动作轻缓。Evans记录了这个清晨的开始。',
    tags: ['#日常感知', '#背景存在'],
  },
  {
    id: '02', color: '#0A84FF', category: '主动智能',
    title: '深夜工作', subtitle: '「他没有说累，但Evans感知到了。」',
    desc: '李明深夜还在工作，Evans主动调低灯光，推送一条日程缓冲建议。',
    tags: ['#主动感知', '#情绪识别'],
  },
  {
    id: '03', color: '#30D158', category: '回家',
    title: '推开门的瞬间', subtitle: '「灯已经亮了，温度已经调好了。」',
    desc: '李明下班推门，家里灯光暖起来，无需开口，Evans已经准备好了。',
    tags: ['#场景联动', '#归家感知'],
  },
  {
    id: '04', color: '#0A84FF', category: '效率',
    title: '跨工具调度', subtitle: '「一句话，三件事同时开始。」',
    desc: '林涵说出需求，Evans同步拉起日历、发出邮件草稿、创建共享文档。',
    tags: ['#跨工具', '#并发执行'],
  },
  {
    id: '05', color: '#FF9F0A', category: '保护',
    title: '诈骗来电拦截', subtitle: '「最重要的介入，是不让骗子得到那一秒。」',
    desc: '电话接通，Evans后台核验号码与话术，老人从容挂断，屏幕角落闪过一行警示。',
    tags: ['#实时核验', '#反诈保护'],
  },
  {
    id: '06', color: '#0A84FF', category: '信息过滤',
    title: '第三选项', subtitle: '「两难之间，Evans提供了第三个答案。」',
    desc: '苏婷面对两个选项犹豫，Evans推送了她忽略的第三方案，带数据支撑。',
    tags: ['#决策辅助', '#信息过滤'],
  },
  {
    id: '07', color: '#FF9F0A', category: '安全守护',
    title: '老人跌倒检测', subtitle: '「它没有惊叫，它只是悄悄叫来了帮助。」',
    desc: '爷爷起身时重心不稳，Evans六轴IMU检测到异常，静默通知李明。',
    tags: ['#跌倒检测', '#家人互联'],
  },
  {
    id: '08', color: '#30D158', category: '陪伴',
    title: '爷孙讲故事', subtitle: '「Evans在听，它记住了这段话。」',
    desc: '爷爷给孙女讲童年故事，Evans同步录制成语音片段，存入家庭记忆库。',
    tags: ['#记忆录制', '#代际连接'],
  },
  {
    id: '09', color: '#FF9F0A', category: '克制',
    title: 'Evans主动沉默', subtitle: '「它知道什么时候不该说话。」',
    desc: '爷爷坐在窗边，Evans的状态指示灯从蓝变灰——它选择了不介入这一刻。',
    tags: ['#主动沉默', '#情绪边界'],
  },
  {
    id: '10', color: '#0A84FF', category: '传记',
    title: '口述人生', subtitle: '「他说给Evans听，Evans帮他留下来。」',
    desc: '李明对着Evans缓缓口述往事，实时生成结构化传记草稿，章节自动归类。',
    tags: ['#传记功能', '#长期记忆'],
  },
  {
    id: '11', color: '#30D158', category: '传承',
    title: '孙女读自传', subtitle: '「从你戴上它的第一天，到你不再需要它的那一天。」',
    desc: '多年后，孙女捧着平板，屏幕上是爷爷的自传——文字、声音、记忆都在。',
    tags: ['#传承', '#跨代记忆'],
  },
  {
    id: '12', color: '#0A84FF', category: '落版',
    title: 'Evans · 你身边的AI', subtitle: '「不替代亲情，翻译亲情。」',
    desc: 'Evans产品特写，胸针形态旋转，23克，白色哑光陶瓷，6轴IMU，36小时续航。',
    tags: ['#Evans', '#23克', '#36h续航'],
  },
];
```

---

## 录制参数（与 puppeteer-animation-recording 配合）

```bash
# 透明 WebM，VP9 alpha
ffmpeg -framerate 30 -i 'frame_%05d.png' \
  -c:v libvpx-vp9 -pix_fmt yuva420p \
  -b:v 0 -crf 20 -auto-alt-ref 0 \
  scene_card_01.webm

# 验证透明通道
ffprobe -v quiet -show_streams -select_streams v scene_card_01.webm 2>&1 | grep pix_fmt
# 期望输出：pix_fmt=yuva420p
```

---

## 关键 Pitfall

1. **场景切换后等 200ms**：`page.evaluate` 重渲染后要 `await new Promise(r=>setTimeout(r,200))` 再开始截帧，否则抓到上一场景的动画残影。
2. **颜色变量 `s.color` 一定要按语意设置**：绿/蓝/橙三色有明确含义，不要偷懒全用 `#0A84FF`。
3. **录制时长设为 4s**（120帧@30fps），不要只录 2s（动画太短停留时间不够）。
4. **右侧毛玻璃卡片内层不加 backdrop-filter**（只外层有），避免双重 blur 导致渲染异常。
5. **SCENE 编号对齐**：两位数补零（`01`–`12`），竖排展示 `writing-mode: vertical-rl`。
