# poster-ai-composite

> AI 生成整张海报底图（含文字排版 + 背景 + 装饰），PIL 只负责精准合成真实照片、Logo、二维码。

## 适用场景

- 🏨 酒店/旅居宣传海报
- 📸 摄影活动/旅游海报
- 🛍️ 商家促销海报
- 🎓 招生/培训海报

## 工作流程

```
意图采集 → 选布局 → AI 烧底图 → PIL 检测占位框 → 擦除轮廓 → 精准 paste → 验收
```

```
Step 0: 文案/风格/素材 → Step 1: 选版式 → Step 2: gpt-image-2 生底图
                                                         ↓
                                        Step 3: PIL 合成（rembg + bbox + paste）
                                                         ↓
                                              Step 4: 自检 + 交付
```

## 快速上手

### 环境要求

```bash
pip install Pillow numpy scipy rembg
```

### 环境变量

```bash
export AZURE_OPENAI_DALLE_ENDPOINT="https://<your-resource>.cognitiveservices.azure.com/openai/deployments/gpt-image-2/images/edits?api-version=2025-04-01-preview"
export AZURE_OPENAI_DALLE_KEY="your-api-key"
```

### 一行命令生成布局预览

```bash
python gen_layouts.py  # 生成 25 套 wireframe + 7 张 contact sheet
```

## 核心创新

传统方案（PIL 模板 / HTML 截图）= 死板，缺乏设计感。本方案：

1. **AI 全权设计** — gpt-image-2 负责整张海报的排版、配色、装饰、文字层级
2. **PIL 精准合成** — 只做像素级 paste（真实照片 + Logo + QR）
3. **rembg 自动抠图** — Logo 背景去除，无需手动 PS
4. **bbox 自动检测** — 用颜色阈值自动找到 AI 画的占位框坐标
5. **轮廓擦除** — paste 前先用背景色填充占位轮廓，成品干净无残留

## 示例

| AI 底图 | 最终合成 |
|---------|---------|
| ![base](examples/example_v4_ai_base.png) | ![final](examples/example_kunming_final.png) |

## 铁律

| # | 规则 |
|---|------|
| 11 | Logo 必须 `rembg` 抠图（不用 threshold） |
| 12 | Logo/QR 必须检测 AI 占位框 bbox 再 paste（不凭空写死坐标） |
| 13 | paste 前必须先擦除占位轮廓（`draw.ellipse()` / `draw.rectangle()` 填背景色） |
| 14 | 背景色采样用占位框外侧环形区域平均（不取单点） |

## 反模式（别踩）

- ❌ PIL 套 wireframe 模板 + 大字 → 模板感太重
- ❌ Logo/QR 凭空写死坐标 paste → 飘在框外
- ❌ 不擦轮廓直接 paste → 灰色圆圈/方框残留
- ❌ 背景填充取单点颜色 → 色差边界明显
- ❌ 预画 magenta 占位框 seed → AI 设计空间被限死

## 目录结构

```
├── SKILL.md                  # Agent 提示词（完整流程文档）
├── gen_layouts.py            # 生成 25 套布局 wireframe
├── layouts/                  # 预生成的布局图
├── prompts/fragments/        # 模块化 prompt 片段
│   ├── style_*.md            # 6 种风格
│   ├── module_*.md           # 价格/CTA/装饰模块
│   └── negative_universal.md # 通用负面约束
└── examples/                 # 示例输出
```

## License

MIT
