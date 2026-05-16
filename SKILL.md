---
name: poster-ai-composite
description: Build high-end commercial promotional posters by letting an image-gen model design the full layout (typography, background, decorative elements, photo placeholders) and using PIL only to paste real product/venue photos, logo, and QR. Use when the user asks for 海报 / 做海报 / 生成海报 / 商家海报 / 酒店海报 / 宣传海报 / poster / AI海报 / 旅居海报 / 促销海报.
---

# poster-ai-composite (v2)

固化 2026-05-16 聚英传媒「昆明八号·新官渡基地」海报实战流程。**这是 K哥 + 陛下 PASS 的唯一正确流程,不要再走 HTML/PIL 模板的老路。**

v2 (2026-05-16 升级): 加意图采集 + 25 套预生成布局库 + prompt fragment 模块化。

## 触发词
中文:做海报、生成海报、商家海报、酒店海报、宣传海报、AI海报、旅居海报、促销海报、招生海报、活动海报、新品海报
英文:poster, marketing poster, promotional poster, hotel poster, AI poster

## 核心思想
> **AI 画整张(含文字 + 背景 + 装饰 + 占位框),PIL 只负责把真实照片/logo/QR 精确 paste 进 AI 画好的占位框。** 不要 PIL 写大字、不要预画 magenta seed、不要走 HTML 模板。

---

---

## Logo / 二维码 尺寸规范 (v2.3)

**预设尺寸(wireframe + AI prompt + PIL paste 三端一致):**
- **Logo**:120×120 px,默认位置「左上 margin 60,60」(圆心 (120, 120))。如需「顶部居中」变体,圆心 (W/2, 80~120)。
- **二维码**:160×160 px,默认位置「右下 margin 60,60」(包含 24px caption)。caption 文字例如「扫码预订 / 扫码关注」。
- **采集后 PIL paste**:陆下给了 logo/QR 路径 → PIL 读源图 → `Image.thumbnail((120,120))` / `(160,160)` 保比例 resize → paste 到预设位置(使用 alpha mask,不拉伸变形)。

**AI prompt 必须加的占位约束**(剩下由 PIL 贴,AI 不画 logo/QR 内容):

```
Reserve a 120x120 circular placeholder at top-left, centered at coordinates (120, 120) for a brand logo. Draw only an empty circular outline in light gray; do NOT generate any logo content, text, mark, or symbol inside this circle.

Reserve a 160x160 square placeholder at bottom-right, with its top-left corner at coordinates (W-220, H-244) for a QR code. Draw only an empty square outline in light gray; do NOT generate any QR pattern or symbol inside. Leave 24 pixels below the square for a small caption like "扫码预订".
```

将 `W`/`H` 替为实际画布尺寸(1024 / 1824 等)。

**PIL paste 代码**:
```python
LOGO_SIZE = (120, 120); LOGO_POS = (60, 60)
QR_SIZE   = (160, 160); QR_POS   = (base.size[0]-220, base.size[1]-244)

if HAS_LOGO:
    logo = Image.open(LOGO).convert('RGBA')
    logo.thumbnail(LOGO_SIZE, Image.LANCZOS)   # 保比例
    base.paste(logo, LOGO_POS, logo)

if HAS_QR:
    qr = Image.open(QR).convert('RGBA')
    qr.thumbnail(QR_SIZE, Image.LANCZOS)
    base.paste(qr, QR_POS, qr)
```

---

## Step 0 - 意图采集(必问清单,缺啥问啥)

触发后立即用以下话术问陛下(一次问完,不一项一项追问):

> **陛下要做海报,我先收集 5 项 →**
>
> 1**完整文案**(主标 / 副标 / 卖点 / 价格 / CTA 各一行;逐字给,我不会改字)
> 2**风格**(1 商务高端 · 2 文艺清新 · 3 国潮 · 4 极简 · 5 节日喜庆 · 6 科技感)
> 3**Logo**(有 / 无;有就给路径,PNG 透明优先)
> 4**二维码**(有 / 无;有就给路径 + 说明文字如「扫码预订」)
> 5**图片素材**(0-6 张;给路径 + 各张比例横/竖)

**任一项缺,必问;不要自作主张猜。**

收完信息:
- 把 1写入 `/tmp/poster_<name>/copy.txt`
- 把 2345写入 `/tmp/poster_<name>/brief.json`

---

## Step 1 - 给布局库让陛下选

按 5的图数(N=0..6),把 `layouts/poster_layouts_<N>img.png` contact sheet 发给陛下选:

