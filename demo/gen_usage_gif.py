# IcoForge 使用方法演示生成脚本
#
# 用 Playwright 驱动真实的网页版 ico-generator.html 走完整流程，逐帧截图，
# 叠加标注（琥珀高亮框 / 步骤角标 / 模拟光标 / 被拖拽的文件缩略图 / 底部字幕条），
# 拼成 demo/usage.gif 与 2×2 静态步骤图 demo/usage-steps.png。
#
# 依赖：playwright（本机 Chrome）、Pillow
# 用法：py gen_usage_gif.py <项目根目录>

import io
import math
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = (sys.argv[1] if len(sys.argv) > 1 else "..").rstrip("/\\")
DEMO = ROOT + "/demo"
WORK = ROOT + "/.tmp/usage"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# 布局参数（CSS px）
VP_W, VP_H = 1000, 880     # 视口
CROP_W, CROP_H = 1000, 780 # 截帧裁剪区域
SCALE = 2                  # deviceScaleFactor
OUT_W = 900                # GIF 最终宽度
BAR_H = 54                 # 底部字幕条
AMBER = (242, 165, 26)
DARK = (20, 18, 48)
INDIGO = (165, 180, 252)
WHITE = (255, 255, 255)


def font(px, bold=False):
    for p in ([r"C:\Windows\Fonts\msyhbd.ttc"] if bold else []) + [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]:
        try:
            return ImageFont.truetype(p, px)
        except OSError:
            continue
    return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_sun(S):
    """琥珀太阳主稿，可输出任意边长（演示输入图用）。"""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    c = S / 2
    px = img.load()
    R = S * 86 / 256
    for y in range(int(c - R) - 1, int(c + R) + 2):
        for x in range(int(c - R) - 1, int(c + R) + 2):
            if 0 <= x < S and 0 <= y < S:
                r = math.hypot(x - c, y - c)
                if r <= R:
                    px[x, y] = lerp((251, 191, 36), (234, 138, 8), r / R) + (255,)
    d = ImageDraw.Draw(img)
    k = S / 256

    def rays(r0, r1, n, w, color):
        for i in range(n):
            a = math.radians(i * 360 / n - 90)
            x0, y0 = c + r0 * k * math.cos(a), c + r0 * k * math.sin(a)
            x1, y1 = c + r1 * k * math.cos(a), c + r1 * k * math.sin(a)
            d.line([x0, y0, x1, y1], fill=color, width=round(w * k))
            rr = w * k / 2
            for (x, y) in ((x0, y0), (x1, y1)):
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=color)

    rays(90, 114, 12, 13, (255, 255, 255, 255))
    hr = 17 * k
    d.ellipse([c - 37 * k - hr, c - 37 * k - hr, c - 37 * k + hr, c - 37 * k + hr], fill=(255, 255, 255, 235))
    for i in range(12):
        a = math.radians(i * 30 + 15)
        x, y = c + 124 * k * math.cos(a), c + 124 * k * math.sin(a)
        rr = 3 * k
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, 255))
    return img


def make_inputs():
    os.makedirs(WORK, exist_ok=True)
    draw_sun(1024).save(WORK + "/sun-1024.png")
    # 不在支持列表的 100×100：灰方块 + "100" 字样
    inv = Image.new("RGBA", (100, 100), (110, 118, 140, 255))
    d = ImageDraw.Draw(inv)
    d.text((50, 44), "100", font=font(34, True), fill=(235, 238, 250), anchor="mm")
    inv.save(WORK + "/block-100.png")


def cursor(frame, x, y):
    """在 CSS 坐标处画模拟光标（2x 像素）。"""
    x, y = x * SCALE, y * SCALE
    halo = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([10, 10, 110, 110], outline=AMBER + (180,), width=6)
    frame.alpha_composite(halo, (round(x - 34), round(y - 30)))
    d = ImageDraw.Draw(frame)
    pts = [(x, y), (x, y + 44), (x + 11, y + 33), (x + 18, y + 46), (x + 26, y + 42), (x + 19, y + 30), (x + 32, y + 30)]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(40, 44, 70, 255))


