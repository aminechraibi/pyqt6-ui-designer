"""Small, dependency-free charts. All painting uses logical widget coordinates."""

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from .components import AdaptiveRow, bar, button, label, panel
from .controls import badge, titled
from .theme import elevate, heading


class Trend(QWidget):
    def __init__(self, themes, values, tone=0, previous=None):
        super().__init__()
        self.themes = themes
        self.values = values
        self.previous = previous
        self.tone = tone
        self.setMinimumSize(*((260, 164) if previous else (48, 32)))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        desc = self.tr("Current: ") + ", ".join(map(str, values))
        if previous:
            desc += self.tr(". Previous: ") + ", ".join(map(str, previous))
        self.setAccessibleName(self.tr("Trend"))
        self.setAccessibleDescription(desc)
        self.setToolTip(desc)

    def paintEvent(self, event):
        c = self.themes.colors
        color = QColor(c.series[self.tone])
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        box = QRectF(self.rect()).adjusted(4, 6, -5, -6)
        low, high = min(self.values), max(self.values)
        if self.previous:
            fm = self.fontMetrics()
            low = 0
            high = max(60000, max(self.values), max(self.previous))
            box.adjust(
                fm.horizontalAdvance("$60k") + 12, fm.height(), -14, -fm.height() - 6
            )
            for step in range(4):
                y = box.bottom() - step * box.height() / 3
                p.setPen(QColor(c.line))
                p.drawLine(QPointF(box.left(), y), QPointF(box.right(), y))
                p.setPen(QColor(c.quiet))
                p.drawText(
                    QPointF(0, y + fm.ascent() / 2), f"${high * step / 3000:.0f}k"
                )
            for i, name in enumerate(self.tr("Jan Feb Mar Apr May Jun").split()):
                p.drawText(
                    QPointF(
                        box.left()
                        + i * box.width() / 5
                        - fm.horizontalAdvance(name) / 2,
                        self.height() - 4,
                    ),
                    name,
                )

        def points(values):
            return QPolygonF(
                [
                    QPointF(
                        box.left() + i * box.width() / max(1, len(values) - 1),
                        box.bottom() - (v - low) * box.height() / max(1, high - low),
                    )
                    for i, v in enumerate(values)
                ]
            )

        line = points(self.values)
        if self.previous:
            fill = QLinearGradient(box.topLeft(), box.bottomLeft())
            wash = QColor(color)
            wash.setAlpha(68)
            fill.setColorAt(0, wash)
            wash.setAlpha(0)
            fill.setColorAt(1, wash)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(fill)
            p.drawPolygon(QPolygonF([box.bottomLeft(), *line, box.bottomRight()]))
            p.setPen(QPen(QColor(c.edge), 2, Qt.PenStyle.DashLine))
            p.drawPolyline(points(self.previous))
        p.setPen(QPen(color, 2.5))
        p.drawPolyline(line)
        p.setBrush(QColor(c.surface))
        for pt in line if self.previous else [line[-1]]:
            p.drawEllipse(pt, 3, 3)
        p.end()


class Ring(QWidget):
    def __init__(self, themes, shares, total):
        super().__init__()
        self.themes = themes
        self.shares = shares
        self.total = total
        self.setMinimumSize(116, 116)
        self.setAccessibleName(total + " " + self.tr("orders"))

    def paintEvent(self, event):
        c = self.themes.colors
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        size = min(self.width(), self.height(), 184)
        box = QRectF(0, 0, size * 0.84, size * 0.84)
        box.moveCenter(QRectF(self.rect()).center())
        start = 90 * 16
        for share, color in zip(self.shares, c.series):
            length = round(share * 360 * 16 / 100)
            p.setPen(
                QPen(
                    QColor(color),
                    size * 0.13,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.FlatCap,
                )
            )
            p.drawArc(box, start, -length + 32)
            start -= length
        p.setPen(QColor(c.ink))
        p.drawText(box, Qt.AlignmentFlag.AlignCenter, self.total)
        p.end()


