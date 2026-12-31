from PIL import Image, ImageDraw
import sys

S = 1024
OUT = sys.argv[1]

def rounded_gradient(size, r, c_top, c_bottom):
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

img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

# background: dark indigo diagonal gradient
bg = Image.new("RGBA", (S, S))
bd = bg.load()
c1 = (46, 42, 94)    # #2e2a5e
c2 = (20, 18, 48)    # #141230
for y in range(S):
    for x in range(S):
        t = (x + y) / (2 * (S - 1))
        bd[x, y] = (
            round(c1[0] + (c2[0] - c1[0]) * t),
            round(c1[1] + (c2[1] - c1[1]) * t),
            round(c1[2] + (c2[2] - c1[2]) * t),
            255,
        )
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=232, fill=255)
img.paste(bg, (0, 0), mask)

d = ImageDraw.Draw(img)

# layer 1: large outlined square (light indigo) top-left
d.rounded_rectangle([110, 110, 580, 580], radius=100, outline=(165, 180, 252, 255), width=66)

# layer 2: medium filled square (amber gradient, forge fire) middle
amber = rounded_gradient(330, 72, (251, 191, 36, 255), (234, 138, 8, 255))  # #fbbf24 -> #ea8a08
img.alpha_composite(amber, (430, 430))

# layer 3: small filled square (white) bottom-right
white = rounded_gradient(180, 44, (255, 255, 255, 255), (238, 242, 255, 255))
img.alpha_composite(white, (700, 700))

img.save(OUT + "/icon-1024.png")
img.resize((256, 256), Image.Resampling.LANCZOS).save(OUT + "/preview-256.png")
img.resize((48, 48), Image.Resampling.LANCZOS).save(OUT + "/preview-48.png")
img.resize((32, 32), Image.Resampling.LANCZOS).save(OUT + "/preview-32.png")
img.resize((16, 16), Image.Resampling.LANCZOS).save(OUT + "/preview-16.png")
img.save(OUT + "/app.ico", format="ICO",
         sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("saved to", OUT)
