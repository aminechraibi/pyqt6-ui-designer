from pathlib import Path

from PyQt6.QtCore import QObject, Qt
from PyQt6.QtGui import QColor, QFont, QFontDatabase, QIcon, QPalette
from PyQt6.QtWidgets import QApplication, QGraphicsDropShadowEffect

from .tokens import (
    BADGE_RADIUS,
    CONTROL_RADIUS,
    DARK,
    ELEVATION,
    FLOAT_RADIUS,
    LIGHT,
    NAV_ACTIVE,
    NAV_FOCUS,
    NAV_TEXT,
    PANEL_RADIUS,
    TRACK_RADIUS,
    TYPE,
)

ROOT = Path(__file__).resolve().parents[1]


def asset(name):
    return (ROOT / "assets" / (name + ".svg")).resolve(strict=True).as_posix()


def icon(name):
    return QIcon(asset(name))


def install_font(app):
    font = QFontDatabase.systemFont(QFontDatabase.SystemFont.GeneralFont)
    font.setFamilies(
        ["Inter", font.family(), "Segoe UI", "Noto Sans", "Helvetica Neue"]
    )
    font.setPixelSize(
        max(TYPE["body"], round(font.pointSizeF() * 96 / 72), font.pixelSize())
    )
    app.setFont(font)


def heading(widget, role="section"):
    font = QFont(QApplication.font())
    font.setPixelSize(round(TYPE[role] * max(1, font.pixelSize() / TYPE["body"])))
    weight = QFont.Weight.DemiBold
    if role in ("card", "caption"):
        weight = QFont.Weight.Medium
    if role in ("body", "secondary"):
        weight = QFont.Weight.Normal
    font.setWeight(weight)
    widget.setFont(font)
    return widget


def elevate(widget, level):
    blur, offset, alpha = ELEVATION[level]
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setColor(QColor(15, 32, 56, alpha))
    shadow.setBlurRadius(blur)
    shadow.setOffset(0, offset)
    widget.setGraphicsEffect(shadow)


