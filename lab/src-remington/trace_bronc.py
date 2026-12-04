# Turns the CC0 museum photo of Remington's "The Bronco Buster" into a small sepia silhouette with a little
# of the bronze's own modelling left in, as a PNG with transparency.  usage: trace_bronc.py <in.jpg> <out.png> <preview.png>
import sys, site
sys.path.append(site.getusersitepackages())
from PIL import Image, ImageFilter, ImageOps, ImageDraw
src, out, prev = sys.argv[1:4]
im = Image.open(src).convert('RGB')
g = ImageOps.grayscale(im)
W, H = g.size
# the bronze is dark on a pale grey backdrop: threshold, then tidy the edge
mask = g.point(lambda v: 255 if v < 112 else 0).filter(ImageFilter.MedianFilter(5))
px = mask.load()
# find the plinth: scanning up from the bottom, the first run of rows where the dark span is very wide
rows = []
for y in range(H):
    xs = [x for x in range(W) if px[x, y]]
    rows.append((min(xs), max(xs), len(xs)) if xs else None)
ys = [y for y, r in enumerate(rows) if r]
top, bot = ys[0], ys[-1]
widest = max(r[2] for r in rows if r)
cut = bot
for y in range(bot, top, -1):
    if rows[y] and rows[y][2] > widest * 0.55: cut = y
    elif cut != bot and rows[y] and rows[y][2] < widest * 0.35: break
print('size', W, H, 'figure rows', top, bot, 'plinth starts about row', cut)
ImageDraw.Draw(mask).rectangle([0, cut, W, H], fill=0)
bbox = mask.getbbox(); print('bbox', bbox)
mask = mask.crop(bbox); g2 = g.crop(bbox)
# sepia ramp driven by the bronze's own highlights
g2 = ImageOps.autocontrast(g2, cutoff=1)
dark, light = (50, 28, 12), (134, 90, 48)
lut = []
for c in range(3):
    lut += [int(dark[c] + (light[c] - dark[c]) * min(1, (v / 255) ** 0.8 * 1.5)) for v in range(256)]
tone = Image.merge('RGB', [g2] * 3).point(lut)
alpha = mask.filter(ImageFilter.GaussianBlur(0.8))
rgba = tone.convert('RGBA'); rgba.putalpha(alpha)
h = 260; rgba = rgba.resize((round(rgba.width * h / rgba.height), h), Image.LANCZOS)
rgba.save(out, optimize=True)
# preview on leather tan: large, and at the two sizes it will be used
big = rgba.resize((rgba.width * 2, rgba.height * 2), Image.LANCZOS)
canvas = Image.new('RGB', (big.width + 260, big.height + 40), (196, 154, 98))
canvas.paste(big, (20, 20), big)
for i, hh in enumerate((46, 90)):
    s = rgba.resize((round(rgba.width * hh / rgba.height), hh), Image.LANCZOS)
    canvas.paste(s, (big.width + 60 + i * 80, canvas.height - hh - 30), s)
canvas.save(prev)
print('out', rgba.size)
