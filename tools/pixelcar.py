"""Generate a pixel-art flying time-machine car as SVG <rect>s.

Shapes are drawn in "design" coordinates (based on a 800x600 side-view reference,
car facing right, rear on the left), rasterised at full res, then sampled every
CELL units to get chunky pixels.
"""
import sys
from PIL import Image, ImageDraw

CELL = 6
X0, Y0, X1, Y1 = 96, 36, 732, 306
W, H = (X1 - X0) // CELL, (Y1 - Y0) // CELL

C = {
    'steel_hi': '#f2eefb', 'steel': '#c9c1de', 'steel_mid': '#a59bc2', 'steel_lo': '#7a6f9c',
    'dark': '#2a2044', 'black': '#140a24', 'glass': '#1d1238', 'glass_hi': '#8f7bd6',
    'tire': '#160c28', 'tread': '#3d2f60', 'hub': '#5c4f80',
    'neon': '#05d9e8', 'neon_hi': '#d8fbff', 'red': '#ff2a6d', 'orange': '#ff9e3d',
    'green': '#3ddc84', 'yellow': '#ffd23f', 'white': '#ffffff', 'blue': '#4d7cff',
}
OUTLINE = '#0b0118'
GLOW = '#b026ff'

img = Image.new('RGBA', (X1 - X0, Y1 - Y0), (0, 0, 0, 0))
d = ImageDraw.Draw(img)


def P(pts):
    return [(x - X0, y - Y0) for x, y in pts]


def R(x0, y0, x1, y1):
    return [x0 - X0, y0 - Y0, x1 - X0, y1 - Y0]


def col(name):
    h = C[name]
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


# --- rear fins (behind body) ---
for fx in (0, 14, 28):
    d.polygon(P([(112 + fx, 128), (104 + fx, 66), (118 + fx, 62), (134 + fx, 124)]), fill=col('black'))
    d.line(P([(110 + fx, 70), (124 + fx, 122)]), fill=col('steel_lo'), width=3)

# --- body silhouette ---
body = [
    (110, 205), (108, 160), (112, 132), (124, 118),          # tail
    (170, 104), (240, 94), (296, 86),                          # rear deck up to roof
    (330, 84), (380, 83), (436, 86),                           # roof
    (460, 100), (486, 118), (512, 136),                        # windshield
    (560, 146), (620, 156), (680, 166), (706, 172),            # hood
    (716, 180), (720, 192), (718, 214), (706, 222),            # nose
    (140, 224), (118, 216),
]
d.polygon(P(body), fill=col('steel'))

# hood / roof highlight
d.polygon(P([(300, 88), (436, 89), (450, 98), (300, 96)]), fill=col('steel_hi'))
d.polygon(P([(512, 140), (706, 175), (712, 182), (520, 150)]), fill=col('steel_hi'))
d.polygon(P([(124, 120), (296, 90), (296, 98), (126, 128)]), fill=col('steel_hi'))

# lower body (below belt crease)
d.polygon(P([(108, 168), (720, 194), (718, 214), (706, 222), (140, 224), (118, 216), (110, 205)]), fill=col('steel_mid'))
d.line(P([(108, 168), (720, 194)]), fill=col('steel_lo'), width=5)
# rocker strip
d.polygon(P([(150, 212), (700, 214), (700, 224), (150, 224)]), fill=col('dark'))

# wheel wells
for cx, cy, rx, ry in ((228, 222, 64, 72), (590, 228, 62, 70)):
    d.ellipse(R(cx - rx, cy - ry, cx + rx, cy + ry), fill=col('steel_lo'))
    d.ellipse(R(cx - rx + 8, cy - ry + 8, cx + rx - 8, cy + ry + 8), fill=col('black'))
# clear everything below the sill line inside the well ellipses
img_px = img.load()
for y in range(224 - Y0, img.size[1]):
    for x in range(img.size[0]):
        if img_px[x, y][3]:
            img_px[x, y] = (0, 0, 0, 0)

# struts inside wells
for cx in (228, 590):
    d.rectangle(R(cx - 14, 176, cx - 4, 226), fill=col('dark'))
    d.rectangle(R(cx + 4, 176, cx + 14, 226), fill=col('dark'))

# side window
d.polygon(P([(318, 96), (436, 96), (468, 114), (498, 140), (318, 140)]), fill=col('glass'))
d.polygon(P([(330, 102), (360, 102), (340, 132), (330, 132)]), fill=col('glass_hi'))
d.polygon(P([(370, 102), (384, 102), (364, 132), (352, 132)]), fill=col('glass_hi'))
# mirror
d.rectangle(R(500, 140, 520, 152), fill=col('black'))

# door seams + handle
d.line(P([(306, 92), (300, 214)]), fill=col('steel_lo'), width=4)
d.line(P([(512, 140), (496, 212)]), fill=col('steel_lo'), width=4)
d.rectangle(R(340, 172, 366, 177), fill=col('dark'))

# rear engine bay
d.polygon(P([(184, 102), (290, 92), (290, 132), (184, 132)]), fill=col('black'))
d.rectangle(R(196, 118, 268, 128), fill=col('green'))
d.rectangle(R(232, 100, 280, 110), fill=col('orange'))
d.rectangle(R(198, 104, 222, 114), fill=col('blue'))
d.rectangle(R(256, 112, 286, 118), fill=col('red'))

