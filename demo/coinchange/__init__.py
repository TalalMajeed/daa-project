"""Coin change (CS-251 Topic T8, Group 08): greedy, DP, memoized and exhaustive search."""

from .canonical import CanonicalReport, find_counterexample
from .common import Result, validate
from .dp import dp_table, dynamic
from .exhaustive import ExhaustiveTimeout, exhaustive
from .greedy import greedy
from .memo import memoized

# Name used on the command line -> function. All share the signature f(coins, amount).
ALGORITHMS = {
    "greedy": greedy,
    "dp": dynamic,
    "memo": memoized,
    "exhaustive": exhaustive,
}

__all__ = [
    "ALGORITHMS",
    "CanonicalReport",
    "ExhaustiveTimeout",
    "Result",
    "dp_table",
    "dynamic",
    "exhaustive",
    "find_counterexample",
    "greedy",
    "memoized",
    "validate",
]
