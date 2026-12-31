"""Colours, easing, the timeline and the canvas that records shapes for Blender.

Positions are pixels on a 1080x1920 layout. Inside BAND the picture floats and the camera
orbits it; above and below it, the title, equations and captions stay still.
"""
import math
import re
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CACHE = Path.home() / ".cache"
FONT = str(CACHE / "reels-fonts/SpaceGrotesk.ttf")
FFMPEG = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
W, H, FPS = 1080, 1920, 30
SS = 2  # supersampling: smooth edges
# MisterB colours (brand skill): page, surface, text, accent
BG, SURFACE, TEXT, ACCENT = (11, 18, 32), (20, 30, 51), (232, 238, 252), (56, 225, 198)
NODE, LINE = (64, 92, 148), (150, 170, 210)  # shades between surface and text, for shapes
DARK = BG  # lettering on light shapes
BAND = (330, 1215)
DIST = 40.0  # camera distance; scene_blender.py uses the same value


def clamp(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def point(a, b, k):
    return lerp(a[0], b[0], k), lerp(a[1], b[1], k)


def mix(colour, level):
    """Fade a colour towards the background: cheaper than alpha compositing."""
    return tuple(int(b + (c - b) * level) for c, b in zip(colour, BG))


@lru_cache(maxsize=256)
def font(size):
    face = ImageFont.truetype(FONT, size)
    face.set_variation_by_name("Medium")
    return face


@lru_cache(maxsize=None)
def background():
    """Soft radial light behind the diagram, computed once per worker (dithered by the blur)."""
    w, h = W // 8, H // 8
    centre, edge = SURFACE, (7, 11, 21)
    data = bytearray()
    for y in range(h):
        for x in range(w):
            k = ease(math.hypot((x - w / 2) / (w * 0.95), (y - h * 0.44) / (h * 0.6)))
            data += bytes(int(a + (b - a) * k) for a, b in zip(centre, edge))
    small = Image.frombytes("RGB", (w, h), bytes(data)).filter(ImageFilter.GaussianBlur(2))
    return small.resize((W * SS, H * SS), Image.BICUBIC)


def bezier(p0, p1, p2, p3, n=26):
    out = []
    for i in range(n + 1):
        u = i / n
        v = 1 - u
        a, b, c, d = v * v * v, 3 * v * v * u, 3 * v * u * u, u * u * u
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def along(pts, u):
    x = clamp(u) * (len(pts) - 1)
    i = min(int(x), len(pts) - 2)
    return point(pts[i], pts[i + 1], x - i)


class Timeline:
    def __init__(self, starts, words, length, focus):
        self.starts, self.words, self.length = starts, words, length
        self.word_starts = [s for s, _ in words]
        self.focus = focus(self.cue)
        self.focus_times = [t for t, _ in self.focus]

    def cue(self, sentence, word=None):
        """Start of a sentence, or of the first matching word in it."""
        t = self.starts[sentence]
        if word is None:
            return t
        end = self.starts[sentence + 1] if sentence + 1 < len(self.starts) else self.length
        i = bisect_right(self.word_starts, t - 0.05)
        return next((s for s, w in self.words[i:] if s < end and w == word), t)

    def level(self, name, t):
        """1 when in focus, 0.3 when dimmed, with a 0.35 s transition."""
        i = max(bisect_right(self.focus_times, t) - 1, 0)
        since, now = self.focus[i]
        old = 1.0 if i == 0 or name in self.focus[i - 1][1] else 0.3
        return lerp(old, 1.0 if name in now else 0.3, ease((t - since) / 0.35))


def rounded(pts):
    return [(round(x, 1), round(y, 1)) for x, y in pts]


def depths(pts):
    """Curved lines bulge towards or away from the camera; straight ones stay flat."""
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    length = math.dist(pts[0], pts[-1]) or 1
    bend = max(abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / length for x, y in pts)
    amount = min(bend / 40, 1) * 1.1 * math.sin(x1 * 0.045 + y1 * 0.031)
    last = len(pts) - 1
    return [round(amount * math.sin(math.pi * 0.75 * i / last), 3) for i in range(len(pts))]


def pulses(t):
    """Swell of a node as signals arrive (first value) and leave (second)."""
    phase = (t * 0.75) % 1 * 2
    return math.exp(-((phase - 1) / 0.13) ** 2), math.exp(-(min(phase, 2 - phase) / 0.13) ** 2)


class Canvas:
    """Records shapes for Blender; text, pills and flat lines go to a transparent 2D overlay.

    morph is the time of the lesson's main transformation, where the camera sweeps wider.
    swells lists (centre, reach, smallest radius, pulse, amount) for the circles that beat.
    """

    def __init__(self, t, morph, swells, float_by=1.0):
        self.t, self.morph, self.swells, self.float_by = t, morph, swells, float_by
        self.prims, self.blob = [], None
        self.im = Image.new("RGBA", (W * SS, H * SS))
        self.d = ImageDraw.Draw(self.im)
        self.glow = Image.new("RGB", (W // 4, H // 4))
        self.g = ImageDraw.Draw(self.glow)

    def sway(self, p):
        """Gentle floating; neighbouring points move together, so joints stay connected."""
        if not BAND[0] < p[1] < BAND[1]:
            return p
        x, y = 540 + (p[0] - 540) * 0.92, 840 + (p[1] - 840) * 0.92  # leave room to move
        return (x + self.float_by * 11 * math.sin(self.t * 1.3 + p[1] / 170),
                y + self.float_by * 13 * math.sin(self.t * 1.7 + p[0] / 190))

    def camera(self):
        """Orbit angle and distance."""
        bump = math.exp(-((self.t - self.morph - 0.7) / 1.6) ** 2)
        angle = 0.23 * math.sin(self.t * 0.52) + 0.22 * bump
        zoom = 1 + 0.035 * math.sin(self.t * 0.37) + 0.05 * bump
        return round(angle, 4), round(DIST / zoom, 3)

    def place(self, p):
        """Where the camera sees a point: keeps labels on their shapes."""
        p = self.sway(p)
        if not BAND[0] < p[1] < BAND[1]:
            return p
        angle, dist = self.camera()
        x, z = (p[0] - 540) / 100, (960 - p[1]) / 100
        scale = DIST * 100 / (dist - x * math.sin(angle))
        return 540 + x * math.cos(angle) * scale, 960 - z * scale

    def circle(self, c, r, fill, depth=0.0):
        if r <= 0.5:
            return
        glow = fill == TEXT and r <= 25  # travelling signals
        for centre, reach, smallest, which, amount in self.swells:
            if math.dist(c, centre) < reach and r > smallest:
                r *= 1 + amount * pulses(self.t)[which]
                break
        self.prims.append(("s", rounded([self.sway(c)])[0], round(r, 1), fill, depth, glow))

    def orb(self, c, r, colour):
        if self.blob and math.dist(c, self.blob) < 40:
            if r < 70:  # nucleus, pushed to the front of the blob
                self.circle(self.blob, r, colour, depth=0.9)
            return
        self.circle(c, r, colour)

    def polygon(self, pts, fill, centre):
        """An irregular solid around a centre."""
        self.blob = centre
        k = 1
        for at, _, _, which, amount in self.swells:
            if at == centre:
                k += amount * pulses(self.t)[which]
        pts = [(centre[0] + (x - centre[0]) * k, centre[1] + (y - centre[1]) * k) for x, y in pts]
        self.prims.append(("b", self.sway(centre), rounded(map(self.sway, pts)), fill))

    def stroke(self, pts, fill, w0, w1):
        """A tube whose width goes from w0 to w1."""
        n = len(pts) - 1
        if n > 0 and max(w0, w1) > 0.5:
            self.prims.append(("t", rounded(map(self.sway, pts)),
                               [round(lerp(w0, w1, i / n) / 2, 2) for i in range(n + 1)], depths(pts), fill))

    def line(self, pts, fill, width):
        self.stroke(pts, fill, width, width)

    def flat_line(self, pts, fill, width):
        """For symbols drawn by hand: stays flat, on top of the 3D layer."""
        self.d.line([(x * SS, y * SS) for x, y in map(self.place, pts)], fill=fill, width=width * SS, joint="curve")

    def pill(self, c, w, h, fill):
        c = self.place(c)
        self.d.rounded_rectangle([(c[0] - w / 2) * SS, (c[1] - h / 2) * SS, (c[0] + w / 2) * SS,
                                  (c[1] + h / 2) * SS], h / 2 * SS, fill=fill)

    def halo(self, c, r, colour, strength=0.5):
        c, strength = self.place(c), strength * 0.45
        if r > 1:
            self.g.ellipse([(c[0] - r) / 4, (c[1] - r) / 4, (c[0] + r) / 4, (c[1] + r) / 4],
                           fill=tuple(int(v * strength) for v in colour))

    def text(self, c, text, size, fill, bold=0.0):
        """Centred text; "_1" (underscore and digit) is a subscript. A same-colour stroke thickens the light font."""
        c = self.place(c)
        parts = []
        for i, chunk in enumerate(re.split(r"_(?=\d)", text)):
            if i:
                parts.append((chunk[0], True))
                chunk = chunk[1:]
            parts.append((chunk, False))
        size = int(size)
        while True:
            if size < 6:
                return
            fonts = [font(size * SS * (6 if sub else 10) // 10) for _, sub in parts]
            widths = [f.getlength(t) for f, (t, _) in zip(fonts, parts)]
            total = sum(widths)
            if total <= (W - 70) * SS:
                break
            size -= 3
        x = c[0] * SS - total / 2
        for (t, sub), f, width in zip(parts, fonts, widths):
            self.d.text((x, (c[1] + (size * 0.22 if sub else 0)) * SS), t, font=f, fill=fill, anchor="lm",
                        stroke_width=round(bold * SS), stroke_fill=fill)
            x += width
