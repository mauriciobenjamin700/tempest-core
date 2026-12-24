"""Typed, web-like inline style model.

This module borrows the *vocabulary* of CSS (flexbox, box model, typography)
expressed as validated Pydantic objects, while deliberately dropping the CSS
*machine*: there are no selectors, no specificity and no implicit cascade.
Every style is explicit, validated and predictable.

The same ``Style`` object is later translated by two leaf renderers
(``Style -> Qt`` and ``Style -> Compose``); keeping it backend-agnostic here is
what allows the desktop simulator to stay honest against the device.
"""

from __future__ import annotations

from enum import IntEnum, StrEnum
from string import hexdigits

from pydantic import ConfigDict, Field, model_validator

from tempest_core._model import _CoreModel

__all__ = [
    "FlexDirection",
    "FlexWrap",
    "JustifyContent",
    "AlignItems",
    "TextAlign",
    "FontWeight",
    "FontStyle",
    "TextDecoration",
    "TextOverflow",
    "GradientDirection",
    "Curve",
    "Position",
    "StackAlign",
    "Variant",
    "FieldVariant",
    "CardVariant",
    "BadgeVariant",
    "AlertVariant",
    "Size",
    "ComponentState",
    "Color",
    "Edge",
    "Border",
    "SideBorder",
    "Corners",
    "Shadow",
    "GradientStop",
    "Gradient",
    "Transition",
    "Style",
]


class FlexDirection(StrEnum):
    """Main-axis direction of a flex container (``flex-direction``).

    Picks which axis is the *main* axis along which children are laid out;
    the perpendicular axis becomes the *cross* axis used by
    :class:`AlignItems`.

    Attributes:
        ROW: Lay children out horizontally, left to right; the main axis is
            horizontal and the cross axis vertical.
        COLUMN: Lay children out vertically, top to bottom; the main axis is
            vertical and the cross axis horizontal.
    """

    ROW = "row"
    COLUMN = "column"


class FlexWrap(StrEnum):
    """Whether a flex container wraps its children onto new lines (``flex-wrap``).

    ``NOWRAP`` keeps every child on a single line (the flex default), while
    ``WRAP`` lets children flow onto subsequent lines once the current one fills
    and ``WRAP_REVERSE`` does the same with the cross-axis order reversed. Only
    flow-capable containers (a :class:`~tempestroid.widgets.Wrap`) react to it;
    the Compose translator lowers it into the spec, while the Qt translator
    realizes wrapping imperatively in its flow-layout widget (see the conformance
    suite).

    Attributes:
        NOWRAP: Keep every child on a single main-axis line, shrinking or
            overflowing rather than wrapping (the flex default).
        WRAP: Allow children to flow onto additional lines once the current
            line is full, stacking lines in the cross-axis direction.
        WRAP_REVERSE: Wrap like :attr:`WRAP`, but stack the new lines in the
            reverse cross-axis order (new lines appear before earlier ones).
    """

    NOWRAP = "nowrap"
    WRAP = "wrap"
    WRAP_REVERSE = "wrap-reverse"


class JustifyContent(StrEnum):
    """Distribution of children along the main axis (``justify-content``).

    Controls how any free space on the main axis is allocated before,
    between and after the children.

    Attributes:
        START: Pack children at the start of the main axis; free space sits
            after the last child.
        END: Pack children at the end of the main axis; free space sits
            before the first child.
        CENTER: Pack children together and center them on the main axis;
            equal free space at both ends.
        SPACE_BETWEEN: Spread children apart with equal space *between* them
            and none at the edges; the first and last touch the edges.
        SPACE_AROUND: Give each child equal space on both sides, so edge
            gaps are half the size of the gaps between children.
        SPACE_EVENLY: Distribute children with equal space everywhere,
            including the two edges (all gaps identical).
    """

    START = "start"
    END = "end"
    CENTER = "center"
    SPACE_BETWEEN = "space-between"
    SPACE_AROUND = "space-around"
    SPACE_EVENLY = "space-evenly"


