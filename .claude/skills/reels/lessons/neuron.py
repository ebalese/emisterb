"""A brain cell does maths: the biological neuron turns into a linear combination.

The animation is cued by sentence number and by key words of SCRIPT: change them together.
"""
import math
from bisect import bisect_right
from functools import lru_cache

from draw import DARK, TEXT, NODE, ACCENT, LINE, W, along, bezier, clamp, ease, lerp, mix, point

LANG, VOICE, RATE = "en", "Samantha", 185
SPOKEN = {"ganas": "gahnahs"}  # pronunciation only; the caption keeps the written word
SCRIPT = (
    "Sit down! Your brain cell does math. So can you.",
    "A neuron listens with its branches, the dendrites. Like you, with me. I hope!",
    "The cell body collects it all. The axon sends it onward.",
    "Now in math: variables x one, x two, x three. Easy!",
    "Not all are equal. Each gets a weight: how much you care.",
    "A positive weight pushes you. A negative weight pulls you back.",
    "Step by step! It multiplies each by its weight, and adds.",
    "Then comes the bias: your mood before anything happens.",
    "The output is y: a linear combination. You know this!",
    "Real life! A taco stand. Do you buy one?",
    "Are you hungry? Yes. Smells good? Yes. Long line? Also yes.",
    "Multiply, add, and the output is zero point eight. Go take that taco!",
    "Learning? Make mistakes, fix the weights, until it is right.",
    "Real networks also add an activation function.",
    "But you got the basics. All you need is ganas!",
)

INPUTS = ((180, 570), (180, 840), (180, 1110))
BODY, OUT = (645, 840), (950, 840)
TITLES = ("your brain does math!",) + ("the biological neuron",) * 2 + ("variables",) + ("weights",) * 2 + \
         ("step by step", "bias", "the output") + ("real life",) * 3 + ("learning",) + ("you got this!",) * 2
EXAMPLE, WEIGHTS = ("hungry?", "smells good", "long line"), ("+0.6", "+0.9", "−0.5")
SWELLS = ((BODY, 40, 100, 0, 0.08), (OUT, 5, 60, 1, 0.12))  # cell body and output beat with the signals


def morph_time(tl):
    return tl.cue(3)


def focus(cue):
    """(time, parts in focus); the other parts are dimmed."""
    every = {"in", "w", "body", "out", "bias"}
    return [(0, every), (cue(1), {"in"}), (cue(2, "body"), {"body"}), (cue(2, "axon"), {"out"}),
            (cue(3), {"in"}), (cue(4), {"w", "in"}), (cue(6), {"w", "body", "in"}),
            (cue(6, "adds"), {"body"}), (cue(7), {"bias", "body"}), (cue(8), {"out"}),
            (cue(8, "linear"), every), (cue(9), {"in"}), (cue(11), every), (cue(12), {"w", "bias"}),
            (cue(13), every)]


@lru_cache(maxsize=None)
def trunk(n):
    """The curved dendrite ending at input n, from its tip to the cell body."""
    tip, side = INPUTS[n], (-1, 1, 1)[n]
    span = BODY[1] - tip[1]
    return tuple(bezier(tip, (tip[0] + 130, tip[1] - 55 * side + span * 0.05),
                        (BODY[0] - 250, BODY[1] - span * 0.45 + 70 * side), BODY))


def morphed(n, m):
    """Dendrite n, straightening into an input line as m goes from 0 to 1."""
    pts = trunk(n)
    if m <= 0:
        return pts
    last = len(pts) - 1
    return [point(p, point(INPUTS[n], BODY, i / last), m) for i, p in enumerate(pts)]


@lru_cache(maxsize=None)
def twigs():
    """Side branches as (dendrite, position on the trunk, curve, width)."""
    out = []
    for n in range(3):
        tip = INPUTS[n]
        for dx, dy, w in ((-112, -88, 11), (-132, 34, 10), (-52, 112, 9)):
            end = (tip[0] + dx, tip[1] + dy)
            curve = bezier(tip, (tip[0] + dx * 0.45, tip[1]), (end[0] + 25, end[1] - dy * 0.35), end, 12)
            out.append((n, 0.0, tuple(curve), w))
            fork = curve[7]
            out.append((n, 0.0, tuple(bezier(fork, (fork[0] - 15, fork[1] - 25), (fork[0] - 30, fork[1] - 35),
                                             (fork[0] - 58, fork[1] - 30), 8)), w * 0.55))
        for u, dx, dy in ((0.3, -20, -105), (0.55, 45, 92)):
            p = along(trunk(n), u)
            out.append((n, u, tuple(bezier(p, (p[0] + dx * 0.2, p[1] + dy * 0.55), (p[0] + dx * 0.8, p[1] + dy * 0.5),
                                           (p[0] + dx, p[1] + dy), 10)), 9))
    return tuple(out)