def stylesheet(c, compact=False):
    pad = 5 if compact else 9
    statuses = ""
    for name in ("success", "warning", "error", "info"):
        tone = getattr(c, name)
        statuses += f"""
        QLabel[role="{name}"] {{color:{tone.foreground}}}
        QLabel[tile="{name}"] {{color:{tone.foreground};background:{tone.background};border-radius:{BADGE_RADIUS}px;padding:6px}}
        QLabel[badge="{name}"] {{color:{tone.foreground};background:{tone.background};border-radius:{BADGE_RADIUS}px;padding:4px 8px}}
        """
    arrow = asset("chevron")
    return (
        statuses
        + f"""
    QFrame#panel {{background:{c.surface}; border:1px solid {c.line}; border-radius:{PANEL_RADIUS}px}}
    QFrame#panel[role="goal"] {{background:{c.selected}}}
    QFrame#rail {{background:{c.sidebar}; border:none}}
    QFrame#rail QLabel {{color:{NAV_FOCUS};padding:4px 12px}}
    QFrame#rail QPushButton {{background:transparent; color:{NAV_TEXT}; text-align:left; padding:9px 12px; border:2px solid transparent}}
    QFrame#rail[collapsed="true"] QPushButton {{text-align:center;padding:9px 4px}}
    QFrame#rail QFrame#divider {{background:{c.nav_hover};border:none}}
    QFrame#rail QPushButton:hover {{background:{c.nav_hover}}}
    QFrame#rail QPushButton:checked {{background:{NAV_ACTIVE};color:white;border-left-color:{NAV_FOCUS}}}
    QFrame#rail QPushButton:checked:hover {{border-color:{NAV_FOCUS}}}
    QFrame#rail QPushButton:pressed,QFrame#rail QPushButton:checked:pressed {{background:{c.nav_hover}}}
    QFrame#rail QPushButton:focus,QFrame#rail QPushButton:checked:focus {{border-color:{NAV_FOCUS}}}
    QFrame#rail QPushButton:disabled {{color:{c.edge};background:{c.sidebar}}}
    QProgressBar[tone="1"]::chunk {{background:{c.series[1]}}}
    QProgressBar[tone="2"]::chunk {{background:{c.series[2]}}}
    QLabel[role="muted"] {{color:{c.quiet}}}

    QLabel[role="error"], QPushButton[role="danger"] {{color:{c.error.foreground}}}
    QPushButton, QLineEdit, QComboBox, QAbstractSpinBox {{
        background:{c.surface}; color:{c.ink}; border:1px solid {c.edge}; border-radius:{CONTROL_RADIUS}px; padding:{pad}px 12px;
    }}
    QComboBox,QAbstractSpinBox {{padding-right:24px}}
    QComboBox::drop-down {{border:none;width:24px}}
    QComboBox::down-arrow {{image:url("{arrow}");width:16px;height:16px}}
    QToolBar {{background:{c.canvas};border:none;spacing:8px;padding:0}}
    QToolButton {{padding:8px;border:1px solid transparent;border-radius:{CONTROL_RADIUS}px}}
    QToolButton:focus {{border-color:{c.accent}}}
    QToolButton:pressed {{background:{c.accent};color:{c.on_accent}}}
    QPushButton[role="ghost"] {{border-color:transparent;background:transparent}}
    QLineEdit:hover,QComboBox:hover,QAbstractSpinBox:hover {{border-color:{c.accent}}}
    QLineEdit[invalid="true"] {{border-color:{c.error.accent};background:{c.error.background}}}
    QPushButton[role="ghost"]:hover {{background:{c.selected}}}
    QPushButton[role="danger"]:hover {{background:{c.error.background};color:{c.error.foreground}}}
    QDialog {{background:{c.surface}}}
    QMenu {{background:{c.elevated};color:{c.ink};border:1px solid {c.line};padding:4px}}
    QMenu::item {{padding:8px 16px;border-radius:{BADGE_RADIUS}px}}
    QFrame#floating {{background:{c.elevated};border-radius:{FLOAT_RADIUS}px}}
    QSlider::groove:horizontal {{height:4px;background:{c.line};border-radius:2px}}
    QSlider::sub-page:horizontal {{background:{c.accent}}}
    QSlider::handle:horizontal {{background:{c.accent};width:16px;margin:-6px 0;border-radius:8px}}
    QSlider::handle:horizontal:focus {{border:2px solid {c.ink}}}
    QPushButton:hover,QToolButton:hover,QMenu::item:selected {{background:{c.selected};color:{c.ink}}}
    QPushButton[role="primary"], QPushButton:checked {{
        background:{c.accent};color:{c.on_accent};border-color:{c.accent}
    }}
    QPushButton[role="primary"]:hover, QPushButton:checked:hover {{background:{c.hover};color:{c.on_accent}}}
    QPushButton:pressed,QPushButton[role="primary"]:pressed,QPushButton:checked:pressed,QPushButton[role="ghost"]:pressed {{background:{c.pressed};color:{c.on_accent}}}
    QAbstractItemView {{border:1px solid {c.line};background:{c.surface};alternate-background-color:{c.canvas};selection-background-color:{c.accent};selection-color:{c.on_accent}}}
    QAbstractItemView::item {{padding:4px}}
    QTableView::item {{border-bottom:1px solid {c.line};padding:4px 8px}}
    QAbstractItemView::item:selected {{background:{c.selected};color:{c.ink};border-bottom:1px solid {c.accent}}}
    QLineEdit[invalid="true"]:focus {{border:2px solid {c.accent}}}
    QAbstractItemView::item:hover:!selected {{background:{c.selected}}}
    QHeaderView::section,QTabBar::tab {{padding:8px;background:{c.surface};color:{c.secondary};border:none;border-bottom:1px solid {c.line}}}
    QTabWidget::pane {{border:0;padding-top:12px}}
    QTabBar::tab {{background:transparent;padding:10px 16px;border-bottom:2px solid {c.line}}}
    QTabBar::tab:selected {{color:{c.accent};border-bottom:2px solid {c.accent}}}
    QTreeView::item {{padding:8px;border-bottom:1px solid {c.line}}}
    QTableView,QTreeView {{border:1px solid transparent}}
    QSlider:horizontal {{min-height:24px}}
    QPushButton:focus,QPushButton[role]:focus,QLineEdit:focus,QComboBox:focus,QAbstractSpinBox:focus,QAbstractItemView:focus {{
        border:2px solid {c.accent}
    }}
    QPushButton:focus,QLineEdit:focus {{padding:{pad - 1}px 11px}}
    QComboBox:focus,QAbstractSpinBox:focus {{padding:{pad - 1}px 23px {pad - 1}px 11px}}
    QCheckBox,QRadioButton {{border:2px solid transparent;padding:4px}}
    QCheckBox:focus,QRadioButton:focus {{border-color:{c.accent};border-radius:{CONTROL_RADIUS}px}}
    QTabBar::tab:hover:!selected {{background:{c.selected}}}
    QTabBar::tab:selected:focus {{border-bottom:2px solid {c.ink};background:{c.selected}}}
    QPushButton[role="primary"]:focus,QPushButton:checked:focus {{border:2px solid {c.ink}}}
    QPushButton:disabled,QPushButton[role]:disabled,QLineEdit:disabled,QComboBox:disabled,QAbstractSpinBox:disabled {{
        background:{c.canvas};color:{c.quiet};border-color:{c.line}
    }}
    QProgressBar {{background:{c.line};border:none;border-radius:{TRACK_RADIUS}px;min-height:8px}}
    QProgressBar::chunk {{background:{c.accent};border-radius:{TRACK_RADIUS}px}}
    QLabel[tile="purple"] {{color:{c.series[2] if c is DARK else "#7246A7"};background:{"#F1ECFB" if c is LIGHT else "#382F53"};padding:6px;border-radius:{BADGE_RADIUS}px}}

    QToolBar::separator {{width:0;background:transparent}}
    QPushButton[role="icon"],QPushButton[role="menu"],QComboBox[toolbar="true"] {{background:{c.surface};border-color:{c.line}}}
    QPushButton[role="menu"]::menu-indicator {{image:none;width:0}}
    QPushButton[role="icon"],QPushButton[role="menu"] {{padding:8px}}
    QPushButton[role="icon"]:hover,QPushButton[role="menu"]:hover,QComboBox[toolbar="true"]:hover {{background:{c.selected};border-color:{c.edge}}}
    QPushButton[role="icon"]:pressed,QPushButton[role="menu"]:pressed {{background:{c.line}}}
    QPushButton[role="icon"]:focus,QPushButton[role="menu"]:focus {{padding:7px;border:2px solid {c.accent}}}
    QComboBox[toolbar="true"]:focus {{border:2px solid {c.accent}}}
    QLineEdit,QComboBox,QAbstractSpinBox {{selection-color:{c.on_accent};selection-background-color:{c.accent}}}
    QLineEdit:!focus:!hover,QComboBox:!focus:!hover,QAbstractSpinBox:!focus:!hover {{border-color:{c.line};background:{c.canvas};placeholder-text-color:{c.quiet}}}
    QComboBox[toolbar="true"]:!focus:!hover {{background:{c.surface}}}
    QLineEdit[invalid="true"]:!focus {{border-color:{c.error.accent};background:{c.error.background}}}
    QLineEdit QToolButton {{border:0;padding:0}}
    QDateEdit::drop-down {{border:none;width:28px}}
    QDateEdit::down-arrow {{image:url("{asset("calendar")}");width:16px;height:16px}}
    QSpinBox::up-button,QSpinBox::down-button {{width:24px;border:none;subcontrol-origin:border}}
    QSpinBox::up-button {{subcontrol-position:top right}}
    QSpinBox::down-button {{subcontrol-position:bottom right}}
    QSpinBox::up-arrow {{image:url("{asset("up")}");width:14px;height:14px}}
    QSpinBox::down-arrow {{image:url("{asset("down")}");width:14px;height:14px}}
    QCheckBox,QRadioButton {{spacing:8px}}
    QCheckBox::indicator,QRadioButton::indicator {{width:16px;height:16px;border:1px solid {c.edge};background:{c.surface};border-radius:4px}}
    QRadioButton::indicator {{border-radius:9px}}
    QCheckBox::indicator:hover,QRadioButton::indicator:hover {{border-color:{c.accent};background:{c.selected}}}
    QCheckBox::indicator:checked {{background:{NAV_ACTIVE};border-color:{NAV_ACTIVE};image:url("{asset("check")}")}}
    QRadioButton::indicator:checked {{width:8px;height:8px;border:5px solid {c.accent};border-radius:9px}}
    QCheckBox[switch="true"]::indicator {{width:36px;height:20px;border:none;border-radius:10px;background:{c.edge};image:url("{asset("switch-off")}")}}
    QCheckBox[switch="true"]::indicator:checked {{background:{NAV_ACTIVE};image:url("{asset("switch-on")}")}}
    QScrollBar:vertical {{background:transparent;width:10px;margin:0}}
    QScrollBar::handle:vertical {{background:{c.edge};border-radius:4px;min-height:24px}}
    QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{height:0}}
    QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical {{background:transparent}}
    QToolTip {{background:{c.ink};color:{c.canvas};border:1px solid {c.edge};padding:4px}}
    """
    )