class AlignItems(StrEnum):
    """Alignment of children along the cross axis (``align-items``).

    Positions children on the axis perpendicular to
    :class:`FlexDirection`'s main axis. Also used per-child via
    :attr:`Style.align_self` to override the container's choice.

    Attributes:
        START: Align children to the start edge of the cross axis (top in a
            row, left in a column).
        END: Align children to the end edge of the cross axis (bottom in a
            row, right in a column).
        CENTER: Center each child on the cross axis.
        STRETCH: Grow children to fill the container's cross-axis extent
            when they have no fixed cross-axis size.
    """

    START = "start"
    END = "end"
    CENTER = "center"
    STRETCH = "stretch"


class TextAlign(StrEnum):
    """Horizontal text alignment (``text-align``).

    Attributes:
        LEFT: Align each line to the left edge of the text box.
        CENTER: Center each line within the text box.
        RIGHT: Align each line to the right edge of the text box.
        JUSTIFY: Stretch inter-word spacing so each line (except the last)
            fills the full width, flush on both edges.
    """

    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"
    JUSTIFY = "justify"


class FontWeight(IntEnum):
    """Common font weights, matching the CSS numeric scale.

    Each member is the CSS/OpenType numeric weight; higher values render
    thicker glyph strokes.

    Attributes:
        THIN: Weight 100 — the thinnest strokes (hairline).
        LIGHT: Weight 300 — lighter than the regular text weight.
        NORMAL: Weight 400 — the default body-text weight (regular).
        MEDIUM: Weight 500 — slightly heavier than regular.
        SEMIBOLD: Weight 600 — between medium and bold.
        BOLD: Weight 700 — the standard bold weight for emphasis.
        BLACK: Weight 900 — the heaviest strokes (extra bold).
    """

    THIN = 100
    LIGHT = 300
    NORMAL = 400
    MEDIUM = 500
    SEMIBOLD = 600
    BOLD = 700
    BLACK = 900


class Curve(StrEnum):
    """Easing curve for an animated transition (CSS ``transition-timing-function``).

    Mirrors the common CSS/Flutter easing presets; the leaf renderer maps each
    onto its native curve (Compose ``Easing``; Qt ``QEasingCurve``). The core's
    own :func:`~tempestroid.animation._apply_curve` also approximates each so the
    simulator/test clock can interpolate without a renderer.

    Attributes:
        LINEAR: Constant speed from start to end, with no acceleration.
        EASE_IN: Start slow and accelerate toward the end.
        EASE_OUT: Start fast and decelerate toward the end.
        EASE_IN_OUT: Accelerate at the start and decelerate at the end
            (symmetric ease).
        EASE: The CSS default — a gentle ease that starts quickly then
            slows, biased differently from ``EASE_IN_OUT``.
        BOUNCE: Overshoot and settle with a bouncing motion near the end,
            like an object dropping onto a surface.
        ELASTIC: Overshoot and oscillate around the target before settling,
            like a spring.
    """

    LINEAR = "linear"
    EASE_IN = "ease-in"
    EASE_OUT = "ease-out"
    EASE_IN_OUT = "ease-in-out"
    EASE = "ease"
    BOUNCE = "bounce"
    ELASTIC = "elastic"


class FontStyle(StrEnum):
    """Font slant (``font-style``).

    Attributes:
        NORMAL: Upright glyphs with no slant (roman).
        ITALIC: Slanted glyphs, using the font's italic/oblique variant.
    """

    NORMAL = "normal"
    ITALIC = "italic"


class TextDecoration(StrEnum):
    """Text line decoration (``text-decoration``).

    Attributes:
        NONE: No decorative line on the text.
        UNDERLINE: Draw a line beneath the text.
        LINE_THROUGH: Draw a line through the middle of the text
            (strikethrough).
    """

    NONE = "none"
    UNDERLINE = "underline"
    LINE_THROUGH = "line-through"


class TextOverflow(StrEnum):
    """How clipped text terminates (``text-overflow`` / Compose ``TextOverflow``).

    Applies when text exceeds its allotted space (e.g. past
    :attr:`Style.max_lines`).

    Attributes:
        CLIP: Cut the overflowing text off sharply at the box edge, with no
            marker.
        ELLIPSIS: Truncate the text and append an ellipsis (``…``) to signal
            that content was cut.
    """

    CLIP = "clip"
    ELLIPSIS = "ellipsis"


