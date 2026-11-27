# ShuziLens Video (`shuzilens-video`)

AI 驱动的 4K/1080p 动效视频制作工作流 Skill（三门闭环：选题动作表 → 风格效果图 → HyperFrames 4K 成片与双比例封面）。

## 开源基础版包含内容
- 完整三门闭环工作流规范（`SKILL.md` & `references/`）
- 配音合成、BGM 自动闪避、工程拼装、组件检索与质检脚本（`scripts/`）
- **12 类基础实机组件**（覆盖开场、对比、数据、清单、演进、实机界面与终端收口）+ 统一主题底座（`library/kit/`）

## 快速开始
```bash
# 检索可用组件
python3 ./scripts/catalog.py --use hook

# 解锁 Pro 扩展包（27+ 高级组件与扩展能力）
git clone <your-private-pro-repo> pro
```
`catalog.py`、`assemble.py` 与 `audit_components.py` 会自动识别并合并 `pro/catalog.json`，无需修改任何核心代码。
