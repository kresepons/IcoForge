# IcoForge 应用图标生成脚本（Pillow）
#
# 产出：
#   icon-1024.png   主设计稿
#   icon.png        README 品牌图标（256，LANCZOS 缩小）
#   icon-16.png     16×16 原生重绘（非缩小，避免发糊）
#   icon-24.png     24×24 原生重绘（非缩小，避免发糊）
#   app.ico         16/24 用原生重绘帧，32~256 用 LANCZOS 缩小帧
#
# 用法：py gen_app_icon.py <输出目录>

from PIL import Image, ImageDraw
import sys

S = 1024
OUT = sys.argv[1].rstrip("/\\")

# 1024 设计稿的几何参数（相对比例）
BG_RADIUS = 232
OUTLINE_BOX = (110, 110, 580, 580)     # 大号描边方块
OUTLINE_STROKE = 66
AMBER_BOX = (430, 430)                 # 中号琥珀方块起点，尺寸 330
AMBER_SIZE = 330
WHITE_POS = (700, 700)                 # 小号白色方块起点，尺寸 180
WHITE_SIZE = 180

C_BG_TOP = (46, 42, 94)      # #2e2a5e
C_BG_BOTTOM = (20, 18, 48)   # #141230
C_OUTLINE = (165, 180, 252, 255)  # #a5b4fc
C_AMBER = (242, 165, 26, 255)     # 琥珀渐变的中值
C_WHITE = (255, 255, 255, 255)


def rounded_gradient(size, r, c_top, c_bottom):
    """竖直渐变的圆角方块图层（1024 主稿用）。"""
    grad = Image.new("RGBA", (1, size))
    gd = grad.load()
    for y in range(size):
        t = y / (size - 1)
        gd[0, y] = (
            round(c_top[0] + (c_bottom[0] - c_top[0]) * t),
            round(c_top[1] + (c_bottom[1] - c_top[1]) * t),
            round(c_top[2] + (c_bottom[2] - c_top[2]) * t),
            255,
        )
    grad = grad.resize((size, size))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=r, fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(grad, (0, 0), mask)
    return out


def draw_master():
    """1024×1024 主设计稿。"""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bg = Image.new("RGBA", (S, S))
    bd = bg.load()
    for y in range(S):
        for x in range(S):
            t = (x + y) / (2 * (S - 1))
            bd[x, y] = (
                round(C_BG_TOP[0] + (C_BG_BOTTOM[0] - C_BG_TOP[0]) * t),
                round(C_BG_TOP[1] + (C_BG_BOTTOM[1] - C_BG_TOP[1]) * t),
                round(C_BG_TOP[2] + (C_BG_BOTTOM[2] - C_BG_TOP[2]) * t),
                255,
            )
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=BG_RADIUS, fill=255)
    img.paste(bg, (0, 0), mask)

    d = ImageDraw.Draw(img)
    d.rounded_rectangle(list(OUTLINE_BOX), radius=100, outline=C_OUTLINE, width=OUTLINE_STROKE)
    amber = rounded_gradient(AMBER_SIZE, 72, (251, 191, 36, 255), (234, 138, 8, 255))
    img.alpha_composite(amber, AMBER_BOX)
    white = rounded_gradient(WHITE_SIZE, 44, C_WHITE, (238, 242, 255, 255))
    img.alpha_composite(white, WHITE_POS)
    return img


def draw_small(size):
    """原生尺寸重绘（16 / 24）。逐像素手工取整，硬边无抗锯齿，避免缩小发糊。

    几何按主稿比例映射到该尺寸并就近取整：
      outline ≈ 0.107S..0.566S（描边 0.065S），amber ≈ 0.42S..0.74S，white ≈ 0.68S..0.86S
    """
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    # 背景：深靛蓝竖直渐变 + 圆角
    bg = rounded_gradient(size, round(BG_RADIUS / S * size), C_BG_TOP, C_BG_BOTTOM)
    img.alpha_composite(bg)

    d = ImageDraw.Draw(img)
    k = size / S
    # 大号描边方块
    ox0, oy0, ox1, oy1 = OUTLINE_BOX
    d.rounded_rectangle(
        [round(ox0 * k), round(oy0 * k), round(ox1 * k), round(oy1 * k)],
        radius=max(1, round(100 * k)),
        outline=C_OUTLINE,
        width=max(1, round(OUTLINE_STROKE * k)),
    )
    # 中号琥珀方块（小尺寸用纯色，渐变在这个尺度不可辨）
    ax = round(AMBER_BOX[0] * k)
    asz = round((AMBER_BOX[0] + AMBER_SIZE) * k) - ax
    d.rounded_rectangle([ax, ax, ax + asz, ax + asz], radius=max(1, round(72 * k)), fill=C_AMBER)
    # 小号白色方块
    wx = round(WHITE_POS[0] * k)
    wsz = round((WHITE_POS[0] + WHITE_SIZE) * k) - wx
    d.rounded_rectangle([wx, wx, wx + wsz, wx + wsz], radius=max(1, round(44 * k)), fill=C_WHITE)
    return img


master = draw_master()

master.save(OUT + "/icon-1024.png")
master.resize((256, 256), Image.Resampling.LANCZOS).save(OUT + "/icon.png")
master.resize((48, 48), Image.Resampling.LANCZOS).save(OUT + "/preview-48.png")
master.resize((32, 32), Image.Resampling.LANCZOS).save(OUT + "/preview-32.png")

im16 = draw_small(16)
im24 = draw_small(24)
im16.save(OUT + "/icon-16.png")
im24.save(OUT + "/icon-24.png")

# 放大预览（最近邻，便于人工检查像素）
im16.resize((128, 128), Image.Resampling.NEAREST).save(OUT + "/preview-native-16.png")
im24.resize((120, 120), Image.Resampling.NEAREST).save(OUT + "/preview-native-24.png")
# 对照：LANCZOS 直接缩小的效果
master.resize((16, 16), Image.Resampling.LANCZOS).resize((128, 128), Image.Resampling.NEAREST).save(OUT + "/preview-lanczos-16.png")
master.resize((24, 24), Image.Resampling.LANCZOS).resize((120, 120), Image.Resampling.NEAREST).save(OUT + "/preview-lanczos-24.png")

# app.ico：16/24 用原生重绘帧，32~256 用 LANCZOS 缩小帧
frames = [
    master.resize((256, 256), Image.Resampling.LANCZOS),
    master.resize((128, 128), Image.Resampling.LANCZOS),
    master.resize((64, 64), Image.Resampling.LANCZOS),
    master.resize((48, 48), Image.Resampling.LANCZOS),
    master.resize((32, 32), Image.Resampling.LANCZOS),
    im24,
    im16,
]
frames[0].save(
    OUT + "/app.ico",
    format="ICO",
    append_images=frames[1:],
    sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)
print("saved to", OUT)