class GradientDirection(StrEnum):
    """Direction of a linear gradient's color progression.

    Names the axis and orientation along which the gradient's stops are
    interpolated, from the first stop to the last.

    Attributes:
        TOP_BOTTOM: Progress vertically downward — first stop at the top,
            last at the bottom.
        BOTTOM_TOP: Progress vertically upward — first stop at the bottom,
            last at the top.
        LEFT_RIGHT: Progress horizontally rightward — first stop on the
            left, last on the right.
        RIGHT_LEFT: Progress horizontally leftward — first stop on the
            right, last on the left.
    """

    TOP_BOTTOM = "top-bottom"
    BOTTOM_TOP = "bottom-top"
    LEFT_RIGHT = "left-right"
    RIGHT_LEFT = "right-left"


class Position(StrEnum):
    """Stacking-flow positioning of a child inside a ``Stack`` (``position``).

    ``STATIC`` (the default) lets the child participate in the stack's normal
    overlap flow, aligned by the stack's :attr:`Style.stack_align`. ``ABSOLUTE``
    pulls the child out of that flow and anchors it by its insets
    (:attr:`Style.top`/:attr:`Style.right`/:attr:`Style.bottom`/:attr:`Style.left`),
    modelled on Flutter's ``Positioned`` / CSS ``position: absolute``.

    Attributes:
        STATIC: The default — the child stays in the stack's normal overlap
            flow and is aligned by :attr:`Style.stack_align`.
        ABSOLUTE: Remove the child from the flow and anchor it by its insets
            (:attr:`Style.top`/:attr:`Style.right`/:attr:`Style.bottom`/
            :attr:`Style.left`), overlaid on top of the stack.
    """

    STATIC = "static"
    ABSOLUTE = "absolute"


class StackAlign(StrEnum):
    """Two-axis alignment of a ``Stack``'s non-positioned children.

    Mirrors Compose ``Alignment`` / Flutter ``AlignmentDirectional`` constants:
    a vertical band (top/center/bottom) crossed with a horizontal band
    (start/center/end). Used only by ``Stack`` containers; ordinary flex
    containers keep using single-axis :class:`JustifyContent`/:class:`AlignItems`.

    Each member pairs a vertical band (top/center/bottom) with a horizontal
    band (start/center/end), where *start* is the leading edge (left in
    left-to-right layouts) and *end* the trailing edge.

    Attributes:
        TOP_START: Pin children to the top edge and the leading side.
        TOP_CENTER: Pin children to the top edge, centered horizontally.
        TOP_END: Pin children to the top edge and the trailing side.
        CENTER_START: Center children vertically, on the leading side.
        CENTER: Center children on both axes.
        CENTER_END: Center children vertically, on the trailing side.
        BOTTOM_START: Pin children to the bottom edge and the leading side.
        BOTTOM_CENTER: Pin children to the bottom edge, centered
            horizontally.
        BOTTOM_END: Pin children to the bottom edge and the trailing side.
    """

    TOP_START = "top-start"
    TOP_CENTER = "top-center"
    TOP_END = "top-end"
    CENTER_START = "center-start"
    CENTER = "center"
    CENTER_END = "center-end"
    BOTTOM_START = "bottom-start"
    BOTTOM_CENTER = "bottom-center"
    BOTTOM_END = "bottom-end"


class Variant(StrEnum):
    """The visual variant of a styled component (Chakra-style ``variant``).

    Picks the emphasis/treatment a component renders with, mapped to a Material 3
    container/outline/text treatment by the H1 variant resolver
    (:func:`~tempest_core.variants.resolve_variant`). The ``color_scheme`` then
    chooses *which* color family the treatment paints with.

    Attributes:
        SOLID: A filled treatment — the role color as the background with its
            legible ``on_*`` content (M3 *filled* button).
        OUTLINE: A transparent background with the role color as both the
            content and a same-color border (M3 *outlined* button).
        GHOST: A transparent background with the role color as the content and
            no border — the lowest-emphasis tappable treatment (M3 *text*
            button without underline).
        LINK: A transparent, inline text treatment — the role color as the
            content with an underline, no padding-heavy hit area styling
            beyond the enforced touch target.
    """

    SOLID = "solid"
    OUTLINE = "outline"
    GHOST = "ghost"
    LINK = "link"


