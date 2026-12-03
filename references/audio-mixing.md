# 配音、字幕对齐、BGM 闪避与音效校准规范

---

## 1. 多引擎配音合成（收费 + 免费自动降级）与断句

- **统一调度脚本**：优先使用 `../scripts/tts_synthesize.py`（`--provider auto`）：
  1. **收费高质感引擎（按环境变量自动选用）**：
     - **豆包 TTS 2.0**（`DOUBAO_TTS_API_KEY`）：默认音色 `zh_male_liufei_uranus_bigtts`（语速 `6`）；
     - **OpenAI / 兼容 TTS**（`OPENAI_API_KEY`，可选 `OPENAI_BASE_URL`）：`gpt-4o-mini-tts` / `tts-1`；
     - **ElevenLabs**（`ELEVENLABS_API_KEY`）：`eleven_multilingual_v2`；
     - **MiniMax**（`MINIMAX_API_KEY` + `MINIMAX_GROUP_ID`）：`speech-02-hd`。
  2. **免费免 Key 自动兜底**：未配置上述任何收费 Key 时，自动切换为免费 **Edge TTS**（`zh-CN-YunxiNeural`）；若网络受限或离线，继续兜底至 macOS 系统语音（`Tingting`）。
- **统一后处理**：所有引擎均自动执行响度提升与限幅（`volume=8dB,alimiter=limit=0.92:attack=5:release=50`）、重采样到 `48000 Hz` 立体声，并输出 `vo_meta.json`。
- **停顿探测与字幕切片**：
  ```bash
  ffmpeg -hide_banner -i vo-01.mp3 -af "silencedetect=noise=-28dB:d=0.10" -f null -
  ```
  根据检测到的气口秒数决定 `captions.html` 中每一条字幕 `["#cap-XX", start, end]`，保证单行宽度不超安全区、字幕切换与说话停顿毫秒级对齐。

---

## 2. 用户自定义 BGM 电平校准与人声闪避

用户提供的外源音乐（如桌面 `bgm.mp3`）通常母带响度极高（实测常见 `-10 dB` 到 `-8 dB`，比配音高 5~8 dB），**直接混音会彻底盖住旁白**。

必须使用 `../scripts/duck_bgm.py`：
1. 先用 `ffmpeg volumedetect` 测出前 N 秒实际 `mean_volume`；
2. 自动把未闪避基底增益压低至约 `-22 dB` 区间；
3. 按 `vo_windows` 在每段配音前后 `-0.12s ~ +0.14s` 做平滑 `0.54`（约 `-5.3 dB`）闪避衰减；
4. 叠加片头 `0.4s` 淡入、片尾 `1.8s` 淡出，最终在 `index.html` 配 `data-volume="0.55~0.60"`，确保人声稳定清晰突出。

---

## 3. 内置卡点音效（`assets/sfx/`）与参考标定

仓库 `assets/sfx/` 已内置以下 **6 款原创无版权 48kHz 立体声卡点音效**（`assemble.py` 会自动拷入新工程），推荐参考标定比例：

| 动作锚点 | 常用音效 | `data-volume` 建议 | 时长裁剪与淡出建议 |
| :--- | :--- | :--- | :--- |
| 主标题砸屏/重磅结论 | `impact-bass-1.mp3` | `0.30 ~ 0.36` | `data-duration="0.80~0.85"`, `data-fade-out="0.45"` |
| 卡片翻转 / `VS` 擦除 / 切幕 | `whoosh-short.mp3` | `0.40 ~ 0.48` | `data-duration="0.50~0.57"` |
| 胶囊弹窗 / 卡片弹出 | `pop.mp3` | `0.52 ~ 0.58` | `data-duration="0.26~0.45"`, `data-fade-out="0.12~0.18"` |
| 多格连续点按 / 列表项 / 剪辑轨 | `click-soft.mp3` | `0.48 ~ 0.60` | `data-duration="0.15~0.35"`（防重叠杂乱） |
| 进度完成 / Logo 解锁 | `ping.mp3` | `0.58 ~ 0.64` | `data-duration="0.85~1.10"`, `data-fade-out="0.30~0.40"` |
| 片尾关注铃声 | `chime.mp3` | `0.70 ~ 0.75` | `data-duration="2.20"`, `data-fade-out="0.60"` |

> **音轨规范**：若 2 个 SFX 在时间上有重叠（如低音重击 + 软点击），务必分配到不同 `data-track-index`（如轨道 `4`、`5`、`6`），避免触发 `duplicate_audio_track` 告警。