def drag_ghost(frame, x, y, img):
    """模拟被拖拽的文件缩略图（带投影）。"""
    s = 44 * SCALE
    tile = img.resize((s, s), Image.Resampling.NEAREST)
    sh = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x * SCALE + 10, y * SCALE + 14, x * SCALE + 10 + s, y * SCALE + 14 + s], radius=10, fill=(0, 0, 0, 90))
    frame.alpha_composite(sh)
    fr = Image.new("RGBA", (s + 16, s + 16), (0, 0, 0, 0))
    frd = ImageDraw.Draw(fr)
    frd.rounded_rectangle([0, 0, s + 15, s + 15], radius=12, fill=(255, 255, 255, 255))
    frd.rounded_rectangle([4, 4, s + 11, s + 11], radius=9, fill=(46, 42, 94, 255))
    fr.alpha_composite(tile, (8, 8))
    frame.alpha_composite(fr, (round(x * SCALE - 4), round(y * SCALE - 22)))


def highlight(frame, box, label=None):
    """琥珀高亮框（CSS 坐标）。"""
    x, y, w, h = [v * SCALE for v in box]
    glow = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle([x - 8, y - 8, x + w + 8, y + h + 8], radius=14, fill=(242, 165, 26, 60))
    frame.alpha_composite(glow)
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, outline=AMBER + (255,), width=5)
    if label:
        tw = d.textlength(label, font=font(20, True))
        lx, ly = x, max(4, y - 34)
        d.rounded_rectangle([lx, ly, lx + tw + 22, ly + 30], radius=8, fill=AMBER + (255,))
        d.text((lx + 11, ly + 15), label, font=font(20, True), fill=(30, 27, 75), anchor="lm")