class FieldVariant(StrEnum):
    """The visual variant of a text-input field (Chakra-style ``field_variant``).

    Picks the treatment a value-bearing field (text input, select, masked input,
    autocomplete, …) renders with, mapped to a Material 3 text-field appearance by
    the H2 field resolver (:func:`~tempest_core.variants.resolve_field_variant`).
    Distinct from :class:`Variant` (which is the *button* treatment) because fields
    have their own affordances: a field is never "solid" or "link", and the
    ``color_scheme`` only tints the focus/caret/label, never the resting fill.

    Attributes:
        OUTLINE: A transparent fill with a full same-color outline border and a
            small radius — the M3 *outlined* text field (the default).
        FILLED: A low-emphasis tonal fill (``surface_variant``) with no resting
            border and a small radius — the M3 *filled* text field.
        FLUSHED: A transparent fill with only a bottom border and no radius — a
            minimal, underline-only field (Chakra ``flushed``).
    """

    OUTLINE = "outline"
    FILLED = "filled"
    FLUSHED = "flushed"


class CardVariant(StrEnum):
    """The visual variant of a surface/card (Chakra-style ``variant``).

    Picks the treatment a non-interactive surface (card, panel, container) renders
    with, mapped to a Material 3 surface appearance by the H3 surface resolver
    (:func:`~tempest_core.variants.resolve_surface_variant`). Distinct from
    :class:`Variant` (the *button* treatment) and :class:`FieldVariant` (the
    *text-field* treatment): a surface is non-interactive, so it has no state layer
    — it simply chooses how the box is filled and whether it casts an elevation
    shadow or carries an outline. The ``color_scheme`` then chooses *which* color
    family the surface tints with (``"neutral"`` uses the plain surface roles; a
    role family uses the tonal ``*_container`` roles).

    Attributes:
        ELEVATED: A ``surface`` background that casts a Material 3 elevation
            shadow and carries no border — the default raised card.
        FILLED: A low-emphasis ``surface_variant`` tonal fill with no shadow and
            no border (the M3 *filled* card).
        OUTLINED: A ``surface`` background with a hairline ``outline`` border and
            no shadow (the M3 *outlined* card).
    """

    ELEVATED = "elevated"
    FILLED = "filled"
    OUTLINED = "outlined"


class BadgeVariant(StrEnum):
    """The visual variant of a badge / tag / chip (Chakra-style ``variant``).

    Picks the treatment a small inline status pill (badge, tag, chip) renders
    with, mapped to a Material 3 treatment by the H4 badge resolver
    (:func:`~tempest_core.variants.resolve_badge_variant`). The ``color_scheme``
    then chooses *which* color family the badge tints with. Distinct from
    :class:`Variant` (the *button* treatment): a badge is a compact, pill-shaped
    label, not a tappable action surface.

    Attributes:
        SOLID: A filled treatment — the role color as the background with its
            legible ``on_*`` content (a high-emphasis status pill).
        SUBTLE: A low-emphasis tonal fill — the ``*_container`` role as the
            background with its ``on_*_container`` content (WCAG-AA safe, the
            default subtle badge).
        OUTLINE: A transparent background with the role color as both the content
            and a same-color border (the lowest-emphasis badge).
    """

    SOLID = "solid"
    SUBTLE = "subtle"
    OUTLINE = "outline"


class AlertVariant(StrEnum):
    """The visual variant of an alert / banner (Chakra-style ``variant``).

    Picks the treatment a block-level status surface (alert, banner) renders
    with, mapped to a Material 3 treatment by the H4 alert resolver
    (:func:`~tempest_core.variants.resolve_alert_variant`). The ``color_scheme``
    then chooses *which* status family the alert tints with. An alert is
    non-interactive (no state layer), like a surface.

    Attributes:
        SUBTLE: A low-emphasis tonal fill — the ``*_container`` role as the
            background with its ``on_*_container`` content (WCAG-AA safe, the
            default alert).
        SOLID: A filled treatment — the role color as the background with its
            legible ``on_*`` content (a high-emphasis alert).
        LEFT_ACCENT: A subtle tonal fill with a thick directional border on the
            leading (start) edge in the saturated role color.
        TOP_ACCENT: A subtle tonal fill with a thick directional border on the
            top edge in the saturated role color.
    """

    SUBTLE = "subtle"
    SOLID = "solid"
    LEFT_ACCENT = "left_accent"
    TOP_ACCENT = "top_accent"


