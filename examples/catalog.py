from PyQt6.QtCore import QRegularExpression, QSortFilterProxyModel, Qt
from PyQt6.QtGui import QColor, QPainter, QStandardItem, QStandardItemModel
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from .tokens import BADGE_RADIUS


class StatusDelegate(QStyledItemDelegate):
    """Paint semantic labels without allocating widgets per row."""

    def __init__(self, view, themes, tones):
        super().__init__(view)
        self.themes = themes
        self.tones = tones

    def paint(self, painter, option, index):
        opts = QStyleOptionViewItem(option)
        self.initStyleOption(opts, index)
        text = opts.text
        if text not in self.tones:
            super().paint(painter, option, index)
            return
        tone = getattr(self.themes.colors, self.tones[text])
        opts.text = ""
        opts.widget.style().drawControl(
            QStyle.ControlElement.CE_ItemViewItem, opts, painter, opts.widget
        )
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        bounds = opts.rect.adjusted(8, 2, -8, -2)
        rect = bounds.toRectF()
        rect.setWidth(
            min(bounds.width(), opts.fontMetrics.horizontalAdvance(text) + 16)
        )
        rect.setHeight(min(bounds.height(), opts.fontMetrics.height() + 6))
        rect.moveCenter(bounds.toRectF().center())
        if opts.direction == Qt.LayoutDirection.RightToLeft:
            rect.moveRight(bounds.right())
        else:
            rect.moveLeft(bounds.left())
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(tone.background))
        painter.drawRoundedRect(rect, BADGE_RADIUS, BADGE_RADIUS)
        painter.setPen(QColor(tone.foreground))
        painter.drawText(
            rect,
            Qt.AlignmentFlag.AlignCenter,
            opts.fontMetrics.elidedText(
                text, Qt.TextElideMode.ElideRight, max(0, int(rect.width()) - 10)
            ),
        )
        painter.restore()


class Page(QSortFilterProxyModel):
    def __init__(self, source, size):
        super().__init__(source)
        self.size = size
        self.start = 0

    def filterAcceptsRow(self, row, parent):
        return self.start <= row < self.start + self.size

    def jump(self, start):
        self.start = start
        self.invalidate()

    def sort(self, column, order=Qt.SortOrder.AscendingOrder):
        self.sourceModel().sort(column, order)
        self.jump(self.start)


def model(headers, rows):
    result = QStandardItemModel()
    result.setHorizontalHeaderLabels(headers)
    for row in rows:
        items = []
        for value in row:
            item = QStandardItem()
            item.setData(value, Qt.ItemDataRole.DisplayRole)
            if isinstance(value, (int, float)):
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                )
            item.setToolTip(str(value))
            items.append(item)
        result.appendRow(items)
    for index in range(result.columnCount()):
        first = result.item(0, index)
        if first and isinstance(first.data(Qt.ItemDataRole.DisplayRole), (int, float)):
            result.setHeaderData(
                index,
                Qt.Orientation.Horizontal,
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                Qt.ItemDataRole.TextAlignmentRole,
            )
    return result


class DataTable(QWidget):
    def __init__(self, source, filters, size=6):
        super().__init__()
        self.source = source
        self.search = QLineEdit(placeholderText=self.tr("Search by name"))
        self.search.setClearButtonEnabled(True)
        self.search.setAccessibleName(self.tr("Search by name"))
        self.filter = QComboBox()
        self.filter.addItems([self.tr("All states"), *filters])
        self.filter.setAccessibleName(self.tr("Filter by state"))
        self.names = QSortFilterProxyModel(self)
        self.names.setSourceModel(source)
        self.names.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.states = QSortFilterProxyModel(self)
        self.states.setSourceModel(self.names)
        self.states.setFilterKeyColumn(1)
        self.page = Page(self.states, size)
        self.page.setSourceModel(self.states)
        self.view = QTableView()
        self.view.setMinimumHeight(7 * (self.fontMetrics().height() + 24))
        self.view.setAccessibleName(self.tr("Results"))
        self.view.setAccessibleDescription(
            self.tr("Select a header to sort all matching records.")
        )
        self.view.setModel(self.page)
        self.view.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.view.setShowGrid(False)
        self.view.setAlternatingRowColors(False)
        self.view.verticalHeader().hide()
        self.view.verticalHeader().setDefaultSectionSize(
            self.fontMetrics().height() + 24
        )
        self.view.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        self.view.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.view.horizontalHeader().setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeading | Qt.AlignmentFlag.AlignVCenter
        )
        self.view.horizontalHeader().setMinimumSectionSize(104)
        self.view.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Interactive
        )
        self.view.setColumnWidth(1, 148)
        self.view.sortByColumn(0, Qt.SortOrder.AscendingOrder)
        self.view.setSortingEnabled(True)
        self.prev = QPushButton(self.tr("Previous"))
        self.next = QPushButton(self.tr("Next"))
        self.count = QLabel()
        self.empty = QLabel(
            self.tr("No matches. Clear the search or change the filter."), wordWrap=True
        )
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        top = QHBoxLayout()
        top.addWidget(self.search, 1)
        top.addWidget(self.filter)
        layout.addLayout(top)
        layout.addWidget(self.view, 1)
        layout.addWidget(self.empty, 1)
        bottom = QHBoxLayout()
        bottom.addWidget(self.count, 1)
        bottom.addWidget(self.prev)
        bottom.addWidget(self.next)
        layout.addLayout(bottom)
        self.prev.clicked.connect(lambda: self.show_page(self.page.start - size))
        self.next.clicked.connect(lambda: self.show_page(self.page.start + size))
        self.search.textChanged.connect(self.refresh)
        self.filter.currentIndexChanged.connect(self.refresh)
        self.refresh()

    def refresh(self):
        self.names.setFilterFixedString(self.search.text())
        state = QRegularExpression.escape(self.filter.currentText())
        self.states.setFilterRegularExpression(
            QRegularExpression.anchoredPattern(state)
            if self.filter.currentIndex()
            else ""
        )
        self.show_page(0)

    def show_page(self, start):
        n = self.states.rowCount()
        end = min(n, start + self.page.size)
        self.page.jump(start)
        self.count.setText(
            self.tr("{first}–{last} of {total}").format(
                first=start + 1 if n else 0, last=end, total=n
            )
        )
        self.prev.setEnabled(start > 0)
        self.next.setEnabled(end < n)
        self.view.setVisible(bool(n))
        self.empty.setVisible(not n)