# reactor on the rear deck
d.rectangle(R(176, 52, 198, 100), fill=col('white'))
d.rectangle(R(172, 44, 202, 56), fill=col('steel_mid'))
d.rectangle(R(176, 70, 198, 78), fill=col('dark'))

# neon flux conduit
cond = P([(302, 84), (302, 136), (208, 136), (152, 210)])
d.line(cond, fill=col('neon'), width=14, joint='curve')
d.line(cond, fill=col('neon_hi'), width=4, joint='curve')

# side wiring along the sill
d.line(P([(300, 206), (500, 206), (520, 196), (548, 176), (600, 166), (640, 176), (668, 188)]), fill=col('red'), width=5)
d.line(P([(320, 212), (500, 212)]), fill=col('yellow'), width=4)

# lights
d.rectangle(R(694, 176, 716, 188), fill=col('white'))
d.rectangle(R(696, 198, 720, 208), fill=col('neon'))
d.rectangle(R(108, 150, 120, 170), fill=col('red'))

# flipped wheels (flight mode)
for cx in (228, 590):
    d.rounded_rectangle(R(cx - 54, 214, cx + 54, 258), radius=12, fill=col('tire'))
    for tx in range(cx - 44, cx + 50, 14):
        d.rectangle(R(tx, 218, tx + 5, 254), fill=col('tread'))
    d.rectangle(R(cx - 54, 232, cx + 54, 238), fill=col('hub'))

# ---- sample into cells ----
grid = [[None] * W for _ in range(H)]
px = img.load()
for gy in range(H):
    for gx in range(W):
        r, g, b, a = px[gx * CELL + CELL // 2, gy * CELL + CELL // 2]
        if a:
            grid[gy][gx] = '#%02x%02x%02x' % (r, g, b)

# outline: dark 1px rim, then a neon glow rim outside it
def rim(src, color):
    out = [row[:] for row in src]
    for y in range(H):
        for x in range(W):
            if src[y][x] is None:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and src[ny][nx] not in (None,):
                        out[y][x] = color
                        break
    return out

grid = rim(grid, OUTLINE)


def rects(g, cls=None):
    out = []
    for y, row in enumerate(g):
        x = 0
        while x < W:
            c = row[x]
            if c is None:
                x += 1
                continue
            x2 = x
            while x2 + 1 < W and row[x2 + 1] == c:
                x2 += 1
            out.append(f'<rect x="{x}" y="{y}" width="{x2 - x + 1}" height="1" fill="{c}"/>')
            x = x2 + 1
    return out


body_rects = rects(grid)

# jets: two frames, pixel flames under each tire
def jet_frame(seed):
    g = [[None] * W for _ in range(H + 8)]
    for cx in (228, 590):
        gx = (cx - X0) // CELL
        base = (258 - Y0) // CELL + 1
        widths = [8, 8, 7, 6, 5, 4, 3, 2] if seed == 0 else [8, 7, 7, 6, 6, 4, 3, 2, 1]
        for i, wdt in enumerate(widths):
            yy = base + i
            if yy >= len(g):
                break
            jitter = (1 if (i + seed) % 3 == 0 else 0) - (1 if (i + seed) % 4 == 1 else 0)
            for xx in range(gx - wdt + jitter, gx + wdt + jitter):
                if 0 <= xx < W:
                    core = abs(xx - gx - jitter) < max(1, wdt // 3) and i < 5
                    g[yy][xx] = '#d8fbff' if core else ('#05d9e8' if i < 5 else '#3a8bff')
    return g

def rects_g(g):
    out = []
    for y, row in enumerate(g):
        x = 0
        n = len(row)
        while x < n:
            c = row[x]
            if c is None:
                x += 1
                continue
            x2 = x
            while x2 + 1 < n and row[x2 + 1] == c:
                x2 += 1
            out.append(f'<rect x="{x}" y="{y}" width="{x2 - x + 1}" height="1" fill="{c}"/>')
            x = x2 + 1
    return out

jA = rects_g(jet_frame(0))
jB = rects_g(jet_frame(1))

scale = float(sys.argv[1]) if len(sys.argv) > 1 else 2.8
tx, ty = (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else ('66', '134')

streaks = []
for i, (yy, ln, color, dur) in enumerate([(8, 22, '#ffffff', .6), (12, 30, '#b026ff', .5), (17, 18, '#ffffff', .7),
                                          (22, 26, '#b026ff', .55), (27, 16, '#05d9e8', .65)]):
    streaks.append(f'<rect class="px-streak" x="-{ln}" y="{yy}" width="{ln}" height="1" fill="{color}" '
                   f'style="animation-duration:{dur}s;animation-delay:-{i * .13:.2f}s"/>')

out = f'''  <!-- pixel-art flying time-machine car (generated by pixelcar.py) -->
  <g transform="translate({tx} {ty}) scale({scale})" shape-rendering="crispEdges">
    <g class="bob">
      <g class="streaks">{''.join(streaks)}</g>
      <g class="jetA">{''.join(jA)}</g>
      <g class="jetB">{''.join(jB)}</g>
      <g>{''.join(body_rects)}</g>
    </g>
  </g>

'''
sys.stdout.write(out)
print(f'<!-- grid {W}x{H}, rects {len(body_rects)} -->', file=sys.stderr)
