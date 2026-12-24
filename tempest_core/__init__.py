"""tempest-core — the renderer-agnostic core shared across the tempest stack.

The engine behind both tempestroid (native renderers) and tempestweb (DOM): the
IR, reconciler, state model, style model, widgets, components and the
cross-cutting helpers (animation, dataviz, i18n, navigation, theme, validators).
It carries no platform-coupled code (no Qt, no JNI, no Android, no DOM) so it
imports cleanly under CPython, Pyodide and a headless server.

This is the single source of truth — consumers depend on the published package and
import from here (``from tempest_core import App, Column, build, diff``) rather than
vendoring a copy.

**Everything a submodule declares public is re-exported here.** That is the whole
policy, and it exists because the alternative was measured: with only part of the
surface re-exported, ``from tempest_core import Input`` raised ImportError and a
consumer had no choice but to reach into ``tempest_core.widgets.inputs`` — 50
files in tempestweb did exactly that, against their own house rule of importing
from the package root. A partial root is a root that teaches people to bypass it.

Each name is re-exported in **both** forms — ``from x import Y as Y`` *and* an
entry in :data:`__all__`. The redundancy is not style: without the ``as`` form,
basedpyright and Pylance in strict mode report "private import usage" at every
consumer call site, and ``__all__`` alone does not silence it.

``tests/test_public_surface.py`` fails if a submodule ever gains a public name
this module does not re-export, so the two can no longer drift.
"""

