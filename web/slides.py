"""The presentation: one function per section. step says how many clicks have revealed so far.

Text, order and builds follow the group's Figma deck. The charts are drawn from
the project's own CSV files in data/ and results/.
"""

from __future__ import annotations

import csv
from math import log10
from pathlib import Path

from draw import *  # noqa: F403  (drawing vocabulary)

ROOT = Path(__file__).resolve().parent.parent
PKR = [1, 2, 5, 10, 20, 50, 100, 500, 1000, 5000]
PKR75 = sorted([*PKR, 75])
MEMBERS = [("Muhammad Talal Majeed", "481401", "greedy, DP, complexity, report"),
           ("Muhammad Hammad", "467513", "exhaustive, memo, tests"),
           ("Muhammad Zain Ikhlaq", "467999", "experiments, case study, graphs")]
ALGOS = [("Greedy", "bolt"), ("Bottom-up DP", "grid"), ("Memoized recursion", "fork"), ("Exhaustive search", "search")]


def rows(name: str) -> list[dict]:
    with open(ROOT / name, newline="") as f:
        return list(csv.DictReader(f))


class Build:
    """Collects parts of a slide; a part added with at=n appears on click n."""

    def __init__(self, step: int, animate: bool):
        self.step, self.animate, self.body = step, animate, ""

    def add(self, part: str, at: int = 0, until: int = 99) -> None:
        if at <= self.step <= until:
            new = self.animate and at == self.step
            self.body += f'<g class="new">{part}</g>' if new else part


def heading(eyebrow: str, title: str, size=43) -> str:
    return text(128, 81, eyebrow, 22, 700, GREEN) + text(128, 138, title, size, 700)


def example_box(formula: str, aside: str) -> str:
    return rect(128, 180, 666, 61) + text(151, 217, formula, 18.5, 600) + text(817, 206, aside, 15, 500, GREY)


def logo() -> str:
    return ('<image href="app/static/nust.png" x="122" y="47" width="64" height="64"/>'
            + text(202, 76, "NUST SEECS\nCS-251 · Group 08", 17, 600))


def title(b: Build) -> None:
    b.add(logo())
    b.add(text(121, 254, "Coin\nChange", 82, 700, lead=1.08))
    b.add(text(122, 419, "Greedy, DP, memoized and exhaustive search,\nand when each one is the right choice.", 21, 500, GREY))
    names = "   ·   ".join(f"{name} ({cms})" for name, cms, _ in MEMBERS)
    b.add(text(122, 548, names, 13, 700))
    art = banknote(441, 236, 430, 200, -15.5, "#0A5C2B", "#7CC79B", COIN, "#0A5C2B", "#7CC79B")
    art += banknote(456, 345, 430, 200, -4, "#107A3B", "#7CC79B", COIN, "#107A3B", "#7CC79B")
    art += banknote(462, 401, 430, 215, 9, "#18A44B", "#B6F0CB", "#FBE48A", "#18A44B", "#B6F0CB")
    art += coin_stack(181, 520, 84, 6)
    art += circle(671, 602, 126, COIN, COIN_EDGE, 9) + circle(671, 602, 93, "none", COIN_EDGE, 4, 'stroke-dasharray="6 9"')
    art += mid(671, 602, "Rs", 88, 700, "#7A5300")
    b.add(f'<g transform="translate(656.7 90) scale(.5425)">{art}</g>')