class Size(StrEnum):
    """The density size of a styled component (Chakra-style ``size``).

    Picks the padding/typography density the H1 variant resolver
    (:func:`~tempest_core.variants.resolve_variant`) applies. The hit target is
    **always** kept at or above the Material 3 minimum (48dp) regardless of size
    — a smaller ``size`` reduces visual density (padding, font) but never the
    accessible touch area.

    Attributes:
        XS: The most compact density.
        SM: A compact density.
        MD: The default, comfortable density.
        LG: A spacious, high-emphasis density.
    """

    XS = "xs"
    SM = "sm"
    MD = "md"
    LG = "lg"


class ComponentState(StrEnum):
    """The interaction state a component is resolved for (M3 state layers).

    The H1 variant resolver (:func:`~tempest_core.variants.resolve_variant`)
    layers a Material 3 *state layer* over the base style for the non-default
    states: ``HOVER`` and ``PRESSED`` overlay the content color at the M3 state
    opacities, ``FOCUS`` adds a focus indicator, and ``DISABLED`` drops content
    to the M3 disabled opacity. The renderers apply the per-state styles in
    response to real pointer/focus events.

    Attributes:
        DEFAULT: The resting state, with no state layer applied.
        HOVER: The pointer-hover state (M3 hover state layer, ~8% overlay).
        PRESSED: The pressed/active state (M3 pressed state layer, ~12% overlay).
        DISABLED: The disabled state (M3 disabled content/container opacities).
        FOCUS: The keyboard/accessibility focus state (focus indicator + the M3
            focus state layer).
    """

    DEFAULT = "default"
    HOVER = "hover"
    PRESSED = "pressed"
    DISABLED = "disabled"
    FOCUS = "focus"


#: The only characters a hex color is made of. ``int(text, 16)`` alone also takes a
#: sign, surrounding spaces and any Unicode decimal digit.
_HEX_DIGITS: frozenset[str] = frozenset(hexdigits)


