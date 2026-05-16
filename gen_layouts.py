#!/usr/bin/env python3
"""poster-ai-composite v2.1 layouts — pure geometric wireframes.
- NO functional labels (no '标题区/价格卡/banner' text)
- Each layout includes: text block(s) + photo box(es) + LOGO slot (⬤) + QR slot (▣)
- 0/1/2 photos: 3 variants; 3/4/5/6 photos: 4 variants. Total 25.
"""
from PIL import Image, ImageDraw, ImageFont
import os, pathlib

W, H = 1024, 1824
CREAM = (251, 244, 225)
NAVY = (28, 50, 90)
GOLD = (190, 155, 90)
PHOTO = (170, 200, 220)
TEXT_OUT = (140, 120, 70)
LOGO_C = (60, 60, 60)
QR_C = (40, 40, 40)
OUT = pathlib.Path.home()/".openclaw/workspace/skills/poster-ai-composite/layouts"
OUT.mkdir(parents=True, exist_ok=True)

# wipe old
for f in OUT.glob("layout_*.png"): f.unlink()
for f in OUT.glob("poster_layouts_*.png"): f.unlink()

def font(s):
    for p in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
             "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, s)
    return ImageFont.load_default()

def new(title):
    im = Image.new('RGB',(W,H),CREAM); d = ImageDraw.Draw(im)
    f = font(30)
    d.text((30, 8), title, fill=NAVY, font=f)
    return im,d

def photo(d, box, idx):
    x1,y1,x2,y2 = box
    d.rectangle(box, fill=PHOTO, outline=NAVY, width=3)
    f = font(36); fs = font(22)
    d.text((x1+12, y1+8), f"图{idx}", fill=NAVY, font=f)
    d.text((x1+12, y2-30), f"{x2-x1}×{y2-y1}", fill=NAVY, font=fs)