def shop() -> str:
    """The campus tuck shop."""
    out = rect(638, 100, 430, 303, PALE, "none", 4)
    for y in (230, 280):
        out += line(638, y, 1068, y, "#7CC79B", 6)
    for x, y, w, h, c in ((665, 179, 40, 45, COIN), (725, 191, 27, 33, GREEN), (785, 191, 20, 33, "#F47B20"), (962, 191, 28, 33, "#22C55E")):
        out += rect(x, y, w, h, c, "none", 3)
    for x, c in ((679, "#7CC79B"), (727, COIN), (775, GREEN), (990, GREEN)):
        out += circle(x, 257, 14.5, c, "none")
    out += rect(638, 308, 430, 96, GREEN, "none", 4) + rect(638, 308, 430, 7, "#0A5C2B", "none", 0)
    out += line(650, 361, 1057, 361, COIN, 5, 'stroke-linecap="round"')
    out += rect(666, 264, 112, 54, "#0A5C2B", "none", 6) + rect(676, 270, 68, 21, "#C9F7D9", "none", 3) + rect(752, 272, 18, 18, COIN, "none", 3)
    out += rect(625, 94, 454, 22, "#0A5C2B", "none", 4)
    w = 454 / 8
    for i in range(8):
        x = 625 + i * w
        out += path(f"M{x} 110h{w}v28a{w / 2} 28 0 0 1 {-w} 0z", GREEN, 1.5, GREEN if i % 2 == 0 else "#FFFFFF")
    out += rect(789, 168, 169, 127, "#FFFFFF", "none", 5, extra='filter="drop-shadow(0 3px 6px rgba(0,0,0,.22))"')
    out += text(803, 190, "Receipt", 13, 500) + text(803, 219, "Bill", 17, 600) + text(944, 219, "Rs 375", 17, 700, INK, "end")
    out += text(803, 247, "Paid", 17, 600) + text(944, 247, "Rs 500", 17, 700, INK, "end")
    note = rect(-65, -30, 130, 60, "#0E8642", "#0A5C2B", 5) + rect(-60, -25, 120, 50, "none", "#7CC79B", 3) + circle(-31, 0, 18, COIN, "none")
    out += f'<g transform="translate(962 329) rotate(-9)">{note + mid(38, -2, "500", 16, 700, "#FFFFFF")}</g>'
    return out


def scenario(b: Build) -> None:
    b.add(text(128, 78, "The scenario", 22, 700, GREEN) + text(128, 133, "Monday, 1 pm, at the\ncampus tuck shop.", 42, 700, lead=1.04))
    for i, (name, line_) in enumerate((("bag", "A student buys snacks for the whole floor."), ("bill", "The bill comes to Rs 375."), ("cash", "They pay with a Rs 500 note."))):
        y = 246 + i * 63.5
        b.add(circle(150, y, 22.5, PALE, "none") + icon(name, 150, y, 21) + text(189, y + 7, line_, 19.5))
    b.add(shop())
    b.add(rect(794, 370, 283, 68, GREEN, "none", 6, extra='filter="drop-shadow(0 4px 7px rgba(0,0,0,.2))"')
          + text(814, 396, "Change to give back", 17, 600, "#FFFFFF") + text(814, 429, "Rs 125", 34, 700, "#FFFFFF")
          + circle(1037, 407, 23, "#FFFFFF", "none") + circle(1037, 407, 9, "none", GREEN, 2) + circle(1037, 407, 4, "none", GREEN, 2), 1)
    chips = "".join(pill(128 + i * 66.5, 494, 58, v, h=36) for i, v in enumerate(PKR))
    b.add(text(128, 483, "Notes and coins in the drawer", 16.5, 500, GREY) + chips
          + text(128, 577, "Goal: give back Rs 125 using the fewest notes and coins.", 22, 700), 2)


STEP_X = (128, 377, 625)


def habit(b: Build) -> None:
    b.add(heading("What a cashier does naturally", "Always hand over the largest note that fits."))
    b.add(coin_stack(992, 519, 45, 4) + coin_stack(1049, 546, 45, 2))
    for i, (give, note, left) in enumerate(((125, 100, 25), (25, 20, 5), (5, 5, 0))):
        x = STEP_X[i]
        part = text(x, 240, f"Step {i + 1}", 17, 700, GREEN) + rect(x, 252, 203, 186)
        part += text(x + 18, 288, f"Rs {give} to give", 17, 500, GREY) + text(x + 18, 328, "Biggest that fits:", 15.5, 500, GREY)
        part += pill(x + 18, 342, 85, note, True) + text(x + 18, 416, f"{left} left", 19.5, 600)
        b.add((arrow(x - 39, x - 7, 346) if i else "") + part, i)
    b.add(rect(874, 252, 203, 186, GREEN, "none") + text(892, 288, "Result", 17, 600, "#FFFFFF") + text(892, 361, "3", 66, 700, "#FFFFFF")
          + text(892, 398, "notes:\n100 + 20 + 5", 17, 600, "#FFFFFF")
          + text(128, 513, "This habit has a name: the greedy algorithm. It is fast and it feels right.", 19.5), 3)


