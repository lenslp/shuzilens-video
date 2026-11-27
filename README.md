<div align="center">

# 🎬 ShuziLens Video (`shuzilens-video`)

**一句话跑通你的 4K 商业级动效视频生产线**  
从 `4 小时` 手动剪辑，变成 `20 分钟` 导演确认 —— 专为 AI 编程智能体（Claude Code / Codex / Cursor / Antigravity）打造。

[![Live Studio](https://img.shields.io/badge/在线体验_39_类实机组件-shuzilens.cn-7c6cf6?style=for-the-badge)](https://shuzilens.cn)
[![License: MIT](https://img.shields.io/badge/License-MIT-10b981?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![4K Output](https://img.shields.io/badge/Render-4K_30fps_HyperFrames-111113?style=for-the-badge)](https://shuzilens.cn/#showcase)

[🌐 官网在线试玩（39 类组件全量预览）](https://shuzilens.cn) · [⚡ 快速安装](#-快速安装) · [🧩 开源 vs Pro 对比](#-开源基础版-vs-pro-扩展包)

</div>

---

## ✨ 实机效果展示（4K 成片 · 多主题 · 双比例封面）

<p align="center">
  <img src="./assets/showcase-4k.webp" alt="4K 动效成片实拍预览" width="88%" />
</p>

### 1. 同套组件，多主题一键切换
| 极简白紫认知流（默认开源主题） | 黑曜流金影视风（Pro 主题质感） |
| :---: | :---: |
| <img src="./assets/theme-white.jpg" alt="极简白紫风格预览" width="100%" /> | <img src="./assets/theme-obsidian.jpg" alt="黑曜流金风格预览" width="100%" /> |

### 2. 自动产出 4:3（B站/YouTube）& 3:4（小红书/抖音）双比例封面
| 4:3 横版封面 | 3:4 竖版封面 |
| :---: | :---: |
| <img src="./assets/cover-4x3.webp" alt="4:3 横版封面" width="420" /> | <img src="./assets/cover-3x4.webp" alt="3:4 竖版封面" width="260" /> |

> 👉 前往官网 **[shuzilens.cn](https://shuzilens.cn)** 可直接在线交互播放全部 **39 类实机组件**、拖动时间轴与实时切换主题。

---

## 🚀 核心工作流：三道确认门闭环（4h → 20m）

不再自己一帧一帧调关键帧。你只负责像导演一样把关 **3 个核心节点**，其余全部由 Skill 自动完成：

1. **门 1 · 选题核实与逐句动作表**：自动抓取产品资料，生成口播稿与「对象 → 变化 → 交接」分镜表，你只需审稿拍板。
2. **门 2 · 风格效果图定调**：先用真实素材渲染差异化静帧预览，选定视觉方向后再写全片动画，彻底避免返工。
3. **门 3 · 自动配音 + BGM 闪避 + 4K 质检交付**：
   - 支持 **多引擎 TTS**（有 `DOUBAO_TTS_API_KEY` / `OPENAI_API_KEY` / `ELEVENLABS_API_KEY` / `MINIMAX_API_KEY` 走收费引擎；无 Key 自动降级免费 `edge-tts` / `say` 兜底）；
   - 按停顿自动反推时间轴并对 BGM 进行 **自动闪避压低**；
   - 执行 `hyperframes lint` + **抽帧三问自检** + 混音峰值校验（`< -1.0 dB`）后渲染 **4K MP4**。

---

## ⚡ 快速安装

### 方式一：一句话让你的 AI Agent 安装（推荐）
直接把下面这句话发给 **Claude Code / Codex / Cursor / Antigravity**：
```text
帮我安装 https://github.com/lenslp/shuzilens-video 作为 shuzilens-video Skill
```

### 方式二：手动克隆到全局 Skills 目录
```bash
git clone https://github.com/lenslp/shuzilens-video.git ~/.gemini/config/skills/shuzilens-video
```
*(若使用 Claude Code / Cursor，放到对应 `.claude/skills/` 或 `.cursor/skills/` 目录即可)*

### 装好后怎么用？
在任意产品目录或对话中直接说：
> **「用 shuzilens-video 给这个产品做一期 4K 介绍视频」**

常用检索与拼装命令：
```bash
# 按用途或关键词检索组件
python3 ./scripts/catalog.py --use hook
python3 ./scripts/catalog.py --query "对比"

# 根据分镜 JSON 一键生成 HyperFrames 工程骨架
python3 ./scripts/assemble.py --storyboard storyboard.json --out-dir ./episode-01
```

---

## 🧩 开源基础版 vs Pro 扩展包

本仓库遵循 **MIT 协议开源**，已包含完整工作流引擎与 **12 类基础实机组件**（覆盖开场、对比、数据、清单、演进、实机界面与终端收口），可直接跑通全流程出片。

| 能力维度 | 开源基础版（本仓库） | Pro 扩展包（`shuzilens-video-pro`） |
| :--- | :--- | :--- |
| **价格** | **¥0（MIT 开源）** | **¥399 一次性买断** |
| **实机组件库** | **12 类基础组件**（`SL-H01/03/04`, `C01`, `D01/02`, `L01/02`, `P01/05`, `U01`, `T01`） | **完整 39+ 类**（新增 **27 类高阶动效**：2.5D 贴面巡游、5:1 前后对比杆、聚光灯、扫描线、2×2 画廊等） |
| **三门闭环 & 4K 导出** | ✅ 完整支持 | ✅ 完整支持 + 复杂场景骨架 |
| **多引擎配音 & BGM 闪避** | ✅ 完整支持 | ✅ 完整支持 |
| **双比例封面 & 持续上新** | ✅ 基础流程 | ✅ 全套爆款风格 + 持续新增组件 + 专属微信群 |

### 如何解锁 Pro 扩展包？
1. 在官网 **[shuzilens.cn/#pricing](https://shuzilens.cn/#pricing)** 扫码添加作者微信（备注 `Pro 扩展包`）获取官方 `shuzilens-video-pro.zip`。
2. 在本仓库目录下执行一条命令即可离线合并解锁全部 39+ 类组件：
```bash
python3 ./scripts/import_pro.py --zip /path/to/shuzilens-video-pro.zip
```
`catalog.py`、`assemble.py` 与 `audit_components.py` 会自动识别 `pro/catalog.json`，无需修改任何核心代码。

---

<div align="center">

**觉得好用的话，欢迎点个 ⭐️ Star 支持一下！**  
官网在线组件库：**[https://shuzilens.cn](https://shuzilens.cn)**

</div>
