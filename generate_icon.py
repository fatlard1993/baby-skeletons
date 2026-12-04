#!/usr/bin/env python3
"""Generate Baby Skeletons' mod menu icon: a grown skeleton and a baby one beside it, each with its bow,
standing on night grass under the moon.

Both are drawn front on from the real models, one scale for the scene: three pixels to a model unit. The
grown one is the vanilla skeleton's cubes, each front face cut from the vanilla texture. The baby is the
same cubes put through the mod's own Pandorical baby model (assets/.../pandorical/entity_models/
baby_skeleton.json): a three-quarter head on a half-width, stubbier body, so it reads as a baby rather
than a grown skeleton shrunk, the way the game draws it. The baby's bow is half the grown one's.

Pure stdlib PNG reader and writer (zlib + struct) so it runs without Pillow, the same script generated
art approach as the rest of the suite. Deterministic: re-running produces identical bytes.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""

import glob
import json
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "src/main/resources/assets/baby-skeletons-justfatlard/icon.png")

CLEAR = (0, 0, 0, 0)
_JAR = None


def minecraft_version():
    """The version this mod targets, so the sprite is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    v = value * 255 // mask
                    row.append((v, v, v, 255))
            pixels.append(row)
        return pixels

    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                row.append((out[i], out[i + 1], out[i + 2], 255))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                row.append((out[i], out[i], out[i], 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


def scale(pixels, n):
    """Nearest neighbour only: these are pixel textures, never smooth them."""
    return [[px for px in row for _ in range(n)] for row in pixels for _ in range(n)]




def stamp(sprite, art, left, top):
    """Lay art onto the sprite at (left, top); transparent source pixels leave
    the sprite alone."""
    for y, row in enumerate(art):
        for x, px in enumerate(row):
            if px[3] and 0 <= top + y < len(sprite) and 0 <= left + x < len(sprite[0]):
                sprite[top + y][left + x] = px
    return sprite


def crop(pixels, left, top, width, height):
    return [row[left:left + width] for row in pixels[top:top + height]]





def sample(pixels, width, height):
    """Nearest neighbour to any size, up or down. Pixel art is never smoothed."""
    src_h, src_w = len(pixels), len(pixels[0])
    return [[pixels[y * src_h // height][x * src_w // width] for x in range(width)]
            for y in range(height)]



SKY = (24, 28, 48, 255)
RIM = (8, 9, 16, 255)        # a one pixel edge round the figures, so they hold at 32px
SCALE = 3                    # pixels to a model unit, for everything in the scene
GROUND = 120                 # where the grass starts, the feet on it
MODELS = "src/main/resources/assets/baby-skeletons-justfatlard/pandorical/entity_models/"

# Each cube of the vanilla skeleton: its front face on the 64x32 sheet (left, top, width,
# height), and the box it covers seen front on, in model units (x from the centre line,
# y down from the top of the head, the feet at 24).
PARTS = {
    "head": ((8, 8, 8, 8), (-4, -8, 4, 0)),
    "body": ((20, 20, 8, 12), (-4, 0, 4, 12)),
    "right_arm": ((42, 18, 2, 12), (-6, 0, -4, 12)),
    "left_arm": ((42, 18, 2, 12), (4, 0, 6, 12)),
    "right_leg": ((2, 18, 2, 12), (-3, 12, -1, 24)),
    "left_leg": ((2, 18, 2, 12), (1, 12, 3, 24)),
}
RIBS_BACK = (32, 20, 8, 12)  # the back of the ribcage, seen through the gaps in the front


def to_pixels(centre, x, y):
    return int(round(centre + x * SCALE)), int(round(GROUND - (24 - y) * SCALE))


def put_face(layer, face, centre, box, mirror=False):
    """One cube's front face, its texels spread over the box it covers."""
    (l, t), (r, b) = to_pixels(centre, *box[:2]), to_pixels(centre, *box[2:])
    if mirror:
        face = [row[::-1] for row in face]
    stamp(layer, sample(face, r - l, b - t), l, t)


def skeleton(layer, centre, baby=False):
    """A skeleton front on, its centre line at pixel column `centre`. A baby's cubes
    go through the mod's baby model: scaled about the model's origin, then moved
    down by its offset, which stands it on the same ground."""
    skin = vanilla("entity/skeleton/skeleton.png")
    transforms = {}
    if baby:
        with open(os.path.join(HERE, MODELS, "baby_skeleton.json")) as f:
            transforms = json.load(f)["transforms"]
    for name, (uv, (x0, y0, x1, y1)) in PARTS.items():
        if name in transforms:
            sx, sy, _ = transforms[name]["scale"]
            oy = transforms[name]["offset"][1]
            x0, x1, y0, y1 = x0 * sx, x1 * sx, y0 * sy + oy, y1 * sy + oy
        if name == "body":
            put_face(layer, crop(skin, *RIBS_BACK), centre, (x0, y0, x1, y1), mirror=True)
        put_face(layer, crop(skin, *uv), centre, (x0, y0, x1, y1), mirror=name.startswith("left"))
    hand_x, hand_y = PARTS["right_arm"][1][0] + 1, PARTS["right_arm"][1][3]
    if baby:
        sx, sy, _ = transforms["right_arm"]["scale"]
        hand_x, hand_y = hand_x * sx, hand_y * sy + transforms["right_arm"]["offset"][1]
    # The bow in its right hand, the grip (the middle of the limb) over the hand:
    # two pixels to a texel for the grown one, one for the baby.
    n = 1 if baby else 2
    l, t = to_pixels(centre, hand_x, hand_y)
    stamp(layer, scale(vanilla("item/bow.png"), n), l - 5 * n, t - 6 * n)


def outline(layer):
    h, w = len(layer), len(layer[0])
    out = [row[:] for row in layer]
    for y in range(h):
        for x in range(w):
            if layer[y][x][3]:
                continue
            if any(0 <= y + dy < h and 0 <= x + dx < w and layer[y + dy][x + dx][3]
                   for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                out[y][x] = RIM
    return out


def build_icon():
    canvas = [[SKY] * 128 for _ in range(128)]
    # The full moon, cut out of its glow, up in the corner the figures leave open.
    moon = crop(vanilla("environment/celestial/moon/full_moon.png"), 12, 12, 8, 8)
    stamp(canvas, scale(moon, 3), 90, 12)
    # Grass at night: a strip of grass block sides, dimmed.
    grass = scale(vanilla("block/grass_block_side.png"), 2)
    dim = [[tuple(c * 3 // 5 for c in px[:3]) + (255,) for px in row] for row in grass]
    for x in range(0, 128, 32):
        stamp(canvas, dim[:128 - GROUND], x, GROUND)
    # The grown skeleton left of centre, the baby fifteen units to its right.
    figures = [[CLEAR] * 128 for _ in range(128)]
    skeleton(figures, 38)
    skeleton(figures, 38 + 15 * SCALE, baby=True)
    stamp(canvas, outline(figures), 0, 0)
    return canvas


if __name__ == "__main__":
    icon = build_icon()
    assert len(icon) == 128 and len(icon[0]) == 128, "mod menu icons are 128x128"
    write_png(OUT, icon)