def twist(b: Build) -> None:
    b.add(heading("The twist", "The drawer also has a Rs 75 note."))
    b.add(banknote(936, 99, 183, 91, -6, GOLD, "#FFF3C4", GREEN, GOLD, "#FFF3C4", "75"))
    b.add("".join(pill(128 + i * 72.3, 179, 63, v, v == 75) for i, v in enumerate(PKR75)) + text(636, 237, "issued by the State Bank in 2022", 14, 600, GREEN, "middle"))
    b.add(text(128, 298, "Greedy", 20, 600, GREY) + "".join(pill(128 + i * 107.5, 309, 85, v) for i, v in enumerate((100, 20, 5)))
          + text(467, 338, "= 3 notes", 33, 700))
    b.add(text(128, 394, "Best possible", 20, 600, GREEN) + pill(128, 405, 85, 75, True) + pill(235.5, 405, 85, 50, True)
          + text(467, 434, "= 2 notes", 33, 700, GREEN) + text(681, 428, "Greedy grabbed 100 first and could never use the 75.", 16, 500, GREY), 1)
    b.add(rect(128, 478, 949, 95) + rect(128, 478, 6, 95, GREEN, "none", 0) + text(156, 512, "The coin change problem", 20, 700)
          + text(156, 541, "Given coin values D and an amount A, find the fewest coins that add up to exactly A, or say it cannot be done.", 17.5), 2)


CARDS = ((128, 180), (608, 180), (128, 383), (608, 383))


def card(i: int, title_dy=49) -> str:
    x, y = CARDS[i]
    name, pic = ALGOS[i]
    return (rect(x, y, 463, 185) + circle(x + 43, y + 43, 20, "none", GREEN, 1.6) + mid(x + 43, y + 43, f"0{i + 1}", 16.5, 700, GREEN)
            + text(x + 79, y + title_dy, name, 22, 700) + badge(pic, x + 419, y + 43))