def caption(frame, idx, text):
    """底部字幕条。"""
    W = frame.size[0]
    d = ImageDraw.Draw(frame)
    y0 = frame.size[1] - BAR_H * SCALE
    d.rectangle([0, y0, W, frame.size[1]], fill=DARK + (255,))
    d.line([0, y0, W, y0], fill=(62, 56, 112, 255), width=SCALE)
    # 步骤圆标
    cx, cy, r = 44 * SCALE, y0 + BAR_H * SCALE / 2, 17 * SCALE
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=AMBER + (255,))
    d.text((cx, cy), str(idx), font=font(24 * SCALE // 2, True), fill=(30, 27, 75), anchor="mm")
    d.text((cx + r + 16 * SCALE, cy), text, font=font(19, True), fill=WHITE + (255,), anchor="lm")


def finish_frame(shot, idx, text, boxes=(), cur=None, ghost=None):
    """截图 → 裁剪 → 标注 → 加字幕条。"""
    frame = shot.crop((0, 0, CROP_W * SCALE, CROP_H * SCALE)).convert("RGBA")
    for box, label in boxes:
        highlight(frame, box, label)
    if cur:
        cursor(frame, *cur)
    if ghost:
        drag_ghost(frame, ghost[0], ghost[1], ghost[2])
    caption(frame, idx, text)
    return frame.resize((OUT_W, round(frame.size[1] * OUT_W / frame.size[0])), Image.Resampling.LANCZOS)


def main():
    make_inputs()
    frames = []
    downloads = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, headless=True)
        ctx = b.new_context(viewport={"width": VP_W, "height": VP_H}, device_scale_factor=SCALE, accept_downloads=True)
        page = ctx.new_page()
        page.goto("file:///" + ROOT.replace("\\", "/") + "/ico-generator.html")
        page.wait_for_timeout(350)

        def bbox(sel):
            bb = page.query_selector(sel).bounding_box()
            return (bb["x"], bb["y"], bb["width"], bb["height"])

        def snap():
            return Image.open(io.BytesIO(page.screenshot())).convert("RGB")

        sun_tile = Image.open(WORK + "/sun-1024.png")
        small16 = Image.open(DEMO + "/native/16.png")

        # ① 空状态
        dz = bbox("#dropzone")
        frames.append(finish_frame(snap(), 1, "打开 IcoForge，把 PNG 拖进窗口",
                                   boxes=[(dz, "拖放区")], cur=(dz[0] + dz[2] * 0.62, dz[1] + dz[3] * 0.55)))
        page.wait_for_timeout(150)

        # ② 拖入 1024 大图
        page.set_input_files("#fileInput", WORK + "/sun-1024.png")
        page.wait_for_function("document.querySelector('.size-src') && document.querySelector('.size-src').textContent.includes('1024')", timeout=8000)
        page.wait_for_timeout(200)
        dz2 = bbox("#dropzone")  # 收缩后的"继续拖入"条
        gx, gy = dz2[0] + dz2[2] * 0.62, dz2[1] + dz2[3] * 0.5
        frames.append(finish_frame(snap(), 2, "拖入一张 1024×1024 大图 → 7 个尺寸自动补齐",
                                   boxes=[(bbox("#sizeList"), "全部自动生成")],
                                   cur=(gx + 60, gy + 80), ghost=(gx, gy, sun_tile)))

        # ③ 再拖入独立小图 16 / 24
        page.set_input_files("#fileInput", [DEMO + "/native/16.png", DEMO + "/native/24.png"])
        page.wait_for_function("[...document.querySelectorAll('.size-src')].some(e => e.textContent.includes('原图 16')) && [...document.querySelectorAll('.size-src')].some(e => e.textContent.includes('原图 24'))", timeout=8000)
        page.wait_for_timeout(200)
        rows = page.evaluate("""() => Array.from(document.querySelectorAll('#sizeList .size-row'))
            .map(r => ({t: r.querySelector('.size-src').textContent, rect: r.getBoundingClientRect()}))
            .filter(x => x.t.includes('原图'))""")
        boxes = [((r["rect"]["x"] - 4, r["rect"]["y"] - 2, r["rect"]["width"] + 8, r["rect"]["height"] + 4), None) for r in rows]
        frames.append(finish_frame(snap(), 3, "再拖入专门绘制的 16 / 24 小图 → 对应行改为原图",
                                   boxes=boxes, cur=(gx + 60, gy + 80), ghost=(gx, gy, small16)))

        # ④ 拖入不合法尺寸 → 警告
        page.set_input_files("#fileInput", WORK + "/block-100.png")
        page.wait_for_selector(".alert", timeout=8000)
        page.wait_for_timeout(200)
        al = bbox(".alert")
        frames.append(finish_frame(snap(), 4, "100×100 不在支持列表 → 琥珀色警告，拒收不入池",
                                   boxes=[((al[0] - 6, al[1] - 4, al[2] + 12, al[3] + 8), "尺寸校验")],
                                   cur=(gx + 60, gy + 80), ghost=(gx, gy, small16)))

        # ⑤ 关掉警告 + 取消勾选 256
        page.click(".alert-x")
        page.wait_for_function("!document.querySelector('.alert')", timeout=5000)
        page.uncheck('input[aria-label="包含 256×256"]')
        page.wait_for_timeout(250)
        row256 = page.evaluate("""() => { const r = [...document.querySelectorAll('#sizeList .size-row')]
            .find(r => r.querySelector('.size-label') && r.querySelector('.size-label').textContent.includes('256'));
            const rc = r.getBoundingClientRect(); return [rc.x, rc.y, rc.width, rc.height]; }""")
        cb = page.evaluate("""() => { const c = document.querySelector('input[aria-label=\"包含 256×256\"]').getBoundingClientRect(); return [c.x, c.y, c.width, c.height]; }""")
        frames.append(finish_frame(snap(), 5, "警告不影响其它图；不需要的尺寸可取消勾选",
                                   boxes=[((row256[0] - 4, row256[1] - 2, row256[2] + 8, row256[3] + 4), "已取消 256")],
                                   cur=(cb[0] + cb[2] / 2, cb[1] + cb[3] / 2)))

        # ⑥ 填文件名
        page.fill("#filename", "sun")
        page.wait_for_timeout(250)
        fb, db = bbox("#filename"), bbox("#downloadBtn")
        summary = page.inner_text("#summary")
        frames.append(finish_frame(snap(), 6, "填好文件名，点「生成并下载 .ico」",
                                   boxes=[(fb, "文件名"), ((db[0] - 4, db[1] - 4, db[2] + 8, db[3] + 8), None)],
                                   cur=(db[0] + db[2] / 2, db[1] + db[3] / 2)))

        # ⑦ 生成下载
        with page.expect_download(timeout=15000) as dl:
            page.click("#downloadBtn")
        dn = dl.value
        target = WORK + "/sun.ico"
        dn.save_as(target)
        downloads["name"] = dn.suggested_filename
        downloads["bytes"] = os.path.getsize(target)
        page.wait_for_timeout(300)
        last = snap()
        frames.append((last, 7))  # 先存原始截图，尾帧特殊排版

        page.evaluate("window.scrollTo(0,0)")
        b.close()

    # ⑦ 尾帧：截图 + 结果横幅
    shot, _ = frames[-1]
    frame = shot.crop((0, 0, CROP_W * SCALE, CROP_H * SCALE)).convert("RGBA")
    ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    bw, bh = 520 * SCALE, 150 * SCALE
    bx, by = (CROP_W * SCALE - bw) // 2, 120 * SCALE
    od.rounded_rectangle([bx, by, bx + bw, by + bh], radius=18 * SCALE, fill=(20, 18, 48, 235), outline=AMBER + (255,), width=3 * SCALE)
    od.rounded_rectangle([bx + 28 * SCALE, by + 30 * SCALE, bx + 92 * SCALE, by + 94 * SCALE], radius=12 * SCALE, fill=(46, 42, 94, 255), outline=INDIGO + (255,), width=2 * SCALE)
    od.text((bx + 60 * SCALE, by + 62 * SCALE), "ICO", font=font(20 * SCALE // 2, True), fill=INDIGO + (255,), anchor="mm")
    od.text((bx + 116 * SCALE, by + 44 * SCALE), "已生成 " + downloads["name"], font=font(19, True), fill=WHITE + (255,), anchor="lm")
    od.text((bx + 116 * SCALE, by + 78 * SCALE), "7 个尺寸 · " + f"{downloads['bytes']:,}" + " 字节 · Windows 各场景自动挑合适的",
            font=font(15), fill=INDIGO + (255,), anchor="lm")
    od.text((bx + 116 * SCALE, by + 112 * SCALE), "任务栏 / 桌面 / 资源管理器各取所需", font=font(15), fill=(148, 156, 186, 255), anchor="lm")
    frame.alpha_composite(ov)
    caption(frame, 7, "完成！全程本地处理，未上传任何数据")
    frames[-1] = frame.resize((OUT_W, round(frame.size[1] * OUT_W / frame.size[0])), Image.Resampling.LANCZOS)

    # ---- GIF ----
    qf = [f.convert("RGB").quantize(colors=256, dither=Image.Dither.NONE) for f in frames]
    durations = [1500, 1500, 1500, 1500, 1300, 1500, 3000]
    qf[0].save(DEMO + "/usage.gif", save_all=True, append_images=qf[1:], duration=durations, loop=0, optimize=True)

    # ---- 2×2 静态步骤图 ----
    picks = [1, 2, 3, 6]
    cell_w = 620
    cells = [frames[i].resize((cell_w, round(frames[i].size[1] * cell_w / frames[i].size[0])), Image.Resampling.LANCZOS) for i in picks]
    ch = max(c.size[1] for c in cells)
    grid = Image.new("RGB", (cell_w * 2 + 24, ch * 2 + 24), DARK)
    for i, cimg in enumerate(cells):
        grid.paste(cimg, (8 + (i % 2) * (cell_w + 8), 8 + (i // 2) * (ch + 8)))
    grid.save(DEMO + "/usage-steps.png")

    # 预览（人工检查）
    frames[0].save(WORK + "/preview-f1.png")
    frames[2].save(WORK + "/preview-f3.png")
    frames[3].save(WORK + "/preview-f4.png")
    frames[6].save(WORK + "/preview-f7.png")

    print("usage.gif frames:", len(frames), "ico:", downloads["name"], downloads["bytes"], "bytes")


if __name__ == "__main__":
    main()