| N 张 | 变体 |
|------|------|
| 0    | A 居中 · B 杂志左对齐 · C 价格突出 |
| 1    | A 顶部大图 · B 半屏 hero · C 底部大图 |
| 2    | A 上下 · B 左右 · C 主+小 |
| 3    | A 1大+2小 · B 2小+1大 · C 三栏 · D 三角 |
| 4    | A 2×2 网格 · B 顶大+三小 · C 4横排 · D 2+2 上下分组 |
| 5    | A 1hero+4小2×2 · B 2+3 · C 中央+四角 · D 1+2+2 |
| 6    | A 2×3 · B 3×2 · C 1+5 · D 2+4 |

陛下回 "A/B/C/D",进 Step 2。

---

## Step 2 - AI 生底图

**铁律**:
- **seed 必须空白 cream/白底**(`Image.new('RGB',(W,H),(251,244,225))`)-- 不要预画 magenta,让 AI 完全自由
- size 用自定义 **WIDTHxHEIGHT**,**宽高都必须能被 16 整除**(gpt-image-2 硬约束;`1024x1820` ❌ 用 `1024x1824` ✅)
- 常用:`1024x1536` 标准 / `1024x1824` 加长 / `1024x1920`

**API**:
- Endpoint: Set `AZURE_OPENAI_DALLE_ENDPOINT` env var (e.g. `https://<your-resource>.cognitiveservices.azure.com/openai/deployments/gpt-image-2/images/edits?api-version=2025-04-01-preview`)
- key: Set `AZURE_OPENAI_DALLE_KEY` env var (or load from `.env`)
- multipart/form-data POST: `prompt`, `n=1`, `size=WxH`, `quality=high`, `image=<seed.png>`
- 单张 ~170-210s,East US 2 S0 配额经常 429,**必读 `Retry-After` header 退避**,serial 不并发

**prompt 组装顺序**(详见 `examples/example_prompt_v4.txt`):
1. 题材 + 尺寸 + "FULLY DESIGNED by you with rich visual hierarchy"
2. **TITLE HIERARCHY (CRITICAL)** - 主标最大、副标小(每次都要强调)
3. **EXACT Chinese text - every character verbatim** - 把 copy.txt 文案分段精确给
4. **N 张照片占位区** - 按陛下选的版式描述(例: "2x2 grid of 4 elegant magenta photo placeholders, framed with thin gold lines, EXACTLY 2 columns x 2 rows, equal size, regularly spaced - DO NOT add captions over these placeholders")
5. **DESIGN LANGUAGE** ← 从 `prompts/fragments/style_<chosen>.md` 拼接
6. **价格卡 / CTA / 装饰** ← 从 `prompts/fragments/module_<price|cta|decor>.md` 按需拼接
7. **NEGATIVE** ← 总是拼 `prompts/fragments/negative_universal.md` + 风格特定 negative

---

## Step 3 - PIL 后期合成

### 3A. 检测照片占位框 + paste 照片

```python
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage

base = Image.open(AI_BASE).convert('RGBA')
arr = np.array(base.convert('RGB'))

# 检测 AI 实际画的照片占位框(颜色范围按 AI 输出调)
# crimson/red:  (R>80, R<220, G<60, B<60, R > G*2)
r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]
mask = (r > 80) & (r < 220) & (g < 60) & (b < 60) & (r.astype(int) > g.astype(int)*2)
lbl, n = ndimage.label(mask)
boxes = []
for i in range(1, n+1):
    yy, xx = np.where(lbl==i)
    if len(yy) < 5000: continue  # 过滤噪点
    boxes.append((int(xx.min()), int(yy.min()), int(xx.max())+1, int(yy.max())+1))
boxes.sort(key=lambda b: (b[1]//80, b[0]))   # 行优先

def cover_fit(img, w, h):
    iw, ih = img.size
    src, dst = iw/ih, w/h
    if src > dst:
        nw = int(ih*dst); x = (iw-nw)//2; img = img.crop((x, 0, x+nw, ih))
    else:
        nh = int(iw/dst); y = (ih-nh)//2; img = img.crop((0, y, iw, y+nh))
    return img.resize((w, h), Image.LANCZOS)

for path, (x1,y1,x2,y2) in zip(PHOTOS, boxes):
    photo = Image.open(path).convert('RGBA')
    fitted = cover_fit(photo, x2-x1, y2-y1)
    base.paste(fitted, (x1, y1), fitted)
```

### 3B. Logo: rembg 抠图 + 检测占位框 + 擦除轮廓 + 精确 paste

**铁律:必须 rembg 抠图 + 检测 AI 画的占位轮廓 bbox + 先擦后贴,不凭空写死坐标。**

