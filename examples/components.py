from PyQt6.QtCore import QDate, Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QBoxLayout,
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDialog,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from .theme import heading, icon
from .tokens import GAP, UNIT


def label(text, role=""):
    w = QLabel(text)
    w.setTextFormat(Qt.TextFormat.PlainText)
    w.setProperty("role", role)
    return w


def button(text, role="secondary"):
    b = QPushButton(text)
    b.setProperty("role", role)
    return b


def panel():
    frame = QFrame()
    frame.setObjectName("panel")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(*[4 * UNIT] * 4)
    layout.setSpacing(2 * UNIT)
    return frame


class AdaptiveRow(QWidget):
    def __init__(self, *widgets):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Maximum)
        self.row = QHBoxLayout(self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(GAP)
        for w in widgets:
            self.row.addWidget(w, 1)

    def resizeEvent(self, event):
        required = sum(
            self.row.itemAt(i).minimumSize().width() for i in range(self.row.count())
        ) + self.row.spacing() * (self.row.count() - 1)
        direction = QBoxLayout.Direction
        self.row.setDirection(
            direction.TopToBottom
            if self.width() < max(required, 560)
            else direction.LeftToRight
        )
        super().resizeEvent(event)


def bar(name, value):
    progress = QProgressBar()
    progress.setAccessibleName(name)
    progress.setTextVisible(False)
    progress.setMaximumHeight(2 * UNIT)
    progress.setValue(value)
    return progress


def stat(name, value, percent):
    card = panel()
    card.layout().addWidget(label(name, "muted"))
    card.layout().addWidget(heading(label(value), "number"))
    card.layout().addWidget(bar(name, percent))
    return card


class SettingsPanel(QWidget):
    submitted = pyqtSignal(str, str, QDate, bool, str)

    def __init__(self):
        super().__init__()
        form = QFormLayout(self)
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form.setLabelAlignment(
            Qt.AlignmentFlag.AlignLeading | Qt.AlignmentFlag.AlignVCenter
        )
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(16)
        self.name = QLineEdit()
        self.name.setPlaceholderText(self.tr("Project name"))
        self.kind = QComboBox()
        self.kind.addItems([self.tr("Editorial"), self.tr("Audio")])
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        self.alert = QCheckBox(self.tr("Send reminders"))
        self.alert.setProperty("switch", True)
        self.path = QLineEdit()
        self.path.setPlaceholderText(self.tr("Select a folder"))
        browse = self.path.addAction(
            icon("folder"), QLineEdit.ActionPosition.TrailingPosition
        )
        browse.setText(self.tr("Browse folders"))
        browse.triggered.connect(self.choose)
        for title, w in [
            (self.tr("&Name"), self.name),
            (self.tr("&Category"), self.kind),
            (self.tr("&Due"), self.date),
            (self.tr("&Folder"), self.path),
        ]:
            form.addRow(title, w)
            w.setAccessibleName(title.replace("&", ""))
        browse.setShortcut("Alt+B")

        form.addRow("", self.alert)
        self.error = label(self.tr("Enter a project name."), "error")
        self.error.hide()
        form.insertRow(1, "", self.error)
        self.save = button(self.tr("&Apply"), "primary")
        form.addRow("", self.save)
        self.save.clicked.connect(self.submit)
        self.name.textChanged.connect(self.error.hide)
        self.name.textChanged.connect(lambda: self.set_invalid(False))

    def choose(self):
        path = QFileDialog.getExistingDirectory(self, self.tr("Choose project folder"))
        if path:
            self.path.setText(path)

    def set_invalid(self, invalid):
        self.name.setProperty("invalid", invalid)
        self.name.setAccessibleDescription(self.error.text() if invalid else "")
        self.name.style().unpolish(self.name)
        self.name.style().polish(self.name)
        self.name.update()

    def submit(self):
        name = self.name.text().strip()
        if not name:
            self.error.show()
            self.name.setFocus()
            self.set_invalid(True)
            return
        self.name.setAccessibleDescription("")
        self.submitted.emit(
            name,
            self.kind.currentText(),
            self.date.date(),
            self.alert.isChecked(),
            self.path.text(),
        )


class Toast(QLabel):
    def __init__(self):
        super().__init__()
        self.setWordWrap(True)
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.timer = QTimer(self, singleShot=True)
        self.timer.timeout.connect(self.hide)
        self.hide()

    def notify(self, message, role="success"):
        self.setText(message)
        self.setProperty("role", role)
        self.style().unpolish(self)
        self.style().polish(self)
        self.show()
        self.timer.start(5000)


class Palette(QDialog):
    def __init__(self, parent, commands):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Commands"))
        layout = QVBoxLayout(self)
        query = QLineEdit(placeholderText=self.tr("Find a command"))
        query.setAccessibleName(query.placeholderText())
        items = QListWidget()
        items.setAccessibleName(self.windowTitle())
        layout.addWidget(query)
        layout.addWidget(items)

        def update(text):
            items.clear()
            items.addItems([k for k in commands if text.casefold() in k.casefold()])
            items.setCurrentRow(0)

        def run():
            if items.currentItem():
                self.accept()
                commands[items.currentItem().text()]()

        query.textChanged.connect(update)
        query.returnPressed.connect(run)
        items.itemActivated.connect(run)
        update("")
