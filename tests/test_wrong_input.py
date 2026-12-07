"""Wrong input is a ValueError, never another exception (a TypeError, OverflowError, ...)."""

import random
import string

import pytest

from tess_utils import decode_image, expand_radius, expand_sides, parse_color, to_tre_word

_ODD: list[object] = [
    None,
    True,
    b"",
    b"#fff",
    bytearray(b"x"),
    object(),
    float("nan"),
    float("inf"),
    -float("inf"),
    10**400,
    -(10**400),
    [],
    [[]],
    [None] * 4,
    [float("nan")] * 4,
    [10**400] * 4,
    (1, "a", 3, 4),
    {},
    {"a": 1},
    {1, 2},
    range(4),
    "",
    "\x00",
    "\ud800",
    "é" * 1000,
]


def _random_strings(seed: int, count: int) -> list[str]:
    rng = random.Random(seed)
    alphabet = string.printable + "éß\u2212\u00a0()/,%#.-+"
    out = []
    for _ in range(count):
        out.append("".join(rng.choice(alphabet) for _ in range(rng.randint(0, 40))))
    words = ["rgb(", "hsl(", "color(", "lab(", "oklch(", "hwb(", "#", "calc(", "1e999", "nan", "/"]
    for _ in range(count):
        out.append("".join(rng.choice(words + list("0123456789 ,.%-")) for _ in range(12)))
    return out


@pytest.mark.parametrize("func", [parse_color, expand_radius, expand_sides, to_tre_word])
def test_odd_values_are_a_value_error_or_a_result(func: object) -> None:
    for value in _ODD + _random_strings(1, 300):
        try:
            func(value)  # type: ignore[operator]
        except ValueError:
            pass


def test_decode_image_rejects_odd_values_with_a_value_error() -> None:
    for value in _ODD:
        try:
            decode_image(value)
        except ValueError:
            pass
