# IcoForge 演示素材生成脚本（Pillow）
#
# 产出（均在 demo/ 下）：
#   sun-256.png            演示主题原图：琥珀太阳（256，细节丰富）
#   from-large/{S}.png     A 套：只用 256 大图 LANCZOS 缩小（模拟"没有小图"）
#   native/{S}.png         B 套：每个尺寸独立重绘（模拟"专门绘制的小图"）
#   compare.gif            左右对比动图（README 使用）
#   preview-frame-*.png    GIF 首帧/末帧预览（人工检查用）
#
# 用法：py gen_demo.py <demo目录>

from PIL import Image, ImageDraw, ImageFont
import math
import os
import sys

OUT = sys.argv[1].rstrip("/\\") if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

AMBER_TOP = (251, 191, 36)     # #fbbf24
AMBER_BOTTOM = (234, 138, 8)   # #ea8a08
AMBER_FLAT = (242, 165, 26)
WHITE = (255, 255, 255, 255)
BG = (20, 18, 48)              # #141230
PANEL = (38, 34, 76)
INDIGO_LIGHT = (165, 180, 252)  # #a5b4fc
GRAY = (148, 156, 186)
SIZES = [16, 24, 32, 48, 64, 128, 256]


def font(sz, bold=False):
    for p in ([r"C:\Windows\Fonts\msyhbd.ttc"] if bold else []) + [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]:
        try:
            return ImageFont.truetype(p, sz)
        except OSError:
            continue
    return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_rays(d, c, r0, r1, n, width, color):
    """从圆心向外画 n 根射线（带圆头）。"""
    for i in range(n):
        a = math.radians(i * 360 / n - 90)
        x0, y0 = c + r0 * math.cos(a), c + r0 * math.sin(a)
        x1, y1 = c + r1 * math.cos(a), c + r1 * math.sin(a)
        d.line([x0, y0, x1, y1], fill=color, width=width)
        rr = width / 2
        for (x, y) in ((x0, y0), (x1, y1)):
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=color)


def draw_master():
    """256×256 琥珀太阳：径向渐变 + 12 根射线 + 高光 + 火花点（细节丰富）。"""
    S = 256
    c = S / 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = img.load()
    R = 86
    for y in range(S):
        for x in range(S):
            r = math.hypot(x - c, y - c)
            if r <= R:
                px[x, y] = lerp(AMBER_TOP, AMBER_BOTTOM, r / R) + (255,)
    d = ImageDraw.Draw(img)
    draw_rays(d, c, 90, 114, 12, 13, WHITE)
    # 左上高光
    d.ellipse([c - 37, c - 37, c - 3, c - 3], fill=(255, 255, 255, 235))
    # 射线间的火花点
    for i in range(12):
        a = math.radians(i * 30 + 15)
        x, y = c + 124 * math.cos(a), c + 124 * math.sin(a)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=WHITE)
    return img


def sun_native(size):
    """按目标尺寸独立重绘：粗形状、去细节，为该像素预算而生。"""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    c = size / 2
    d = ImageDraw.Draw(img)
    R = size * 0.40
    d.ellipse([c - R, c - R, c + R, c + R], fill=AMBER_FLAT + (255,))
    n = 8
    width = max(2, round(size * 0.11))
    draw_rays(d, c, size * 0.44, size * 0.485, n, width, WHITE)
    if size >= 48:  # 中尺寸补回高光
        hr = size * 0.09
        d.ellipse([c - size * 0.17 - hr, c - size * 0.17 - hr,
                   c - size * 0.17 + hr, c - size * 0.17 + hr], fill=WHITE)
    return img


master = draw_master()

# ---- 两套 PNG ----
os.makedirs(OUT + "/from-large", exist_ok=True)
os.makedirs(OUT + "/native", exist_ok=True)
master.save(OUT + "/sun-256.png")
master.save(OUT + "/from-large/256.png")
master.save(OUT + "/native/256.png")
for s in [128, 64, 48, 32, 24, 16]:
    master.resize((s, s), Image.Resampling.LANCZOS).save(f"{OUT}/from-large/{s}.png")
