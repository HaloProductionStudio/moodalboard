# Two-tone trace of the rodeo reference Ryan supplied: the black ink becomes saddle brown, the paper becomes transparent
# so the pedal's leather shows through the highlights.  usage: trace_ref.py <in.png> <out.png>
import sys, site
sys.path.append(site.getusersitepackages())
from PIL import Image, ImageFilter, ImageOps
src, out = sys.argv[1:3]
g = ImageOps.grayscale(Image.open(src).convert('RGB'))
g = g.crop((16, 32, g.width - 8, g.height - 8))      # trim the screenshot's own edges
W, H = g.size
g = g.resize((W * 3, H * 3), Image.LANCZOS)          # supersample for a clean edge
mask = g.point(lambda v: 255 if v < 118 else 0)
px = mask.load(); W3, H3 = mask.size
filled = [any(px[x, y] for x in range(0, W3, 3)) for y in range(H3)]
ys = [y for y, f in enumerate(filled) if f]
# drop the tuft of ground under the horse: cut at the widest empty band in the lower half
best, start, cut = 0, None, ys[-1] + 1
for y in range(H3 // 2, ys[-1] + 1):
    if not filled[y]:
        if start is None: start = y
        if y - start > best: best, cut = y - start, start
    else: start = None
mask = mask.crop((0, 0, W3, cut))
bbox = mask.getbbox(); mask = mask.crop(bbox).filter(ImageFilter.GaussianBlur(1.1))
h = 420; mask = mask.resize((round(mask.width * h / mask.height), h), Image.LANCZOS)
mask = ImageOps.mirror(mask)                          # Ryan: face the other way
rgb = tuple(int(v) for v in sys.argv[3].split(',')) if len(sys.argv) > 3 else (52, 29, 12)   # ink colour, r,g,b
ink = Image.new('RGBA', mask.size, rgb + (255,)); ink.putalpha(mask)
ink.save(out, optimize=True)
print('traced', ink.size, 'cut at row', cut // 3, 'of', H)