from tempest_core.animation import (
    AnimationController as AnimationController,
)
from tempest_core.animation import (
    Spring as Spring,
)
from tempest_core.animation import (
    Tween as Tween,
)
from tempest_core.components import (
    ACCENT as ACCENT,
)
from tempest_core.components import (
    BACKGROUND as BACKGROUND,
)
from tempest_core.components import (
    BREADCRUMB_HREF_SCHEMES as BREADCRUMB_HREF_SCHEMES,
)
from tempest_core.components import (
    MUTED as MUTED,
)
from tempest_core.components import (
    ON_MUTED as ON_MUTED,
)
from tempest_core.components import (
    ON_SURFACE as ON_SURFACE,
)
from tempest_core.components import (
    SURFACE as SURFACE,
)
from tempest_core.components import (
    Accordion as Accordion,
)
from tempest_core.components import (
    AddressInput as AddressInput,
)
from tempest_core.components import (
    Alert as Alert,
)
from tempest_core.components import (
    AppBar as AppBar,
)
from tempest_core.components import (
    AreaChart as AreaChart,
)
from tempest_core.components import (
    Avatar as Avatar,
)
from tempest_core.components import (
    Badge as Badge,
)
from tempest_core.components import (
    Banner as Banner,
)
from tempest_core.components import (
    BarChart as BarChart,
)
from tempest_core.components import (
    Breadcrumb as Breadcrumb,
)
from tempest_core.components import (
    BreadcrumbItem as BreadcrumbItem,
)
from tempest_core.components import (
    Burger as Burger,
)
from tempest_core.components import (
    Calendar as Calendar,
)
from tempest_core.components import (
    Card as Card,
)
from tempest_core.components import (
    ChartSeries as ChartSeries,
)
from tempest_core.components import (
    Chip as Chip,
)
from tempest_core.components import (
    Clock as Clock,
)
from tempest_core.components import (
    CNPJInput as CNPJInput,
)
from tempest_core.components import (
    CollapsingAppBar as CollapsingAppBar,
)
from tempest_core.components import (
    ConfidenceBadge as ConfidenceBadge,
)
from tempest_core.components import (
    CPFInput as CPFInput,
)
from tempest_core.components import (
    DataTable as DataTable,
)
from tempest_core.components import (
    DetectionBox as DetectionBox,
)
from tempest_core.components import (
    DetectionOverlay as DetectionOverlay,
)
from tempest_core.components import (
    Divider as Divider,
)
from tempest_core.components import (
    DocumentPicker as DocumentPicker,
)
from tempest_core.components import (
    Drawer as Drawer,
)
from tempest_core.components import (
    EmailInput as EmailInput,
)
from tempest_core.components import (
    EmptyState as EmptyState,
)
from tempest_core.components import (
    Footer as Footer,
)
from tempest_core.components import (
    Grid as Grid,
)
from tempest_core.components import (
    Header as Header,
)
from tempest_core.components import (
    HStack as HStack,
)
from tempest_core.components import (
    ImagePicker as ImagePicker,
)
from tempest_core.components import (
    ImagePicture as ImagePicture,
)
from tempest_core.components import (
    LineChart as LineChart,
)
from tempest_core.components import (
    ListTile as ListTile,
)
from tempest_core.components import (
    MetricCard as MetricCard,
)
from tempest_core.components import (
    NavBar as NavBar,
)
from tempest_core.components import (
    PasswordInput as PasswordInput,
)
from tempest_core.components import (
    PhoneInput as PhoneInput,
)
from tempest_core.components import (
    PieChart as PieChart,
)
from tempest_core.components import (
    ProgressStepper as ProgressStepper,
)
from tempest_core.components import (
    RadarChart as RadarChart,
)
from tempest_core.components import (
    RadioGroup as RadioGroup,
)
from tempest_core.components import (
    Rating as Rating,
)
from tempest_core.components import (
    ResultView as ResultView,
)
from tempest_core.components import (
    Scaffold as Scaffold,
)
from tempest_core.components import (
    SearchBar as SearchBar,
)
from tempest_core.components import (
    SegmentedControl as SegmentedControl,
)
from tempest_core.components import (
    Sidebar as Sidebar,
)
from tempest_core.components import (
    Stat as Stat,
)
from tempest_core.components import (
    StatCard as StatCard,
)
from tempest_core.components import (
    Stepper as Stepper,
)
from tempest_core.components import (
    StyledContainer as StyledContainer,
)
from tempest_core.components import (
    Surface as Surface,
)
from tempest_core.components import (
    Table as Table,
)
from tempest_core.components import (
    TableCell as TableCell,
)
from tempest_core.components import (
    TableRow as TableRow,
)
from tempest_core.components import (
    Tabs as Tabs,
)
from tempest_core.components import (
    Tag as Tag,
)
from tempest_core.components import (
    VStack as VStack,
)
from tempest_core.components import (
    confidence_scheme as confidence_scheme,
)
from tempest_core.components import (
    merge_style as merge_style,
)
from tempest_core.core import (
    CARRIED_PROPS as CARRIED_PROPS,
)
from tempest_core.core import (
    App as App,
)
from tempest_core.core import (
    Insert as Insert,
)
from tempest_core.core import (
    Node as Node,
)
from tempest_core.core import (
    OverlayEntry as OverlayEntry,
)
from tempest_core.core import (
    Patch as Patch,
)
from tempest_core.core import (
    Path as Path,
)
from tempest_core.core import (
    Remove as Remove,
)
from tempest_core.core import (
    Reorder as Reorder,
)
from tempest_core.core import (
    Replace as Replace,
)
from tempest_core.core import (
    Scene as Scene,
)
from tempest_core.core import (
    Update as Update,
)
from tempest_core.core import (
    build as build,
)
from tempest_core.core import (
    build_scene as build_scene,
)
from tempest_core.core import (
    diff as diff,
)
from tempest_core.core import (
    diff_scene as diff_scene,
)
from tempest_core.core import (
    event_catalog as event_catalog,
)
from tempest_core.core import (
    introspect as introspect,
)
from tempest_core.core import (
    widget_catalog as widget_catalog,
)
from tempest_core.dataviz import (
    CHART_HUE_STEP as CHART_HUE_STEP,
)
from tempest_core.dataviz import (
    CHART_MIN_CONTRAST as CHART_MIN_CONTRAST,
)
from tempest_core.dataviz import (
    CHART_MIN_SATURATION as CHART_MIN_SATURATION,
)
from tempest_core.dataviz import (
    NICE_FACTORS as NICE_FACTORS,
)
from tempest_core.dataviz import (
    NICE_THRESHOLDS as NICE_THRESHOLDS,
)
from tempest_core.dataviz import (
    chart_palette as chart_palette,
)
from tempest_core.dataviz import (
    format_tick as format_tick,
)
from tempest_core.dataviz import (
    linear_map as linear_map,
)
from tempest_core.dataviz import (
    nice_step as nice_step,
)
from tempest_core.dataviz import (
    nice_ticks as nice_ticks,
)
from tempest_core.devices import (
    DEFAULT_DEVICE as DEFAULT_DEVICE,
)
from tempest_core.devices import (
    Device as Device,
)
from tempest_core.devices import (
    resolve_device as resolve_device,
)
from tempest_core.i18n import (
    RELATIVE_TIME_FALLBACK_LANGUAGE as RELATIVE_TIME_FALLBACK_LANGUAGE,
)
from tempest_core.i18n import (
    RELATIVE_TIME_JUST_NOW_SECONDS as RELATIVE_TIME_JUST_NOW_SECONDS,
)
from tempest_core.i18n import (
    RELATIVE_TIME_TRANSLATIONS as RELATIVE_TIME_TRANSLATIONS,
)
from tempest_core.i18n import (
    RELATIVE_TIME_UNITS as RELATIVE_TIME_UNITS,
)
from tempest_core.i18n import (
    Locale as Locale,
)
from tempest_core.i18n import (
    relative_time as relative_time,
)
from tempest_core.i18n import (
    t as t,
)
from tempest_core.i18n import (
    translate as translate,
)
from tempest_core.icons import (
    ICON_PATHS as ICON_PATHS,
)
from tempest_core.icons import (
    MATERIAL_ALIASES as MATERIAL_ALIASES,
)
from tempest_core.icons import (
    Icons as Icons,
)
from tempest_core.icons import (
    icon_names as icon_names,
)
from tempest_core.icons import (
    icon_path as icon_path,
)
from tempest_core.icons import (
    register_icon as register_icon,
)
from tempest_core.icons import (
    svg_to_path as svg_to_path,
)
from tempest_core.navigation import (
    NavStack as NavStack,
)
from tempest_core.navigation import (
    Route as Route,
)
from tempest_core.navigation import (
    routes_from_path as routes_from_path,
)
from tempest_core.style import (
    AlertVariant as AlertVariant,
)
from tempest_core.style import (
    AlignItems as AlignItems,
)
from tempest_core.style import (
    BadgeVariant as BadgeVariant,
)
from tempest_core.style import (
    Border as Border,
)
from tempest_core.style import (
    CardVariant as CardVariant,
)
from tempest_core.style import (
    Color as Color,
)
from tempest_core.style import (
    ComponentState as ComponentState,
)
from tempest_core.style import (
    Corners as Corners,
)
from tempest_core.style import (
    Curve as Curve,
)
from tempest_core.style import (
    Edge as Edge,
)
from tempest_core.style import (
    FieldVariant as FieldVariant,
)
from tempest_core.style import (
    FlexDirection as FlexDirection,
)
from tempest_core.style import (
    FlexWrap as FlexWrap,
)
from tempest_core.style import (
    FontStyle as FontStyle,
)
from tempest_core.style import (
    FontWeight as FontWeight,
)
from tempest_core.style import (
    Gradient as Gradient,
)
from tempest_core.style import (
    GradientDirection as GradientDirection,
)
from tempest_core.style import (
    GradientStop as GradientStop,
)
from tempest_core.style import (
    JustifyContent as JustifyContent,
)
from tempest_core.style import (
    Position as Position,
)
from tempest_core.style import (
    Shadow as Shadow,
)
from tempest_core.style import (
    SideBorder as SideBorder,
)
from tempest_core.style import (
    Size as Size,
)
from tempest_core.style import (
    StackAlign as StackAlign,
)
from tempest_core.style import (
    Style as Style,
)
from tempest_core.style import (
    TextAlign as TextAlign,
)
from tempest_core.style import (
    TextDecoration as TextDecoration,
)
from tempest_core.style import (
    TextOverflow as TextOverflow,
)
from tempest_core.style import (
    Transition as Transition,
)
from tempest_core.style import (
    Variant as Variant,
)
from tempest_core.theme import (
    MediaQueryData as MediaQueryData,
)
from tempest_core.theme import (
    Theme as Theme,
)
from tempest_core.theme import (
    ThemeMode as ThemeMode,
)
from tempest_core.theme import (
    current_theme as current_theme,
)
from tempest_core.theme import (
    use_theme as use_theme,
)
from tempest_core.tokens import (
    Breakpoints as Breakpoints,
)
from tempest_core.tokens import (
    ColorRole as ColorRole,
)
from tempest_core.tokens import (
    ColorScheme as ColorScheme,
)
from tempest_core.tokens import (
    ColorSchemes as ColorSchemes,
)
from tempest_core.tokens import (
    ElevationScale as ElevationScale,
)
from tempest_core.tokens import (
    MotionScale as MotionScale,
)
from tempest_core.tokens import (
    ShapeScale as ShapeScale,
)
from tempest_core.tokens import (
    SpacingScale as SpacingScale,
)
from tempest_core.tokens import (
    TokenRef as TokenRef,
)
from tempest_core.tokens import (
    TokenSet as TokenSet,
)
from tempest_core.tokens import (
    TonalPalette as TonalPalette,
)
from tempest_core.tokens import (
    TypographyScale as TypographyScale,
)
from tempest_core.tokens import (
    TypographyToken as TypographyToken,
)
from tempest_core.tokens import (
    color_schemes_from_seed as color_schemes_from_seed,
)
from tempest_core.tokens import (
    contrast_ratio as contrast_ratio,
)
from tempest_core.tokens import (
    default_tokens as default_tokens,
)
from tempest_core.tokens import (
    relative_luminance as relative_luminance,
)
from tempest_core.tokens import (
    tonal_palette_from_seed as tonal_palette_from_seed,
)
from tempest_core.validators import (
    EMAIL_PATTERN as EMAIL_PATTERN,
)
from tempest_core.validators import (
    validate_cnpj as validate_cnpj,
)
from tempest_core.validators import (
    validate_cpf as validate_cpf,
)
from tempest_core.validators import (
    validate_email as validate_email,
)
from tempest_core.validators import (
    validate_phone as validate_phone,
)
from tempest_core.variants import (
    BADGE_DENSITY as BADGE_DENSITY,
)
from tempest_core.variants import (
    DISABLED_CONTAINER_OPACITY as DISABLED_CONTAINER_OPACITY,
)
from tempest_core.variants import (
    DISABLED_CONTENT_OPACITY as DISABLED_CONTENT_OPACITY,
)
from tempest_core.variants import (
    ELEVATION_SHADOW_COLOR as ELEVATION_SHADOW_COLOR,
)
from tempest_core.variants import (
    FOCUS_OPACITY as FOCUS_OPACITY,
)
from tempest_core.variants import (
    HOVER_OPACITY as HOVER_OPACITY,
)
from tempest_core.variants import (
    MIN_TOUCH_TARGET as MIN_TOUCH_TARGET,
)
from tempest_core.variants import (
    PRESSED_OPACITY as PRESSED_OPACITY,
)
from tempest_core.variants import (
    SELECTION_SIZE as SELECTION_SIZE,
)
from tempest_core.variants import (
    SLIDER_SIZE as SLIDER_SIZE,
)
from tempest_core.variants import (
    VALID_COLOR_SCHEMES as VALID_COLOR_SCHEMES,
)
from tempest_core.variants import (
    ResponsiveSize as ResponsiveSize,
)
from tempest_core.variants import (
    merge_styles as merge_styles,
)
from tempest_core.variants import (
    resolve_alert_variant as resolve_alert_variant,
)
from tempest_core.variants import (
    resolve_badge_variant as resolve_badge_variant,
)
from tempest_core.variants import (
    resolve_badge_variant_states as resolve_badge_variant_states,
)
from tempest_core.variants import (
    resolve_field_variant as resolve_field_variant,
)
from tempest_core.variants import (
    resolve_field_variant_states as resolve_field_variant_states,
)
from tempest_core.variants import (
    resolve_selection_variant as resolve_selection_variant,
)
from tempest_core.variants import (
    resolve_selection_variant_states as resolve_selection_variant_states,
)
from tempest_core.variants import (
    resolve_size as resolve_size,
)
from tempest_core.variants import (
    resolve_slider_variant as resolve_slider_variant,
)
from tempest_core.variants import (
    resolve_slider_variant_states as resolve_slider_variant_states,
)
from tempest_core.variants import (
    resolve_surface_variant as resolve_surface_variant,
)
from tempest_core.variants import (
    resolve_variant as resolve_variant,
)
from tempest_core.variants import (
    resolve_variant_states as resolve_variant_states,
)
from tempest_core.widgets import (
    DEFAULT_WINDOW_SIZE as DEFAULT_WINDOW_SIZE,
)
from tempest_core.widgets import (
    ActionSheet as ActionSheet,
)
from tempest_core.widgets import (
    Animated as Animated,
)
from tempest_core.widgets import (
    AnimatedList as AnimatedList,
)
from tempest_core.widgets import (
    AppState as AppState,
)
from tempest_core.widgets import (
    ArcTo as ArcTo,
)
from tempest_core.widgets import (
    AspectRatio as AspectRatio,
)
from tempest_core.widgets import (
    Autocomplete as Autocomplete,
)
from tempest_core.widgets import (
    BackdropFilter as BackdropFilter,
)
from tempest_core.widgets import (
    Blur as Blur,
)
from tempest_core.widgets import (
    BottomSheet as BottomSheet,
)
from tempest_core.widgets import (
    Button as Button,
)
from tempest_core.widgets import (
    CameraFrameEvent as CameraFrameEvent,
)
from tempest_core.widgets import (
    CameraPreview as CameraPreview,
)
from tempest_core.widgets import (
    Canvas as Canvas,
)
from tempest_core.widgets import (
    Checkbox as Checkbox,
)
from tempest_core.widgets import (
    ClipPath as ClipPath,
)
from tempest_core.widgets import (
    ClipShape as ClipShape,
)
from tempest_core.widgets import (
    Close as Close,
)
from tempest_core.widgets import (
    Column as Column,
)
from tempest_core.widgets import (
    Component as Component,
)
from tempest_core.widgets import (
    ConnectivityEvent as ConnectivityEvent,
)
from tempest_core.widgets import (
    ConnectivityState as ConnectivityState,
)
from tempest_core.widgets import (
    Container as Container,
)
from tempest_core.widgets import (
    DateChangeEvent as DateChangeEvent,
)
from tempest_core.widgets import (
    DateChangeHandler as DateChangeHandler,
)
from tempest_core.widgets import (
    DatePicker as DatePicker,
)
from tempest_core.widgets import (
    DeepLinkEvent as DeepLinkEvent,
)
from tempest_core.widgets import (
    Dialog as Dialog,
)
from tempest_core.widgets import (
    DismissEvent as DismissEvent,
)
from tempest_core.widgets import (
    DismissHandler as DismissHandler,
)
from tempest_core.widgets import (
    Dismissible as Dismissible,
)
from tempest_core.widgets import (
    DoubleTapHandler as DoubleTapHandler,
)
from tempest_core.widgets import (
    DragEvent as DragEvent,
)
from tempest_core.widgets import (
    Draggable as Draggable,
)
from tempest_core.widgets import (
    DragHandler as DragHandler,
)
from tempest_core.widgets import (
    DragTarget as DragTarget,
)
from tempest_core.widgets import (
    DrawCommand as DrawCommand,
)
from tempest_core.widgets import (
    DrawOval as DrawOval,
)
from tempest_core.widgets import (
    DrawRect as DrawRect,
)
from tempest_core.widgets import (
    DrawText as DrawText,
)
from tempest_core.widgets import (
    Dropdown as Dropdown,
)
from tempest_core.widgets import (
    EndReachedEvent as EndReachedEvent,
)
from tempest_core.widgets import (
    EndReachedHandler as EndReachedHandler,
)
from tempest_core.widgets import (
    Event as Event,
)
from tempest_core.widgets import (
    EventHandler as EventHandler,
)
from tempest_core.widgets import (
    EventValidationError as EventValidationError,
)
from tempest_core.widgets import (
    FilePicker as FilePicker,
)
from tempest_core.widgets import (
    FileSelectEvent as FileSelectEvent,
)
from tempest_core.widgets import (
    FileSelectHandler as FileSelectHandler,
)
from tempest_core.widgets import (
    FillCmd as FillCmd,
)
from tempest_core.widgets import (
    Form as Form,
)
from tempest_core.widgets import (
    FormField as FormField,
)
from tempest_core.widgets import (
    FormState as FormState,
)
from tempest_core.widgets import (
    GestureDetector as GestureDetector,
)
from tempest_core.widgets import (
    Hero as Hero,
)
from tempest_core.widgets import (
    Icon as Icon,
)
from tempest_core.widgets import (
    IconButton as IconButton,
)
from tempest_core.widgets import (
    Image as Image,
)
from tempest_core.widgets import (
    ImageFit as ImageFit,
)
from tempest_core.widgets import (
    Input as Input,
)
from tempest_core.widgets import (
    InteractiveViewer as InteractiveViewer,
)
from tempest_core.widgets import (
    KeyboardAvoidingView as KeyboardAvoidingView,
)
from tempest_core.widgets import (
    KeyboardType as KeyboardType,
)
from tempest_core.widgets import (
    LazyColumn as LazyColumn,
)
from tempest_core.widgets import (
    LazyGrid as LazyGrid,
)
from tempest_core.widgets import (
    LazyRow as LazyRow,
)
from tempest_core.widgets import (
    LifecycleEvent as LifecycleEvent,
)
from tempest_core.widgets import (
    LineTo as LineTo,
)
from tempest_core.widgets import (
    LocaleChangeEvent as LocaleChangeEvent,
)
from tempest_core.widgets import (
    LongPressEvent as LongPressEvent,
)
from tempest_core.widgets import (
    LongPressHandler as LongPressHandler,
)
from tempest_core.widgets import (
    MapView as MapView,
)
from tempest_core.widgets import (
    MaskedInput as MaskedInput,
)
from tempest_core.widgets import (
    Menu as Menu,
)
from tempest_core.widgets import (
    MenuItem as MenuItem,
)
from tempest_core.widgets import (
    MenuSelectEvent as MenuSelectEvent,
)
from tempest_core.widgets import (
    MenuSelectHandler as MenuSelectHandler,
)
from tempest_core.widgets import (
    MoveTo as MoveTo,
)
from tempest_core.widgets import (
    Navigator as Navigator,
)
from tempest_core.widgets import (
    PageChangeEvent as PageChangeEvent,
)
from tempest_core.widgets import (
    PageChangeHandler as PageChangeHandler,
)
from tempest_core.widgets import (
    PageView as PageView,
)
from tempest_core.widgets import (
    PanEvent as PanEvent,
)
from tempest_core.widgets import (
    PanHandler as PanHandler,
)
from tempest_core.widgets import (
    PinInput as PinInput,
)
from tempest_core.widgets import (
    Popover as Popover,
)
from tempest_core.widgets import (
    ProgressBar as ProgressBar,
)
from tempest_core.widgets import (
    QrScanEvent as QrScanEvent,
)
from tempest_core.widgets import (
    QrScanner as QrScanner,
)
from tempest_core.widgets import (
    RangeChangeEvent as RangeChangeEvent,
)
from tempest_core.widgets import (
    RangeChangeHandler as RangeChangeHandler,
)
from tempest_core.widgets import (
    RangeSlider as RangeSlider,
)
from tempest_core.widgets import (
    RefreshControl as RefreshControl,
)
from tempest_core.widgets import (
    RefreshEvent as RefreshEvent,
)
from tempest_core.widgets import (
    RefreshHandler as RefreshHandler,
)
from tempest_core.widgets import (
    ReorderableList as ReorderableList,
)
from tempest_core.widgets import (
    ReorderEvent as ReorderEvent,
)
from tempest_core.widgets import (
    ReorderHandler as ReorderHandler,
)
from tempest_core.widgets import (
    RouteChangeEvent as RouteChangeEvent,
)
from tempest_core.widgets import (
    RouteChangeHandler as RouteChangeHandler,
)
from tempest_core.widgets import (
    RouteDrawer as RouteDrawer,
)
from tempest_core.widgets import (
    Row as Row,
)
from tempest_core.widgets import (
    SafeArea as SafeArea,
)
from tempest_core.widgets import (
    SafeAreaEdge as SafeAreaEdge,
)
from tempest_core.widgets import (
    ScaleEvent as ScaleEvent,
)
from tempest_core.widgets import (
    ScaleHandler as ScaleHandler,
)
from tempest_core.widgets import (
    ScrollEvent as ScrollEvent,
)
from tempest_core.widgets import (
    ScrollHandler as ScrollHandler,
)
from tempest_core.widgets import (
    ScrollView as ScrollView,
)
from tempest_core.widgets import (
    SectionHeader as SectionHeader,
)
from tempest_core.widgets import (
    SectionList as SectionList,
)
from tempest_core.widgets import (
    SelectEvent as SelectEvent,
)
from tempest_core.widgets import (
    SelectHandler as SelectHandler,
)
from tempest_core.widgets import (
    Semantics as Semantics,
)
from tempest_core.widgets import (
    SensorEvent as SensorEvent,
)
from tempest_core.widgets import (
    SensorType as SensorType,
)
from tempest_core.widgets import (
    Shimmer as Shimmer,
)
from tempest_core.widgets import (
    Skeleton as Skeleton,
)
from tempest_core.widgets import (
    SlideEvent as SlideEvent,
)
from tempest_core.widgets import (
    SlideHandler as SlideHandler,
)
from tempest_core.widgets import (
    Slider as Slider,
)
from tempest_core.widgets import (
    Spacer as Spacer,
)
from tempest_core.widgets import (
    Spinner as Spinner,
)
from tempest_core.widgets import (
    Stack as Stack,
)
from tempest_core.widgets import (
    StrokeCmd as StrokeCmd,
)
from tempest_core.widgets import (
    SubmitEvent as SubmitEvent,
)
from tempest_core.widgets import (
    SubmitHandler as SubmitHandler,
)
from tempest_core.widgets import (
    Svg as Svg,
)
from tempest_core.widgets import (
    SwipeDirection as SwipeDirection,
)
from tempest_core.widgets import (
    SwipeEvent as SwipeEvent,
)
from tempest_core.widgets import (
    SwipeHandler as SwipeHandler,
)
from tempest_core.widgets import (
    Switch as Switch,
)
from tempest_core.widgets import (
    TabBar as TabBar,
)
from tempest_core.widgets import (
    TabView as TabView,
)
from tempest_core.widgets import (
    TapEvent as TapEvent,
)
from tempest_core.widgets import (
    TapHandler as TapHandler,
)
from tempest_core.widgets import (
    Text as Text,
)
from tempest_core.widgets import (
    TextArea as TextArea,
)
from tempest_core.widgets import (
    TextChangeEvent as TextChangeEvent,
)
from tempest_core.widgets import (
    TextChangeHandler as TextChangeHandler,
)
from tempest_core.widgets import (
    ThemeChangeEvent as ThemeChangeEvent,
)
from tempest_core.widgets import (
    TimeChangeEvent as TimeChangeEvent,
)
from tempest_core.widgets import (
    TimeChangeHandler as TimeChangeHandler,
)
from tempest_core.widgets import (
    TimePicker as TimePicker,
)
from tempest_core.widgets import (
    Toast as Toast,
)
from tempest_core.widgets import (
    ToggleEvent as ToggleEvent,
)
from tempest_core.widgets import (
    ToggleHandler as ToggleHandler,
)
from tempest_core.widgets import (
    Tooltip as Tooltip,
)
from tempest_core.widgets import (
    ValidationEvent as ValidationEvent,
)
from tempest_core.widgets import (
    ValidationHandler as ValidationHandler,
)
from tempest_core.widgets import (
    Validator as Validator,
)
from tempest_core.widgets import (
    VideoPlayer as VideoPlayer,
)
from tempest_core.widgets import (
    WebView as WebView,
)
from tempest_core.widgets import (
    Widget as Widget,
)
from tempest_core.widgets import (
    Wrap as Wrap,
)
from tempest_core.widgets import (
    handler_accepts_event as handler_accepts_event,
)
from tempest_core.widgets import (
    parse_event as parse_event,
)

