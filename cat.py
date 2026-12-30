"""Draws cat.svg and cat-phone.svg: a pixel cat collects the days with contributions.

The data comes from the GitHub CLI (`gh`), so there is nothing to install.
"""
import json
import subprocess
import sys

U = 4  # size of one pixel of the drawing
PITCH = 5  # one day: a 4x4 square and a gap of 1
TOP = 20  # first row of days, in drawing pixels
SKY = ["#172a59", "#1f3d6c", "#244873", "#29517a"]
LIT = {"FIRST_QUARTILE": "#c98645", "SECOND_QUARTILE": "#f0a94e", "THIRD_QUARTILE": "#ffcf6e", "FOURTH_QUARTILE": "#fff0bd"}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
weeks{contributionDays{weekday contributionCount contributionLevel}}}}}}"""
# Letters as (advance, one bit mask per row).
GLYPHS = {
    ' ': (4, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
    '+': (10, [0, 0, 16, 16, 16, 254, 16, 16, 16, 0, 0, 0, 0]),
    ',': (4, [0, 0, 0, 0, 0, 0, 0, 0, 6, 6, 6, 2, 0]),
    '0': (8, [62, 99, 99, 99, 99, 99, 99, 99, 62, 0, 0, 0, 0]),
    '1': (8, [0, 24, 30, 24, 24, 24, 24, 24, 24, 126, 0, 0, 0]),
    '2': (8, [0, 62, 97, 96, 96, 48, 24, 12, 6, 127, 0, 0, 0]),
    '3': (8, [0, 62, 97, 96, 96, 60, 96, 96, 97, 62, 0, 0, 0]),
    '4': (8, [0, 48, 56, 52, 50, 49, 127, 48, 48, 48, 0, 0, 0]),
    '5': (8, [0, 126, 6, 6, 62, 96, 96, 96, 97, 62, 0, 0, 0]),
    '6': (8, [0, 60, 6, 3, 63, 99, 99, 99, 99, 62, 0, 0, 0]),
    '7': (8, [0, 127, 96, 48, 48, 24, 24, 12, 12, 12, 0, 0, 0]),
    '8': (8, [0, 62, 99, 99, 99, 62, 99, 99, 99, 62, 0, 0, 0]),
    '9': (8, [62, 99, 99, 99, 99, 126, 96, 48, 30, 0, 0, 0, 0]),
    'a': (7, [0, 0, 0, 28, 50, 48, 62, 51, 51, 62, 0, 0, 0]),
    'b': (8, [3, 3, 3, 59, 103, 99, 99, 99, 99, 63, 0, 0, 0]),
    'c': (6, [0, 0, 0, 30, 3, 3, 3, 3, 3, 30, 0, 0, 0]),
    'e': (7, [0, 0, 0, 30, 51, 51, 63, 3, 35, 30, 0, 0, 0]),
    'h': (8, [3, 3, 3, 59, 103, 99, 99, 99, 99, 99, 0, 0, 0]),
    'i': (4, [0, 3, 0, 3, 3, 3, 3, 3, 3, 3, 0, 0, 0]),
    'l': (4, [3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0, 0]),
    'm': (11, [0, 0, 0, 479, 819, 819, 819, 819, 819, 819, 0, 0, 0]),
    'n': (8, [0, 0, 0, 59, 103, 99, 99, 99, 99, 99, 0, 0, 0]),
    'o': (7, [0, 0, 0, 62, 99, 99, 99, 99, 99, 62, 0, 0, 0]),
    'r': (5, [0, 0, 0, 11, 15, 3, 3, 3, 3, 3, 0, 0, 0]),
    's': (6, [0, 0, 0, 14, 19, 3, 14, 24, 25, 14, 0, 0, 0]),
    't': (5, [0, 6, 6, 31, 6, 6, 6, 6, 6, 28, 0, 0, 0]),
    'u': (8, [0, 0, 0, 99, 99, 99, 99, 99, 115, 110, 0, 0, 0]),
    'x': (7, [0, 0, 0, 51, 51, 30, 12, 30, 51, 51, 0, 0, 0]),
    'y': (7, [0, 0, 0, 25, 25, 25, 15, 15, 6, 6, 3, 3, 0]),
}
WALK = [
    "##.......##..##",
    "###......######",
    ".##......######",
    ".##......#o##o#",
    ".##......######",
    ".#############.",
    ".###########...",
    "..##########...",
]
STEP_A = WALK + ["..###..###.....", ".##..##..##...."]
STEP_B = WALK + ["..##....##.....", "..##....##....."]


def runs(cells, colour, u=U, ox=0, oy=0, cls=""):
    """One path for all cells of a colour; neighbours in a row are joined."""
    rows, d = {}, ""
    for x, y in cells:
        rows.setdefault(y, set()).add(x)
    for y, xs in sorted(rows.items()):
        for x in sorted(xs):
            if x - 1 in xs:
                continue
            w = 1
            while x + w in xs:
                w += 1
            d += f"M{ox + x * u} {oy + y * u}h{w * u}v{u}h-{w * u}z"
    return f'<path d="{d}" fill="{colour}"' + (f' class="{cls}"' if cls else "") + "/>" if d else ""


def rect(x, y, w, h):
    return [(i, j) for i in range(x, x + w) for j in range(y, y + h)]


def text(s, x, y, colour, u=2):
    cells, at = [], 0
    for ch in s:
        advance, rows = GLYPHS[ch]
        cells += [(at + i, j) for j, bits in enumerate(rows) for i in range(20) if bits >> i & 1]
        at += advance
    return runs(cells, colour, u, x, y), at * u


def frame(w, h):
    s = [(0, 3), (1, 3), (1, 1), (3, 1), (3, 0)]
    p = [(x * U, y * U) for x, y in s]
    p = p + [(w - x, y) for x, y in reversed(p)] + [(w - x, h - y) for x, y in p] + [(x, h - y) for x, y in reversed(p)]
    return "M" + "L".join(f"{x} {y}" for x, y in p) + "Z"


def backdrop(width, height, ground):
    defs = body = ""
    band = ground // len(SKY) + 1
    for i, colour in enumerate(SKY):
        body += f'<rect y="{i * band * U}" width="{width * U}" height="{band * U}" fill="{colour}"/>'
        if i:
            steps = ([(0, 0), (2, 2)], [(0, 0), (2, 2), (2, 0), (0, 2)], [(x, y) for x in range(4) for y in range(4) if (x + y) % 2 == 0])
            for k, cells in enumerate(steps):
                defs += f'<pattern id="t{i}{k}" width="{4 * U}" height="{4 * U}" patternUnits="userSpaceOnUse"><rect width="{4 * U}" height="{4 * U}" fill="{SKY[i - 1]}"/>{runs(cells, colour)}</pattern>'
                body += f'<rect y="{(i * band - (3 - k) * 2) * U}" width="{width * U}" height="{2 * U}" fill="url(#t{i}{k})"/>'
    stars = [(i * i * 37 % 991 * width // 991, i * i * 53 % 997 * 17 // 997) for i in range(1, width // 6)]
    body += runs(stars[::2], "#8fb0c9") + runs(stars[1::2], "#fff3cf", cls="tw")
    body += f'<rect y="{ground * U}" width="{width * U}" height="{(height - ground) * U}" fill="#080f26"/>' + runs(rect(0, ground, width, 1), "#2a4b74")
    return f"<defs>{defs}</defs>{body}"


def route(days):
    """Week by week, starting each week from the end nearest to the cat."""
    out, row = [], 3
    for week in sorted({d[0] for d in days}):
        col = sorted((d for d in days if d[0] == week), key=lambda d: d[1])
        if abs(col[-1][1] - row) < abs(col[0][1] - row):
            col.reverse()
        out += col
        row = col[-1][1]
    return out


def draw(name, weeks, width, period):
    """weeks: list of weeks, each a list of (weekday, count, level)."""
    height, ground = 71, 58
    left = (width - len(weeks) * PITCH + 1) // 2
    days = [(w, d, n, level) for w, week in enumerate(weeks) for d, n, level in week]
    total = sum(d[2] for d in days)
    todo = route([d for d in days if d[2]])
    # Timeline of the cat: (seconds, x, y, easing until the next entry).
    pause, hop = (0.7, 0.16) if len(todo) <= 60 else (0.25, 0.1)
    feet = lambda row: TOP + row * PITCH - 10
    row = todo[0][1] if todo else 3
    t, x, y = 0.0, -16, feet(row)
    path, rests, got = [(t, x, y)], [], []
    for week, day, _, _ in todo:
        tx, ty = left + week * PITCH - 5, feet(day)
        start = tx if ty == y else tx - 4
        if start > x:
            t += (start - x) / 45
            x = start
            path.append((t, x, y))
        if ty != y:
            path.append((t + hop, (x + tx) // 2, min(y, ty) - 3))
            t += 2 * hop
            x, y = tx, ty
            path.append((t, x, y))
        got.append(t)
        rests.append((t, t + pause))
        t += pause
        path.append((t, x, y))
    t += (width + 4 - x) / 45
    path.append((t, width + 4, y))
    loop = t + 1.6
    pc = lambda s: f"{s / loop * 100:.2f}%"
    css, body = "", backdrop(width, height, ground)
    body += runs([c for w, d, _, _ in days for c in rect(left + w * PITCH, TOP + d * PITCH, 4, 4)], "#3d6c8e")
    pops = ""
    for i, ((week, day, n, level), at) in enumerate(zip(todo, got)):
        px, py = left + week * PITCH, TOP + day * PITCH
        css += f"@keyframes d{i}{{0%,{pc(at)}{{opacity:1}}{pc(at + 0.05)},{pc(loop - 0.8)}{{opacity:0}}{pc(loop - 0.7)}{{opacity:1}}}}.d{i}{{animation:d{i} {loop:.2f}s infinite}}"
        body += runs(rect(px, py, 4, 4), LIT[level], cls=f"d{i}")
        label = f"+{n}"
        wide = text(label, 0, 0, "")[1]
        lx = max(8, min(width * U - wide - 8, (px + 2) * U - wide // 2))
        glyphs = text(label, lx + 2, (py - 11) * U - 22, "#0b1230")[0] + text(label, lx, (py - 11) * U - 24, "#fff0bd")[0]
        css += f"@keyframes p{i}{{0%,{pc(at)}{{opacity:0;transform:translateY(12px)}}{pc(at + 0.08)}{{opacity:1}}{pc(at + 0.6)}{{opacity:1;transform:none}}{pc(at + 0.9)},100%{{opacity:0;transform:none}}}}.p{i}{{opacity:0;animation:p{i} {loop:.2f}s infinite}}"
        pops += f'<g class="p{i}">{glyphs}</g>'
    frames = ""
    for (s, x0, y0), nxt in zip(path, path[1:] + [None]):
        ease = f"animation-timing-function:steps({max(1, abs(nxt[1] - x0), abs(nxt[2] - y0))})" if nxt else ""
        frames += f"{pc(s)}{{transform:translate({x0 * U}px,{y0 * U}px);{ease}}}"
    css += f"@keyframes go{{{frames}100%{{transform:translate({(width + 4) * U}px,{y * U}px)}}}}"
    # Without motion the cat sits on the last day it would reach.
    still = path[-2] if todo else (0, width // 2, y)
    css += f".go{{transform:translate({still[1] * U}px,{still[2] * U}px);animation:go {loop:.2f}s infinite}}"
    show = lambda a, b: f"0%{{opacity:{a}}}" + "".join(f"{pc(s)}{{opacity:{b}}}{pc(e)}{{opacity:{a}}}" for s, e in rests)
    css += f"@keyframes wk{{{show(1, 0)}}}@keyframes st{{{show(0, 1)}}}.wk{{opacity:0;animation:wk {loop:.2f}s step-end infinite}}.st{{animation:st {loop:.2f}s step-end infinite}}"
    css += "@keyframes tw{50%{opacity:.2}}.tw{animation:tw 3.6s steps(3) infinite}@keyframes la{0%,49.9%{opacity:1}50%,100%{opacity:0}}.la{animation:la .3s infinite}.lb{animation:la .3s infinite -.15s}"

    def cat(rows):
        cells = [(i, j) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch == "#"]
        return runs(cells, "#050917") + runs([(10, 3), (13, 3)], "#ffd479")

    body += f'<g class="go"><g class="wk"><g class="la">{cat(STEP_A)}</g><g class="lb">{cat(STEP_B)}</g></g><g class="st">{cat(STEP_B)}</g></g>{pops}'
    line = f"{total:,} contribution{'' if total == 1 else 's'} in the last {period}"
    body += text(line, left * U, (ground + 2) * U + 5, "#d9e6ea")[0]
    w, h = width * U, height * U
    with open(name, "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{line}" shape-rendering="crispEdges"><style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><clipPath id="f"><path d="{frame(w, h)}"/></clipPath><g clip-path="url(#f)">{body}</g></svg>\n')


def fetch(login):
    done = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={login}"], capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        sys.exit(done.stderr)
    return json.loads(done.stdout)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def main(login):
    weeks = [[(d["weekday"], d["contributionCount"], d["contributionLevel"]) for d in w["contributionDays"]] for w in fetch(login)["weeks"]]
    draw("cat.svg", weeks, 320, "year")
    draw("cat-phone.svg", weeks[-26:], 160, "six months")


if __name__ == "__main__":
    main(sys.argv[1])