def overview(themes, open_projects):
    root = QWidget()
    layout = QVBoxLayout(root)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(16)
    cards = []
    for i, (title, value, change, samples) in enumerate(
        [
            ("Revenue", "$48,240", "+12.8%", [1, 3, 2, 5, 4, 8, 10]),
            ("Orders", "1,284", "+9.2%", [1, 2, 3, 2, 5, 6, 5, 7]),
            ("Customers", "846", "+6.4%", [2, 4, 3, 6, 5, 7, 9]),
            ("Conversion rate", "3.8%", "+0.6 pp", [4, 2, 5, 6, 6, 8, 9]),
        ]
    ):
        card = panel()
        col = card.layout()
        col.addLayout(
            titled(
                ("wallet", "bag", "users", "target")[i],
                root.tr(title),
                ("info", "success", "purple", "warning")[i],
            )
        )
        row = QHBoxLayout()
        row.addWidget(heading(label(value), "number"))
        row.addWidget(Trend(themes, samples, i), 1)
        col.addLayout(row)
        changes = QHBoxLayout()
        changes.addWidget(badge(change, "success"))
        changes.addWidget(
            heading(label(root.tr("vs. last month"), "muted"), "caption"), 1
        )
        col.addLayout(changes)
        cards.append(card)
    subtitle = label(
        root.tr("Revenue, customers and growth   |   January - June"), "muted"
    )
    subtitle.setWordWrap(True)
    layout.addWidget(subtitle)
    layout.addWidget(AdaptiveRow(*cards))
    trend = panel()
    trend.layout().addWidget(heading(label(root.tr("Revenue trend"))))
    trend.layout().addWidget(
        label(root.tr("January – June   ·   Previous period dashed"), "muted")
    )
    trend.layout().addWidget(
        Trend(
            themes,
            [24000, 29000, 26000, 36000, 42000, 48240],
            previous=[20000, 22000, 21000, 28000, 33000, 36000],
        ),
        1,
    )
    channels = panel()
    channels.layout().addWidget(heading(label(root.tr("Sales channels"))))
    row = QHBoxLayout()
    ring = heading(Ring(themes, [52, 32, 16], "1,284"), "section")
    row.addWidget(ring, 1)
    legend = QVBoxLayout()
    legend.addStretch()
    for i, (name, share) in enumerate(
        zip(["Direct", "Organic", "Referral"], [52, 32, 16])
    ):
        legend.addWidget(label(f"{root.tr(name)}    {share}%"))
        meter = bar(name, share)
        meter.setProperty("tone", str(i))
        legend.addWidget(meter)
    legend.addStretch()
    row.addLayout(legend, 1)
    channels.layout().addLayout(row, 1)
    charts = AdaptiveRow(trend, channels)
    charts.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
    charts.row.setStretch(0, 2)
    layout.addWidget(charts, 1)
    orders = panel()
    head = QHBoxLayout()
    head.addWidget(heading(label(root.tr("Recent orders"))), 1)
    link = button(root.tr("Open projects"), "ghost")
    link.clicked.connect(open_projects)
    head.addWidget(link)
    orders.layout().addLayout(head)
    grid = QGridLayout()
    grid.setSpacing(12)
    for r, record in enumerate(
        [
            ("Customer", "Product", "Status", "Total"),
            ("Lena Morris", "Team plan", "Paid", "$248.00"),
            ("Ryan Carter", "Pro plan", "Paid", "$124.00"),
            ("Maya Turner", "Team plan", "Paid", "$248.00"),
        ]
    ):
        for j, text in enumerate(record):
            cell = label(
                root.tr(text), "muted" if not r else "success" if j == 2 else ""
            )
            if r and j == 2:
                cell = badge(root.tr(text), "success")
            if j == 3:
                cell.setAlignment(
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                )
            grid.addWidget(cell, r, j)
    for column, stretch in enumerate((4, 3, 2, 1)):
        grid.setColumnStretch(column, stretch)
    orders.layout().addLayout(grid)
    goal = panel()
    goal.setProperty("role", "goal")
    elevate(goal, "card")
    for w in (
        heading(label(root.tr("Monthly goal"))),
        heading(label("$48,240"), "number"),
        label(root.tr("80.4% of $60,000")),
        bar(root.tr("Monthly goal"), 80),
        label(root.tr("$11,760 remaining"), "muted"),
    ):
        goal.layout().addWidget(w)
    bottom = AdaptiveRow(orders, goal)
    bottom.row.setStretch(0, 2)
    layout.addWidget(bottom)
    return root