```python
from rembg import remove

# Step 1: rembg 抠 logo 背景
logo_src = Image.open(LOGO_PATH).convert('RGBA')
logo_nobg = remove(logo_src)
bbox = logo_nobg.getbbox()
logo_cropped = logo_nobg.crop(bbox)  # 裁到内容边界

# Step 2: 检测 AI 画的灰色圆形占位轮廓 bbox
# 在左上 250x250 区域找 gray outline pixels
top_left = arr[:250, :250]
tl_avg = (top_left[:,:,0].astype(int) + top_left[:,:,1].astype(int) + top_left[:,:,2].astype(int)) / 3
is_gray = (tl_avg > 130) & (tl_avg < 190) & \
          (np.abs(top_left[:,:,0].astype(int) - top_left[:,:,1].astype(int)) < 15) & \
          (np.abs(top_left[:,:,1].astype(int) - top_left[:,:,2].astype(int)) < 15)
yy, xx = np.where(is_gray)
logo_bbox = (int(xx.min()), int(yy.min()), int(xx.max())+1, int(yy.max())+1)
cx = (logo_bbox[0] + logo_bbox[2]) // 2
cy = (logo_bbox[1] + logo_bbox[3]) // 2
radius = max(logo_bbox[2]-logo_bbox[0], logo_bbox[3]-logo_bbox[1]) // 2 + 4

# Step 3: 采样背景色(占位框外侧环形区域平均色)
ys, xs = np.mgrid[:180, :200]
dist = np.sqrt((xs - cx)**2 + (ys - cy)**2)
outside_ring = (dist > radius) & (dist < radius + 40)
bg_pixels = arr[:180, :200][outside_ring]
bg_color = tuple(bg_pixels.mean(axis=0).astype(np.uint8))

# Step 4: 用背景色椭圆填掉整个占位圆圈(含轮廓线)
draw = ImageDraw.Draw(base)
draw.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], fill=(*bg_color, 255))

# Step 5: paste logo 居中到占位圆心
logo_cropped.thumbnail((radius*2 - 10, radius*2 - 10), Image.LANCZOS)
px = cx - logo_cropped.size[0] // 2
py = cy - logo_cropped.size[1] // 2
base.paste(logo_cropped, (px, py), logo_cropped)
```

### 3C. QR: 检测方框占位 + 擦除轮廓 + paste

```python
# Step 1: 检测右下区域灰色方框占位
br_region = arr[H-300:, W-300:]  # H, W = base.size[1], base.size[0]
br_avg = (br_region[:,:,0].astype(int) + br_region[:,:,1].astype(int) + br_region[:,:,2].astype(int)) / 3
is_qr_gray = (br_avg > 130) & (br_avg < 195) & \
             (np.abs(br_region[:,:,0].astype(int) - br_region[:,:,1].astype(int)) < 15)
lbl_qr, n_qr = ndimage.label(is_qr_gray)
max_area = 0; qr_bbox = None
for i in range(1, n_qr+1):
    ry, rx = np.where(lbl_qr == i)
    if len(ry) > max_area:
        max_area = len(ry)
        qr_bbox = (int(rx.min())+W-300, int(ry.min())+H-300,
                   int(rx.max())+W-299, int(ry.max())+H-299)

# Step 2: 采样背景色 + 矩形填充擦除方框轮廓
qr_bg_sample = arr[qr_bbox[1]-10:qr_bbox[1], qr_bbox[0]:qr_bbox[0]+20]
qr_bg = tuple(qr_bg_sample.mean(axis=(0,1)).astype(np.uint8))
draw.rectangle([qr_bbox[0]-3, qr_bbox[1]-3, qr_bbox[2]+3, qr_bbox[3]+3], fill=(*qr_bg, 255))

# Step 3: paste QR 居中到方框内
qr = Image.open(QR_PATH).convert('RGBA')
qr_target = min(qr_bbox[2]-qr_bbox[0], qr_bbox[3]-qr_bbox[1]) - 6
qr.thumbnail((qr_target, qr_target), Image.LANCZOS)
qr_px = qr_bbox[0] + (qr_bbox[2]-qr_bbox[0] - qr.size[0]) // 2
qr_py = qr_bbox[1] + (qr_bbox[3]-qr_bbox[1] - qr.size[1]) // 2
base.paste(qr, (qr_px, qr_py), qr)

# Step 4: 保存
base.convert('RGB').save(OUT, optimize=True)
```

---

## Step 4 - 验收

自检 checklist:
- [ ] 文案逐字对照 copy.txt 全准(无漏字/错字/多余字)
- [ ] 主副标层级对(酒店/品牌名 > 宣传语)
- [ ] 照片填满,无 magenta/crimson 残留(注意:照片本身的红色元素如红灯笼不算残留)
- [ ] Logo rembg 抠图成功 + 占位圆圈轮廓已擦除 + logo 居中对位
- [ ] QR 占位方框轮廓已擦除 + QR 居中对位 + 「扫码xx」小字保留
- [ ] 无 negative 元素
- [ ] 整体风格符合陛下选的 style
- [ ] **肉眼 crop 左上角 + 右下角截图确认无灰色轮廓残留**