AXON = tuple(bezier(BODY, (BODY[0] + 120, BODY[1] + 85), (OUT[0] - 90, BODY[1] - 80), OUT, 40))


def axon(m):
    return AXON if m <= 0 else [point(p, point(BODY, OUT, i / 40), m) for i, p in enumerate(AXON)]


def soma(r, m):
    """Cell body outline: irregular with bulges at the dendrites, becoming a circle."""
    roots = [math.atan2(along(trunk(n), 0.8)[1] - BODY[1], along(trunk(n), 0.8)[0] - BODY[0]) for n in range(3)]
    roots.append(0.6)  # axon hillock
    pts = []
    for i in range(120):
        a = i / 120 * math.tau
        bulge = max(max(0.0, math.cos(a - root)) ** 14 for root in roots)
        k = 1 + (1 - m) * (0.27 * bulge + 0.035 * math.sin(5 * a) + 0.02 * math.sin(9 * a + 1) - 0.07)
        pts.append((BODY[0] + r * k * math.cos(a), BODY[1] + r * k * math.sin(a)))
    return pts


def dot(c, p, r=15):
    c.halo(p, r * 3.2, ACCENT, 1.9)
    c.circle(p, r, TEXT)


def travel(c, a, ra, b, rb, k, label=None, r=15):
    """A signal moving from the edge of one circle to the edge of another."""
    dist = math.dist(a, b)
    p = point(a, b, lerp(ra / dist, 1 - rb / dist, clamp(k)))
    if label:
        c.halo(p, 90, ACCENT, 0.7)
        c.pill(p, 130, 62, TEXT)
        c.text(p, label, 40, DARK)
    else:
        for i in (3, 2, 1):  # short fading trail
            u = clamp(k - 0.075 * i)
            c.circle(point(a, b, lerp(ra / dist, 1 - rb / dist, u)), r * (1 - 0.22 * i), mix(TEXT, 1 - 0.2 * i))
        dot(c, p, r)


def products(c, tl, t):
    """Each input times its weight travels into the sum."""
    for n, arrive in enumerate(times_of_sum(tl)[:3]):
        k = (t - (arrive - 0.8)) / 0.8
        if 0 <= k < 1:
            travel(c, INPUTS[n], 100, BODY, 70, ease(k), WEIGHTS[n])


def draw(c, tl, t, s, show):
    """Sentence s is being spoken at time t; show(start) eases from 0 to 1."""
    if s == 0:
        pop, beat = show(0.05, 0.5), 1 + 0.04 * math.sin(t * 6)
        c.halo((540, 840), 360 * pop * beat, NODE, 0.75)
        c.orb((540, 840), 270 * pop * beat, NODE)
        c.text((540, 840), "?", 300 * pop, TEXT)
    else:
        diagram(c, tl, t, s, show)


