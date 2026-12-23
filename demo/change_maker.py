"""Demo A: type the notes you have and an amount, get the fewest notes that make it.

    python demo/change_maker.py

    Denominations: 1, 2, 5, 10, 20, 50, 75, 100
    Amount to make: 125

The answer comes from the project's bottom-up DP, so it is always optimal.
Greedy is run on the same input to show whether a cashier would do as well.
Press Enter on an empty line to quit. Needs no extra libraries.
"""

from __future__ import annotations

import os
import sys

from coinchange import dynamic, greedy, validate

# Presentation colours (green, gold, grey) as 256-colour terminal codes.
COLOUR = sys.stdout.isatty() and "NO_COLOR" not in os.environ
GREEN, GOLD, GREY, BOLD, CHIP = "38;5;29", "38;5;178", "38;5;245", "1", "1;48;5;29;38;5;231"


def paint(text: str, *codes: str) -> str:
    return f"\033[{';'.join(codes)}m{text}\033[0m" if COLOUR else text


def ask_denominations() -> list[int] | None:
    """Read one comma-separated line; None means quit."""
    while True:
        line = input(paint("  Denominations (separated by commas): ", BOLD)).strip()
        if not line:
            return None
        try:
            return validate([int(part) for part in line.split(",") if part.strip()], 0)
        except ValueError:
            print(paint("  Use up to 20 whole numbers above 0, like 1, 2, 5, 10\n", GOLD))


def ask_amount(coins: list[int]) -> int | None:
    while True:
        line = input(paint("  Amount to make: ", BOLD)).strip()
        if not line:
            return None
        try:
            amount = int(line)
            validate(coins, amount)
            return amount
        except ValueError:
            print(paint("  Use a whole number from 0 to 1,000,000\n", GOLD))


def notes(count: int) -> str:
    return f"{count:,} note" + ("" if count == 1 else "s")


def show(coins: list[int], amount: int) -> None:
    best, quick = dynamic(coins, amount), greedy(coins, amount)
    print()
    if not best.feasible:
        print(paint(f"  Rs {amount:,} cannot be made from these notes.\n", BOLD, GOLD))
        return

    print(paint(f"  Rs {amount:,} with the fewest notes", BOLD, GREEN))
    print(paint(f"  {'Note':<12}{'How many':>10}{'Total':>16}", GREY))
    for value, count in best.used.items():
        chip = f" Rs {value} "
        print(f"  {paint(chip, CHIP)}{' ' * (12 - len(chip))}{count:>10,}{f'Rs {value * count:,}':>16}")
    print(paint(f"  {'All':<12}{best.count:>10,}{f'Rs {best.total():,}':>16}", BOLD))

    print()
    if not quick.feasible:
        print(paint("  Greedy gets stuck here and finds no exact change.", GOLD))
    elif quick.count == best.count:
        print(paint(f"  Greedy also needs {notes(quick.count)} for this amount.", GREY))
    else:
        used = ", ".join(f"{c} x{q}" for c, q in quick.used.items())
        print(paint(f"  Greedy needs {notes(quick.count)}: {used}", GOLD))
        print(paint("  So this is a non-canonical system.", GOLD))
    print()


def main() -> None:
    print()
    print(paint("  CS-251 · Group 08", GREEN))
    print(paint("  Coin Change", BOLD))
    print(paint("  Press Enter on an empty line to quit.\n", GREY))
    try:
        while (coins := ask_denominations()) and (amount := ask_amount(coins)) is not None:
            show(coins, amount)
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
