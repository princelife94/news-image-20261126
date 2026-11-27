"""Recompose the 26 Nov 2026 newspaper from the v1 panels:
lead story full-width, correct Guinea-Bissau flag, factual subheads.
Deterministic: same input -> same output bytes."""
from PIL import Image, ImageDraw, ImageFont
import math

SRC = '/home/hatch/workspace/makefun/news-image-20261126/entry.png'
OUT = '/home/hatch/workspace/makefun/news-image-20261126/entry-v2.png'
NAVY = (26, 38, 68)
GRAY = (90, 96, 110)
RED = (206, 17, 38)
GREEN = (0, 122, 61)
YELLOW = (252, 209, 22)

SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SANS_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

def font(path, size):
    return ImageFont.truetype(path, size)

def fit_font(draw, text, path, max_size, width):
    size = max_size
    while size > 10:
        f = font(path, size)
        if draw.textlength(text, font=f) <= width:
            return f
        size -= 1
    return font(path, 10)

def star(draw, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy - rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)

def cover_crop(im, w, h):
    """Center-crop to aspect then resize (deterministic)."""
    iw, ih = im.size
    s = max(w / iw, h / ih)
    nw, nh = round(iw * s), round(ih * s)
    im2 = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    y = (nh - h) // 2
    return im2.crop((x, y, x + w, y + h))

src = Image.open(SRC).convert('RGB')

# --- fix the Guinea-Bissau flag in the R2-left panel (original coords) ---
# flag occupies about x228-254, y496-528; pole at x~226.
d0 = ImageDraw.Draw(src)
d0.rectangle([218, 496, 236, 528], fill=RED)          # hoist band
d0.rectangle([237, 496, 254, 511], fill=GREEN)        # fly top
d0.rectangle([237, 512, 254, 528], fill=YELLOW)       # fly bottom
star(d0, 229, 512, 5, (0, 0, 0))

# panel crops (image only, no headlines)
panels = {
    'iran':     src.crop((80, 186, 496, 410)),
    'refinery': src.crop((528, 186, 944, 410)),
    'gb':       src.crop((80, 475, 496, 680)),
    'macy':     src.crop((528, 475, 944, 680)),
    'uk':       src.crop((80, 745, 496, 951)),
    'nvidia':   src.crop((528, 745, 944, 951)),
}

W = 1024
page = Image.new('RGB', (W, 1024), 'white')
d = ImageDraw.Draw(page)

# masthead
d.text((W // 2, 52), 'THE WORLD', font=font(SERIF_B, 62), fill=NAVY, anchor='mm')
d.text((W // 2, 96), '26 NOVEMBER 2026', font=font(SANS, 24), fill=NAVY, anchor='mm')
d.line([56, 116, 968, 116], fill=NAVY, width=2)

def headline_block(y, text, sub, width, cx, max_h=34):
    f = fit_font(d, text, SANS_B, max_h, width)
    d.text((cx, y), text, font=f, fill=NAVY, anchor='ma')
    fh = f.size
    fs = fit_font(d, sub, SANS, 15, width)
    d.text((cx, y + fh + 6), sub, font=fs, fill=GRAY, anchor='ma')
    return y + fh + 6 + fs.size

# lead: Iran full width
page.paste(cover_crop(panels['iran'], 912, 258), (56, 128))
headline_block(398, 'IRAN DRONE STRIKE IN KUWAIT',
               'Two Italian technicians killed in Kuwait', 912, W // 2, 34)

# row A: 3 panels
ax = [56, 368, 680]
aw = 288
for i, (key, head, sub) in enumerate([
        ('refinery', 'REFINERY FIRE IN RUSSIA', 'Slavyansk refinery in Krasnodar hit'),
        ('gb', 'GUINEA-BISSAU VOTE DELAYED', 'Elections delayed to November 2028'),
        ('macy', "MACY'S PARADE POSTPONED", 'First delay in 100 years, now 28 Nov')]):
    x = ax[i]
    page.paste(cover_crop(panels[key], aw, 178), (x, 472))
    headline_block(660, head, sub, aw, x + aw // 2, 21)

# row B: 2 panels
bx = [56, 524]
bw = 444
for i, (key, head, sub) in enumerate([
        ('uk', 'UK MIGRATION FALLS', 'Net migration 77,000, lowest since 1997'),
        ('nvidia', 'NVIDIA HALTS SHIPMENTS', 'Halts server shipments to four countries')]):
    x = bx[i]
    page.paste(cover_crop(panels[key], bw, 178), (x, 724))
    headline_block(912, head, sub, bw, x + bw // 2, 24)

# footer
d.text((W // 2, 990), 'Sources: Reuters  ·  NDTV  ·  Financial Times',
       font=font(SANS, 14), fill=GRAY, anchor='mm')

page.save(OUT, 'PNG', optimize=True)
print('saved', OUT)
