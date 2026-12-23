"""Demo B: time all four algorithms live while the amount N grows from 0 to 100,000.

    python demo/live_timing.py
    python demo/live_timing.py --coins 1,3,4 --step 20

Every point on the graph is measured at the moment it is drawn; nothing is
loaded from a file. Press Start to begin and Stop to hold; Start carries on from
the same place, and runs it again once it has finished. Exhaustive search cannot
reach N = 100,000: when one run passes --limit seconds, its line ends in a cross
and the other three carry on. The N axis widens as the run goes.

Keys: space = start / stop, L = switch log / linear time axis, R = run again.
"""

from __future__ import annotations

import argparse
import gc
from functools import partial
from pathlib import Path

import matplotlib
from matplotlib.widgets import Button

from coinchange import ALGORITHMS, ExhaustiveTimeout, exhaustive, validate
from coinchange.measure import median_time_ms

GREEN, INK, GREY, GOLD, PALE, EDGE = "#0B7A3B", "#1C191A", "#8D8B8C", "#E0A800", "#E8F4EC", "#6EBD8C"
STYLE = {  # algorithm -> (label, colour, line style)
    "exhaustive": ("Exhaustive search", GOLD, "-"),
    "memo": ("Memoized recursion", INK, "--"),
    "dp": ("Bottom-up DP", GREEN, "-"),
    "greedy": ("Greedy", GREY, "-"),
}
REPEATS = {"greedy": 5, "dp": 5, "memo": 5, "exhaustive": 1}  # median of this many runs