class ThemeManager(QObject):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.compact = False
        self.mode = "System"
        app.styleHints().colorSchemeChanged.connect(self.refresh)
        self.refresh()

    def set_compact(self, compact):
        self.compact = compact
        self.refresh()

    def apply(self, mode):
        self.mode = mode
        self.refresh()

    def refresh(self):
        dark = (
            self.app.styleHints().colorScheme() == Qt.ColorScheme.Dark
            if self.mode == "System"
            else self.mode == "Dark"
        )
        c = self.colors = DARK if dark else LIGHT
        p = QPalette()
        for roles, value in [
            ("Window AlternateBase", c.canvas),
            ("Base Button", c.surface),
            ("WindowText Text ButtonText ToolTipBase", c.ink),
            ("PlaceholderText", c.quiet),
            ("Highlight Link", c.accent),
            ("HighlightedText", c.on_accent),
            ("ToolTipText", c.canvas),
            ("Light Midlight Mid Dark Shadow", c.line),
            ("BrightText LinkVisited", c.error.foreground),
        ]:
            for name in roles.split():
                role = QPalette.ColorRole[name]
                p.setColor(role, QColor(value))
                if name in ("Text", "ButtonText", "WindowText"):
                    p.setColor(QPalette.ColorGroup.Disabled, role, QColor(c.quiet))
        self.app.setPalette(p)
        self.app.setStyleSheet(stylesheet(c, self.compact))
