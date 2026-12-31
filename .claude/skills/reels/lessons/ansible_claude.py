"""Ansible folders compared with .claude folders: two trees, row by row.

The animation is cued by sentence number and by key words of SCRIPT: change them together.
"""
from draw import ACCENT, DARK, LINE, NODE, TEXT, W, clamp, font, mix, point

LANG, VOICE, RATE = "en", "Samantha", 170
SPOKEN = {"CLAUDE.md": "Claude dot M D", "SKILL": "skill"}  # pronunciation only
SCRIPT = (
    "Two folders. One sets up servers. One guides an AI.",
    "Ansible is a tool that sets up computers from text files.",
    "Claude Code is an AI helper that works inside your project.",
    "In Ansible, group vars all holds what is true everywhere.",
    "For Claude, that is CLAUDE.md, read at the start of every session.",
    "Ansible packs a job into a role: tasks, templates and files.",
    "Claude packs a job into a skill: one SKILL file, plus helpers.",
    "It loads when you call it, or when your request matches.",
    "Host vars change things for one server. Local settings change things for you.",
    "Handlers react to changes. Hooks react to events.",
    "Claude also has agents: helpers that work on the side.",
    "Now, the big difference.",
    "Ansible runs your steps as written.",
    "Claude reads your notes and uses judgment. Settings are the strict part.",
    "So write roles like orders, and skills like advice to a colleague.",
)
TITLES = ("two folders", "Ansible", "Claude Code") + ("always true",) * 2 + ("one job, one folder",) * 2 + \
         ("loaded when needed", "just for one", "reacting", "agents") + ("the big difference",) * 3 + \
         ("how to write them",)
NOTES = {3: "group_vars/all", 4: "group_vars/all ≈ CLAUDE.md", 5: "a role", 6: "a role ≈ a skill",
         7: "/web  or  a matching request", 8: "host_vars ≈ settings.local.json", 9: "handlers ≈ hooks",
         10: "no close match in Ansible", 12: "same steps, every run", 13: "guidance, not a guarantee",
         14: "similar folders, different readers"}
SWELLS, SWAY = (), 0.3

# (row, indent, is a folder, name)
ANSIBLE = ((0, 0, False, "group_vars/all"), (1, 0, True, "roles/web/"), (2, 1, True, "tasks/"),
           (3, 1, True, "templates/  files/"), (4, 0, True, "host_vars/"), (5, 0, True, "handlers/"))
CLAUDE = ((0, 0, False, "CLAUDE.md"), (1, 0, True, ".claude/skills/web/"), (2, 1, False, "SKILL.md"),
          (3, 1, False, "helper files"), (4, 0, False, "settings.local.json"),
          (5, 0, False, "settings.json: hooks"), (6, 0, True, ".claude/agents/"))
LEFT, RIGHT = 75, 565  # x of each tree


def height(row):
    return 525 + 100 * row


def morph_time(tl):
    return tl.cue(11)


def focus(cue):
    return [(0, set())]  # this lesson brightens rows itself


def folder(c, x, y, k, colour):
    c.stroke([(x - 19 * k, y - 17 * k), (x - 3 * k, y - 17 * k)], colour, 16 * k, 16 * k)
    for dy in range(-7, 17, 4):
        c.stroke([(x - 14 * k, y + dy * k), (x + 14 * k, y + dy * k)], colour, 22 * k, 22 * k)


def page(c, x, y, k, colour):
    for dx in (-7, 7):
        c.stroke([(x + dx * k, y - 16 * k), (x + dx * k, y + 16 * k)], colour, 18 * k, 18 * k)


def label(c, x, y, text, size, colour):
    """Text that starts at x."""
    c.text((x + font(size).getlength(text) / 2, y), text, size, colour)


def entry(c, x, y, is_folder, name, colour, k, level, size, icon):
    """An icon and its name; x is the middle of the icon."""
    shape = folder if is_folder else page
    shape(c, x, y, icon * k, mix((colour if is_folder else TEXT), k * level))
    label(c, x + 60 * icon, y, name, size, mix(TEXT, k * level))


def overview(c, tl, t, s, show):
    """Both trees side by side."""
    cue = tl.cue
    for x, title, rows, sentence, colour in ((LEFT, "Ansible", ANSIBLE, 1, NODE),
                                             (RIGHT, "Claude Code", CLAUDE, 2, ACCENT)):
        opened = cue(14) if s == 14 else cue(sentence)
        closed = 0 if s == 14 else 1 - show(opened, 0.6)
        if closed > 0.02:  # one big folder until the tree opens
            middle = (x + 185, 780)
            c.halo(middle, 230 * closed, colour, 0.6)
            folder(c, *middle, 5 * closed, colour)
            c.text((middle[0], 960), title, 52, mix(TEXT, closed * show(0.2)))
        head = show(opened, 0.5)
        if head > 0:
            label(c, x - 20, 415, title, 52, mix(colour if colour == ACCENT else LINE, head))
        for i, (row, indent, is_folder, name) in enumerate(rows):
            k = show(opened + 0.2 * i, 0.35)
            if k <= 0:
                continue
            at = (x + 48 * indent, height(row))
            if indent:  # branch from the folder above
                c.stroke([(x, height(row) - 68), (x, at[1]), (at[0] - 26, at[1])], mix(LINE, 0.8 * k), 6, 6)
            entry(c, at[0], at[1], is_folder, name, colour, k, 1.0, 36, 1.0)


