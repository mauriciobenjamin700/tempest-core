# Tempest Core

📚 **Documentation:** [Português (Brasil)](https://mauriciobenjamin700.github.io/tempest-core/)
· [English (US)](https://mauriciobenjamin700.github.io/tempest-core/en/) — bilingual, on GitHub Pages.
Includes an in-depth **[component gallery](https://mauriciobenjamin700.github.io/tempest-core/gallery/buttons/)** — every widget and component with its props, variants, states and nuances.

**Renderer-agnostic UI core** shared across the tempest stack — the engine behind
both [tempestroid](https://github.com/mauriciobenjamin700/tempestroid) (native
renderers: Qt / Compose / Android) and tempestweb (DOM, WASM + server modes).

It is the *one tree, many renderers* core: the IR, the reconciler (`build` /
`diff`), the state model (`App`), the typed style model (`Style`, `Color`, `Edge`),
the widget and component trees, plus the cross-cutting helpers (animation, i18n,
navigation, theme, validators). It carries **no platform-coupled code** — no Qt, no
JNI, no Android, no DOM — so it imports cleanly under CPython, Pyodide and a
headless server. Renderers live in the consumers; this package only produces and
diffs the tree.

```python
from tempest_core import App, Column, Text, Button, Style, build, diff

old = build(Column(children=[Text(content="Count: 0", key="label")]))
new = build(Column(children=[Text(content="Count: 1", key="label")]))
patches = diff(old, new)  # -> [Update(set_props={"content": "Count: 1"})]
```

### Design system (Chakra-style variants → Material 3)

Components take Chakra-ergonomics props (`variant`/`size`/`color_scheme`) and a
`theme`, and resolve a concrete Material 3 `Style` via pure resolvers in
`variants.py` — `resolve_variant` (buttons), `resolve_field_variant` (text
inputs / select / masked / autocomplete / pin), `resolve_selection_variant`
(checkbox / switch), `resolve_slider_variant` (sliders), `resolve_surface_variant`
(cards / surfaces — H3), `resolve_badge_variant` (badges / tags / chips — H4) and
`resolve_alert_variant` (alerts / banners — H4). The interactive resolvers each
ship a `*_states` sibling returning the per-state table (default/hover/pressed/
disabled/focus) the renderers apply on real events; surfaces and alerts are
non-interactive, so there is no state table. The touch target is held ≥ 48dp and
WCAG-AA contrast is preserved. An explicit `style=` is always merged on top.

```python
from tempest_core import Alert, Badge, CardVariant, IconButton, Stat, Tabs, Theme
from tempest_core.components import (
    AppBar,
    Card,
    HStack,
    NavBar,
    SearchBar,
    Surface,
    VStack,
)
from tempest_core.widgets import Input, Spacer, Text
from tempest_core.style import AlertVariant, BadgeVariant, FieldVariant

field = Input(value="", field_variant=FieldVariant.FILLED, color_scheme="primary")
button = IconButton(icon="settings", color_scheme="primary", label="Open settings")

# H3 styled surface & layout kit: cards/surfaces (elevated/filled/outlined) +
# SwiftUI-style stacks with token-step gaps + a flex Spacer.
card = Card(
    variant=CardVariant.OUTLINED,
    color_scheme="primary",
    children=[
        HStack(
            gap="md", children=[Text(content="Title"), Spacer(), Text(content="42")]
        ),
    ],
)

# H4 styled data-display & feedback kit: status families (success/warning/info) +
# badge/tag/chip + alert/banner + stat.
ok = Badge(label="LIVE", variant=BadgeVariant.SUBTLE, color_scheme="success")
note = Alert(
    title="Saved",
    body="Your changes are live.",
    variant=AlertVariant.LEFT_ACCENT,
    color_scheme="success",
)
metric = Stat(label="Active users", value="1.2k", delta="+12%", delta_up=True)

# H5 styled navigation kit: themed bars + an active accent pill / underline tab.
bar = AppBar(title="Inbox", color_scheme="primary", actions=[button])
search = SearchBar(value="", on_change=lambda e: None, color_scheme="primary")
nav = NavBar(items=["Home", "Search", "You"], active=0, on_select=lambda i: None)
tabs = Tabs(tabs=["Overview", "Activity"], active=0, on_select=lambda i: None)

# H6 research kit: metric cards, charts (over the Canvas) and a detection overlay
# for showing an ONNX / ort-vision-sdk result end to end.
from tempest_core import (
    BarChart,
    ChartSeries,
    ConfidenceBadge,
    DetectionBox,
    DetectionOverlay,
    LineChart,
    MetricCard,
)

acc = MetricCard(label="Accuracy", value="92%", delta="+3%", delta_up=True)
conf = ConfidenceBadge(confidence=0.92, label="cat")  # success pill "cat 92%"
chart = LineChart(
    series=[ChartSeries(points=[0.1, 0.4, 0.35, 0.8], color_scheme="primary")]
)
bars = BarChart(values=[3.0, 5.0, 2.0], labels=["a", "b", "c"])
boxed = DetectionOverlay(
    image_src="photo.jpg",
    boxes=[
        DetectionBox(x1=0.1, y1=0.2, x2=0.5, y2=0.6, name="cat", conf=0.93),
    ],
)

# Charts share one theme-derived palette (every color >= 3:1 on the surface,
# WCAG 1.4.11) and one 1/2/5 nice-tick scale.
from tempest_core import AreaChart, PieChart, RadarChart, chart_palette, nice_ticks

area = AreaChart(
    stacked=True,
    labels=["jan", "feb", "mar"],
    series=[ChartSeries(points=[10, 14, 9]), ChartSeries(points=[4, 6, 8])],
)
pie = PieChart(slices=[("organic", 62.0), ("paid", 38.0)], hole=0.5)
radar = RadarChart(
    axes=["power", "speed", "range"], series=[ChartSeries(points=[3, 4, 2])]
)
colors = chart_palette(4)  # series 0..3, same in every chart
ticks = nice_ticks(0.0, 23.1, count=4)  # [0.0, 5.0, 10.0, 15.0, 20.0, 25.0]
```

The H3 surface kit (`CardVariant`, `resolve_surface_variant`, `Surface`,
`StyledContainer`, `HStack`/`VStack`, `Spacer`) realizes Material 3 elevation as a
`Shadow` mapped from the M3 level (`elevation=0..5`) — **no new `Style` field**.
`Card`/`Divider`/`ListTile`/`Accordion`/`Grid` are themed off the tokens, and the
old call sites stay backward-compatible.

The H4 data-display & feedback kit adds three Material 3 status color families —
`success` / `warning` / `info` (new `ColorRole` members + `ColorScheme` fields,
generated from fixed semantic seeds, fully back-compatible) — and two new variant
resolvers/enums (`BadgeVariant`/`resolve_badge_variant`,
`AlertVariant`/`resolve_alert_variant`). New components `Alert`, `Stat`,
`ProgressStepper` and the `Tag` (a static `Chip` preset) join the re-themed
`Badge`/`Banner`/`Avatar`/`EmptyState`/`SegmentedControl`/`Rating`/`Chip`. Because a
saturated status role on white can fail WCAG-AA (e.g. success solid = 3.02), the
subtle status surfaces use the tonal `*_container` / `on_*_container` pairing (AA-
safe). Still **no new `Style` field** — status flows through `color_scheme`.

The H5 navigation kit is a pure **skin pass** over the existing navigation
components — **no new resolver, no new enum, no new `Style` field**. `AppBar` /
`Footer` / `CollapsingAppBar` / `Sidebar` / `Drawer` resolve their bar/panel
surface via `resolve_surface_variant` (variant / color_scheme / elevation);
`NavBar` paints the active item as an accent pill (`resolve_badge_variant`) over a
ghost inactive item (`resolve_variant`); the new **`Tabs`** strip gives the active
tab an underline indicator (a bottom `SideBorder` in the accent role); `SearchBar`
resolves its field via `resolve_field_variant` and its clear button as an
`IconButton`; `Burger` lowers to an `IconButton` (the `menu` icon); `Header` and
`Breadcrumb` migrate to theme roles. Every old call site and explicit `style=`
keeps working.

`Breadcrumb` also takes `BreadcrumbItem(label, href)` crumbs: each renders as an
`<a href>` inside a labelled `<nav>`, the last one marked `aria-current="page"`,
so a server-rendered trail links every step back to its folder. Plain `str`
crumbs + `on_select` keep working on the platforms with events. `unstyled=True`
emits no `style`, so the page's stylesheet (and its dark mode) paints the trail.

The H6 research / data-science kit (`tempest_core/components/research.py`) is the
surface a researcher uses to show an ONNX / [`ort-vision-sdk`](https://github.com/mauriciobenjamin700/ort-vision-sdk)
result end to end — **no new `Style` field, no new resolver, no new `Canvas` draw
command**. `MetricCard` / `StatCard` compose the H3 `Card` around the H4 `Stat`;
`ConfidenceBadge` colors a `Badge` by the `confidence_scheme` traffic-light helper
(`success`/`warning`/`error`); `LineChart` / `BarChart` draw over the E7 `Canvas`
using only the existing command vocabulary (a line is `MoveTo`+`LineTo`+`StrokeCmd`
— there is no `DrawLine`; a bar is `DrawRect`+`FillCmd`; y-tick labels are
right-aligned `DrawText`) and emit a **deterministic** command list;
`DetectionOverlay` stacks an `Image` under a `Canvas` of confidence-colored
bounding boxes (`DetectionBox` is normalized `[0, 1]` `xyxy`, multiplied by the
canvas size at draw time — the engine takes no `ort-vision-sdk` dependency); and
`ResultView` is the image-picker → result flow. `DataTable` gains app-driven sort
(`sort_column`/`on_sort`) + pagination (`page`/`page_size`/`on_page`) and themed
colors; `Calendar`/`Clock` migrate to theme tokens (the default look shifts from
the legacy dark palette to M3 light).

### Component keys are namespaced (0.15.0, breaking)

Events route by key, so a component that named its inner nodes with a fixed key
(`key="seg-0"`) sent the event to the wrong instance the moment a screen held two
of them. Every component now hangs its keys off its own key:

```python
from tempest_core import SegmentedControl

control = SegmentedControl(key="quality", options=[], on_select=lambda i: None)

control.base_key  # "quality" — the root it emits
control.child_key("item-0")  # "quality-item-0" — every inner node

SegmentedControl(options=[], on_select=lambda i: None).base_key  # "segmented"
```

`Component` gained `default_key` (the component's name, used when the caller
passes no `key`), the `base_key` property and the `child_key(suffix)` helper — use
them in your own components too. The inner key *names* changed with it (`seg-1` →
`<key>-item-1`, `dt-next` → `<key>-next`, `card-body` → `<key>-body`), so code
that looks a node up by a literal key needs the new form: full table in the
tutorial ([PT-BR](https://mauriciobenjamin700.github.io/tempest-core/tutorial/keys/)
· [EN-US](https://mauriciobenjamin700.github.io/tempest-core/en/tutorial/keys/)).

### Relative time, in the app's language (0.21.0)

`relative_time` turns a signed delta in seconds (`target - now`) into "há 3
minutos" / "3 minutes ago", resolving the language from the same `Locale` you
hand to `translate`. The core never reads a clock, so it stays deterministic:

```python
from tempest_core import Locale, relative_time

relative_time(-1)  # "agora"
relative_time(-45)  # "há 45 segundos"
relative_time(-90, Locale(language="en"))  # "2 minutes ago"
relative_time(172_800, Locale(language="en"))  # "in 2 days"
```

Under 30 s is "now", rounding is half up, and an amount rounded up to a unit's
limit moves to the next unit (59.5 s is "1 minute", never "60 seconds"). Full
rules in the tutorial
([PT-BR](https://mauriciobenjamin700.github.io/tempest-core/tutorial/i18n/)
· [EN-US](https://mauriciobenjamin700.github.io/tempest-core/en/tutorial/i18n/)).

### Contrast helpers and strict hex parsing (0.24.0)

`contrast_ratio` and `relative_luminance` are public and exported from the root
package (shared across `tempest-core`, `tempestweb` and `tempest-fastapi-sdk`).
`Color.from_hex` and Pydantic validation now accept only ASCII hex digits
(`#RGB`, `#RRGGBB`, `#RRGGBBAA`, with or without `#`), rejecting signs, spaces,
underscores and Unicode digits:

```python
from tempest_core import Color, contrast_ratio, relative_luminance

brand = Color.from_hex("#f97316")
relative_luminance(brand)  # ~0.325
contrast_ratio(brand, Color.from_hex("#000000"))  # ~7.49
```

`Breadcrumb(unstyled=True)` also leaves styling to the page's stylesheet (only an
explicit `style=` remains on the root). Full guides in the tutorial
([PT-BR](https://mauriciobenjamin700.github.io/tempest-core/tutorial/style/)
· [EN-US](https://mauriciobenjamin700.github.io/tempest-core/en/tutorial/style/)).

## Install

```bash
pip install tempest-core
```

Requires Python `>=3.11`. Only hard dependency: `pydantic>=2`.

Models are built lazily (`defer_build=True` on the shared base): importing the
core no longer builds ~260 validators up front, and each class is built on its
first use instead.

## Status

Extracted from tempestroid's vendored core. **tempestweb** consumes it directly
(no vendored copy). tempestroid's own migration to depend on this package — with
its full Qt↔Compose conformance suite green — is the next phase.

## Develop

```bash
make install   # uv sync --all-extras
make check     # ruff + mypy --strict + pytest
```

## Release

Releases run on the maintainer's machine; nothing depends on GitHub Actions.

```bash
make publish VERSION=X.Y.Z DRY_RUN=1   # every check and the build, no upload
make publish VERSION=X.Y.Z             # asks for the PyPI token, or reads it from stdin
make docs-deploy                       # builds the site and pushes it to gh-pages
```

`make publish` runs from a clean checkout of the pushed tag, `make docs-deploy`
from a clean checkout of `origin/main`.