def text_blk(d, box):
    x1,y1,x2,y2 = box
    d.rectangle(box, outline=GOLD, width=2)
    f = font(34)
    label = "AI 生成区"
    bb = d.textbbox((0,0), label, font=f)
    tw, th = bb[2]-bb[0], bb[3]-bb[1]
    d.text((x1 + (x2-x1-tw)//2, y1 + (y2-y1-th)//2 - 14), label, fill=TEXT_OUT, font=f)
    fs = font(20)
    sz = f"{x2-x1}×{y2-y1}"
    sbb = d.textbbox((0,0), sz, font=fs); sw = sbb[2]-sbb[0]
    d.text((x1 + (x2-x1-sw)//2, y1 + (y2-y1)//2 + 22), sz, fill=TEXT_OUT, font=fs)

def logo_slot(d, cx=120, cy=120, size=120):
    """L LOGO 圆形位, 默认 120×120, 左上 margin 60,60。只在圈内标 L + 尺寸"""
    r = size//2
    d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=LOGO_C, width=3)
    f = font(40)
    bb = d.textbbox((0,0), "L", font=f); tw, th = bb[2]-bb[0], bb[3]-bb[1]
    d.text((cx-tw//2, cy-th//2-bb[1]-12), "L", fill=LOGO_C, font=f)
    fs = font(18)
    sz = f"{size}×{size}"; sbb = d.textbbox((0,0), sz, font=fs); sw = sbb[2]-sbb[0]
    d.text((cx-sw//2, cy+8), sz, fill=LOGO_C, font=fs)

def qr_slot(d, x=None, y=None, size=160, cap_h=24):
    """Q QR 方形位, 默认 160×160, 右下 margin 60,60 (包含 24px caption)。只在方块内标 Q + 尺寸"""
    if x is None: x = W - 60 - size
    if y is None: y = H - 60 - cap_h - size
    d.rectangle((x, y, x+size, y+size), outline=QR_C, width=3)
    cx, cy = x+size//2, y+size//2
    f = font(56)
    bb = d.textbbox((0,0), "Q", font=f); tw, th = bb[2]-bb[0], bb[3]-bb[1]
    d.text((cx-tw//2, cy-th//2-bb[1]-16), "Q", fill=QR_C, font=f)
    fs = font(18)
    sz = f"{size}×{size}"; sbb = d.textbbox((0,0), sz, font=fs); sw = sbb[2]-sbb[0]
    d.text((cx-sw//2, cy+14), sz, fill=QR_C, font=fs)
    # caption line below (within reserved space)
    fc = font(16)
    cap = "扫码"; cbb = d.textbbox((0,0), cap, font=fc); cw = cbb[2]-cbb[0]
    d.text((cx-cw//2, y+size+4), cap, fill=QR_C, font=fc)

# ============== 0 PHOTO ==============
def p0_A():
    im,d = new("0img-A"); logo_slot(d)
    text_blk(d,(100, 200, W-100, 700))
    text_blk(d,(100, 740, W-100, 1500))
    qr_slot(d)
    im.save(OUT/"layout_0img_A.png")

def p0_B():
    im,d = new("0img-B"); logo_slot(d)
    text_blk(d,(60, 200, 520, 1100))
    text_blk(d,(560, 200, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_0img_B.png")

def p0_C():
    im,d = new("0img-C"); logo_slot(d)
    text_blk(d,(60, 200, W-60, 420))
    text_blk(d,(60, 460, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_0img_C.png")

# ============== 1 PHOTO ==============
def p1_A():
    im,d = new("1img-A"); logo_slot(d)
    photo(d,(60, 200, W-60, 900), 1)
    text_blk(d,(60, 940, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_1img_A.png")

def p1_B():
    im,d = new("1img-B")
    photo(d,(0, 0, W, 900), 1)  # full bleed top
    logo_slot(d)  # logo on top of hero
    text_blk(d,(60, 940, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_1img_B.png")

def p1_C():
    im,d = new("1img-C"); logo_slot(d)
    text_blk(d,(60, 200, W-60, 900))
    photo(d,(60, 940, W-60, 1500), 1)
    qr_slot(d)
    im.save(OUT/"layout_1img_C.png")

# ============== 2 PHOTO ==============
def p2_A():
    im,d = new("2img-A"); logo_slot(d)
    photo(d,(60, 200, W-60, 700), 1)
    photo(d,(60, 720, W-60, 1220), 2)
    text_blk(d,(60, 1260, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_2img_A.png")

def p2_B():
    im,d = new("2img-B"); logo_slot(d)
    photo(d,(60, 200, 500, 1300), 1)
    photo(d,(540, 200, W-60, 1300), 2)
    text_blk(d,(60, 1340, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_2img_B.png")

def p2_C():
    im,d = new("2img-C"); logo_slot(d)
    photo(d,(60, 200, W-60, 800), 1)
    photo(d,(60, 840, 500, 1180), 2)
    text_blk(d,(540, 840, W-60, 1180))
    text_blk(d,(60, 1220, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_2img_C.png")

# ============== 3 PHOTO ==============
def p3_A():
    im,d = new("3img-A 1大+2小"); logo_slot(d)
    photo(d,(60, 200, W-60, 700), 1)
    photo(d,(60, 720, 500, 1070), 2); photo(d,(540, 720, W-60, 1070), 3)
    text_blk(d,(60, 1110, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_3img_A.png")

def p3_B():
    im,d = new("3img-B 2小+1大"); logo_slot(d)
    photo(d,(60, 200, 500, 550), 1); photo(d,(540, 200, W-60, 550), 2)
    photo(d,(60, 570, W-60, 1070), 3)
    text_blk(d,(60, 1110, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_3img_B.png")

def p3_C():
    im,d = new("3img-C 三栏等大"); logo_slot(d)
    for i,(x1,x2) in enumerate([(40,348),(358,666),(676,W-40)]):
        photo(d,(x1, 200, x2, 800), i+1)
    text_blk(d,(60, 840, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_3img_C.png")

def p3_D():
    im,d = new("3img-D 三角不等大"); logo_slot(d)
    photo(d,(60, 200, 540, 1100), 1)
    photo(d,(560, 200, W-60, 630), 2); photo(d,(560, 650, W-60, 1100), 3)
    text_blk(d,(60, 1140, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_3img_D.png")

# ============== 4 PHOTO ==============
def p4_A():
    im,d = new("4img-A 2×2 网格"); logo_slot(d)
    photo(d,(40, 200, 502, 508), 1); photo(d,(522, 200, W-40, 508), 2)
    photo(d,(40, 528, 502, 836), 3); photo(d,(522, 528, W-40, 836), 4)
    text_blk(d,(60, 880, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_4img_A.png")

def p4_B():
    im,d = new("4img-B 顶大+三小"); logo_slot(d)
    photo(d,(60, 200, W-60, 680), 1)
    for i,(x1,x2) in enumerate([(40,348),(358,666),(676,W-40)]):
        photo(d,(x1, 700, x2, 1020), i+2)
    text_blk(d,(60, 1060, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_4img_B.png")

def p4_C():
    im,d = new("4img-C 4 横排一字"); logo_slot(d)
    w = (W-100)//4; gap = 8
    for i in range(4):
        x1 = 50 + i*(w+gap); photo(d,(x1, 200, x1+w, 1300), i+1)
    text_blk(d,(40, 1340, W-40, 1500))
    qr_slot(d)
    im.save(OUT/"layout_4img_C.png")

def p4_D():
    im,d = new("4img-D 2+2 上下分组"); logo_slot(d)
    photo(d,(40, 200, 502, 610), 1); photo(d,(522, 200, W-40, 610), 2)
    photo(d,(40, 630, 502, 1040), 3); photo(d,(522, 630, W-40, 1040), 4)
    text_blk(d,(60, 1080, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_4img_D.png")

# ============== 5 PHOTO ==============
def p5_A():
    im,d = new("5img-A 1hero+4小2×2"); logo_slot(d)
    photo(d,(60, 200, W-60, 600), 1)
    photo(d,(40, 620, 502, 928), 2); photo(d,(522, 620, W-40, 928), 3)
    photo(d,(40, 948, 502, 1256), 4); photo(d,(522, 948, W-40, 1256), 5)
    text_blk(d,(60, 1290, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_5img_A.png")

def p5_B():
    im,d = new("5img-B 2+3"); logo_slot(d)
    photo(d,(40, 200, 502, 690), 1); photo(d,(522, 200, W-40, 690), 2)
    for i,(x1,x2) in enumerate([(40,348),(358,666),(676,W-40)]):
        photo(d,(x1, 710, x2, 1090), i+3)
    text_blk(d,(60, 1130, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_5img_B.png")

def p5_C():
    im,d = new("5img-C 中央hero+四角"); logo_slot(d)
    photo(d,(40, 200, 402, 540), 1); photo(d,(622, 200, W-40, 540), 2)
    photo(d,(232, 560, W-232, 990), 3)
    photo(d,(40, 1010, 402, 1350), 4); photo(d,(622, 1010, W-40, 1350), 5)
    text_blk(d,(60, 1390, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_5img_C.png")

def p5_D():
    im,d = new("5img-D 1+2+2 三层"); logo_slot(d)
    photo(d,(60, 200, W-60, 590), 1)
    photo(d,(40, 610, 502, 910), 2); photo(d,(522, 610, W-40, 910), 3)
    photo(d,(40, 930, 502, 1230), 4); photo(d,(522, 930, W-40, 1230), 5)
    text_blk(d,(60, 1270, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_5img_D.png")

# ============== 6 PHOTO ==============
def p6_A():
    im,d = new("6img-A 2×3 横向"); logo_slot(d)
    cols = [(40,348),(358,666),(676,W-40)]; rows = [(200,600),(620,1020)]
    n=1
    for y1,y2 in rows:
        for x1,x2 in cols:
            photo(d,(x1,y1,x2,y2), n); n+=1
    text_blk(d,(60, 1060, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_6img_A.png")

def p6_B():
    im,d = new("6img-B 3×2 竖向"); logo_slot(d)
    cols = [(40,502),(522,W-40)]; rows = [(200,540),(560,900),(920,1260)]
    n=1
    for y1,y2 in rows:
        for x1,x2 in cols:
            photo(d,(x1,y1,x2,y2), n); n+=1
    text_blk(d,(60, 1300, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_6img_B.png")

def p6_C():
    im,d = new("6img-C 1hero+5"); logo_slot(d)
    photo(d,(60, 200, W-60, 600), 1)
    photo(d,(40, 620, 502, 920), 2); photo(d,(522, 620, W-40, 920), 3)
    for i,(x1,x2) in enumerate([(40,348),(358,666),(676,W-40)]):
        photo(d,(x1, 940, x2, 1240), i+4)
    text_blk(d,(60, 1280, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_6img_C.png")

def p6_D():
    im,d = new("6img-D 2+4"); logo_slot(d)
    photo(d,(40, 200, 502, 580), 1); photo(d,(522, 200, W-40, 580), 2)
    photo(d,(40, 600, 502, 900), 3); photo(d,(522, 600, W-40, 900), 4)
    photo(d,(40, 920, 502, 1220), 5); photo(d,(522, 920, W-40, 1220), 6)
    text_blk(d,(60, 1260, W-60, 1500))
    qr_slot(d)
    im.save(OUT/"layout_6img_D.png")

groups = {
    0: [(p0_A,"A 居中三段"),(p0_B,"B 左右分栏"),(p0_C,"C 上下不等大")],
    1: [(p1_A,"A 顶部大图"),(p1_B,"B 半屏 hero"),(p1_C,"C 底部大图")],
    2: [(p2_A,"A 上下"),(p2_B,"B 左右"),(p2_C,"C 主+小")],
    3: [(p3_A,"A 1大+2小"),(p3_B,"B 2小+1大"),(p3_C,"C 三栏"),(p3_D,"D 三角")],
    4: [(p4_A,"A 2×2 网格"),(p4_B,"B 顶大+三小"),(p4_C,"C 4横排"),(p4_D,"D 2+2 上下")],
    5: [(p5_A,"A 1hero+4小2×2"),(p5_B,"B 2+3"),(p5_C,"C 中央+四角"),(p5_D,"D 1+2+2")],
    6: [(p6_A,"A 2×3"),(p6_B,"B 3×2"),(p6_C,"C 1hero+5"),(p6_D,"D 2+4")],
}
for n, lst in groups.items():
    for fn,_ in lst: fn()

# contact sheets
for n, lst in groups.items():
    cols = len(lst)
    thumb_w, thumb_h = 460, 819
    sheet = Image.new('RGB',(cols*(thumb_w+30)+30, thumb_h+140),(255,255,255))
    sd = ImageDraw.Draw(sheet)
    title_f = font(36); label_f = font(28); leg_f = font(20)
    sd.text((30, 18), f"{n} 张图片素材 — 变体（L=Logo 120×120  Q=二维码 160×160  AI=生成区）", fill=(20,20,20), font=title_f)
    for i,(_,label) in enumerate(lst):
        var = chr(ord('A')+i)
        im = Image.open(OUT/f"layout_{n}img_{var}.png")
        im.thumbnail((thumb_w, thumb_h), Image.LANCZOS)
        sheet.paste(im, (30+i*(thumb_w+30), 110))
        sd.text((30+i*(thumb_w+30), 70), label, fill=(20,20,20), font=label_f)
    out_skill = OUT/f"poster_layouts_{n}img.png"
    sheet.save(out_skill, optimize=True)
    out_outbound = pathlib.Path.home()/f".openclaw-2/media/outbound/poster_layouts_{n}img.png"
    sheet.save(out_outbound, optimize=True)
    print(n, '->', out_outbound)

print('total layouts:', len(list(OUT.glob('layout_*.png'))))