def four_ways(b: Build) -> None:
    b.add(text(128, 113, "Four ways to solve it", 43, 700) + text(128, 146, "The same problem each time: coins {1, 3, 4}, make 6.", 16.5, 500, GREY))
    b.add(card(0) + circle(187, 305, 35, "none", GREEN, 1.8) + coin(187, 305, 4, 30, 26) + coin(255, 305, 3, 24, 21) + coin(308, 305, 1, 17, 15)
          + arrow(342, 384, 305) + rect(400, 263, 162, 83, "#FFFFFF") + coin(442, 305, 4, 30, 26) + coin(498, 305, 1, 17, 15) + coin(539, 305, 1, 17, 15))
    cells = "".join(rect(647 + a * 56.4, 304, 47, 47, GREEN if a == 6 else "#FFFFFF", GREEN if a == 6 else EDGE, 4)
                    + mid(670.5 + a * 56.4, 327.5, a, 20, 700, "#FFFFFF" if a == 6 else INK) for a in range(7))
    hops = "".join(path(f"M{670.5 + a * 56.4} 302C{670.5 + a * 56.4} {t} 1006 {t} 1009 292") for a, t in ((2, 245), (3, 257), (5, 274)))
    b.add(card(1) + cells + hops + path("M1009 302l-6 -12h12z", "none", 0, GREEN), 1)
    tree = line(173, 507, 300, 478, EDGE, 2.2) + line(173, 507, 235, 537, EDGE, 2.2) + line(235, 537, 300, 537, EDGE, 2.2)
    for x, y, v, seen in ((173, 507, 6, 0), (300, 478, 2, 0), (235, 537, 3, 0), (300, 537, 2, 1)):
        tree += coin(x, y, v, 18, 17) if seen else circle(x, y, 18.500, GREEN, "none") + mid(x, y, v, 17, 700, "#FFFFFF")
    b.add(card(2) + tree + arrow(320, 400, 478) + arrow(400, 322, 537) + text(360, 472, "save", 13.5, 500, GREY, "middle") + text(360, 530, "look up", 13.5, 500, GREY, "middle")
          + rect(405, 461, 152, 92, "#FFFFFF") + text(481, 484, "Answers so far", 14, 500, GREY, "middle") + text(481, 522, "2  =  1 + 1", 21, 700, GREEN, "middle"), 2)
    combos = ""
    for i, combo in enumerate(((4, 1, 1), (3, 3), (3, 1, 1, 1), (1,) * 6)):
        x, best = 632 + i * 107.2, i == 1
        combos += rect(x, 461, 94, 92, GREEN if best else "#FFFFFF", GREEN if best else EDGE)
        per = 3 if len(combo) in (3, 6) else 2
        for j, v in enumerate(combo):
            cy = 495 if len(combo) <= per else 481 + 28 * (j // per)
            combos += coin(x + 47 + (j % per - (per - 1) / 2) * 28.3, cy, v, 12, 12)
        combos += text(x + 47, 544, f"{len(combo)} coins", 13.5, 500, "#FFFFFF" if best else GREY, "middle")
    b.add(card(3) + combos, 3)


def greedy_example(b: Build) -> None:
    b.add(heading("Greedy on a small example", "Take the largest coin that fits. Repeat."))
    b.add(example_box("Coins {1, 3, 4}. Make 6.  Go through the coins once: 4, then 3, then 1.", "One division per coin tells us how many\ntimes it fits."))
    for i, (make, c, why, left) in enumerate(((6, 4, "6 ÷ 4: fits 1 time", 2), (2, 3, "3 is too big: skip", 2), (2, 1, "2 ÷ 1: fits 2 times", 0))):
        x = STEP_X[i]
        b.add(text(x, 292, f"Step {i + 1}", 17, 700, GREEN) + rect(x, 304, 203, 185) + text(x + 18, 337, f"{make} to make", 16, 500, GREY)
              + coin(x + 159, 348, c, 25.500, 22) + text(x + 18, 387, f"Try coin {c}", 16.5, 600) + text(x + 18, 415, why, 16)
              + text(x + 18, 467, f"{left} left", 19.5, 700) + (arrow(x - 39, x - 7, 396) if i else ""))
    b.add(rect(874, 304, 203, 185, GREEN, "none") + text(892, 337, "Result", 16.5, 600, "#FFFFFF") + text(892, 402, "3", 58, 700, "#FFFFFF")
          + text(892, 450, "coins:\n4 + 1 + 1", 16.5, 600, "#FFFFFF"))
    b.add(text(128, 540, "The best answer is 3 + 3, only 2 coins, so {1, 3, 4} is a non-canonical system.\nIn a canonical system, greedy gives the best answer for every amount.", 17.5)
          + text(817, 540, "Time O(k log k), memory O(k).", 17))


def dp_example(b: Build) -> None:
    b.add(heading("Bottom-up DP on a small example", "Coins {1, 3, 4}. Make 6 with the fewest coins."))
    b.add(example_box("fewest(a)  =  1 + smallest of  fewest(a – 1),  fewest(a – 3),  fewest(a – 4)", "Every answer is built from answers we\nalready have."))
    how = ("start", "1", "1+1", "3", "4", "4+1", "3+3")
    for a, (n, w, at) in enumerate(zip((0, 1, 2, 1, 1, 2, 2), how, (0, 1, 1, 1, 2, 2, 2))):
        x = 128 + a * 135.6
        b.add(text(x + 62, 295, f"a = {a}", 14.5, 500, GREY, "middle"))
        b.add(rect(x, 310, 124, 112, PALE, EDGE, 4), 0, at - 1)
        done = a == 6 and b.step == 3  # the answer turns green on the last click
        b.add(rect(x, 310, 124, 112, GREEN if done else "#FFFFFF", GREEN if done else INK, 4, 1.4)
              + mid(x + 62, 353, n, 54, 700, "#FFFFFF" if done else INK) + text(x + 62, 405, w, 15, 500, "#FFFFFF" if done else GREY, "middle"), at)
    b.add(text(128, 496, "Greedy:   4 + 1 + 1  =  3 coins", 18.5, 500, GREY) + text(128, 534, "DP:   3 + 3  =  2 coins", 22, 700, GREEN)
          + text(625, 507, "A table of A + 1 answers, each trying k coins:  time O(kA),\nmemory O(A).", 17), 3)


def memo_example(b: Build) -> None:
    b.add(heading("Memoized recursion on a small example", "Start from 6 and ask downwards."))
    b.add(example_box("To solve a, ask about a – 4, a – 3 and a – 1. Keep the best, plus one coin.", "Each answer is written down the first\ntime it is found."))
    # id: (x, y, amount, kind, parent, coin taken); kind s = solved, k = already known, z = zero
    nodes = {"6": (387, 292, 6, "s", None, 0), "2": (153, 368, 2, "s", "6", 4), "3": (270, 368, 3, "s", "6", 3), "5": (504, 368, 5, "s", "6", 1),
             "1": (153, 445, 1, "s", "2", 1), "3a": (231, 445, 0, "z", "3", 3), "3b": (309, 445, 2, "k", "3", 1),
             "5a": (387, 445, 1, "k", "5", 4), "5b": (465, 445, 2, "k", "5", 3), "4": (621, 445, 4, "s", "5", 1),
             "1a": (153, 521, 0, "z", "1", 1), "4a": (543, 521, 0, "z", "4", 4), "4b": (621, 521, 1, "k", "4", 3), "4c": (699, 521, 3, "k", "4", 1)}
    edges = dots = ""
    for x, y, v, kind, parent, taken in nodes.values():
        if parent:
            px, py = nodes[parent][:2]
            edges += line(px, py, x, y, EDGE, 1.8)
            edges += rect((px + x) / 2 - 13, (py + y) / 2 - 9, 26, 18, "#FFFFFF", "none", 0) + mid((px + x) / 2, (py + y) / 2, f"–{taken}", 13, 500, GREY)
        fill, ring, ink = {"s": (GREEN, GREEN, "#FFFFFF"), "k": (COIN, COIN_EDGE, INK), "z": ("#FFFFFF", GREY, GREY)}[kind]
        dots += circle(x, y, 21.500, fill, ring) + mid(x, y, v, 20, 700, ink)
    b.add(edges + dots)
    for x, fill, ring, label in ((135, GREEN, GREEN, "solved once"), (260, COIN, COIN_EDGE, "already known, looked up"), (463, "#FFFFFF", GREY, "0 needs no coins")):
        b.add(circle(x, 574, 7, fill, ring) + text(x + 14, 579, label, 15, 500, GREY))
    b.add(rect(817, 270, 260, 198) + text(835, 297, "Written down, in order", 15.500, 700, GREEN))
    for i, (n, w) in enumerate(((1, "1"), (2, "1+1"), (1, "3"), (1, "4"), (2, "4+1"), (2, "3+3"))):
        y, last = 326 + i * 24.8, i == 5
        b.add(text(835, y, f"fewest({i + 1})  =  {n}", 15.500, 700 if last else 600, GREEN if last else INK)
              + text(1060, y, w, 15.500, 700 if last else 500, GREEN if last else GREY, "end"))
    b.add(text(817, 504, "Memo:   3 + 3  =  2 coins", 20, 700, GREEN)
          + text(817, 533, "6 amounts solved, 5 repeats looked up.\nTime O(kA), memory O(A) plus the call\nstack.", 15.500))


def exhaustive_example(b: Build) -> None:
    b.add(heading("Exhaustive search on a small example", "List every combination. Keep the shortest."))
    b.add(example_box("Coins {1, 3, 4}. Make 6.  Try every set of coins that adds up to 6.", "Largest coin first, so 4 + 1 + 1 and 1 + 4 + 1\nare not counted twice."))
    for i, combo in enumerate(((4, 1, 1), (3, 3), (3, 1, 1, 1), (1,) * 6)):
        y, best = 264.500 + i * 65.5, i == 1
        ink = "#FFFFFF" if best else INK
        b.add(rect(128, y, 666, 56, GREEN if best else PALE, GREEN if best else EDGE) + text(146, y + 34, i + 1, 18, 700, "#FFFFFF" if best else GREEN)
              + "".join(coin(207 + j * 52, y + 28, v, 19, 17) for j, v in enumerate(combo))
              + text(512, y + 33, " + ".join(map(str, combo)), 15, 500, "#FFFFFF" if best else GREY) + text(777, y + 34, f"{len(combo)} coins", 18.5, 700, ink, "end"))
    b.add(text(817, 364, "Best", 18.5, 700, GREEN) + text(868, 363, "fewest coins of all four", 16, 500, GREY))
    b.add(text(817, 445, "Always right, but the list explodes.\nFor Rs 125 with 11 notes and coins it\ntook 82 ms. DP took 0.08 ms.", 16.5))
    b.add(text(128, 562, "Exhaustive:   3 + 3  =  2 coins", 22, 700, GREEN))


def complexity(b: Build) -> None:
    b.add(text(128, 113, "Complexity", 43, 700) + text(128, 147, "k = number of coin types,  A = the amount", 16.5, 500, GREY))
    info = (("Take the largest coin that fits. Repeat.", "O(k log k)", "O(k)", "Fast. Optimal only for canonical coin systems."),
            ("Solve every amount from 1 up to A, reusing\nthe smaller answers.", "O(kA)", "O(A)", "Always right."),
            ("Same idea from the top: ask about A minus\neach coin, and remember every answer.", "O(kA)", "O(A) + stack", "Always right. Recursion can get very deep."),
            ("Try every combination of coins.", "Exponential in k", "O(A)", "Always right, tiny inputs only. Our test referee."))
    for i, (what, time, space, verdict) in enumerate(info):
        x, y = CARDS[i][0] + 79, CARDS[i][1]
        b.add(card(i, 46) + text(x, y + 71, what, 15.5) + text(x, y + 129, "Time", 15, 500, GREY) + text(x + 169, y + 129, "Space", 15, 500, GREY)
              + text(x, y + 147, time, 17, 700) + text(x + 169, y + 147, space, 17, 700)
              + text(x, y + 172, verdict, 14, 600 if i == 0 else 500, GREEN if i == 0 else GREY), i)


def power(x, y, exp, anchor="middle") -> str:
    small = f'<tspan font-size="10" dy="-6">{exp}</tspan>'
    return f'<text x="{x}" y="{y}" font-size="14.500" font-weight="500" fill="{INK}" text-anchor="{anchor}">10{small}</text>'


def speed(b: Build) -> None:
    b.add(text(128, 80, "Experiment 1 · PKR with Rs 75, A up to 1,000,000", 22, 700, GREEN) + text(128, 131, "Greedy stays flat.\nDP and memo grow\nwith A.", 37, 700, lead=1.03))
    sx = lambda a: 613 + (log10(a) - 2) * 91  # noqa: E731
    sy = lambda ms: 324 - log10(ms) * 47  # noqa: E731
    chart = line(592, 156, 592, 408, GREY, 1) + line(592, 408, 1048, 408, GREY, 1)
    for e in range(2, 7):
        chart += line(sx(10**e), 156, sx(10**e), 408, "#EDF0EE", 1) + power(sx(10**e), 428, e)
    for e in range(-1, 4):
        chart += line(592, sy(10**e), 1048, sy(10**e), "#EDF0EE", 1) + power(585, sy(10**e) + 5, e, "end")
    chart += text(820, 450, "Amount A (rupees, log scale)", 14.5, 500, INK, "middle")
    chart += text(0, 0, "Median time (ms, log scale)", 14.5, 500, INK, "middle", 'transform="translate(550 282) rotate(-90)"')
    data = [r for r in rows("data/e1_runtime_vs_amount.csv") if r["system"] == "PKR with Rs 75" and r["status"] == "ok"]
    for name, label, colour, dash in (("greedy", "Greedy", "#8D8B8C", ""), ("dp", "Bottom-up DP", GREEN, ""), ("memo", "Memoized", INK, 'stroke-dasharray="9 5"')):
        pts = [(sx(int(r["amount"])), sy(float(r["median_ms"]))) for r in data if r["algorithm"] == name]
        chart += path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts), colour, 2.6, extra=dash) + "".join(circle(x, y, 4.2, colour, "none") for x, y in pts)
        chart += text(pts[-1][0] + 10, pts[-1][1] + 5, label, 14.5, 700, colour)
    r = next(r for r in data if r["algorithm"] == "exhaustive")
    x, y = sx(int(r["amount"])), sy(float(r["median_ms"]))
    chart += path(f"M{x - 5} {y - 5}l10 10m0 -10l-10 10", GOLD, 5) + text(x + 13, y - 4, "Exhaustive\n(gives up after A = 100)", 13, 500, "#8A6A1C")
    b.add(chart + text(529, 489, "Median of 10 runs, Python 3.12, Apple M4. Both axes on log scales.", 12.5, 500, GREY))
    notes = ("10,000 times more A gave about 9,000\ntimes more DP time: the O(kA) line.", "Memo has the same bound but is 1.8 to 3.2\ntimes slower: every step is a function call.",
             "Exhaustive search gives up after A = 100\nwith 11 coin types.")
    for i, note in enumerate(notes):
        y = 280 + i * 96
        b.add(rect(128, y - 10, 7, 7, GREEN, "none", 0) + text(150, y, note, 17.5, 500, GREEN if i == 2 else INK), i)


