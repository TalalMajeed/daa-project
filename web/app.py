"""Coin Change: the presentation and its two live demos in one Streamlit page.

    pip install -r web/requirements.txt
    cd web && streamlit run app.py

Right arrow or Page Down: next. Left arrow or Page Up: back. Everything is
Python: slides are drawn in slides.py, algorithms run from src/coinchange.
"""

from __future__ import annotations

from itertools import cycle
from math import log10

import streamlit as st

from draw import *  # noqa: F403
from engine import Engine, check
from slides import PKR, PKR75, SECTIONS, render

st.set_page_config("Coin Change · CS-251 Group 08", "🪙", layout="wide", initial_sidebar_state="collapsed")

CSS = """<style>
:root{--w:min(100vw,calc((100dvh - 50px)*1.7778))}
[data-testid=stHeader],[data-testid=stToolbar],[data-testid=stStatusWidget],[data-testid=stDecoration],footer{display:none!important}
.stApp,.stMain{background:#fff;overflow:hidden}
.stMainBlockContainer{padding:0!important;max-width:none!important}
.stMainBlockContainer>[data-testid=stVerticalBlock]{gap:0}
[data-stale=true]{opacity:1!important;transition:none!important}
.st-key-stage{width:var(--w);height:calc(var(--w)*.5625);margin:0 auto;gap:0;overflow:hidden;font-size:calc(var(--w)/68)}
.slide{display:block;width:var(--w);height:auto;font-family:Urbanist,sans-serif}
.st-key-stage [data-testid=stMarkdownContainer]{margin:0!important}
.new{animation:rise .35s ease-out both}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@media(prefers-reduced-motion:reduce){.new{animation:none}}
.st-key-nav{position:fixed;bottom:0;left:0;right:0;height:46px;padding:4px 20px;background:#fff;z-index:5}
.st-key-nav button{min-height:36px;border:0;background:none;color:#5F5D5E}
.st-key-nav button:hover{background:#E8F4EC;color:#0B7A3B}
.st-key-nav kbd,.st-key-nav button [data-testid*=hortcut]{display:none}
.st-key-more_keys{position:absolute;left:-999px;width:1px;height:1px;overflow:hidden}
.st-key-controls{width:calc(var(--w)*.8747);margin:0 auto 0 calc(var(--w)*.0627);gap:calc(var(--w)/100)}
.st-key-controls p,.st-key-controls input,.st-key-controls button{font-size:calc(var(--w)/75)!important}
.st-key-controls label p{color:#5F5D5E}
.st-key-controls button{min-height:calc(var(--w)/33);font-weight:600}
</style>"""

STYLE = {"exhaustive": ("Exhaustive search", GOLD, ""), "memo": ("Memoized recursion", INK, 'stroke-dasharray="9 5"'),
         "dp": ("Bottom-up DP", GREEN, ""), "greedy": ("Greedy", "#8D8B8C", "")}
ss = st.session_state


def show(drawing: str, where=st) -> None:
    where.markdown(drawing, unsafe_allow_html=True)  # st.html would strip the SVG


@st.cache_resource
def engines():
    """Two worker processes, shared out between visitors."""
    return cycle([Engine(), Engine()])


def engine() -> Engine:
    if "engine" not in ss:
        ss.engine = next(engines())
    return ss.engine


# ---------- moving through the deck ----------

def start() -> None:
    if "at" in ss:
        return
    try:
        at = int(st.query_params.get("slide", 1)) - 1
    except ValueError:
        at = 0
    ss.at, ss.step, ss.forward = min(max(at, 0), len(SECTIONS) - 1), 0, False


def go(at: int, step: int = 0, forward: bool = False) -> None:
    ss.at, ss.step, ss.forward, ss.running = at, step, forward, False
    st.query_params["slide"] = at + 1


def forward() -> None:
    if ss.step < SECTIONS[ss.at][2]:
        go(ss.at, ss.step + 1, True)
    elif ss.at + 1 < len(SECTIONS):
        go(ss.at + 1)


def back() -> None:
    if ss.step:
        go(ss.at, ss.step - 1)
    elif ss.at:
        go(ss.at - 1, SECTIONS[ss.at - 1][2])