def diagram(c, tl, t, s, show):
    cue = tl.cue
    m = show(cue(3), 1.4)  # morph: 0 biological, 1 model
    lv_in, lv_w, lv_body, lv_out, lv_bias = (tl.level(n, t) for n in ("in", "w", "body", "out", "bias"))
    bio_in = show(cue(1), 0.9)

    # dendrites straighten into input lines
    ink = mix(LINE, lv_in)
    if m < 1:
        for n, u, curve, w in twigs():
            k = bio_in * (1 - m)
            if k > 0.02:
                base_point = along(morphed(n, m), u)
                pts = [(base_point[0] + (p[0] - curve[0][0]) * k, base_point[1] + (p[1] - curve[0][1]) * k)
                       for p in curve]
                c.stroke(pts, ink, w * k, 3 * k)
    for n in range(3):
        pts = morphed(n, m)
        if bio_in < 1:
            pts = pts[:max(int(bio_in * len(pts)), 2)]
        c.stroke(pts, ink, lerp(10, 7, m), lerp(30, 7, m))

    # axon becomes the output line
    grow = show(cue(2, "axon") - 0.3, 0.6)
    if grow > 0:
        path = axon(m)
        path = path[:max(int(grow * len(path)), 2)]
        ink = mix(LINE, lv_out)
        c.stroke(path, ink, lerp(30, 11, m), lerp(17, 11, m))
        if m < 1:
            sheath = mix(ACCENT, lv_out)
            for a in (19, 26, 33):  # myelin segments
                if a + 5 < len(path):
                    c.stroke(path[a:a + 5], sheath, 36 * (1 - m), 32 * (1 - m))
        if m < 1 and grow > 0.95:
            for dx, dy in ((88, -108), (112, 6), (78, 112)):
                end = point((OUT[0] + dx, OUT[1] + dy), OUT, m)
                c.stroke(bezier(OUT, (OUT[0] + dx * 0.55, OUT[1]), (end[0] - dx * 0.2, end[1] - dy * 0.2), end, 14),
                         ink, 13 * (1 - m), 6 * (1 - m))
                c.orb(end, 19 * (1 - m), mix(ACCENT, lv_out))

    signals(c, tl, t, s, m)

    # cell body
    body_in = show(cue(1), 0.5)
    r = lerp(150, 160, m) * body_in
    if body_in > 0:
        c.halo(BODY, r * 1.3, NODE, 0.85 * max(lv_body - 0.3, 0))
        if m < 1:
            c.polygon(soma(r, m), mix(NODE, lv_body), BODY)
            c.orb((BODY[0], BODY[1]), r * 0.86, mix(NODE, lv_body))
            nucleus = 55 * (1 - m) * body_in
            c.halo(BODY, nucleus * 1.6, ACCENT, 0.6 * max(lv_body - 0.3, 0))
            c.orb(BODY, nucleus, mix(ACCENT, lv_body))
        else:
            c.orb(BODY, r, mix(NODE, lv_body))
    sigma = show(cue(6, "adds"))
    if sigma > 0:  # drawn by hand: the font has no sigma
        x, y, a = *BODY, 70 * sigma
        c.flat_line(((x + a * .8, y - a * .7), (x + a * .8, y - a), (x - a * .8, y - a), (x + a * .1, y),
                (x - a * .8, y + a), (x + a * .8, y + a), (x + a * .8, y + a * .7)), mix(TEXT, lv_body), 13)

    # labels of the biological neuron
    for start, pos, text in ((cue(1, "dendrites"), (270, 390), "dendrites"),
                             (cue(2, "body"), (645, 620), "cell body"), (cue(2, "axon"), (890, 990), "axon")):
        k = show(start) * (1 - clamp(m * 3))
        if k > 0:
            c.text(pos, text, 58, mix(ACCENT, k))

    # inputs
    for n, (p, word) in enumerate(zip(INPUTS, ("one", "two", "three"))):
        k = show(cue(3) + 0.5 + 0.15 * n)
        c.halo(p, 135 * k, LINE, 0.3 * max(lv_in - 0.3, 0))
        c.orb(p, 100 * k, mix(TEXT, lv_in))
        named = show(cue(3, word), 0.3)
        value = show(cue(10, ("hungry", "smells", "line")[n]), 0.3) if s < 12 else 0
        if value > 0.5:
            c.text(p, "1", 96 * value, DARK)
        elif named > 0:
            c.text(p, f"x_{n + 1}", 84 * named, DARK)
        if 9 <= s < 12:
            label = show(cue(9) + 0.4 + 0.2 * n)
            c.text((p[0] + 4, p[1] - 132), EXAMPLE[n], 41, mix(LINE, label * lv_in))

    # weights
    for n, p in enumerate(INPUTS):
        k = show(cue(4) + 0.3 + 0.25 * n)
        if k <= 0:
            continue
        at = point(p, BODY, 0.51)
        text, fill = f"w_{n + 1}", ACCENT
        if s == 5:
            positive = t >= cue(5, "positive")
            negative = t >= cue(5, "negative")
            if n < 2 and positive:
                text = "+"
            if n == 2 and negative:
                text, fill = "−", LINE
        elif 9 <= s < 12 and (s == 11 or t >= cue(9) + 0.3):
            text = WEIGHTS[n] if s == 11 else text
        elif s == 12:  # learning: the values keep changing
            settle = 1 - show(cue(12, "until"), 1.5)
            base = (0.6, 0.9, -0.5)[n]
            text = f"{base + settle * 0.6 * math.sin(t * 5 + 2 * n):+.1f}".replace("-", "−")
        c.pill(at, 134 * k, 92 * k, mix(fill, lv_w))
        c.text(at, text, 52 * k, DARK)

    if s == 11:
        products(c, tl, t)

    # bias
    k = show(cue(7, "bias"))
    if k > 0:
        top, bottom = BODY[1] + 160, BODY[1] + 160 + 110 * k
        c.line(((BODY[0], top), (BODY[0], bottom)), mix(LINE, lv_bias), 9)
        text = "bias −0.2" if s in (11, 12) else "bias b"
        c.text((BODY[0], bottom + 50), text, 58 * k, mix(ACCENT, lv_bias))

    # output
    k = show(cue(2, "onward") if s < 3 else cue(3) + 0.9) * m
    c.halo(OUT, 150 * k, ACCENT, 0.75 * max(lv_out - 0.3, 0))
    c.orb(OUT, 98 * k, mix(ACCENT, lv_out))
    value = "y"
    if s == 11:
        value = running_total(tl, t) or "y"
    c.text(OUT, value, 84 * k, DARK)

    if s >= 13:  # activation function on the way out
        k = show(cue(13, "activation"))
        if k > 0:
            at = (828, 840)
            c.pill(at, 76 * k, 108 * k, TEXT)
            c.text(at, "f", 64 * k, DARK)

    equations(c, tl, t, s, show)


