"""Reusable controls and a non-dashboard export preferences example."""

from PyQt6.QtCore import QEvent, QSize, Qt, QTimer
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QRadioButton,
    QSizePolicy,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from .components import AdaptiveRow, button, label, panel
from .theme import heading, icon
from .tokens import GAP, ICON


def icon_button(name, title):
    b = button("", "icon")
    b.setIcon(icon(name))
    b.setIconSize(QSize(ICON, ICON))
    b.setToolTip(title)
    b.setAccessibleName(title)
    return b


def badge(text, tone):
    w = heading(label(text), "caption")
    w.setProperty("badge", tone)
    w.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
    return w


class IconTile(QLabel):
    """Recolor the SVG alpha mask when the palette or screen changes."""

    def __init__(self, name, tone):
        super().__init__()
        self.source = icon(name)
        self.setProperty("tile", tone)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAccessibleName(name)
        self.refresh()

    def refresh(self):
        pixmap = self.source.pixmap(QSize(ICON, ICON), self.devicePixelRatioF())
        painter = QPainter(pixmap)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        painter.fillRect(pixmap.rect(), self.palette().windowText().color())
        painter.end()
        self.setPixmap(pixmap)

    def event(self, event):
        result = super().event(event)
        if event.type() in (
            QEvent.Type.Polish,
            QEvent.Type.PaletteChange,
            QEvent.Type.DevicePixelRatioChange,
        ) and hasattr(self, "source"):
            self.refresh()
        return result


def titled(name, title, tone="info"):
    row = QHBoxLayout()
    row.setSpacing(12)
    row.addWidget(IconTile(name, tone))
    row.addWidget(heading(label(title), "card"), 1)
    return row


def switch(text):
    control = QCheckBox(text)
    control.setProperty("switch", True)
    return control


class ExportPreferences(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(GAP)
        options = panel()
        options.layout().addLayout(titled("folder", self.tr("Output options")))
        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form.setLabelAlignment(
            Qt.AlignmentFlag.AlignLeading | Qt.AlignmentFlag.AlignVCenter
        )
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(12)
        self.filename = QLineEdit("Studio collection")
        self.filename.setClearButtonEnabled(True)
        self.filename.addAction(
            icon("folder"), QLineEdit.ActionPosition.LeadingPosition
        ).setEnabled(False)
        self.kind = QComboBox()
        self.kind.addItems(["PNG", "JPEG", "WebP"])
        self.count = QSpinBox()
        self.count.setRange(1, 999)
        self.quality = QSlider(Qt.Orientation.Horizontal)
        self.quality.setRange(1, 100)
        self.quality.setValue(85)
        quality = QHBoxLayout()
        quality.addWidget(self.quality)
        value = label("85%")
        quality.setSpacing(12)
        quality.addWidget(value)
        self.quality.valueChanged.connect(lambda v: value.setText(f"{v}%"))
        for title, w in [
            (self.tr("File &name"), self.filename),
            (self.tr("&Format"), self.kind),
            (self.tr("&Copies"), self.count),
            (self.tr("&Quality"), self.quality),
        ]:
            w.setAccessibleName(title.replace("&", ""))
            form.addRow(title, quality if w is self.quality else w)
        form.labelForField(quality).setBuddy(self.quality)
        options.layout().addLayout(form)
        options.layout().addStretch()
        prefs = panel()
        prefs.layout().addLayout(titled("target", self.tr("Delivery"), "warning"))
        self.local = QRadioButton(self.tr("Local folder"))
        self.local.setChecked(True)
        self.archive = QRadioButton(self.tr("Compressed archive"))
        self.metadata = QCheckBox(self.tr("Include metadata"))
        self.metadata.setChecked(True)
        self.notify = switch(self.tr("Notify when complete"))
        self.notify.setChecked(True)
        for w in (self.local, self.archive, self.metadata, self.notify):
            prefs.layout().addWidget(w)
        prefs.layout().addStretch()
        layout.addWidget(AdaptiveRow(options, prefs))
        preview = panel()
        col = preview.layout()
        col.addWidget(heading(label(self.tr("Export preview"))))
        self.summary = label("", "muted")
        self.summary.setWordWrap(True)
        col.addWidget(self.summary)
        actions = QHBoxLayout()
        self.reset = button(self.tr("Reset"), "danger")
        self.reset.setIcon(icon("trash"))
        self.reset.clicked.connect(self.restore)
        actions.addWidget(self.reset)
        actions.addStretch()
        self.run = button(self.tr("Test export"), "primary")
        self.run.clicked.connect(self.start)
        self.timer = QTimer(self, singleShot=True)
        self.timer.timeout.connect(self.finish)
        actions.addWidget(self.run)
        col.addLayout(actions)
        layout.addWidget(preview)
        states = panel()
        states.layout().addWidget(heading(label(self.tr("Queue states"))))
        for text, tone, desc in [
            ("Ready", "info", "Waiting to start"),
            ("Complete", "success", "Saved to destination"),
            ("Review", "warning", "Check the selected format"),
            ("Failed", "error", "Choose a writable folder"),
        ]:
            row = QHBoxLayout()
            row.addWidget(badge(self.tr(text), tone))
            description = label(self.tr(desc), "muted")
            description.setWordWrap(True)
            row.addWidget(description, 1)
            states.layout().addLayout(row)
        layout.addWidget(states)
        layout.addStretch()
        for signal in (
            self.filename.textChanged,
            self.kind.currentTextChanged,
            self.count.valueChanged,
            self.quality.valueChanged,
            self.archive.toggled,
            self.metadata.toggled,
            self.notify.toggled,
        ):
            signal.connect(self.update_summary)
        self.update_summary()

    def update_summary(self):
        self.run.setEnabled(
            bool(self.filename.text().strip()) and not self.timer.isActive()
        )
        self.summary.setText(
            self.tr("{file}.{ext}   ·   Copies: {n}   ·   {q}%   ·   {dest}").format(
                file=self.filename.text(),
                ext=self.kind.currentText().lower(),
                n=self.count.value(),
                q=self.quality.value(),
                dest=self.archive.text()
                if self.archive.isChecked()
                else self.local.text(),
            )
        )

    def restore(self):
        self.timer.stop()
        self.run.setText(self.tr("Test export"))
        self.filename.setText("Studio collection")
        self.kind.setCurrentIndex(0)
        self.local.setChecked(True)
        self.metadata.setChecked(True)
        self.notify.setChecked(True)
        self.count.setValue(1)
        self.quality.setValue(85)
        self.update_summary()

    def start(self):
        self.run.setDisabled(True)
        self.run.setText(self.tr("Testing…"))
        self.timer.start(800)

    def finish(self):
        self.run.setText(self.tr("Test export"))
        self.update_summary()
        self.summary.setText(self.tr("Preview complete. No files written."))
