"""Tests for the strictness of ``Color`` hex parsing.

``int(text, 16)`` accepts more than hex digits: a sign, surrounding spaces and any
Unicode decimal digit. Parsing each channel with it let those through, so a value
that is not a color became one (issue #36, found comparing with the SDK's parser).
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from tempest_core import Color


@pytest.mark.parametrize(
    "value",
    ["#+1+1+1", "# 1 1 1", "#\uff11\uff12\uff13", "#1_11_1", "#ggg", "#ffff", ""],
)
def test_non_hex_is_refused(value: str) -> None:
    with pytest.raises(ValueError, match="invalid hex color"):
        Color.from_hex(value)
    with pytest.raises(ValidationError, match="invalid hex color"):
        Color.model_validate(value)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("#abc", (170, 187, 204, 1.0)),
        ("ABC", (170, 187, 204, 1.0)),
        ("#0b3d91", (11, 61, 145, 1.0)),
        ("#0B3D9100", (11, 61, 145, 0.0)),
    ],
)
def test_hex_forms_still_parse(
    value: str, expected: tuple[int, int, int, float]
) -> None:
    color = Color.from_hex(value)
    assert (color.r, color.g, color.b, color.a) == expected