# what each comparison shows: (words that bring it in, indent, is a folder, name)
ROLE = ((None, 0, True, "roles/web/"), ("tasks", 1, True, "tasks/"), ("templates", 1, True, "templates/"),
        ("files", 1, True, "files/"))
SKILL = ((None, 0, True, ".claude/skills/web/"), ("one", 1, False, "SKILL.md"), ("helpers", 1, False, "helper files"))
PAIRS = {  # sentence: (Ansible sentence, rows), (Claude sentence, rows)
    3: ((3, ((None, 0, False, "group_vars/all"),)), None),
    4: ((3, ((None, 0, False, "group_vars/all"),)), (4, ((None, 0, False, "CLAUDE.md"),))),
    5: ((5, ROLE), None),
    6: ((5, ROLE), (6, SKILL)),
    7: ((5, ROLE), (6, SKILL)),
    8: ((8, ((None, 0, True, "host_vars/"),)), (8, ((("local"), 0, False, ".claude/settings.local.json"),))),
    9: ((9, ((None, 0, True, "handlers/"),)),
        (9, ((("hooks"), 0, False, ".claude/settings.json"), ("hooks", 1, False, "hooks")))),
    10: (None, (10, ((None, 0, True, ".claude/agents/"),))),
}


def pair(c, tl, t, s, show):
    """One comparison, large: Ansible on top, Claude below."""
    ansible, claude = PAIRS[s]
    speaking_claude = claude is not None and t >= tl.cue(claude[0])
    for part, title, top, colour, dim in ((ansible, "Ansible", 385, NODE, speaking_claude and s != 7),
                                          (claude, "Claude Code", 855, ACCENT, False)):
        if part is None:
            continue
        sentence, rows = part
        head = show(tl.cue(sentence), 0.35)
        if head <= 0:
            continue
        label(c, 90, top, title, 54, mix(colour if colour == ACCENT else LINE, head))
        for i, (word, indent, is_folder, name) in enumerate(rows):
            start = tl.cue(sentence, word) if word else tl.cue(sentence)
            if title == "Claude Code" and s == 9:
                start += 0.3 * i
            k = show(start, 0.35)
            if k <= 0:
                continue
            at = (130 + 80 * indent, top + 92 + 78 * i)
            if indent:
                c.stroke([(130, at[1] - 55), (130, at[1]), (at[0] - 42, at[1])], mix(LINE, 0.8 * k), 7, 7)
            entry(c, at[0], at[1], is_folder, name, colour, k, 0.75 if dim else 1.0, 52, 1.5)
    if s == 7:  # the request reaches the skill
        for start, words in ((tl.cue(7, "call"), "/web"), (tl.cue(7, "request"), "your request")):
            k = clamp((t - start) / 0.9)
            if 0 < k < 1:
                p = point((1000, 1190), (600, 945), k)
                c.halo(p, 110, ACCENT, 0.9)
                c.pill(p, 100 + 20 * len(words), 76, ACCENT)
                c.text(p, words, 44, DARK)


def steps(c, tl, t, s, show):
    """Sentences 11 to 13: a straight line of steps against a choice."""
    cue = tl.cue
    k = show(cue(11), 0.5)
    lv = 1.0 if s != 13 else 0.45
    label(c, 90, 430, "Ansible", 52, mix(LINE, k * lv))
    nodes = [(200 + 340 * i, 560) for i in range(3)]
    c.stroke([nodes[0], nodes[2]], mix(LINE, k * lv), 10, 10)
    for i, p in enumerate(nodes):
        c.orb(p, 68 * k, mix(NODE, lv))
        c.text(p, str(i + 1), 60 * k, TEXT)
    if s >= 12:
        run = ((t - cue(12)) * 0.8) % 1
        p = point(nodes[0], nodes[2], run)
        if s == 12:
            c.halo(p, 70, ACCENT, 1.6)
            c.circle(p, 20, TEXT)
    ck = show(cue(13), 0.6)
    if ck <= 0:
        return
    label(c, 90, 730, "Claude Code", 52, mix(ACCENT, ck))
    notes, ends = (220, 915), [(690, 800 + 115 * i) for i in range(3)]
    chosen = show(cue(13, "judgment"), 0.4)
    for i, end in enumerate(ends):
        level = ck * (1.0 if i == 1 else 1.0 - 0.6 * chosen)
        c.stroke([notes, point(notes, end, ck)], mix(ACCENT if i == 1 and chosen else LINE, level), 10, 10)
        c.orb(end, 44 * ck, mix(ACCENT if i == 1 and chosen else NODE, level))
    c.orb(notes, 105 * ck, NODE)
    c.text(notes, "notes", 44 * ck, TEXT)
    lock = show(cue(13, "settings"), 0.4)
    if lock > 0:
        x, y = 690, 1165
        c.pill((x, y), 390 * lock, 84 * lock, TEXT)
        c.text((x + 30, y), "settings.json", 40 * lock, DARK)
        c.flat_line([(x - 155, y - 2), (x - 155, y - 24), (x - 131, y - 24), (x - 131, y - 2)], DARK, 6)
        c.flat_line([(x - 143, y + 4), (x - 143, y + 16)], DARK, 30)


def draw(c, tl, t, s, show):
    if 11 <= s <= 13:
        steps(c, tl, t, s, show)
    elif s in PAIRS:
        pair(c, tl, t, s, show)
    else:
        overview(c, tl, t, s, show)
    if s in NOTES:
        start = tl.cue(s)
        c.text((W / 2, 1310), NOTES[s], 50, mix(ACCENT, show(start, 0.4)))
