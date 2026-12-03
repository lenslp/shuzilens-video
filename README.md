<div align="center">

# 🎬 ShuziLens Video (`shuzilens-video`)

**HTML-native 4K/1080p AI 视频生产线 Skill · 一句话选题到成片交付**  
从 `4 小时` 手动剪辑，变成 `20 分钟` 导演拍板 —— 专为 **Claude Code / Codex / Cursor / Antigravity** 打造。

[![Live Studio](https://img.shields.io/badge/在线体验_52_类动效组件-shuzilens.cn-7c6cf6?style=for-the-badge)](https://shuzilens.cn/components)
[![Pro Edition](https://img.shields.io/badge/Pro_扩展包-解锁全部_52_类组件-f59e0b?style=for-the-badge)](https://shuzilens.cn/pro)
[![4K Pipeline](https://img.shields.io/badge/Output-4K_30fps_MP4-141416?style=for-the-badge)](https://shuzilens.cn)
[![License: MIT](https://img.shields.io/badge/License-MIT-10b981?style=for-the-badge)](https://opensource.org/licenses/MIT)

[🌐 官网在线体验](https://shuzilens.cn) · [🎞️ 4K 动效预览](#-4k-实机成片动效预览) · [🎨 风格与封面](#-多视觉风格与双比例封面) · [⚡ 30 秒安装](#-30-秒安装与品牌自定义) · [💎 开源 vs Pro](#-开源基础版-vs-pro-扩展包)

</div>

---

## 🎞️ 4K 实机成片动效预览

> 以下画面**全部由本工作流通过 HTML / GSAP / HyperFrames 直接渲染为 4K 30fps 成片**，非 AE 手工关键帧。

| 多轨时间轴痛点对比 | 对话直出动效演示 |
| :---: | :---: |
| <img src="./assets/demo-openmotion-timeline.gif" alt="多轨时间轴痛点对比" width="100%" /> | <img src="./assets/demo-openmotion-prompt.gif" alt="对话直出动效演示" width="100%" /> |

| 暗黑 Bento 规范卡 | 滚动交互三栏实机 |
| :---: | :---: |
| <img src="./assets/demo-5sites-refero.gif" alt="暗黑 Bento 规范卡" width="100%" /> | <img src="./assets/demo-5sites-scrolltide.gif" alt="滚动交互三栏实机" width="100%" /> |

| 实机网页对比 | 官方实机动效连播 |
| :---: | :---: |
| <img src="./assets/demo-white-violet.gif" alt="实机网页对比" width="100%" /> | <img src="./assets/demo-dark-motion.gif" alt="官方实机动效连播" width="100%" /> |

| 黄金开场钩子 | 高密度开场钩子 |
| :---: | :---: |
| <img src="./assets/demo-photowall-hook.gif" alt="黄金开场钩子" width="100%" /> | <img src="./assets/demo-white-violet-hook.gif" alt="高密度开场钩子" width="100%" /> |

<p align="center">
  👉 前往官网 <b><a href="https://shuzilens.cn/components">shuzilens.cn/components</a></b> 可在线实时播放全部 <b>52 类动效组件</b>、拖动时间轴与实时切换主题
</p>

---

## 🎨 多视觉风格与双比例封面

### 1. 同套工作流适配多种视觉气质 + `.env` 品牌可配标准片尾
| 极简白紫认知流（默认主力） | 黑金社论实景 B-Roll 流 | 品牌可配标准片尾（`.env` 驱动） |
| :---: | :---: | :---: |
| <img src="./assets/style-white-violet.webp" alt="极简白紫认知流" width="100%" /> | <img src="./assets/style-obsidian-broll.webp" alt="黑金社论实景流" width="100%" /> | <img src="./assets/style-outro-cta.webp" alt="品牌可配标准片尾" width="100%" /> |

### 2. 自动产出 `4:3`（B站 / YouTube）& `3:4`（小红书 / 抖音）高点击双比例封面
| 小红书暖米手账荧光笔风（`4:3`） | 黑金社论实景拼贴风（`4:3`） | 极简白紫金工作室风（`4:3`） |
| :---: | :---: | :---: |
| <img src="./assets/cover-xhs-4x3.webp" alt="小红书暖米手账风 4:3" width="100%" /> | <img src="./assets/cover-fengji-4x3.webp" alt="黑金社论拼贴风 4:3" width="100%" /> | <img src="./assets/cover-4x3.webp" alt="极简白紫金工作室风 4:3" width="100%" /> |

| 小红书竖版封面（`3:4`） | 黑金社论竖版封面（`3:4`） | 极简白紫金竖版封面（`3:4`） |
| :---: | :---: | :---: |
| <img src="./assets/cover-xhs-3x4.webp" alt="小红书暖米手账风 3:4" width="76%" /> | <img src="./assets/cover-fengji-3x4.webp" alt="黑金社论拼贴风 3:4" width="76%" /> | <img src="./assets/cover-3x4.webp" alt="极简白紫金工作室风 3:4" width="76%" /> |

---

## 🔁 核心工作流：三道确认门闭环（4h → 20m）

```mermaid
flowchart LR
  A["给选题 / 产品链接"] --> B["门 1：核实事实 + 逐句动作表"]
  B --> C["门 2：渲染差异化风格静帧"]
  C --> D["多引擎配音 + BGM 闪避 + 组件拼装"]
  D --> E["门 3：抽帧三问自检 + 4K MP4 导出"]
  E --> F["3:4 / 4:3 双封面 + 发布包"]
```

- **门 1 · 选题核实与逐句动作表**：自动抓取产品真实资料，生成口播稿与「对象 → 变化 → 交接」分镜表，你只需审稿拍板。
- **门 2 · 风格效果图定调**：先用真实截图渲染差异化静帧预览，选定方向后再写全片动画，彻底避免返工。
- **门 3 · 配音闪避与 4K 质检交付**：
  - 支持 **多引擎 TTS**（有 `DOUBAO_TTS_API_KEY` / `OPENAI_API_KEY` / `ELEVENLABS_API_KEY` / `MINIMAX_API_KEY` 走收费引擎；无 Key 自动降级免费 `edge-tts` / `say` 兜底）；
  - 按停顿自动反推时间轴并对 BGM 进行 **自动闪避压低**；
  - 执行 `hyperframes lint` + **抽帧三问自检** + 音量峰值校验（`< -1.0 dB`）后渲染 **4K MP4**。

---

## ⚡ 10 秒一行安装与品牌自定义

### 方式一：一行 CLI 命令全局安装（最推荐）
```bash
npx -y skills add lenslp/shuzilens-video -g --all
```
*(自动安装到 Claude Code / Cursor / Codex / Antigravity 全局技能目录)*

### 方式二：一句话让 AI Agent 自动安装
直接把下面这句话发给 **Claude Code / Codex / Cursor / Antigravity**：
```text
帮我安装 https://github.com/lenslp/shuzilens-video 作为 shuzilens-video Skill
```

### 方式三：手动克隆与版本自检升级
```bash
git clone https://github.com/lenslp/shuzilens-video.git ~/.gemini/config/skills/shuzilens-video

# 检查是否有新版 / 一键升级
python3 ~/.gemini/config/skills/shuzilens-video/scripts/check_update.py
python3 ~/.gemini/config/skills/shuzilens-video/scripts/check_update.py --upgrade
```

### 自定义你的品牌水印、片尾与配音（`.env`）
```bash
cp .env.example .env
# 在 .env 中填入你的频道名 BRAND_NAME、片尾口号 OUTRO_SLOGAN（绝不写死任何第三方品牌）
# 如需自动合成配音，可选填入 DOUBAO_TTS_API_KEY / OPENAI_API_KEY；不填则自动降级免费 edge-tts
```

### 装好后怎么用？
在任意项目目录或对话中直接说：
> **「用 shuzilens-video 给这个产品做一期 4K 介绍视频」**

<details>
<summary>常用脚本命令（检索组件 / 一键拼装工程 / 批量审计）</summary>

```bash
# 按用途或关键词检索组件
python3 ./scripts/catalog.py --use hook
python3 ./scripts/catalog.py --query "对比"

# 根据分镜 JSON 一键生成 HyperFrames 工程骨架（自动读取 .env 品牌配置与内置 14 款音效）
python3 ./scripts/assemble.py --storyboard storyboard.json --out-dir ./episode-01

# 直接套用「产品上线宣传片（Launch Film · 无配音快节奏）」模版
python3 ./scripts/assemble.py --storyboard ./templates/launch-film/storyboard.json --out-dir ./my-launch-film

# 批量抽帧审计全部组件可用性
python3 ./scripts/audit_components.py
```

</details>

---

## 💎 开源基础版 vs Pro 扩展包

本仓库遵循 **MIT 协议开源**，包含完整三门闭环工作流、`.env` 品牌自定义与 **13 类基础实机组件**，可直接跑通全流程出片。

| 能力维度 | 开源基础版（本仓库） | Pro 扩展包（`shuzilens-video-pro`） |
| :--- | :--- | :--- |
| **价格** | **¥0（MIT 开源）** | **¥399 一次性买断** |
| **实机组件库** | **13 类基础组件**（`SL-H01/03/04/08`, `C01`, `D01/02`, `L01/02`, `P01/05`, `U01`, `T01`） | **完整 52 类**（新增 **39 类高阶动效**：2.5D 贴面巡游、5:1 前后对比杆、聚光灯、扫描线、2×2 画廊、录屏/UI 交互等） |
| **三门闭环 & 4K 导出** | ✅ 完整支持 | ✅ 完整支持 + 复杂场景骨架 |
| **品牌自定义 · 配音与音效** | ✅ `.env` 自定义品牌 + 免费配音 + **14 款 48kHz 卡点音效** | ✅ 全套多主题换肤 + 持续新增组件 |
| **双比例封面 & 售后支持** | ✅ 基础流程 | ✅ 全套爆款封面风格 + 专属微信答疑群 |

### 如何解锁 Pro 扩展包？
1. 前往官网 **[shuzilens.cn/pro](https://shuzilens.cn/pro)** 扫码添加作者微信（备注 `Pro 扩展包`）获取官方 `shuzilens-video-pro.zip`。
2. 在本仓库目录下执行一条命令即可离线合并解锁全部 **52 类**组件：
```bash
python3 ./scripts/import_pro.py --zip /path/to/shuzilens-video-pro.zip
```
`catalog.py`、`assemble.py` 与 `audit_components.py` 会自动识别 `pro/catalog.json`，无需修改任何核心代码。

---

<div align="center">

**觉得有帮助的话，欢迎点个 ⭐️ Star 支持一下！**  
🌐 官网：**[shuzilens.cn](https://shuzilens.cn)** · 🧰 工具箱：**[shuzilens.cn/toolbox](https://shuzilens.cn/toolbox)** · 💎 Pro 版：**[shuzilens.cn/pro](https://shuzilens.cn/pro)**

</div>