def canonical(b: Build) -> None:
    b.add(text(128, 80, "Experiment 2 · every amount from 1 to 5,000", 22, 700, GREEN) + text(128, 131, "Greedy is optimal only on canonical systems.", 37, 700))
    left, scale = 249, 4.54
    chart = "".join(line(left + v * scale, 452, left + v * scale, 457, GREY, 1) + text(left + v * scale, 473, v, 14, 500, INK, "middle") for v in range(0, 101, 20))
    for i, r in enumerate(rows("results/table3_greedy_gap.csv")):
        y, pct, stuck = 223 + i * 29.8, float(r["Greedy not optimal (%)"]), r["System"].startswith("{4, 7, 10}")
        chart += line(left, y, 703, y, "#EDF0EE", 1) + text(left - 4, y + 5, "{4, 7, 10} (no Rs 1)" if stuck else r["System"], 14, 500, INK, "end")
        if not pct:
            chart += text(left + 7, y + 4, "0% (canonical)", 12.5, 500, GREY)
            continue
        chart += rect(left, y - 9.5, pct * scale, 19, "url(#hatch)" if stuck else GREEN, GOLD if stuck else "none", 0)
        chart += text(left + pct * scale + 7, y + 5, f"{pct:.0f}%" + (" no answer" if stuck else ""), 13.5, 700)
    hatch = f'<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#FFFFFF"/><rect width="2" height="6" fill="{GOLD}"/></pattern></defs>'
    b.add(hatch + chart + line(left, 202, left, 452, GREY, 1) + line(left, 452, 703, 452, GREY, 1)
          + text(476, 495, "Amounts 1 to 5,000 where greedy is not optimal (%)", 14, 500, INK, "middle"))
    b.add(text(772, 217, "Canonical", 20, 700, GREEN) + text(772, 242, "Greedy is optimal for every amount.\nRupees, US coins and powers of 2.", 16.5)
          + text(772, 305, "Non-canonical", 20, 700) + text(772, 330, "Greedy fails for at least one amount. Add\nthe Rs 75 note and it is wrong 12% of the\ntime, always by one note.", 16.5))
    tiles = text(772, 418, "Canonical systems out of 500 random ones", 15, 500, GREY)
    for i, r in enumerate(rows("results/table4_random_systems_canonical.csv")[:4]):
        x = 772 + i * 78
        tiles += rect(x, 430, 71, 76) + mid(x + 35.5, 454, r["Canonical"], 28, 700, GREEN) + text(x + 35.5, 492, f"{r['k']} coins", 13.5, 500, GREY, "middle")
    b.add(tiles, 1)