class Color(_CoreModel):
    """An RGBA color.

    Construct it directly, from a hex string via :meth:`from_hex`, or by passing
    a hex string anywhere a ``Color`` is expected (a ``before`` validator coerces
    ``str`` into a ``Color``).

    Attributes:
        r: Red channel, 0-255.
        g: Green channel, 0-255.
        b: Blue channel, 0-255.
        a: Alpha channel, 0.0 (transparent) to 1.0 (opaque).

    Methods:
        from_hex: Build a color from a hex string (classmethod).
        rgba: Build a color from explicit channel values (classmethod).
        to_hex: Render the color as ``#RRGGBB`` (or ``#RRGGBBAA`` when translucent).
        to_rgba_string: Render the color as a CSS-style ``rgba(...)`` string.
        with_alpha: Return a copy with a replaced alpha channel.
        blend: Linearly interpolate toward another color by a factor.
        overlay: Composite a translucent color on top of this one (M3 state
            layers).
    """

    model_config = ConfigDict(frozen=True)

    r: int = Field(ge=0, le=255)
    g: int = Field(ge=0, le=255)
    b: int = Field(ge=0, le=255)
    a: float = Field(default=1.0, ge=0.0, le=1.0)

    @model_validator(mode="before")
    @classmethod
    def _coerce_str(cls, value: object) -> object:
        """Coerce a hex string into the channel mapping Pydantic expects.

        Args:
            value: Raw input — either a hex string or an already-shaped mapping.

        Returns:
            A ``dict`` of channels when given a string, otherwise ``value``
            unchanged.
        """
        if isinstance(value, str):
            r, g, b, a = cls._parse_hex(value)
            return {"r": r, "g": g, "b": b, "a": a}
        return value

    @staticmethod
    def _parse_hex(value: str) -> tuple[int, int, int, float]:
        """Parse a ``#RGB``/``#RRGGBB``/``#RRGGBBAA`` string into channels.

        Args:
            value: The hex string, with or without a leading ``#``.

        Returns:
            The ``(r, g, b, a)`` channels — RGB as 0-255 ints, alpha as 0.0-1.0.

        Raises:
            ValueError: If the string is not a valid hex color.
        """
        text = value.lstrip("#")
        if len(text) == 3:
            text = "".join(ch * 2 for ch in text)
        if len(text) not in (6, 8) or not set(text) <= _HEX_DIGITS:
            raise ValueError(f"invalid hex color: {value!r}")
        r = int(text[0:2], 16)
        g = int(text[2:4], 16)
        b = int(text[4:6], 16)
        a = int(text[6:8], 16) / 255 if len(text) == 8 else 1.0
        return r, g, b, a

    @classmethod
    def from_hex(cls, value: str) -> Color:
        """Build a color from a hex string.

        Args:
            value: A ``#RGB``, ``#RRGGBB`` or ``#RRGGBBAA`` string.

        Returns:
            The parsed color.

        Raises:
            ValueError: If the string is not a valid hex color.
        """
        r, g, b, a = cls._parse_hex(value)
        return cls(r=r, g=g, b=b, a=a)

    @classmethod
    def rgba(cls, r: int, g: int, b: int, a: float = 1.0) -> Color:
        """Build a color from explicit channel values.

        Args:
            r: Red channel, 0-255.
            g: Green channel, 0-255.
            b: Blue channel, 0-255.
            a: Alpha channel, 0.0-1.0.

        Returns:
            The constructed color.
        """
        return cls(r=r, g=g, b=b, a=a)

    def to_hex(self) -> str:
        """Render the color as ``#RRGGBB`` (or ``#RRGGBBAA`` when translucent).

        Returns:
            The hex representation.
        """
        base = f"#{self.r:02x}{self.g:02x}{self.b:02x}"
        if self.a < 1.0:
            return f"{base}{round(self.a * 255):02x}"
        return base

    def to_rgba_string(self) -> str:
        """Render the color as a CSS-style ``rgba(...)`` string.

        Returns:
            The ``rgba(r, g, b, a)`` representation.
        """
        return f"rgba({self.r}, {self.g}, {self.b}, {self.a})"

    def with_alpha(self, alpha: float) -> Color:
        """Return a copy of this color with a replaced alpha channel.

        Args:
            alpha: The new alpha, 0.0 (transparent) to 1.0 (opaque). Clamped
                into range.

        Returns:
            A new color with the same RGB channels and the given alpha.
        """
        clamped = min(1.0, max(0.0, alpha))
        return Color(r=self.r, g=self.g, b=self.b, a=clamped)

    def blend(self, other: Color, t: float) -> Color:
        """Linearly interpolate from this color toward ``other`` by ``t``.

        Interpolates every channel — RGB and alpha — by the factor ``t``: at
        ``t=0.0`` the result equals ``self``, at ``t=1.0`` it equals ``other``,
        and intermediate values mix the two proportionally. ``t`` is clamped into
        ``[0.0, 1.0]``.

        Args:
            other: The color to interpolate toward.
            t: The interpolation factor, 0.0 (this color) to 1.0 (``other``).

        Returns:
            The interpolated color.
        """
        factor = min(1.0, max(0.0, t))

        def _mix(a: int, b: int) -> int:
            return round(a + (b - a) * factor)

        return Color(
            r=_mix(self.r, other.r),
            g=_mix(self.g, other.g),
            b=_mix(self.b, other.b),
            a=self.a + (other.a - self.a) * factor,
        )

    def overlay(self, on: Color, opacity: float) -> Color:
        """Alpha-composite this color over ``on`` at a given opacity.

        Computes the *source-over* compositing of ``self`` (taken at ``opacity``)
        on top of the opaque ``on`` color — the operation a Material 3 **state
        layer** uses: a hover layer is the content color overlaid on the
        background at ~8% opacity, pressed at ~12%, etc. The result is opaque
        (the backdrop ``on`` is treated as fully opaque).

        Args:
            on: The backdrop color the state layer sits on (treated as opaque).
            opacity: The state-layer opacity, 0.0 (no change) to 1.0 (fully
                ``self``). Clamped into range.

        Returns:
            The composited, opaque color.
        """
        # ``on`` is the backdrop, ``self`` the layer at ``opacity``: the
        # source-over result is simply a linear blend of the two RGB channels by
        # the layer opacity, kept opaque.
        clamped = min(1.0, max(0.0, opacity))
        layer = self.with_alpha(1.0)
        blended = on.with_alpha(1.0).blend(layer, clamped)
        return blended.with_alpha(1.0)