def spread(stop: int, step: int | None) -> list[int]:
    """Amounts to time: every `step`, or by default 30 up to N = 3,000 and then every 1,000."""
    if step:
        return [*range(0, stop, step), stop]
    near = min(stop, 3000)  # small gaps here, where exhaustive search is still running
    return [*range(0, near, max(1, near // 30)), *range(near, stop, 1000), stop]


def pretty(ms: float) -> str:
    if ms >= 1000:
        return f"{ms / 1000:.2f} s"
    return f"{ms:.3f} ms" if ms < 10 else f"{ms:.0f} ms"


class LiveTiming:
    def __init__(self, coins: list[int], stop: int, step: int | None, limit: float) -> None:
        self.coins, self.stop, self.limit = coins, stop, limit
        self.amounts = spread(stop, step)
        self.algorithms = dict(ALGORITHMS, exhaustive=partial(exhaustive, time_limit=limit))
        self.log, self.paused = True, True  # wait for Start
        self.build()
        self.restart()

    def build(self) -> None:
        self.fig = plt.figure(figsize=(14, 7.875), facecolor="white")
        self.fig.canvas.manager.set_window_title("Coin Change: live timing")
        names = ", ".join(map(str, self.coins))
        self.fig.text(0.0625, 0.825, "Same amount, four very different times.", color=INK, fontsize=32, fontweight="bold")
        self.fig.text(0.0625, 0.775, f"Coins {{{names}}}. Each point is timed as it is drawn.", color=GREY, fontsize=15)
        self.status = self.fig.text(0.0625, 0.035, "", color=INK, fontsize=15)
        self.fig.text(0.945, 0.035, "Space: start or stop    L: log or linear    R: run again", color=GREY, fontsize=12, ha="right")

        self.ax = self.fig.add_axes((0.0925, 0.17, 0.575, 0.56))
        self.ax.set_xlabel("Amount N")
        self.ax.xaxis.set_major_formatter("{x:,.0f}")
        self.ax.spines[["top", "right"]].set_visible(False)
        self.ax.grid(True)
        self.lines, self.crosses, self.times, self.ratios = {}, {}, {}, {}
        for i, (name, (label, colour, dash)) in enumerate(STYLE.items()):
            self.lines[name], = self.ax.plot([], [], color=colour, linestyle=dash)
            self.crosses[name], = self.ax.plot([], [], color=colour, marker="X", markersize=14, linestyle="none")
            card = self.fig.add_axes((0.71, 0.605 - 0.15 * i, 0.235, 0.13))
            card.set(xticks=[], yticks=[], xlim=(0, 1), ylim=(0, 1), facecolor=PALE)
            for spine in card.spines.values():
                spine.set_color(EDGE)
            card.plot([0.06, 0.15], [0.77, 0.77], color=colour, linestyle=dash)
            card.text(0.19, 0.77, label, color=INK, fontsize=15, fontweight="bold", va="center")
            self.times[name] = card.text(0.06, 0.32, "", color=INK, fontsize=22, fontweight="bold", va="center")
            self.ratios[name] = card.text(0.94, 0.30, "", color=GREY, fontsize=13, va="center", ha="right")
        self.start_button = self.add_button(0.71, "Start", self.on_start)
        self.stop_button = self.add_button(0.8325, "Stop", self.on_stop)
        self.fig.canvas.mpl_connect("key_press_event", self.on_key)

    def add_button(self, left: float, label: str, action) -> Button:
        button = Button(self.fig.add_axes((left, 0.775, 0.1125, 0.065)), label)
        button.label.set(fontsize=17, fontweight="bold")
        for spine in button.ax.spines.values():
            spine.set_color(EDGE)
        button.on_clicked(action)
        return button

    def show_buttons(self) -> None:
        """Fill the button that can be pressed now in green and fade the other one."""
        for button, active in ((self.start_button, self.paused or self.done), (self.stop_button, not self.paused and not self.done)):
            button.color = button.hovercolor = GREEN if active else PALE
            button.ax.set_facecolor(button.color)
            button.label.set_color("white" if active else GREY)

    def restart(self) -> None:
        self.next = 0
        self.points = {name: ([], []) for name in STYLE}
        self.stopped: set[str] = set()
        for name in STYLE:
            self.crosses[name].set_data([], [])
        self.redraw()

    def measure_next(self) -> None:
        """Time every algorithm at the next amount and add the points to the graph."""
        gc.freeze()  # keep the window's own objects out of the timer's garbage collections
        amount = self.amounts[self.next]
        self.next += 1
        for name in reversed(STYLE):
            if name in self.stopped:
                continue
            try:
                ms, _ = median_time_ms(self.algorithms[name], self.coins, amount, REPEATS[name])
            except ExhaustiveTimeout:
                self.stopped.add(name)
                xs, ys = self.points[name]
                self.crosses[name].set_data(xs[-1:], ys[-1:])
                continue
            self.points[name][0].append(amount)
            self.points[name][1].append(ms)
        self.redraw()

    @property
    def done(self) -> bool:
        return self.next >= len(self.amounts)

    def redraw(self) -> None:
        tops = [max(ys) for _, ys in self.points.values() if ys]
        top = max(tops, default=0.1)
        if self.log:
            self.ax.set_yscale("log")
            self.ax.set_ylim(0.001, max(1.0, top * 2))
        else:
            self.ax.set_yscale("linear")
            self.ax.set_ylim(0, top * 1.08)
        self.ax.yaxis.set_major_formatter("{x:,g}")  # 0.01 and 100 instead of powers of ten
        self.ax.set_ylabel(f"Time (ms, {'log' if self.log else 'linear'} scale)")

        reached = self.amounts[max(self.next - 1, 0)]
        self.ax.set_xlim(0, min(self.stop, max(1000, reached * 1.05)))

        greedy_ms = self.points["greedy"][1]
        for name, (xs, ys) in self.points.items():
            self.lines[name].set_data(xs, ys)
            if name in self.stopped:
                self.times[name].set_text("Stopped")
                self.ratios[name].set_text(f"after N = {xs[-1]:,}" if xs else "")
            elif ys:
                self.times[name].set_text(pretty(ys[-1]))
                self.ratios[name].set_text("" if name == "greedy" else f"{ys[-1] / greedy_ms[-1]:,.0f}x greedy")
            else:
                self.times[name].set_text("")
                self.ratios[name].set_text("")

        if self.done:
            if "exhaustive" in self.stopped:
                text = (f"Exhaustive search passed {self.limit:g} s and stopped. "
                        f"DP reached N = {self.stop:,} in {pretty(self.points['dp'][1][-1])}.")
            else:
                ratio = self.points["exhaustive"][1][-1] / self.points["dp"][1][-1]
                text = f"At N = {self.stop:,}, exhaustive search took {ratio:,.0f} times longer than DP."
        else:
            text = f"N = {reached:,} of {self.stop:,}" + ("  (stopped)" if self.paused else "")
            if self.next == 0 and self.paused:
                text = "Press Start to begin."
        self.status.set_text(text)
        self.show_buttons()
        self.fig.canvas.draw_idle()

    def on_start(self, _event=None) -> None:
        self.paused = False
        if self.done:
            self.restart()
        else:
            self.redraw()

    def on_stop(self, _event=None) -> None:
        if not self.done:
            self.paused = True
            self.redraw()

    def on_key(self, event) -> None:
        if event.key == " ":
            self.on_start() if self.paused or self.done else self.on_stop()
        elif event.key in ("l", "L"):
            self.log = not self.log
            self.redraw()
        elif event.key in ("r", "R"):
            self.paused = False
            self.restart()

    def tick(self) -> None:
        if not self.paused and not self.done:
            self.measure_next()

    def show(self) -> None:
        timer = self.fig.canvas.new_timer(interval=30)
        timer.add_callback(self.tick)
        timer.start()
        plt.show()


def main() -> None:
    parser = argparse.ArgumentParser(description="Live timing of the four coin change algorithms")
    parser.add_argument("--coins", default="1,50,75,100", help="denominations separated by commas (default 1,50,75,100)")
    parser.add_argument("--max", type=int, default=100_000, help="largest amount N (default 100000)")
    parser.add_argument("--step", type=int, help="gap between amounts (default 100 up to N = 3000, then 1000)")
    parser.add_argument("--limit", type=float, default=1.0, help="seconds before exhaustive search is stopped (default 1)")
    parser.add_argument("--save", type=Path, help="run without a window and save the final graph to this image")
    args = parser.parse_args()
    try:
        coins = validate([int(part) for part in args.coins.split(",") if part.strip()], args.max)
    except ValueError as exc:
        parser.error(str(exc))
    if args.max < 1 or (args.step is not None and args.step < 1):
        parser.error("--max and --step must be at least 1")

    global plt
    if args.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Urbanist", "Avenir Next", "Helvetica Neue", "DejaVu Sans"],
        "font.size": 14, "axes.edgecolor": GREY, "axes.labelcolor": INK, "axes.labelsize": 15,
        "xtick.color": INK, "ytick.color": INK, "grid.color": "#E6EBEE", "lines.linewidth": 3,
        "keymap.yscale": [], "keymap.home": [],  # free the L and R keys
    })
    demo = LiveTiming(coins, args.max, args.step, args.limit)
    if args.save:
        while not demo.done:
            demo.measure_next()
        demo.fig.savefig(args.save, dpi=110)
        print(f"saved {args.save}")
    else:
        demo.show()


if __name__ == "__main__":
    main()