发陛下,等 PASS / 修改意见。
- 改文案 → 回 Step 0 重烧
- 改装饰/色调 → 改 prompt 重烧 Step 2
- 图位偏 → 重检测重 paste
- 占位轮廓残留 → 加大擦除半径重新填充 + paste

---

## 铁律(不可违反)

1. **触发后必问 5 项**(内容/风格/logo/二维码/图数),缺一不进 Step 1
2. **seed 必须空白 cream,绝不预画 magenta** - 否则 AI 只是套你的框 = HTML 模板感
3. **主标最大、副标小** - 商家/酒店名 > 宣传语,永远不要反
4. **AI 全权设计** - PIL 不写任何 > 24pt 的大字,不画 banner、不画价格卡,只 paste 像素资产(真照/logo/QR)
5. **不走 HTML 模板** - 看到 PIL 在生成 banner/标题/价格表,立即 STOP
6. **size 宽高都能被 16 整除** - `1024x1820` 会 400,要用 `1024x1824`
7. **报 PID 必须 `ps -ef | grep` 验证** - 不要凭记忆报 PID
8. **bg 进程烧完没自动通知** → 主动 `tail -3 <log>` 查完成,再说"出图完成"
9. **改方向时第一分钟内 kill 旧 burn** - 别等烧完浪费配额
10. **改文案 = 重走 Step 0** - 烧图中途不改字
11. **Logo 必须 rembg 抠图** - 不用 threshold、不用手动去背景,陛下明令
12. **Logo/QR 必须检测 AI 占位框 bbox 再 paste** - 绝不凭空写死坐标(踩坑教训:v2 飘在框外)
13. **paste 前必须先擦除占位轮廓** - `draw.ellipse()` / `draw.rectangle()` 用背景色填充,再 paste(踩坑教训:v3 灰圆圈残留)
14. **背景色采样用占位框外侧环形区域平均** - 不取单点,防色差边界

---

## 文件布局约定

```
~/.openclaw/workspace/skills/poster-ai-composite/
  SKILL.md                       # 本文档
  gen_layouts.py                 # 生成 25 套 wireframe + contact sheet
  layouts/
    layout_0img_A.png ... layout_6img_D.png   # 25 张布局 wireframe
    poster_layouts_<N>img.png    # 7 张 contact sheet (按图数)
  prompts/fragments/
    style_business_luxury.md
    style_literary_fresh.md
    style_guochao.md
    style_minimal.md
    style_festive.md
    style_tech.md
    module_price.md
    module_cta.md
    module_decor.md
    negative_universal.md
  examples/
    example_v4_ai_base.png       # AI 出的纯底图
    example_prompt_v4.txt        # PASS 版 prompt (2693c)
    example_kunming_final.png    # 终稿

/tmp/poster_<name>/
  copy.txt                       # Step 0 文案
  brief.json                     # Step 0 风格/logo/QR/图数
  seed_blank.png                 # Step 2 空白 seed
  prompt_v<N>.txt
  run_v<N>_burn.py
  v<N>_runs/                     # AI 输出
  v<N>_burn.log
  composite_v<N>.py              # Step 3 PIL 合成

~/.openclaw-2/media/outbound/
  poster_<name>_v<N>_final.png   # 最终输出
```

---

## 反模式（曾踩坑，不要再来）

- ❌ 预画 magenta 4 框 seed → AI 必须保留 → 框歪七扭八 + 设计感差
- ❌ PIL 套 wireframe 模板 + 大字 → 陛下：「这就是 HTML 模板，一成不变」
- ❌ 主副标层级反 → 把宣传语放大、酒店名缩小
- ❌ size `1024x1820` → 400 invalid（不能被 16 整除）
- ❌ 凭记忆报 PID → 陛下「忽悠我」
- ❌ 后台烧完不主动 tail log → 用户问「好了么」才发现已经好了 5 分钟
- ❌ 烧 5 张并发 → 配额耗尽 + 429 不断退避 → 改 1 张 serial
- ❌ 触发后不问意图直接做 → 文案/风格/logo/QR/图数全靠猜 → 一定返工
- ❌ **Logo 用 threshold 去背景** → 陛下明令必须 rembg，不接受其他方式
- ❌ **Logo/QR 凭空写死坐标 paste** → v2 教训：飘在占位框外，陛下打回
- ❌ **不擦占位轮廓直接 paste** → v3 教训：灰色圆圈残留，陛下打回
- ❌ **背景填充取单点颜色** → 可能产生色差边界，应取环形区域平均