def times_of_sum(tl):
    """When each of the three products and the bias arrive at the sum."""
    a, b = tl.cue(11), tl.cue(11, "output")
    step = max(b - a, 2.0) / 4
    return [a + step * (i + 1) for i in range(4)]


def running_total(tl, t):
    n = bisect_right(times_of_sum(tl), t)
    return ("", "0.6", "1.5", "1.0", "0.8")[n]


def signals(c, tl, t, s, m):
    if s == 0:
        return
    if s == 11:
        return  # see products()
    if t < tl.cue(2, "sends") and s < 3:
        return
    phase = (t * 0.75) % 1 * 2
    if s < 3:
        if phase >= 1:
            dot(c, along(AXON, phase - 1), 20)
        else:
            for n in range(3):
                p = along(trunk(n), phase)
                if math.dist(p, BODY) > 150:
                    dot(c, p, 17)
    elif m >= 1 and s not in (3, 9, 10):
        if phase < 1:
            for p in INPUTS:
                travel(c, p, 100, BODY, 160, phase)
        else:
            travel(c, BODY, 160, OUT, 98, phase - 1, r=18)


def equations(c, tl, t, s, show):
    cue = tl.cue
    full = "y = w_1·x_1 + w_2·x_2 + w_3·x_3 + b"

    def row(i, text, start, colour=TEXT, size=64):
        k = show(start)
        if k > 0:
            c.text((W / 2, 1300 + i * 95 + 20 * (1 - k)), text, size, mix(colour, k))

    if s == 6:
        row(0, "w_1·x_1 + w_2·x_2 + w_3·x_3", cue(6, "multiplies"))
    elif s == 7:
        row(0, "w_1·x_1 + w_2·x_2 + w_3·x_3 + b", cue(7, "bias"))
    elif s == 8:
        row(0, full, cue(8))
        row(1, "a linear combination", cue(8, "linear"), ACCENT, 58)
    elif s == 10:
        n = sum(t >= cue(10, w) for w in ("hungry", "smells", "line"))
        if n:
            row(0, f"x = ({', '.join('1' * n)})", cue(10, "hungry"))
    elif s == 11:
        n = bisect_right(times_of_sum(tl), t)
        if n:
            text = "y = " + " ".join(("0.6", "+ 0.9", "− 0.5", "− 0.2")[:n]) + (" = 0.8" if n == 4 else "")
            row(0, text, times_of_sum(tl)[0])
        row(1, "take that taco!", cue(11, "take"), ACCENT, 62)
    elif s == 12:
        row(0, full, cue(12))
        row(1, "learning adjusts w and b", cue(12) + 0.4, ACCENT, 54)
    elif s >= 13:
        row(0, "y = f(w·x + b)" if t >= cue(13, "activation") else full, 0)
        row(1, "the basic model of a neuron", cue(14), ACCENT, 54)
