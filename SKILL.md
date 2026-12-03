---
name: shuzilens-video
description: >-
  End-to-end 4K/1080p explainer and short-video production workflow with three user-confirmation
  gates (plus a fast-track mode): (1) topic to human-sounding viral copy with action beats,
  (2) confirmed copy to custom style/layout mockup previews, and (3) confirmed style to
  HyperFrames rendering with TTS voiceover, ducked BGM, calibrated SFX, real dynamic demos, and
  verification. Layouts, styles, and durations adapt dynamically to each topic.
---

# ShuziLens Video · 动态视频制作工作流

将「给选题 → 定文案 → 看效果图定风格 → 成片制作与校验」标准化。**排版、视觉风格、横竖画幅与成片时长全部由实际内容决定，不套固定模板或死秒数。**

---

## 核心原则

1. **三道确认门 + 直出快车道 + Launch Film 无配音模版（复杂度留给系统，不留给用户）**：
   - **默认三门**：门 1（先定文案）→ 门 2（先看效果图定风格）→ 门 3（成片校验交付）。
   - **快车道**：当用户明确要求「直接出片」「一路出片」或已给齐文案/录音/素材时，跳过门 1 / 门 2 等待，直接完成全流程并执行门 3 内部校验后交付。
   - **Launch Film 无配音快节奏模版**：当用户要做无配音、纯音乐卡点的产品上线宣传片时，可直接复用 [templates/launch-film/storyboard.json](./templates/launch-film/storyboard.json)（5 拍 20s，自带 14 款内置音效卡点）。
   - **静默版本自检**：每次开工可先静默运行 `python3 ./scripts/check_update.py --quiet`（24 小时缓存，有新版时一行提示升级）。
   - **系统能判断的不留给用户**：画幅、停顿切分、时长匹配、封面裁切与过审规避由系统自动兜底；面向普通用户的界面与交付物不暴露代码/JSON 参数。
2. **动态决定版式与时长**：依据选题密度决定分幕数量、画幅（`16:9` / `9:16`）与视觉气质，不硬凑秒数；痛点幕用反面案例对比，不提前剧透正片成品。
3. **Apple 级状态变化动效语言**：按「状态变化（出现、消失、移动、缩放、换内容、数值跳动）」设计动画——动效负责解释「从哪来、到哪去」，全片统一缓动曲线、克制轻快、GPU 纯变换，绝不抖动、闪烁或重排溢出。
4. **非专业/大众可读（除非指定硬核向）**：用生活化口语、真人口播节奏与直观对比展示价值。
5. **平台发布合规**：成片画面、字幕及发布文案默认不出现 `.com`/`.cn` 域名和硬导流词。

---

## 第一阶段：选题 → 口播文案与逐句动作表（门 1）

1. **核实事实与定位**：先核实工具/产品的真实卖点、免费政策与可展示画面，严禁编造参数。
2. **撰写文案提案**：
   - **前 3 秒黄金钩子（2~3 个备选方向）**：反常识自证流、痛点/省钱对比流、真实场景代入流。
   - **口播文案 + 逐句动作表**：
     - 去掉说明书腔与固定客套开场白，句式短促有呼吸感；
     - 每句先明确「**对象 → 变化 → 证据在哪 → 观众看哪 → 交接给谁**」，严禁把旁白换个字号抄一遍，或每句机械堆砌灰卡片；
     - 片尾按 `.env` 中的 `BRAND_NAME` / `OUTRO_SLOGAN`（或用户指定频道名与口号）引导收口；**片尾关注引导必须单独成一幕（独立收口幕），严禁与上一幕内容总结混在同一幕内**；若本期采用 **极简白紫认知流**，片尾统一使用 **OpenMotion 同款白底高对比号召样式**（详见 [visual-styles.md](./references/visual-styles.md)）。

---

## 第二阶段：视觉风格效果图与组件选型（门 2）

1. **组件是武器库，不是填空模板**：
   - 运行 `python3 ./scripts/catalog.py --use <use> --query "<对象与动作>"` 从 [原创参数化组件库](./library/catalog.json) 检索**前 3 个候选**，并按 [paired-examples.md](./references/paired-examples.md) 写出淘汰理由后再定型，严禁直接退化成纯大字页或机械三栏灰卡；
   - **禁止每期机械套固定顺序或填空模板**：常规段落可直接通过 `SLKit` 注入参数复用，核心重磅段落必须按本期口播内容拆解或重写场景（调整布局、时序或组合多个动作）。
2. **渲染高清静帧预览**：详见 [visual-styles.md](./references/visual-styles.md)，输出 **2~4 套差异化效果图**（可用 `python3 ./scripts/audit_components.py` 批量校验组件状态），确认方向后再推进整片。

---

## 第三阶段：成片制作与校验（门 3）

