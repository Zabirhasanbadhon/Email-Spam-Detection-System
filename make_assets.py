"""Generates logo, icons and background with Pillow (anti-aliased via supersampling)."""
import os
from PIL import Image, ImageDraw
from config import ASSETS_DIR, COLORS

S = 4  # supersampling factor


def glyph(name, size, color="white"):
    """Draw a simple icon glyph on a transparent square canvas."""
    n = size * S
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = n / 100
    P = lambda *v: [x * f for x in v]
    w = int(8 * f)
    if name == "dashboard":
        for b in ((15, 15, 45, 45), (55, 15, 85, 45), (15, 55, 45, 85), (55, 55, 85, 85)):
            d.rounded_rectangle(P(*b), radius=6 * f, fill=color)
    elif name == "predict":
        d.rounded_rectangle(P(12, 25, 88, 75), radius=8 * f, outline=color, width=w)
        d.line(P(16, 30, 50, 55, 84, 30), fill=color, width=w, joint="curve")
    elif name == "dataset":
        for y in (20, 43, 66):
            d.rounded_rectangle(P(15, y, 85, y + 14), radius=6 * f, fill=color)
    elif name == "performance":
        for b in ((18, 55, 34, 85), (42, 35, 58, 85), (66, 15, 82, 85)):
            d.rounded_rectangle(P(*b), radius=4 * f, fill=color)
    elif name == "history":
        d.ellipse(P(15, 15, 85, 85), outline=color, width=w)
        d.line(P(50, 50, 50, 28), fill=color, width=w)
        d.line(P(50, 50, 68, 60), fill=color, width=w)
    elif name == "alert":
        d.line(P(50, 22, 50, 58), fill=color, width=int(11 * f))
        d.ellipse(P(43, 67, 57, 81), fill=color)
    elif name == "check":
        d.line(P(25, 52, 43, 70, 75, 32), fill=color, width=int(11 * f), joint="curve")
    return img.resize((size, size), Image.LANCZOS)


def circle_icon(name, bg, size=96):
    n = size * S
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse((0, 0, n - 1, n - 1), fill=bg)
    img = img.resize((size, size), Image.LANCZOS)
    g = glyph(name, int(size * 0.6))
    img.paste(g, ((size - g.width) // 2, (size - g.height) // 2), g)
    return img


def make_logo(size=256):
    n = size * S
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i in range(n):  # vertical gradient
        t = i / n
        c = (int(37 + (29 - 37) * t), int(99 + (78 - 99) * t), int(235 + (216 - 235) * t), 255)
        d.line([(0, i), (n, i)], fill=c)
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, n - 1, n - 1), radius=n // 5, fill=255)
    img.putalpha(mask)
    img = img.resize((size, size), Image.LANCZOS)
    g = glyph("predict", int(size * 0.62))
    img.paste(g, ((size - g.width) // 2, int(size * 0.2)), g)
    badge = circle_icon("check", COLORS["success"], int(size * 0.32))
    img.paste(badge, (int(size * 0.62), int(size * 0.62)), badge)
    return img


def make_background(w=1600, h=900):
    img = Image.new("RGB", (w, h), COLORS["bg"])
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((w - 500, -250, w + 200, 450), fill=(37, 99, 235, 22))
    d.ellipse((-250, h - 350, 350, h + 250), fill=(22, 163, 74, 18))
    return img


def ensure_assets():
    """Create any missing asset files."""
    os.makedirs(ASSETS_DIR, exist_ok=True)
    p = lambda n: os.path.join(ASSETS_DIR, n)
    jobs = {
        "logo.png": lambda: make_logo(),
        "spam_icon.png": lambda: circle_icon("alert", COLORS["danger"]),
        "ham_icon.png": lambda: circle_icon("check", COLORS["success"]),
        "background.png": lambda: make_background(),
        "records_icon.png": lambda: circle_icon("dataset", COLORS["primary"]),
        "accuracy_icon.png": lambda: circle_icon("performance", "#7C3AED"),
    }
    for nav in ("dashboard", "predict", "dataset", "performance", "history"):
        jobs[f"nav_{nav}.png"] = (lambda n=nav: glyph(n, 28))
    for fname, make in jobs.items():
        if not os.path.isfile(p(fname)):
            make().save(p(fname))


if __name__ == "__main__":
    ensure_assets()
    print("Assets created in", ASSETS_DIR)