def case_study(b: Build) -> None:
    b.add(rect(X0, Y0, 361.500, H, PALE, "none", 0) + text(117, 80, "Case study", 22, 700, GREEN))
    stats = (("1,141", "real cash bills from Khaapa, October\n5 to 29"), ("3,097", "notes with standard rupees.\nCanonical: greedy is optimal."), ("2,896", "notes if Rs 75 is added and\nchange is optimal. Non-canonical."))
    for i, (n, what) in enumerate(stats):
        y = 157 + i * 141
        b.add(text(117, y, n, 54, 700, GREEN if i == 2 else INK) + text(117, y + 31, what, 16), i)
    receipt = path("M778 337h136v203l-12 -9 -11 9 -12 -9 -11 9 -11 -9 -11 9 -12 -9 -11 9 -11 -9 -11 9 -12 -9 -11 9z", GREEN, 2, "#FFFFFF")
    for y, w, c, sw in ((364, 58, GREEN, 9), (393, 101, "#7CC79B", 6), (419, 101, "#7CC79B", 6), (444, 79, "#7CC79B", 6), (469, 101, "#7CC79B", 6), (502, 89, COIN, 13)):
        receipt += line(799, y, 799 + w, y, c, sw, 'stroke-linecap="round"')
    b.add(text(478, 124, "Paying real bills with the fewest notes", 34, 700)
          + text(478, 232, "Each bill total is the amount A.\nThe notes in circulation are the coins D.\nThe answer is the fewest notes for that bill.", 19)
          + receipt + banknote(982, 404, 128, 64, 12, GREEN, "#7CC79B", COIN, GREEN, "#7CC79B") + coin_stack(987, 486, 45, 5), 0, 1)
    if b.step < 2:
        return
    sy = lambda n: 494 - n * 36.6  # noqa: E731
    chart = line(529, 220, 529, 494, GREY, 1) + line(529, 494, 1069, 494, GREY, 1)
    chart += "".join(line(525, sy(n), 529, sy(n), GREY, 1) + text(521, sy(n) + 6, n, 16, 500, INK, "end") for n in range(8))
    chart += text(0, 0, "Notes handed over", 15, 500, INK, "middle", 'transform="translate(502 357) rotate(-90)"')
    chart += rect(538, 232, 21, 7, GOLD, "none", 0) + text(567, 240, "Greedy", 12, 500) + rect(621, 232, 21, 7, GREEN, "none", 0) + text(650, 240, "Optimal (DP)", 12, 500)
    bills = rows("results/table6_case_study_greedy_failures.csv")
    for i, r in enumerate(bills):
        x = 573.500 + i * 50.2
        g, d = int(r["Greedy with Rs 75"].split()[0]), int(r["Optimal with Rs 75"].split()[0])
        chart += rect(x - 19.5, sy(g), 19, 494 - sy(g), GOLD, "none", 0) + rect(x + .5, sy(d), 19, 494 - sy(d), GREEN, "none", 0) + text(x, 515, f"Rs {r['Bill (Rs)']}", 12.5, 500, INK, "middle")
    b.add(text(478, 124, "But a greedy cashier gives 16 extra\nnotes.", 34, 700, lead=1.08) + chart
          + text(478, 547, f"The {len(bills)} bill amounts where greedy loses once Rs 75 exists. Checked against DP for every amount Rs 1 to 5,000.", 12.3, 500, GREY), 2)