### Step 1：真材实料准备与分辨率准入
- 优先使用真实界面截图、实机录屏（MP4）与官方图标；避免长时间空白静态等待。
- **素材分辨率硬门槛**：外部下载的图片、GIF 或视频在写入场景前，必须先用 `PIL` / `ffprobe` 校验原生像素尺寸；主视窗展示素材宽度 **不得低于 `1000px`**，严禁将低清 GIF/缩略图直接拉大放进 4K 画面（若无高清录屏，改用高清原图局部展示或 **4K 矢量级 HTML/GSAP 交互模拟**）。

### Step 2：配音合成 + 停顿切分
详细规范见 [audio-mixing.md](./references/audio-mixing.md)：
1. 若用户未提供真人录音，调用 [tts_synthesize.py](./scripts/tts_synthesize.py)（`--provider auto`：有 `DOUBAO_TTS_API_KEY` / `OPENAI_API_KEY` / `ELEVENLABS_API_KEY` / `MINIMAX_API_KEY` 时优先走对应收费引擎；**未提供任何 Key 时自动降级为免费 `edge-tts` / macOS 离线 `say` 兜底**），统一生成 48kHz 立体声配音，获取 `vo-XX.mp3` 实测时长与 `vo_meta.json` 停顿点；
2. **由实测时长反推工程时间轴**：确定每幕 `data-start`、`data-duration` 与字幕 `cues`。

### Step 3：工程拼装、BGM 闪避与音效编排
1. **快速拼装（按需）**：可用 `python3 ./scripts/assemble.py --storyboard <storyboard.json> --out-dir <ep-dir>` 一键生成含 `index.html`、`compositions/scene-XX.html` 与 `captions.html` 的 HyperFrames 工程骨架，再对重点镜头做场景级定制。
2. **BGM 处理**：运行 [duck_bgm.py](./scripts/duck_bgm.py) 校准响度并按配音窗口自动闪避。
3. **画面与节奏**：遵循 [visual-styles.md](./references/visual-styles.md) 第 4 节（纯净设备直出、按内容决定是否推近、连续对象交接、结构去重、GPU 纯变换）。
   - **标注截图与按钮防错硬规范**：
     - 凡需叠加高亮框、箭头或聚焦遮罩的界面截图，外层容器必须**严格锁定原图宽高比**，禁止对被标注截图使用 `object-fit: cover` 裁剪；高亮框一律使用 **百分比坐标（`%`）**，并在落盘前用 `10%` 辅助网格核对坐标。
     - 所有按钮、Badge、Tag 默认必须附带 `white-space: nowrap; flex-shrink: 0;`，防止被同级长文本挤压折行。
4. **卡点音效**：在标题砸屏、对比擦除、按钮点击与片尾锚点卡位，避免多轨杂乱重叠。

### Step 4：HyperFrames 检查与导出校验
1. **Lint 与三问自检**：
   - 执行 `hyperframes lint`，确保 `0 error(s)`；
   - 执行 `hyperframes snapshot --at=...` 抽查各幕开场、中段变化、结尾与段间交接，**且必须覆盖所有两段式转场前的子状态（如痛点弹窗）及所有叠加高亮框的时刻**，用 `read_file` 过完 **三问自检**：
     1. 关掉声音只看画面，能否看懂每段发生了什么变化？
     2. 口播提到的名词、数字、动作是否清晰可读（正文 ≥ 24px，主体 `y ≤ 900` 避开字幕区），按钮/标签无折行挤压？
     3. 主体对象是否干净利落（无多余紫框/双层边框，无莫名裁切，**高亮框与截图目标严丝合缝对齐**）？
2. **正式渲染与校验**：
   - 使用 `hyperframes render . --resolution=landscape-4k`（或 `portrait-4k` / `1080p`）`--quality=looks` 导出 MP4；
   - 运行 `python3 ./scripts/readability_audit.py --video <out.mp4>` 执行 macOS Vision OCR 可读性硬检（拦截连续 `≥ 3s` 小字不可读画面）；
   - 运行 `python3 ./scripts/loudness.py <out.mp4>` 核实综合响度（`≥ -10.5 LUFS`）与真峰值（`≤ -1.0 dBTP`），并用 `ffprobe` 核实分辨率/帧率/时长；
   - 输出至目标目录并核对 `SHA-256`，从**最终 MP4** 中抽帧并用 `read_file` 复核画面。

### Step 5（按需）：导出双比例封面与发布文案
- 使用 Headless Chrome 输出 **`3:4` 竖图与 `4:3` 横图** 高清封面 PNG（短边 ≥ `1200px`），按 [visual-styles.md](./references/visual-styles.md) 第 5 节匹配封面风格，出图后用 `sips` 核对尺寸并看图验收；
- 配套输出合规标题、简介、话题标签与首评文案。
