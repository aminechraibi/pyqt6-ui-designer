"""Logical units and contrast-tested text roles shared by Qt Widgets and charts."""

from dataclasses import dataclass

UNIT = 4
XS, SM, MD, GAP, LG, XL = (UNIT * n for n in (1, 2, 3, 4, 6, 8))
BADGE_RADIUS, CONTROL_RADIUS, PANEL_RADIUS, FLOAT_RADIUS = 6, 8, 14, 16
TRACK_RADIUS = 4
SIDEBAR, RAIL, ICON = 224, 68, 20
TYPE = {
    "page": 27,
    "section": 19,
    "card": 15,
    "number": 30,
    "body": 14,
    "secondary": 13,
    "caption": 12,
}
ELEVATION = {"card": (12, 2, 16), "menu": (20, 4, 28), "dialog": (28, 8, 36)}
NAV_TEXT = "#E3ECFB"
NAV_FOCUS = "#BAD5FF"
NAV_ACTIVE = "#365BD8"
CHART = ("#4164DB", "#38B3A0", "#A58AD9", "#D6A052", "#A7B2C3")


@dataclass(frozen=True)
class Semantic:
    accent: str
    foreground: str
    background: str


@dataclass(frozen=True)
class Colors:
    canvas: str
    surface: str
    elevated: str
    sidebar: str
    nav_hover: str
    ink: str
    secondary: str
    muted: str
    quiet: str
    line: str
    edge: str
    accent: str
    on_accent: str
    hover: str
    pressed: str
    selected: str
    success: Semantic
    warning: Semantic
    error: Semantic
    info: Semantic
    series: tuple[str, ...]


LIGHT = Colors(
    canvas="#F4F6FA",
    surface="#FFFFFF",
    elevated="#FFFFFF",
    sidebar="#14243D",
    nav_hover="#20334D",
    ink="#172235",
    secondary="#64748B",
    muted="#94A3B8",
    quiet="#52647C",
    line="#E5E9F0",
    edge="#78879C",
    accent="#365BD8",
    on_accent="#FFFFFF",
    hover="#2D4FC4",
    pressed="#2544AD",
    selected="#E8EFFF",
    success=Semantic("#168A72", "#096853", "#E6F6F0"),
    warning=Semantic("#B7791F", "#83500E", "#FFF3DB"),
    error=Semantic("#DC4545", "#AA2934", "#FDECEF"),
    info=Semantic("#3678D8", "#2256A6", "#E8EFFF"),
    series=CHART,
)
DARK = Colors(
    canvas="#111827",
    surface="#1B2535",
    elevated="#243247",
    sidebar="#0F192B",
    nav_hover="#243247",
    ink="#F1F5F9",
    secondary="#A8B4C7",
    muted="#8B99AF",
    quiet="#B5C3D8",
    line="#303E52",
    edge="#8292AE",
    accent="#7292FF",
    on_accent="#091226",
    hover="#8EA9FF",
    pressed="#688BF9",
    selected="#273B62",
    success=Semantic("#38B3A0", "#85E9CE", "#153E39"),
    warning=Semantic("#D6A052", "#FFD185", "#45351F"),
    error=Semantic("#F0747C", "#FFB6BD", "#492733"),
    info=Semantic("#85ACFF", "#B4D1FF", "#223959"),
    series=("#89A5FF", "#57CCB9", "#C1A8F2", "#E9B96F", "#A7B2C3"),
)
