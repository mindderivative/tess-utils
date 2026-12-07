"""Seeded property tests: what must hold for every input, not for chosen examples."""

import random

import pytest

from tess_utils import (
    decode_image,
    decode_image_file,
    expand_radius,
    expand_sides,
    parse_color,
    to_tre_order,
    to_tre_word,
)


def _rng(seed: int) -> random.Random:
    return random.Random(seed)


def test_hex_colors_round_trip_and_stay_in_range() -> None:
    rng = _rng(1)
    for _ in range(500):
        channels = [rng.randrange(256) for _ in range(4)]
        text = "#" + "".join(f"{c:02x}" for c in channels)
        assert parse_color(text) == tuple(channels)
        assert parse_color(text.upper()) == tuple(channels)
        assert parse_color(f"  {text}\n") == tuple(channels)


def test_any_color_function_gives_four_channels_0_to_255() -> None:
    rng = _rng(2)
    funcs = ["rgb", "rgba", "hsl", "hsla", "hwb", "lab", "lch", "oklab", "oklch"]
    for _ in range(1000):
        args = " ".join(f"{rng.uniform(-500, 500):.3f}" for _ in range(3))
        alpha = f" / {rng.uniform(-2, 3):.3f}" if rng.random() < 0.5 else ""
        try:
            result = parse_color(f"{rng.choice(funcs)}({args}{alpha})")
        except ValueError:
            continue
        assert len(result) == 4
        assert all(type(c) is int and 0 <= c <= 255 for c in result)


def test_expand_sides_one_number_and_four_numbers_agree() -> None:
    rng = _rng(3)
    for _ in range(300):
        n = rng.uniform(-1000, 1000)
        assert expand_sides(n) == expand_sides([n] * 4) == (n, n, n, n)
        quad = [rng.uniform(-1000, 1000) for _ in range(4)]
        assert expand_sides(quad) == tuple(quad)
        named = dict(zip(["Left", "TOP", "right", "Bottom"], quad, strict=True))
        assert expand_sides(named) == tuple(quad)


def test_to_tre_order_four_applications_are_the_identity() -> None:
    rng = _rng(4)
    for _ in range(100):
        sides = tuple(rng.uniform(-9, 9) for _ in range(4))
        once = to_tre_order(sides)  # type: ignore[arg-type]
        assert once == (sides[1], sides[2], sides[3], sides[0])
        result = sides
        for _ in range(4):
            result = to_tre_order(result)  # type: ignore[arg-type]
        assert result == sides


def test_expand_radius_is_never_negative_or_nan() -> None:
    rng = _rng(5)
    for _ in range(300):
        value = rng.uniform(-50, 50)
        if value < 0:
            with pytest.raises(ValueError, match="negative"):
                expand_radius(value)
        else:
            assert expand_radius(value) == (value,) * 4


def test_to_tre_word_lowercases_and_is_idempotent() -> None:
    rng = _rng(6)
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    for _ in range(300):
        word = rng.choice(alphabet[:52]) + "".join(
            rng.choice(alphabet) for _ in range(rng.randrange(8))
        )
        out = to_tre_word(word)
        assert out == word.lower()
        assert to_tre_word(out) == out


def test_random_bytes_are_never_an_image() -> None:
    rng = _rng(7)
    for _ in range(200):
        data = bytes(rng.randrange(256) for _ in range(rng.randrange(1, 200)))
        with pytest.raises(ValueError):
            decode_image(data)


def test_odd_image_paths_are_a_value_error_or_an_oserror() -> None:
    for path in ["", "\x00", "no/such/file.png", "/", "a" * 5000]:
        with pytest.raises((ValueError, OSError)):
            decode_image_file(path)