def conclusion(b: Build) -> None:
    b.add(heading("Conclusion", "Check the coin system once. Then pick.") + rect(128, 180, 949, 382))
    lines = (("Canonical system, like standard rupees", "Greedy. Instant and provably optimal. Check the system once with --check-greedy."),
             ("Non-canonical system, like rupees with Rs 75", "Bottom-up DP. Always optimal: 0.66 s at A = 1,000,000 in Python."),
             ("Memoized recursion", "Same answers, but 1.8 to 3.2 times slower and up to A calls deep."),
             ("Exhaustive search", "Testing only. It is exponential in the number of coin types."))
    for i, (head, body) in enumerate(lines):
        y = 224 + i * 90.300
        b.add(text(161, y + 14, f"0{i + 1}", 39, 700, GREEN) + text(264, y - 2, head, 19.5, 700) + text(264, y + 23, body, 16)
              + circle(1022, y + 2, 23, "#DDF0E4", "none") + icon(ALGOS[i][1], 1022, y + 2, 21), i)


def thanks(b: Build) -> None:
    b.add(logo() + text(121, 377, "Thank you", 80, 700) + text(122, 422, "Questions are welcome.", 21, 500, GREY))
    for i, (name, cms, part) in enumerate(MEMBERS):
        b.add(text(122, 497 + i * 35, name, 14.5, 700) + text(300, 497 + i * 35, f"{cms} · {part}", 14, 500, GREY))
    art = circle(897, 325, 152, PALE, "none") + rect(727, 196, 260, 158, GREEN, "none", 14) + path("M780 350v49l54 -49z", "none", 0, GREEN)
    art += mid(857, 278, "?", 118, 700, "#FFFFFF")
    art += path("M985 432l42 36 -8 -42z", COIN_EDGE, 2.4, COIN) + rect(900, 314, 163, 117, COIN, COIN_EDGE, 14, 2.4) + path("M978 427h40l2 5z", COIN, 6, COIN)
    art += "".join(circle(947 + i * 34, 373, 8, "#0A5C2B", "none") for i in range(3))
    art += circle(1048, 213, 7, "#7CC79B", "none") + circle(1071, 258, 4, COIN, "none") + circle(726, 438, 9.500, COIN, "none")
    b.add(art)


# (name in the menu, function or name of a live demo, clicks inside the section)
SECTIONS = [
    ("Title", title, 0), ("The scenario", scenario, 2), ("The cashier's habit", habit, 3), ("The twist", twist, 2),
    ("Four ways to solve it", four_ways, 3), ("Greedy example", greedy_example, 0), ("DP example", dp_example, 3),
    ("Memoized example", memo_example, 0), ("Exhaustive example", exhaustive_example, 0), ("Complexity", complexity, 3),
    ("Experiment 1: speed", speed, 2), ("Experiment 2: canonical systems", canonical, 1), ("Case study", case_study, 2),
    ("Live demo: change maker", "change", 0), ("Live demo: timing race", "timing", 0),
    ("Conclusion", conclusion, 3), ("Thank you", thanks, 0),
]


def render(index: int, step: int, animate: bool = False) -> str:
    name, draw, _ = SECTIONS[index]
    b = Build(step, animate)
    draw(b)
    return svg(b.body, label=name)
