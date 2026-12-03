# 产品上线宣传片模版（Launch Film · 无配音快节奏）

适用于独立开发者、SaaS 与开源项目的 **20 秒无配音纯音乐卡点上线宣传片（Launch Film）**，默认采用 **黑曜流金（`obsidian-gold`）** 主题，全部基于开源基础组件 + 内置 `assets/sfx/` 14 款音效构建。

## 5 拍节奏结构（20.2s）

| 节拍 | 时长 | 组件 | 卡点音效 | 视觉任务 |
| :--- | :--- | :--- | :--- | :--- |
| **Beat 1 · 钩子砸屏** | `0.0s – 4.2s` | `SL-H04` | `impact-bass-1.mp3` | 三词高节奏砸屏 + 产品 Slogan 落定 |
| **Beat 2 · 痛点划除** | `4.2s – 8.7s` | `SL-H01` | `brush-stroke.mp3` + `whoosh-short.mp3` | 红线划除旧工作流，引出新方案对比 |
| **Beat 3 · 速度碾压** | `8.7s – 12.7s` | `SL-D02` | `riser.mp3` + `whoosh-cinematic.mp3` | 性能/耗时横向赛跑进度条 |
| **Beat 4 · 核心指标** | `12.7s – 16.2s` | `SL-D01` | `sparkle.mp3` + `ping.mp3` | 3 组核心数字跳表定格 |
| **Beat 5 · 终端收口** | `16.2s – 20.2s` | `SL-T01` | `chime.mp3` | 一行安装命令 + 品牌发布号召 |

## 一键生成工程

```bash
python3 ./scripts/assemble.py \
  --storyboard ./templates/launch-film/storyboard.json \
  --out-dir ./my-launch-film
```

生成后在 `my-launch-film/` 中：
1. 替换 `storyboard.json` 里的文案与产品截图（`leftImg` / `rightImg`）；
2. 如需加入自己的无版权节奏 BGM，在 `index.html` 中挂载 `<audio id="bgm" ... data-volume="0.65" data-fade-in="0.3" data-fade-out="1.2"></audio>`（无配音模式下无需做人声闪避）；
3. 运行 `npx hyperframes render . --resolution=landscape-4k --quality=looks` 即可导出 4K 宣传片。