class Edge(_CoreModel):
    """Per-side spacing in logical pixels (used for padding and margin).

    Attributes:
        top: Spacing on the top side.
        right: Spacing on the right side.
        bottom: Spacing on the bottom side.
        left: Spacing on the left side.

    Methods:
        all: Build an edge with the same spacing on every side (classmethod).
        symmetric: Build an edge with mirrored vertical/horizontal spacing
            (classmethod).
    """

    model_config = ConfigDict(frozen=True)

    top: float = 0.0
    right: float = 0.0
    bottom: float = 0.0
    left: float = 0.0

    @classmethod
    def all(cls, value: float) -> Edge:
        """Build an edge with the same spacing on every side.

        Args:
            value: Spacing applied to all four sides.

        Returns:
            The constructed edge.
        """
        return cls(top=value, right=value, bottom=value, left=value)

    @classmethod
    def symmetric(cls, *, vertical: float = 0.0, horizontal: float = 0.0) -> Edge:
        """Build an edge with mirrored vertical and horizontal spacing.

        Args:
            vertical: Spacing for the top and bottom sides.
            horizontal: Spacing for the left and right sides.

        Returns:
            The constructed edge.
        """
        return cls(top=vertical, bottom=vertical, left=horizontal, right=horizontal)


class Border(_CoreModel):
    """A uniform border (``border-width`` + ``border-color``).

    Applies the same width and color to all four sides. Use it in
    :attr:`Style.border`; reach for :class:`SideBorder` when sides differ.
    Frozen so the reconciler can diff it by value.

    Attributes:
        width: Border thickness in logical pixels (``0.0`` draws no border).
        color: The border color, or ``None`` to defer to the renderer's
            default border color.
    """

    model_config = ConfigDict(frozen=True)

    width: float = 0.0
    color: Color | None = None


class SideBorder(_CoreModel):
    """A per-side border (``border-top``/``border-right``/…).

    Each side is an independent :class:`Border`, or ``None`` to leave that side
    unset. Use it in :attr:`Style.border` instead of a uniform :class:`Border`
    when sides differ (e.g. only a bottom divider).
    """

    model_config = ConfigDict(frozen=True)

    top: Border | None = None
    right: Border | None = None
    bottom: Border | None = None
    left: Border | None = None


class Corners(_CoreModel):
    """Per-corner border radii in logical pixels (``border-*-radius``).

    Use it in :attr:`Style.radius` instead of a single float when corners differ
    (e.g. a sheet rounded only on top).
    """

    model_config = ConfigDict(frozen=True)

    top_left: float = 0.0
    top_right: float = 0.0
    bottom_right: float = 0.0
    bottom_left: float = 0.0


class Shadow(_CoreModel):
    """A drop shadow (``box-shadow``) / Material elevation.

    Compose maps it to elevation; Qt approximates it with a
    ``QGraphicsDropShadowEffect``. Frozen so the reconciler can diff it by value.

    Attributes:
        color: The shadow color (renderer default when ``None``).
        blur: The blur radius in logical pixels.
        offset_x: Horizontal offset in logical pixels.
        offset_y: Vertical offset in logical pixels.
    """

    model_config = ConfigDict(frozen=True)

    color: Color | None = None
    blur: float = Field(default=0.0, ge=0.0)
    offset_x: float = 0.0
    offset_y: float = 0.0


class GradientStop(_CoreModel):
    """One color stop of a :class:`Gradient`.

    Attributes:
        color: The stop's color.
        position: The stop's position along the gradient, 0.0-1.0.
    """

    model_config = ConfigDict(frozen=True)

    color: Color
    position: float = Field(ge=0.0, le=1.0)


class Gradient(_CoreModel):
    """A linear color gradient usable wherever a background color is.

    Attributes:
        stops: The ordered color stops (at least two for a visible gradient).
        direction: The direction the colors progress in.
    """

    model_config = ConfigDict(frozen=True)

    stops: list[GradientStop] = Field(min_length=1)
    direction: GradientDirection = GradientDirection.TOP_BOTTOM


