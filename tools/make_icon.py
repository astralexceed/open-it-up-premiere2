# The icon of Open It UP Premiere 2 (chosen by the author): "PR2" in red block letters with a
# yellow outline, on rgb(41, 93, 210) that fades to black by the middle. The red is also the
# launchers' "It UP". Own artwork. Run from assets/icons: python3 ../../tools/make_icon.py
import struct, io
from PIL import Image, ImageDraw
BLUE = (41, 93, 210)
BLACK = (0, 0, 0)
RED = (228, 32, 40)
YELLOW = (255, 214, 0)
SIZE = 0.85       # The letters (and their outline) at 85% about the icon's centre.
OUT = 24 * SIZE   # Width of the yellow outline, in units of the 1000 x 1000 icon.
TOP = 260         # Letters of 230 x 480 with strokes of 70, 85 apart (before SIZE).
def at(x0, pts): return [(500 + (x0 + x - 500) * SIZE, 500 + (TOP + y - 500) * SIZE) for x, y in pts]
# Each letter: its outer contour and its holes.
LETTERS = [
    (at(70, [(0,0),(230,0),(230,240),(70,240),(70,480),(0,480)]),
     [at(70, [(70,70),(160,70),(160,170),(70,170)])]),
    (at(385, [(0,0),(230,0),(230,230),(195,265),(230,300),(230,480),(160,480),(160,300),(70,300),(70,480),(0,480)]),
     [at(385, [(70,70),(160,70),(160,170),(70,170)])]),
    (at(700, [(0,0),(230,0),(230,270),(70,270),(70,410),(230,410),(230,480),(0,480),(0,200),(160,200),(160,70),(0,70)]),
     []),
]
def hexc(c): return '#%02x%02x%02x' % c
def path(poly): return 'M' + ' L'.join('%g,%g' % (round(x, 2), round(y, 2)) for x, y in poly) + ' Z'
def svg():
    letters = ''.join('<path d="%s" fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="%g" stroke-linejoin="miter" paint-order="stroke"/>'
                      % (' '.join(path(p) for p in [outer] + holes), hexc(RED), hexc(YELLOW), 2 * OUT) for outer, holes in LETTERS)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">'
            '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="%s"/><stop offset="0.5" stop-color="%s"/></linearGradient></defs>' % (hexc(BLUE), hexc(BLACK)) +
            '<rect width="1000" height="1000" rx="140" fill="url(#g)"/>' + letters + '</svg>')
def letter_mask(big, k, dx=0, dy=0):
    m = Image.new('L', (big, big), 0); d = ImageDraw.Draw(m)
    for outer, holes in LETTERS:
        d.polygon([(x * k + dx, y * k + dy) for x, y in outer], fill=255)
        for h in holes: d.polygon([(x * k + dx, y * k + dy) for x, y in h], fill=0)
    return m
def render(size):
    s = 4; big = size * s; k = big / 1000
    mask = Image.new('L', (big, big), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,big-1,big-1), radius=int(140*k), fill=255)
    bg = Image.new('RGBA', (big, big), BLACK + (255,)); dg = ImageDraw.Draw(bg)
    half = big // 2
    for y in range(half):
        f = y / half
        dg.line((0, y, big, y), fill=tuple(round(c * (1 - f)) for c in BLUE) + (255,))
    im = Image.new('RGBA', (big, big), (0,0,0,0)); im.paste(bg, (0,0), mask)
    # The outline: the letters grown by OUT (a square's worth, for square corners).
    grown = Image.new('L', (big, big), 0); r = OUT * k; steps = 8
    for i in range(-steps, steps + 1):
        for j in range(-steps, steps + 1):
            grown.paste(255, (0, 0), letter_mask(big, k, r * i / steps, r * j / steps))
    im.paste(Image.new('RGBA', (big, big), YELLOW + (255,)), (0, 0), grown)
    im.paste(Image.new('RGBA', (big, big), RED + (255,)), (0, 0), letter_mask(big, k))
    return im.resize((size,size), Image.LANCZOS)
cache = {}
def png(size):
    if size not in cache:
        b = io.BytesIO(); render(size).save(b, 'PNG'); cache[size] = b.getvalue()
    return cache[size]
open('icon.svg','w').write(svg())
open('icon.png','wb').write(png(1024))
# .ico with PNGs inside, 6 sizes
sizes = [16,32,48,64,128,256]; data = [png(z) for z in sizes]
out = struct.pack('<HHH',0,1,len(sizes)); off = 6 + 16*len(sizes)
for z,b in zip(sizes,data):
    out += struct.pack('<BBBBHHII', z%256, z%256, 0, 0, 1, 32, len(b), off); off += len(b)
open('icon.ico','wb').write(out + b''.join(data))
# .icns with PNGs inside
ents = [(b'icp4',16),(b'icp5',32),(b'icp6',64),(b'ic07',128),(b'ic08',256),(b'ic09',512),(b'ic10',1024),
        (b'ic11',32),(b'ic12',64),(b'ic13',256),(b'ic14',512)]
body = b''.join(t + struct.pack('>I', 8+len(p)) + p for t,p in ((t,png(z)) for t,z in ents))
open('icon.icns','wb').write(b'icns' + struct.pack('>I', 8+len(body)) + body)
print(svg())
