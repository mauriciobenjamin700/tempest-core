"""Tests for the public WCAG helpers, ``relative_luminance`` and ``contrast_ratio``.

``tempest-fastapi-sdk`` carried its own copy of the luminance formula. The values
below came from that copy, so the two packages cannot drift apart without this file
failing (issue #36).
"""

from __future__ import annotations

import pytest

from tempest_core import Color, contrast_ratio, relative_luminance

#: ``(color, luminance)`` as ``tempest_fastapi_sdk.utils.color.relative_luminance``
#: returned them in 1.9.0.
SDK_LUMINANCES: list[tuple[str, float]] = [
    ("#000000", 0.0),
    ("#ffffff", 1.0),
    ("#0b3d91", 0.05452968231058704),
    ("#ffd166", 0.6782023770967178),
    ("#777777", 0.184474994500441),
    ("#abc", 0.4844632879252147),
    ("#0a0b0c", 0.003304184574161733),
]


@pytest.mark.parametrize(("color", "expected"), SDK_LUMINANCES)
def test_luminance_matches_the_sdk_copy(color: str, expected: float) -> None:
    assert relative_luminance(Color.from_hex(color)) == pytest.approx(expected)


def test_no_channel_depends_on_which_cutoff_the_formula_uses() -> None:
    """WCAG prints 0.03928 and IEC 61966-2-1 prints 0.04045."""
    assert [v for v in range(256) if 0.03928 < v / 255 <= 0.04045] == []


def test_luminance_ignores_alpha() -> None:
    opaque = Color(r=11, g=61, b=145)
    assert relative_luminance(opaque.with_alpha(0.2)) == relative_luminance(opaque)


def test_contrast_is_symmetric_and_spans_1_to_21() -> None:
    black, white = Color.from_hex("#000"), Color.from_hex("#fff")
    assert contrast_ratio(black, white) == pytest.approx(21.0)
    assert contrast_ratio(white, black) == contrast_ratio(black, white)
    assert contrast_ratio(white, white) == 1.0


def test_contrast_separates_the_aa_boundary_grays() -> None:
    """``#767676`` is the lightest gray that passes AA (4.5:1) on white."""
    white = Color.from_hex("#ffffff")
    assert contrast_ratio(Color.from_hex("#767676"), white) >= 4.5
    assert contrast_ratio(Color.from_hex("#777777"), white) < 4.5