class Transition(_CoreModel):
    """An implicit animation applied when a style's properties change.

    Modelled on CSS ``transition`` / Flutter's implicitly-animated widgets: when
    a node is rebuilt with a different ``Style``, the renderer tweens the changed
    visual properties over ``duration_ms`` using ``curve`` rather than snapping.
    Frozen so the reconciler can diff it by value.

    Attributes:
        duration_ms: Animation duration in milliseconds (must be positive).
        curve: The easing curve to apply.
        delay_ms: Delay before the animation starts, in milliseconds.
    """

    model_config = ConfigDict(frozen=True)

    duration_ms: int = Field(gt=0)
    curve: Curve = Curve.EASE_IN_OUT
    delay_ms: int = Field(default=0, ge=0)


class Style(_CoreModel):
    """An inline, typed style object.

    Every field is optional: ``None`` means "unset", letting the leaf renderer
    fall back to its own default. Styles are frozen; combine them with
    :meth:`merge` to layer overrides without mutation.

    Methods:
        merge: Layer another style on top of this one (returns a new ``Style``).
    """

    model_config = ConfigDict(frozen=True)

    # Flexbox layout.
    direction: FlexDirection | None = None
    justify: JustifyContent | None = None
    align: AlignItems | None = None
    align_self: AlignItems | None = None
    grow: float | None = None
    gap: float | None = None
    flex_wrap: FlexWrap | None = None

    # Box model.
    padding: Edge | None = None
    margin: Edge | None = None
    border: Border | SideBorder | None = None
    radius: float | Corners | None = None

    # Paint.
    background: Color | Gradient | None = None
    color: Color | None = None
    opacity: float | None = Field(default=None, ge=0.0, le=1.0)
    shadow: Shadow | None = None

    # Typography.
    font_family: str | None = None
    font_size: float | None = None
    font_weight: FontWeight | None = None
    font_style: FontStyle | None = None
    text_align: TextAlign | None = None
    text_decoration: TextDecoration | None = None
    letter_spacing: float | None = None
    line_height: float | None = None
    max_lines: int | None = Field(default=None, gt=0)
    text_overflow: TextOverflow | None = None
    #: Multiplier applied to ``font_size`` (``1.0`` is neutral). The Qt
    #: translator scales the emitted ``font-size``; the Compose translator emits
    #: it as ``textScale`` for the device's ``LocalDensity`` to apply.
    text_scale: float | None = Field(default=None, gt=0.0)
    #: Path to a custom font asset relative to the app bundle (e.g.
    #: ``"fonts/Roboto.ttf"``). Both renderers load it (Qt ``QFontDatabase``,
    #: Compose ``FontFamily``) and apply it as the node's font family.
    font_asset: str | None = None

    # Dimensions (logical pixels).
    width: float | None = None
    height: float | None = None
    min_width: float | None = None
    max_width: float | None = None
    min_height: float | None = None
    max_height: float | None = None
    aspect_ratio: float | None = Field(default=None, gt=0.0)

    # Stacking / overlay. ``stack_align`` lives on a ``Stack`` and aligns its
    # non-positioned children; ``position`` + the four insets live on a *child*
    # of a Stack and anchor it absolutely (CSS ``position`` / Flutter
    # ``Positioned``). The leaf renderers realize these imperatively (Qt geometry,
    # Compose ``Box`` alignment/offset), so the pure ``Style → Qt`` translator does
    # not react to them — see the conformance suite.
    stack_align: StackAlign | None = None
    position: Position | None = None
    top: float | None = None
    right: float | None = None
    bottom: float | None = None
    left: float | None = None

    # Animation. Implicitly tween changed visual props on rebuild (Compose maps
    # this to ``animate*AsState``; Qt animation is renderer-imperative, so the
    # ``Style → Qt`` translator does not react to it — see the conformance suite).
    transition: Transition | None = None

    def merge(self, other: Style) -> Style:
        """Layer another style on top of this one.

        Fields explicitly set on ``other`` (i.e. not ``None``) win; everything
        else is inherited from ``self``.

        Args:
            other: The overriding style.

        Returns:
            A new, merged style.
        """
        overrides = other.model_dump(exclude_none=True)
        return self.model_copy(update=overrides)
