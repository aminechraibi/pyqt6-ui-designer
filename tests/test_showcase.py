import os

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QBoxLayout

from examples.components import Palette
from examples.showcase import create
from examples.theme import icon
from examples.tokens import DARK, LIGHT


@pytest.fixture
def studio(qtbot):
    app, w = create()
    qtbot.addWidget(w)
    w.resize(1040, 760)
    w.navigate(0)
    w.show()
    w.activateWindow()
    qtbot.waitUntil(w.isVisible)
    yield w
    w.themes.deleteLater()


def test_smoke(studio, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert not icon("mark").pixmap(32).isNull()
    for i in range(5):
        studio.navigate(i)
        assert studio.pages.currentWidget().isVisible()
        assert not studio.grab().isNull()


def test_keyboard(studio, qtbot):
    t = studio.table
    t.search.setFocus()
    qtbot.waitUntil(t.search.hasFocus)
    qtbot.keyClick(t.search, Qt.Key.Key_Tab)
    assert t.filter.hasFocus()
    qtbot.keyClick(t.filter, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
    assert t.search.hasFocus()
    dialog = Palette(studio, studio.commands)
    dialog.show()
    from PyQt6.QtWidgets import QLineEdit

    field = dialog.findChild(QLineEdit)
    qtbot.keyClicks(field, "sett")
    qtbot.keyClick(field, Qt.Key.Key_Return)
    assert studio.pages.currentIndex() == 2


def test_pages(studio, qtbot):
    t = studio.table
    t.view.sortByColumn(2, Qt.SortOrder.DescendingOrder)

    def values():
        return [t.page.index(i, 2).data() for i in range(t.page.rowCount())]

    first = values()
    qtbot.mouseClick(t.next, Qt.MouseButton.LeftButton)
    assert len(first) == 6 and min(first) > max(values())
    t.filter.setCurrentIndex(1)
    assert t.page.rowCount() == 4
    qtbot.keyClicks(t.search, "missing")
    assert t.empty.isVisible() and not t.next.isEnabled()
    t.search.clear()
    assert t.view.isVisible()


def test_resize_and_rtl(studio, qtbot):
    studio.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    studio.table.source.item(0).setText("Long translation " * 80)
    for width, compact in [(480, True), (1100, False)]:
        studio.resize(width, 620)
        qtbot.waitUntil(lambda: studio.rail.isHidden() == compact)
        direction = QBoxLayout.Direction
        qtbot.waitUntil(
            lambda: (
                studio.cards.row.direction()
                == (direction.TopToBottom if compact else direction.LeftToRight)
            )
        )
        assert studio.table.view.width() <= studio.table.width()
        if compact:
            assert studio.pages.currentWidget().verticalScrollBar().maximum() > 0


def test_theme(studio):
    for i, c in [(2, DARK), (1, LIGHT)]:
        studio.theme.setCurrentIndex(i)
        assert studio.themes.colors == c
        assert studio.palette().window().color().name() == c.canvas.lower()
    studio.theme.setCurrentIndex(0)
    assert studio.themes.mode == "System"


def test_validation(studio, qtbot):
    studio.navigate(2)
    form = studio.settings
    form.save.click()
    assert form.error.isVisible()
    qtbot.keyClicks(form.name, "Folio")
    with qtbot.waitSignal(form.submitted):
        form.save.click()
    assert studio.toast.isVisible() and not form.error.isVisible()


def test_scaling(studio):
    shot = studio.grab()
    assert abs(shot.width() / shot.devicePixelRatio() - studio.width()) < 1
    if os.getenv("QT_QPA_PLATFORM") == "offscreen":
        assert shot.devicePixelRatio() == pytest.approx(
            float(os.getenv("QT_SCALE_FACTOR", "1"))
        )


@pytest.mark.parametrize("c", [LIGHT, DARK])
def test_contrast(c):
    def luminance(color):
        def linear(x):
            return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

        return sum(
            w * linear(int(color[i : i + 2], 16) / 255)
            for w, i in zip((0.2126, 0.7152, 0.0722), (1, 3, 5))
        )

    def ratio(a, b):
        x, y = sorted([luminance(a), luminance(b)])
        return (y + 0.05) / (x + 0.05)

    for bg in (c.surface, c.canvas):
        for fg in (c.ink, c.quiet, c.success.foreground, c.error.foreground, c.accent):
            assert ratio(bg, fg) >= 4.5
        assert ratio(bg, c.edge) >= 3
    for shade in (c.accent, c.hover, c.pressed):
        assert ratio(c.on_accent, shade) >= 4.5
    for tone in (c.success, c.info, c.warning, c.error):
        assert ratio(tone.foreground, tone.background) >= 4.5
    assert ratio(c.secondary, c.surface) >= 4.5
    assert ratio(c.ink, c.selected) >= 4.5


def test_overview_reflow(studio, qtbot):
    from examples.overview import Trend

    studio.navigate(3)
    area = studio.pages.currentWidget()
    trends = area.findChildren(Trend)
    assert len(trends) == 5
    for width in (480, 1300):
        studio.resize(width, 800)
        qtbot.waitUntil(lambda: all(w.width() >= w.minimumWidth() for w in trends))
        assert all(w.accessibleDescription() for w in trends)
        if width == 480:
            qtbot.waitUntil(lambda: area.verticalScrollBar().maximum() > 0)
        assert not area.grab().isNull()


def test_controls_and_density(studio, qtbot):
    studio.navigate(4)
    c = studio.controls
    c.filename.clear()
    assert not c.run.isEnabled()
    c.reset.click()
    c.run.click()
    assert c.timer.isActive() and not c.run.isEnabled()
    qtbot.waitUntil(c.run.isEnabled, timeout=3000)
    studio.density(True)
    assert studio.themes.compact
    studio.toggle_rail()
    assert studio.rail.property("collapsed")
    assert all(b.accessibleName() for b in studio.nav.buttons())
    studio.toggle_rail()
    assert studio.nav.button(4).text().strip() == "Controls"


def test_utility(qtbot):
    from examples.export import utility

    w = utility()
    qtbot.addWidget(w)
    w.show()
    w.resize(460, 550)
    assert not w.grab().isNull()


def test_focus_geometry(studio, qtbot):
    studio.navigate(2)
    form = studio.settings
    form.kind.setFocus()
    qtbot.waitUntil(form.kind.hasFocus)
    before = form.name.sizeHint()
    form.name.setFocus()
    qtbot.waitUntil(form.name.hasFocus)
    assert form.name.sizeHint() == before
    form.save.click()
    assert form.name.property("invalid") and form.name.accessibleDescription()
    form.name.setText("Ok")
    assert not form.name.property("invalid")