__all__ = [
    "ACCENT",
    "Accordion",
    "ActionSheet",
    "AddressInput",
    "Alert",
    "AlertVariant",
    "AlignItems",
    "Animated",
    "AnimatedList",
    "AnimationController",
    "App",
    "AppBar",
    "AppState",
    "ArcTo",
    "AreaChart",
    "AspectRatio",
    "Autocomplete",
    "Avatar",
    "BACKGROUND",
    "BADGE_DENSITY",
    "BackdropFilter",
    "Badge",
    "BadgeVariant",
    "Banner",
    "BarChart",
    "Blur",
    "Border",
    "BottomSheet",
    "BREADCRUMB_HREF_SCHEMES",
    "Breadcrumb",
    "BreadcrumbItem",
    "Breakpoints",
    "Burger",
    "Button",
    "CARRIED_PROPS",
    "CHART_HUE_STEP",
    "CHART_MIN_CONTRAST",
    "CHART_MIN_SATURATION",
    "CNPJInput",
    "CPFInput",
    "Calendar",
    "CameraFrameEvent",
    "CameraPreview",
    "Canvas",
    "Card",
    "CardVariant",
    "ChartSeries",
    "Checkbox",
    "Chip",
    "ClipPath",
    "ClipShape",
    "Clock",
    "Close",
    "CollapsingAppBar",
    "Color",
    "ColorRole",
    "ColorScheme",
    "ColorSchemes",
    "Column",
    "Component",
    "ComponentState",
    "ConfidenceBadge",
    "ConnectivityEvent",
    "ConnectivityState",
    "Container",
    "Corners",
    "Curve",
    "DEFAULT_DEVICE",
    "DEFAULT_WINDOW_SIZE",
    "DISABLED_CONTAINER_OPACITY",
    "DISABLED_CONTENT_OPACITY",
    "DataTable",
    "DateChangeEvent",
    "DateChangeHandler",
    "DatePicker",
    "DeepLinkEvent",
    "DetectionBox",
    "DetectionOverlay",
    "Device",
    "Dialog",
    "DismissEvent",
    "DismissHandler",
    "Dismissible",
    "Divider",
    "DocumentPicker",
    "DoubleTapHandler",
    "DragEvent",
    "DragHandler",
    "DragTarget",
    "Draggable",
    "DrawCommand",
    "DrawOval",
    "DrawRect",
    "DrawText",
    "Drawer",
    "Dropdown",
    "ELEVATION_SHADOW_COLOR",
    "EMAIL_PATTERN",
    "Edge",
    "ElevationScale",
    "EmailInput",
    "EmptyState",
    "EndReachedEvent",
    "EndReachedHandler",
    "Event",
    "EventHandler",
    "EventValidationError",
    "FOCUS_OPACITY",
    "FieldVariant",
    "FilePicker",
    "FileSelectEvent",
    "FileSelectHandler",
    "FillCmd",
    "FlexDirection",
    "FlexWrap",
    "FontStyle",
    "FontWeight",
    "Footer",
    "Form",
    "FormField",
    "FormState",
    "GestureDetector",
    "Gradient",
    "GradientDirection",
    "GradientStop",
    "Grid",
    "HOVER_OPACITY",
    "HStack",
    "Header",
    "Hero",
    "ICON_PATHS",
    "Icon",
    "IconButton",
    "Icons",
    "Image",
    "ImageFit",
    "ImagePicker",
    "ImagePicture",
    "Input",
    "Insert",
    "InteractiveViewer",
    "JustifyContent",
    "KeyboardAvoidingView",
    "KeyboardType",
    "LazyColumn",
    "LazyGrid",
    "LazyRow",
    "LifecycleEvent",
    "LineChart",
    "LineTo",
    "ListTile",
    "Locale",
    "LocaleChangeEvent",
    "LongPressEvent",
    "LongPressHandler",
    "MATERIAL_ALIASES",
    "MIN_TOUCH_TARGET",
    "MUTED",
    "MapView",
    "MaskedInput",
    "MediaQueryData",
    "Menu",
    "MenuItem",
    "MenuSelectEvent",
    "MenuSelectHandler",
    "MetricCard",
    "MotionScale",
    "MoveTo",
    "NICE_FACTORS",
    "NICE_THRESHOLDS",
    "NavBar",
    "NavStack",
    "Navigator",
    "Node",
    "ON_MUTED",
    "ON_SURFACE",
    "OverlayEntry",
    "PRESSED_OPACITY",
    "PageChangeEvent",
    "PageChangeHandler",
    "PageView",
    "PanEvent",
    "PanHandler",
    "PasswordInput",
    "Patch",
    "Path",
    "PhoneInput",
    "PieChart",
    "PinInput",
    "Popover",
    "Position",
    "ProgressBar",
    "ProgressStepper",
    "QrScanEvent",
    "QrScanner",
    "RadarChart",
    "RadioGroup",
    "RangeChangeEvent",
    "RangeChangeHandler",
    "RangeSlider",
    "Rating",
    "RefreshControl",
    "RefreshEvent",
    "RefreshHandler",
    "RELATIVE_TIME_FALLBACK_LANGUAGE",
    "RELATIVE_TIME_JUST_NOW_SECONDS",
    "RELATIVE_TIME_TRANSLATIONS",
    "RELATIVE_TIME_UNITS",
    "Remove",
    "Reorder",
    "ReorderEvent",
    "ReorderHandler",
    "ReorderableList",
    "Replace",
    "ResponsiveSize",
    "ResultView",
    "Route",
    "RouteChangeEvent",
    "RouteChangeHandler",
    "RouteDrawer",
    "Row",
    "SELECTION_SIZE",
    "SLIDER_SIZE",
    "SURFACE",
    "SafeArea",
    "SafeAreaEdge",
    "Scaffold",
    "ScaleEvent",
    "ScaleHandler",
    "Scene",
    "ScrollEvent",
    "ScrollHandler",
    "ScrollView",
    "SearchBar",
    "SectionHeader",
    "SectionList",
    "SegmentedControl",
    "SelectEvent",
    "SelectHandler",
    "Semantics",
    "SensorEvent",
    "SensorType",
    "Shadow",
    "ShapeScale",
    "Shimmer",
    "SideBorder",
    "Sidebar",
    "Size",
    "Skeleton",
    "SlideEvent",
    "SlideHandler",
    "Slider",
    "Spacer",
    "SpacingScale",
    "Spinner",
    "Spring",
    "Stack",
    "StackAlign",
    "Stat",
    "StatCard",
    "Stepper",
    "StrokeCmd",
    "Style",
    "StyledContainer",
    "SubmitEvent",
    "SubmitHandler",
    "Surface",
    "Svg",
    "SwipeDirection",
    "SwipeEvent",
    "SwipeHandler",
    "Switch",
    "TabBar",
    "TabView",
    "Table",
    "TableCell",
    "TableRow",
    "Tabs",
    "Tag",
    "TapEvent",
    "TapHandler",
    "Text",
    "TextAlign",
    "TextArea",
    "TextChangeEvent",
    "TextChangeHandler",
    "TextDecoration",
    "TextOverflow",
    "Theme",
    "ThemeChangeEvent",
    "ThemeMode",
    "TimeChangeEvent",
    "TimeChangeHandler",
    "TimePicker",
    "Toast",
    "ToggleEvent",
    "ToggleHandler",
    "TokenRef",
    "TokenSet",
    "TonalPalette",
    "Tooltip",
    "Transition",
    "Tween",
    "TypographyScale",
    "TypographyToken",
    "Update",
    "VALID_COLOR_SCHEMES",
    "VStack",
    "ValidationEvent",
    "ValidationHandler",
    "Validator",
    "Variant",
    "VideoPlayer",
    "WebView",
    "Widget",
    "Wrap",
    "build",
    "build_scene",
    "chart_palette",
    "color_schemes_from_seed",
    "confidence_scheme",
    "contrast_ratio",
    "current_theme",
    "default_tokens",
    "diff",
    "diff_scene",
    "event_catalog",
    "format_tick",
    "handler_accepts_event",
    "icon_names",
    "icon_path",
    "introspect",
    "linear_map",
    "merge_style",
    "merge_styles",
    "nice_step",
    "nice_ticks",
    "parse_event",
    "register_icon",
    "relative_luminance",
    "relative_time",
    "resolve_alert_variant",
    "resolve_badge_variant",
    "resolve_badge_variant_states",
    "resolve_device",
    "resolve_field_variant",
    "resolve_field_variant_states",
    "resolve_selection_variant",
    "resolve_selection_variant_states",
    "resolve_size",
    "resolve_slider_variant",
    "resolve_slider_variant_states",
    "resolve_surface_variant",
    "resolve_variant",
    "resolve_variant_states",
    "routes_from_path",
    "svg_to_path",
    "t",
    "tonal_palette_from_seed",
    "translate",
    "use_theme",
    "validate_cnpj",
    "validate_cpf",
    "validate_email",
    "validate_phone",
    "widget_catalog",
]
