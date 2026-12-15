"""Build index.html (inject job data) and og.png / favicon.png."""
import json, re, pathlib
from PIL import Image, ImageDraw, ImageFont

root = pathlib.Path(__file__).parent
D = json.loads((root / "data.json").read_text())  # WEF growth + OpenAI exposure + matched occupations
assert len(D) == 158, len(D)
import sys; sys.path.insert(0, str(root))
import usage  # writes data2.json: [name, growth, exposure, occupations, usage 0-100, raw]
D = [r[:6] for r in usage.out]  # name, growth, exposure, occupations, AI usage, human<->machine
html = (root / "template.html").read_text().replace("/*DATA*/", json.dumps(D, ensure_ascii=False, separators=(",", ":"))).replace("/*MED*/", str(usage.MEDIAN)).replace("/*FA*/", json.dumps(json.loads((root / "fa_jobs.json").read_text()), ensure_ascii=False)).replace("/*STATS*/", (root / "stats" / "url.txt").read_text().strip() if (root / "stats" / "url.txt").exists() else "")
(root / "index.html").write_text(html)

# ---- OG image 1200x630 (drawn 2x for smooth edges)
S = 2
Wd, Ht = 1200 * S, 630 * S
img = Image.new("RGB", (Wd, Ht), "#0a0a0a")
d = ImageDraw.Draw(img)
HV = "/System/Library/Fonts/HelveticaNeue.ttc"
def font(sz, bold=False):
    return ImageFont.truetype(HV, sz * S, index=1 if bold else 0) if False else ImageFont.truetype(HV, sz * S, index=(1 if bold else 0))
# chart area (right)
cx0, cy0, cx1, cy1 = 640 * S, 60 * S, 1150 * S, 570 * S
GMIN, GMAX = -33, 47
X = lambda v: cx0 + v / 100 * (cx1 - cx0)               # human (0) -> machine (100)
Y = lambda v: cy0 + (1 - (v - GMIN) / (GMAX - GMIN)) * (cy1 - cy0)  # growth, up = growing
d.rectangle([cx0, Y(0), cx1, cy1], fill="#1c120d")
d.rectangle([cx0, cy0, cx1, cy1], outline="#27272a", width=2)
d.line([cx0, Y(0), cx1, Y(0)], fill="#9a9aa2", width=2)
d.line([X(50), cy0, X(50), cy1], fill="#9a9aa2", width=2)
for n, g, _, _, _, hm in D:
    r = 6 * S
    x, y = X(hm), Y(g)
    if g >= 0:
        d.ellipse([x - r, y - r, x + r, y + r], fill="#60a5fa", outline="#0a0a0a", width=2)
    else:
        q = r * 1.25
        d.polygon([(x, y - q), (x + q, y), (x, y + q), (x - q, y)], fill="#fb923c", outline="#0a0a0a")
f = font(17, True)
d.text((cx0 + 12 * S, cy0 + 10 * S), "Growing · human work", font=f, fill="#cfcfd6")
d.text((cx1 - 12 * S, cy0 + 10 * S), "Growing · machine work", font=f, fill="#cfcfd6", anchor="ra")
d.text((cx0 + 12 * S, cy1 - 12 * S), "Shrinking · human work", font=f, fill="#cfcfd6", anchor="ld")
d.text((cx1 - 12 * S, cy1 - 12 * S), "Shrinking · machine work", font=f, fill="#cfcfd6", anchor="rd")
# text (left)
d.text((60 * S, 70 * S), "158 JOBS · 2027–2032", font=font(24, True), fill="#fbbf24")
for k, line in enumerate(["Job growth:", "human vs.", "machine work"]):
    d.text((60 * S, (130 + k * 92) * S), line, font=font(78, True), fill="#f4f4f1")
d.text((60 * S, 430 * S), "Which jobs grow, which shrink, and", font=font(28), fill="#b8b8c0")
d.text((60 * S, 468 * S), "do they work with people or machines?", font=font(28), fill="#b8b8c0")
# avatar + handle
av = Image.open(root / "avatar.jpg").convert("RGB").resize((88 * S, 88 * S))
mask = Image.new("L", av.size, 0)
ImageDraw.Draw(mask).ellipse([0, 0, av.size[0], av.size[1]], fill=255)
img.paste(av, (60 * S, 508 * S), mask)
d.text((166 * S, 552 * S), "@navidn94", font=font(34, True), fill="#f4f4f1", anchor="lm")
img.resize((1200, 630), Image.LANCZOS).save(root / "og.png", optimize=True)

# ---- favicon + square avatar
a = Image.open(root / "avatar.jpg").convert("RGB")
a.resize((256, 256), Image.LANCZOS).save(root / "avatar.jpg", quality=88)
a.resize((64, 64), Image.LANCZOS).save(root / "favicon.png")
print("built", (root / "index.html").stat().st_size, "bytes")