for s in [128, 64]:
    master.resize((s, s), Image.Resampling.LANCZOS).save(f"{OUT}/native/{s}.png")  # 大尺寸直接用大图即可
for s in [48, 32, 24, 16]:
    sun_native(s).save(f"{OUT}/native/{s}.png")

# ---- 对比 GIF ----
STEPS = [256, 128, 64, 32, 24, 16]
VIEW = 96          # 面板内显示尺寸（最近邻放大）
W, H = 560, 352
BOX_L = (24, 92, 268, 268)
BOX_R = (292, 92, 536, 268)


def frame(size, final=False):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((W / 2, 26), "同一个太阳：16px 的两种来源", font=font(22, True), fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 62), f"{size}×{size}", font=font(26, True), fill=AMBER_FLAT, anchor="mm")

    for box, src, cap in ((BOX_L, f"from-large/{size}.png", "由 256 直接缩小"),
                          (BOX_R, f"native/{size}.png", "独立绘制小图")):
        d.rounded_rectangle(box, radius=14, fill=PANEL)
        tile = Image.open(f"{OUT}/{src}").convert("RGBA")
        tile = tile.resize((VIEW, VIEW), Image.Resampling.NEAREST)
        # 透明底垫上棋盘格，方便看出透明区
        checker = Image.new("RGB", (VIEW, VIEW), (46, 42, 94))
        cd = checker.load()
        for yy in range(0, VIEW, 12):
            for xx in range(0, VIEW, 12):
                if (xx // 12 + yy // 12) % 2:
                    for yy2 in range(yy, min(yy + 12, VIEW)):
                        for xx2 in range(xx, min(xx + 12, VIEW)):
                            cd[xx2, yy2] = (52, 48, 102)
        checker.paste(tile, (0, 0), tile)
        bx0, by0, bx1, by1 = box
        im.paste(checker, (round((bx0 + bx1 - VIEW) / 2), by0 + 16))
        d.text(((bx0 + bx1) / 2, by1 - 30), cap, font=font(17), fill=INDIGO_LIGHT, anchor="mm")

    if final:
        d.text((W / 2, 312), "16×16：缩小的糊成色块，重绘的依然清晰", font=font(18, True), fill=AMBER_FLAT, anchor="mm")
        d.text((W / 2, 336), "IcoForge —— 小图优先，大图兜底", font=font(13), fill=GRAY, anchor="mm")
    else:
        d.text((W / 2, 320), "左列每帧由更大一档缩小（LANCZOS）· 右列按该尺寸重新绘制", font=font(13), fill=GRAY, anchor="mm")
        d.text((W / 2, 340), "显示为最近邻放大，看清真实像素", font=font(13), fill=(104, 112, 140), anchor="mm")
    return im


frames, durations = [], []
for i, s in enumerate(STEPS):
    frames.append(frame(s))
    durations.append(1000 if i == 0 else 800)
frames.append(frame(16, final=True))
durations.append(2600)

qframes = [f.quantize(colors=256, dither=Image.Dither.NONE) for f in frames]
qframes[0].save(OUT + "/compare.gif", save_all=True, append_images=qframes[1:],
                duration=durations, loop=0, optimize=True)
frames[0].save(OUT + "/preview-frame-first.png")
frames[-1].save(OUT + "/preview-frame-final.png")

# 关键对比放大预览（人工检查用）
for s in (16, 24, 32):
    comp = Image.new("RGB", (s * 4 * 2 + 24, s * 4 + 16), BG)
    a = Image.open(f"{OUT}/from-large/{s}.png").resize((s * 4, s * 4), Image.Resampling.NEAREST)
    b = Image.open(f"{OUT}/native/{s}.png").resize((s * 4, s * 4), Image.Resampling.NEAREST)
    comp.paste(a, (8, 8)); comp.paste(b, (s * 4 + 16, 8))
    comp.save(OUT + f"/preview-pair-{s}.png")

print("demo assets saved to", OUT)
