"""Generate or check deterministic snapshots on the same platform."""

import argparse
from pathlib import Path

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QImage

from .showcase import create
from .theme import ROOT


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts")
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    baseline = args.compare.resolve() if args.compare else None
    if output == baseline:
        parser.error("Use a separate baseline folder")
    output.mkdir(exist_ok=True, parents=True)
    app, w = create()
    w.settings.date.setDate(QDate(2026, 1, 15))
    w.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    w.show()
    failed = []

    def capture(widget, name):
        path = output / (name + ".png")
        if not widget.grab().save(str(path)):
            raise OSError(path)
        if baseline and QImage(str(path)) != QImage(str(baseline / path.name)):
            failed.append(name)

    for name, page, width, mode in [
        ("light", 3, 1300, 1),
        ("dark", 3, 1300, 2),
        ("projects", 0, 1024, 1),
        ("compact", 0, 480, 1),
        ("narrow", 3, 480, 2),
        ("settings", 2, 720, 2),
        ("validation", 2, 720, 1),
        ("controls", 4, 1150, 1),
        ("controls-dark", 4, 1150, 2),
        ("activity", 1, 950, 1),
    ]:
        w.resize(width, 830 if page == 3 else 760)
        w.navigate(page)
        w.theme.setCurrentIndex(mode)
        for _ in range(3):
            app.processEvents()
        if app.focusWidget():
            app.focusWidget().clearFocus()
        if name == "validation":
            w.settings.save.click()
            app.processEvents()
        capture(w, name)
    from .export import utility

    standalone = utility()
    standalone.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    standalone.resize(900, 740)
    standalone.show()
    app.processEvents()
    capture(standalone, "utility")
    standalone.close()
    w.close()
    if failed:
        raise SystemExit("Snapshot differences: " + ", ".join(failed))


if __name__ == "__main__":
    main()