def navigation() -> None:
    with st.container(key="nav", horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
        st.button("Back", key="back", on_click=back, shortcut="Left", disabled=not (ss.at or ss.step))
        with st.popover(f"{ss.at + 1} / {len(SECTIONS)}   {SECTIONS[ss.at][0]}"):
            for i, (name, _, _) in enumerate(SECTIONS):
                st.button(f"{i + 1}. {name}", key=f"go{i}", on_click=go, args=(i,), type="tertiary")
        st.button("Next", key="next", on_click=forward, shortcut="Right", disabled=ss.at + 1 == len(SECTIONS))
    with st.container(key="more_keys"):  # presentation clickers send Page Up and Page Down
        st.button("Back", key="back2", on_click=back, shortcut="PageUp")
        st.button("Next", key="next2", on_click=forward, shortcut="PageDown", disabled=ss.at + 1 == len(SECTIONS))


# ---------- demo A: change maker ----------

EXAMPLES = {"Rupees with Rs 75": (PKR75, 125), "Standard rupees": (PKR, 125), "{1, 3, 4}": ([1, 3, 4], 6),
            "No coin of 1": ([4, 7, 10], 15)}


def pretty(ms: float) -> str:
    return f"{ms / 1000:.2f} s" if ms >= 1000 else f"{ms:.3f} ms" if ms < 10 else f"{ms:,.0f} ms"


def load_example() -> None:
    if ss.example:
        coins, amount = EXAMPLES[ss.example]
        ss.coins_text, ss.amount_text = ", ".join(map(str, coins)), str(amount)


def own_input() -> None:
    ss.example = None


def listed(used, room=30) -> str:
    out = " + ".join(f"{c}" if q == 1 else f"{q:,} × {c}" for c, q in used)
    return out if len(out) <= room else out[:room - 1].rsplit(" + ", 1)[0] + " + …"


def change_maker() -> None:
    if "coins_text" not in ss:
        ss.example = "Rupees with Rs 75"
        load_example()
    show(svg(text(128, 78, "Live demo · change maker", 22, 700, GREEN) + text(128, 128, "Type the notes and an amount.", 40, 700), h=136, label="Change maker"))
    with st.container(key="controls"):
        a, b, c = st.columns([5, 1.5, 6.5], vertical_alignment="bottom")
        a.text_input("Notes and coins", key="coins_text", on_change=own_input)
        b.text_input("Amount (Rs)", key="amount_text", on_change=own_input)
        c.pills("Examples", list(EXAMPLES), key="example", on_change=load_example)
    y0 = 236
    try:
        coins, amount = [int(p) for p in ss.coins_text.replace(";", ",").split(",") if p.strip()], int(ss.amount_text.replace(",", ""))
        coins = check(coins, amount)
    except ValueError:
        show(svg(rect(128, 250, 949, 70, "#FFF7DD", GOLD) + text(151, 292, "Use up to 20 whole numbers from 1 to 10,000, like 1, 2, 5, 10, and an amount from 0 to 100,000.", 18, 600), y0, 380))
        return
    try:
        runs = engine().call("time_all", coins, amount, ["greedy", "dp", "memo", "exhaustive"], 5 if amount <= 10_000 else 1, 1.0)
        report = engine().call("canonical", coins)
    except TimeoutError:
        show(svg(rect(128, 250, 949, 70, "#FFF7DD", GOLD) + text(151, 292, "That run took too long. Try a smaller amount.", 18, 600), y0, 380))
        return

    best, out = runs["dp"], ""
    # Left: the answer, from the DP
    out += rect(128, 250, 380, 262, GREEN, "none", 8)
    if best["count"] is None:
        out += text(152, 292, f"Rs {amount:,}", 20, 600, "#FFFFFF") + text(152, 350, "Cannot be made\nfrom these notes.", 36, 700, "#FFFFFF")
    else:
        out += text(152, 288, f"Fewest notes for Rs {amount:,}", 19, 600, "#FFFFFF") + text(152, 368, f"{best['count']:,}", 82, 700, "#FFFFFF")
        x, y = 152, 390
        for value, n in best["used"]:  # at most three rows of chips fit
            label = f"Rs {value:,}" + (f" × {n:,}" if n > 1 else "")
            w = 22 + len(label) * 7.6
            if x + w > 496:
                x, y = 152, y + 38
            if y > 470:
                break
            out += rect(x, y, w, 32, "#FFFFFF", "none", 16) + mid(x + w / 2, y + 16, label, 14.5, 700, GREEN)
            x += w + 8
    # Right: all four algorithms on the same input
    out += text(536, 268, "Algorithm", 14.5, 500, GREY) + text(708, 268, "Answer", 14.5, 500, GREY) + text(1077, 268, "Time", 14.5, 500, GREY, "end")
    for i, name in enumerate(("greedy", "dp", "memo", "exhaustive")):
        y, r = 280 + i * 58, runs[name]
        if r is None:
            answer, clock, ok = "Stopped after 1 s", "> 1 s", False
        elif r["count"] is None:
            answer, clock, ok = "No exact change found", pretty(r["ms"]), best["count"] is None
        else:
            answer, clock, ok = f"{r['count']:,} note{'' if r['count'] == 1 else 's'}", pretty(r["ms"]), r["count"] == best["count"]
        out += rect(520, y, 557, 50, PALE if ok else "#FFF7DD", EDGE if ok else GOLD) + text(536, y + 31, STYLE[name][0], 17, 700)
        out += text(708, y + 31, answer, 17, 700, GREEN if ok else "#8A6A1C") + text(1062, y + 31, clock, 16, 600, GREY, "end")
        if r and r["count"]:
            out += text(790 if r["count"] < 1000 else 830, y + 30, listed(r["used"]), 13.5, 500, GREY)
    # Bottom: is this coin system safe for greedy?
    if report["canonical"]:
        head = "Canonical: greedy is always optimal." if report["complete"] else "Greedy matches the optimum so far."
        proof = f"Checked against DP up to Rs {report['upto']:,}" + (", which is enough to prove it." if report["complete"] else ".")
    else:
        head = f"Non-canonical: greedy first fails at Rs {report['at']:,}."
        proof = f"Greedy {'gets stuck' if report['greedy'] is None else 'uses ' + str(report['greedy']) + ' notes'}, the best is {report['best']}."
    good = report["canonical"]
    out += rect(128, 528, 949, 62, PALE if good else "#FFF7DD", EDGE if good else GOLD) + rect(128, 528, 6, 62, GREEN if good else GOLD, "none", 0)
    out += text(152, 566, head, 20, 700) + text(1058, 565, proof, 16, 500, GREY, "end")
    show(svg(out, y0, 380, "Result"))


# ---------- demo B: timing race ----------

AMOUNTS = [*range(0, 3000, 100), *range(3000, 20_000, 1000), *range(20_000, 100_001, 5000)]
SYSTEMS = {"{1, 50, 75, 100}": [1, 50, 75, 100], "{1, 3, 4}": [1, 3, 4], "Rupees with Rs 75": PKR75}
LIMIT = 1.0


def new_race() -> None:
    ss.race = {"next": 0, "points": {n: [] for n in STYLE}, "stopped": []}


def press_start() -> None:
    if ss.race["next"] >= len(AMOUNTS):
        new_race()
    ss.running = True


def press_stop() -> None:
    ss.running = False


def change_system() -> None:
    ss.running = False
    new_race()


def race_chart() -> str:
    race, log = ss.race, ss.log_axis
    pts, done = race["points"], race["next"] >= len(AMOUNTS)
    reached = AMOUNTS[max(race["next"] - 1, 0)]
    xmax = min(AMOUNTS[-1], max(1000, reached * 1.05))
    top = max((ms for p in pts.values() for _, ms in p), default=0.1)
    left, right, y_top, y_bot = 200, 760, 250, 530
    sx = lambda a: left + a / xmax * (right - left)  # noqa: E731
    if log:
        hi = max(1, int(log10(max(top, 1) * 1.5)) + 1)
        sy = lambda ms: y_bot - (log10(max(ms, .001)) + 3) / (hi + 3) * (y_bot - y_top)  # noqa: E731
        ticks = [10.0**e for e in range(-3, hi + 1)]
    else:
        unit = 10 ** int(log10(max(top, .1)) - (top < 1))
        step = next(unit * m for m in (.1, .2, .5, 1, 2, 5, 10) if top / (unit * m) <= 6)
        ceiling = top * 1.08
        sy = lambda ms: y_bot - ms / ceiling * (y_bot - y_top)  # noqa: E731
        ticks = [i * step for i in range(int(ceiling / step) + 1)]
    out = ""
    for t in ticks:
        out += line(left, sy(t), right, sy(t), "#E6EBEE", 1) + text(left - 8, sy(t) + 5, f"{t:,g}", 14, 500, INK, "end")
    gap = next(g for g in (200, 500, 1000, 2000, 5000, 10_000, 20_000) if xmax / g <= 6)
    for a in range(0, int(xmax) + 1, gap):
        out += line(sx(a), y_top, sx(a), y_bot, "#F0F3F1", 1) + text(sx(a), y_bot + 20, f"{a:,}", 14, 500, INK, "middle")
    out += line(left, y_top, left, y_bot, GREY, 1.2) + line(left, y_bot, right, y_bot, GREY, 1.2)
    out += text((left + right) / 2, y_bot + 42, "Amount A", 15, 600, INK, "middle")
    out += text(0, 0, f"Time (ms, {'log' if log else 'linear'} scale)", 15, 600, INK, "middle", f'transform="translate(138 {(y_top + y_bot) / 2}) rotate(-90)"')
    greedy_ms = pts["greedy"][-1][1] if pts["greedy"] else None
    for i, (name, (label, colour, dash)) in enumerate(STYLE.items()):
        p, y = pts[name], 246 + i * 80
        if p:
            out += path("M" + "L".join(f"{sx(a):.1f} {sy(ms):.1f}" for a, ms in p), colour, 3, extra=dash + ' stroke-linejoin="round"')
        out += rect(790, y, 287, 72) + line(806, y + 21, 832, y + 21, colour, 4, dash) + text(842, y + 27, label, 16.5, 700)
        if name in race["stopped"]:
            if p:
                x, yy = sx(p[-1][0]), sy(p[-1][1])
                out += path(f"M{x - 6} {yy - 6}l12 12m0 -12l-12 12", colour, 5)
            out += text(806, y + 58, "Stopped", 25, 700) + text(1062, y + 57, f"after A = {p[-1][0]:,}" if p else "", 14.5, 500, GREY, "end")
        elif p:
            out += text(806, y + 58, pretty(p[-1][1]), 25, 700)
            if name != "greedy":
                out += text(1062, y + 57, f"{p[-1][1] / greedy_ms:,.0f}x greedy", 14.5, 500, GREY, "end")
    if done and "exhaustive" in race["stopped"]:
        status = f"Exhaustive search passed {LIMIT:g} s and stopped. DP reached A = {AMOUNTS[-1]:,} in {pretty(pts['dp'][-1][1])}."
    elif race["next"] == 0:
        status = "Press Start. Every point is timed on the server as it is drawn."
    else:
        status = f"A = {reached:,} of {AMOUNTS[-1]:,}" + ("" if ss.get("running") or done else "  (stopped)")
    return svg(out + text(128, 604, status, 17, 600), 236, 383.8, "Live timing chart")


def timing_race() -> None:
    if "race" not in ss:
        new_race()
    show(svg(text(128, 78, "Live demo · timing race", 22, 700, GREEN) + text(128, 128, "Same amount, four very different times.", 40, 700), h=136, label="Timing race"))
    with st.container(key="controls"):
        a, b, c, d = st.columns([6, 2.6, 1.7, 1.7], vertical_alignment="bottom")
        a.pills("Notes and coins", list(SYSTEMS), default="{1, 50, 75, 100}", required=True, key="system", on_change=change_system)
        b.toggle("Log time axis", value=True, key="log_axis")
        running = ss.get("running", False)
        c.button("Start", key="start", on_click=press_start, type="secondary" if running else "primary", width="stretch", disabled=running)
        d.button("Stop", key="stop", on_click=press_stop, type="primary" if running else "secondary", width="stretch", disabled=not running)
    chart = st.empty()
    show(race_chart(), chart)
    race = ss.race
    while ss.get("running") and race["next"] < len(AMOUNTS):
        amount = AMOUNTS[race["next"]]
        names = [n for n in STYLE if n not in race["stopped"]]
        try:
            result = engine().call("time_all", SYSTEMS[ss.system], amount, names, 7 if amount < 3000 else 3, LIMIT)
        except TimeoutError:
            break
        for name, r in result.items():
            if r is None:
                race["stopped"].append(name)
            else:
                race["points"][name].append((amount, r["ms"]))
        race["next"] += 1
        show(race_chart(), chart)
    if ss.get("running"):
        ss.running = False
        st.rerun()


# ---------- page ----------

start()
st.html(CSS)
navigation()  # drawn first, so Back and Next work while the race is running
with st.container(key="stage"):
    kind = SECTIONS[ss.at][1]
    if kind == "change":
        change_maker()
    elif kind == "timing":
        timing_race()
    else:
        show(render(ss.at, ss.step, ss.forward))
