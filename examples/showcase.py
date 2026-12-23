import sys

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QKeySequence
from PyQt6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QComboBox,
    QDockWidget,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QMainWindow,
    QMenu,
    QMessageBox,
    QProgressBar,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QStackedWidget,
    QTabWidget,
    QToolBar,
    QTreeView,
    QVBoxLayout,
    QWidget,
)

from .catalog import DataTable, StatusDelegate, model
from .components import (
    AdaptiveRow,
    Palette,
    SettingsPanel,
    Toast,
    bar,
    button,
    label,
    panel,
)
from .controls import ExportPreferences, icon_button, titled
from .overview import Ring, overview
from .theme import ThemeManager, heading, icon, install_font
from .tokens import ICON, RAIL, SIDEBAR


def scroll(content):
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setFrameShape(QScrollArea.Shape.NoFrame)
    area.setWidget(content)
    return area


class Studio(QMainWindow):
    def __init__(self, themes):
        super().__init__()
        self.themes = themes
        self.setWindowTitle(self.tr("Folio Studio"))
        self.setWindowIcon(icon("mark"))
        self.setMinimumSize(420, 360)
        shell = QWidget()
        self.setCentralWidget(shell)
        body = QHBoxLayout(shell)
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        self.rail = panel()
        self.rail.setObjectName("rail")
        self.rail.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        body.addWidget(self.rail)
        brand = self.brand = heading(button(" Workspace", "ghost"), "section")
        brand.setIcon(self.windowIcon())
        brand.setIconSize(QSize(24, 24))
        brand.setToolTip(self.tr("Toggle navigation"))
        brand.clicked.connect(self.toggle_rail)
        self.rail.layout().addWidget(brand)
        self.rail.layout().addSpacing(24)
        self.groups = []

        def group(title):
            caption = heading(label(title), "caption")
            self.groups.append(caption)
            self.rail.layout().addWidget(caption)

        group(self.tr("Main menu"))
        self.pages = QStackedWidget()
        self.pages.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.nav = QButtonGroup(self)
        self.names = [
            self.tr("Projects"),
            self.tr("Activity"),
            self.tr("Settings"),
            self.tr("Overview"),
            self.tr("Controls"),
        ]
        self.commands = {}
        for index in (3, 0, 1, 4, 2):
            if index == 4:
                self.rail.layout().addSpacing(12)
                line = QFrame()
                line.setObjectName("divider")
                line.setFixedHeight(1)
                self.rail.layout().addWidget(line)
                group(self.tr("Manage"))
            title = self.names[index]
            b = button("  " + title, "ghost")
            b.setIcon(
                icon(("projects", "activity", "gear", "overview", "controls")[index])
            )
            b.setCheckable(True)
            b.setIconSize(QSize(ICON, ICON))
            b.setAccessibleName(title)
            b.setToolTip(title)
            self.nav.addButton(b, index)
            self.rail.layout().addWidget(b)
            self.commands[title] = lambda i=index: self.navigate(i)
        self.nav.idClicked.connect(self.navigate)
        self.rail.layout().addStretch()
        shortcut = self.shortcut = button("  " + self.tr("Commands"), "ghost")
        shortcut.setToolTip(
            QKeySequence("Ctrl+K").toString(QKeySequence.SequenceFormat.NativeText)
        )
        shortcut.setIcon(icon("command"))
        shortcut.setAccessibleName(self.tr("Commands"))
        shortcut.clicked.connect(self.palette_dialog)
        self.rail.layout().addWidget(shortcut)
        right = QVBoxLayout()
        body.addLayout(right, 1)
        top = QToolBar()
        top.setMovable(False)
        right.setContentsMargins(24, 20, 24, 20)
        right.setSpacing(16)
        menu = QMenu(self)
        menu.setToolTipsVisible(True)

        def action(title, shortcut, callback):
            a = menu.addAction(title)
            a.setShortcut(QKeySequence(shortcut))
            a.triggered.connect(callback)
            self.addAction(a)
            return a

        action(
            self.tr("Navigation"),
            "Ctrl+B",
            self.toggle_rail,
        )
        action(self.tr("Commands"), "Ctrl+K", self.palette_dialog)
        self.inspector = QDockWidget(self.tr("Inspector"), self)
        self.detail = label(self.tr("Select a project"))
        self.detail.setWordWrap(True)
        self.inspector.setWidget(self.detail)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.inspector)
        self.inspector.hide()
        menu.addAction(self.inspector.toggleViewAction())

        density = menu.addAction(self.tr("Compact spacing"))
        density.setCheckable(True)
        density.toggled.connect(self.density)
        self.menu_button = icon_button("more", self.tr("Workspace menu"))
        self.menu_button.setMenu(menu)
        self.menu_button.setProperty("role", "menu")
        top.addWidget(self.menu_button)
        search = icon_button("search", self.tr("Search projects"))
        search.clicked.connect(self.find_project)
        top.addWidget(search)

        self.theme = QComboBox()
        self.theme.setProperty("toolbar", True)
        self.theme.setAccessibleName(self.tr("Appearance"))
        for mode in ("System", "Light", "Dark"):
            self.theme.addItem(
                icon({"System": "monitor", "Light": "sun", "Dark": "moon"}[mode]),
                self.tr(mode),
                mode,
            )
        self.theme.currentIndexChanged.connect(
            lambda: self.themes.apply(self.theme.currentData())
        )
        top.addWidget(self.theme)
        head = QHBoxLayout()
        home = self.home = icon_button("sidebar", self.tr("Back to overview"))
        home.clicked.connect(lambda: self.navigate(3))
        head.addWidget(home)

        self.title = heading(label(""), "page")
        self.title.setWordWrap(True)
        self.brand.setAccessibleName(self.tr("Toggle navigation"))
        head.setSpacing(12)
        head.addWidget(self.title, 1)
        head.addWidget(top)
        right.addLayout(head)
        self.toast = Toast()
        right.addWidget(self.toast)
        right.addWidget(self.pages, 1)

        states = [self.tr("In progress"), self.tr("In review"), self.tr("Complete")]
        titles = [
            "Atlas of sound",
            "Botanical studies",
            "City archives",
            "Design notes",
            "Field recordings",
            "Garden journal",
            "Harbour lights",
            "Inland routes",
            "June issue",
            "Kitchen stories",
            "Local voices",
            "Morning edition",
        ]
        assignments = [0, 1, 2, 0, 2, 2, 1, 0, 2, 2, 0, 2]
        source = model(
            [self.tr("Project"), self.tr("State"), self.tr("Files")],
            [
                (name, states[assignments[i]], (i * 17) % 51 + 8 + i)
                for i, name in enumerate(titles)
            ],
        )
        self.table = DataTable(source, states)
        self.table.view.setItemDelegateForColumn(
            1,
            StatusDelegate(
                self.table.view,
                themes,
                dict(zip(states, ("info", "warning", "success"))),
            ),
        )
        self.table.search.addAction(
            icon("search"), self.table.search.ActionPosition.LeadingPosition
        ).setEnabled(False)
        self.table.view.selectionModel().currentRowChanged.connect(self.inspect)
        find = menu.addAction(self.tr("Search projects"))
        self.addAction(find)
        find.setShortcut(QKeySequence.StandardKey.Find)
        find.triggered.connect(self.find_project)
        projects = QWidget()
        grid = QVBoxLayout(projects)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(16)
        cards = []
        for i, state in enumerate(states):
            summary = panel()
            summary.layout().addLayout(
                titled(
                    ("folder", "target", "bag")[i],
                    state,
                    ("info", "warning", "success")[i],
                )
            )
            summary.layout().addWidget(
                heading(label(str(assignments.count(i))), "number")
            )
            cards.append(summary)
        self.cards = AdaptiveRow(*cards)
        grid.addWidget(self.cards)
        card = panel()
        card.layout().addWidget(self.table)
        grid.addWidget(card, 1)
        self.pages.addWidget(scroll(projects))
        tabs = QTabWidget()
        split = QSplitter()
        self.tree = QTreeView()
        self.outline = model([self.tr("Collection"), self.tr("Files")], [])
        for i, state in enumerate(states):
            group_model = model(
                [],
                [
                    (
                        state,
                        sum(
                            source.item(j, 2).data(Qt.ItemDataRole.DisplayRole)
                            for j, k in enumerate(assignments)
                            if i == k
                        ),
                    )
                ],
            )
            group = group_model.takeRow(0)
            for j, k in enumerate(assignments):
                if i == k:
                    group[0].appendRow(
                        [source.item(j, 0).clone(), source.item(j, 2).clone()]
                    )
            self.outline.appendRow(group)
        self.tree.setModel(self.outline)
        self.tree.expandAll()
        self.tree.header().setStretchLastSection(False)
        self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tree.header().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        self.tree.setMinimumWidth(220)
        self.tree.setUniformRowHeights(True)
        self.tree.setAccessibleName(self.tr("Project outline"))
        self.tree.setEditTriggers(self.table.view.editTriggers())
        outline_panel = panel()
        outline_panel.layout().addLayout(titled("folder", self.tr("Project library")))
        outline_panel.layout().addWidget(self.tree)
        split.addWidget(outline_panel)
        split.setHandleWidth(16)
        split.setChildrenCollapsible(False)
        chart = panel()
        chart.layout().addLayout(
            titled("bag", self.tr("Storage allocation"), "success")
        )
        storage = heading(Ring(themes, [55, 35, 10], "130 GB"), "section")
        storage.setAccessibleName(self.tr("130 gigabytes used"))
        chart.layout().addWidget(storage, 1)
        for i, (name, value) in enumerate(
            [("Audio", 72), ("Images", 46), ("Text", 12)]
        ):
            line = QHBoxLayout()
            line.addWidget(label(self.tr(name)), 1)
            line.addWidget(heading(label(f"{value} GB"), "card"))
            chart.layout().addLayout(line)
            meter = bar(name, round(100 * value / 130))
            meter.setProperty("tone", str(i))
            chart.layout().addWidget(meter)
        chart.layout().addSpacing(12)
        chart.layout().addWidget(label(self.tr("70 GB available"), "muted"))
        split.addWidget(chart)
        split.setStretchFactor(0, 2)
        split.setStretchFactor(1, 1)
        tabs.addTab(split, self.tr("Library"))
        feedback = panel()
        busy = QProgressBar()
        busy.setRange(0, 0)
        busy.setAccessibleName(self.tr("Loading preview"))
        self.loading = label(self.tr("Loading preview…"))
        feedback.layout().addWidget(self.loading)
        feedback.layout().addWidget(busy)
        cancel = button(self.tr("Cancel preview"), "danger")
        cancel.clicked.connect(lambda: self.cancel(busy, cancel))
        feedback.layout().addWidget(cancel)
        feedback.layout().addStretch()
        tabs.addTab(feedback, self.tr("Loading example"))
        self.pages.addWidget(scroll(tabs))
        self.settings = SettingsPanel()
        self.settings.submitted.connect(self.preview)
        form = panel()
        form.layout().addLayout(titled("folder", self.tr("Project details")))
        form.layout().addWidget(self.settings)
        form.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        wrapper = QWidget()
        settings_layout = QVBoxLayout(wrapper)
        settings_layout.setContentsMargins(0, 0, 0, 0)
        settings_layout.addWidget(form)
        settings_layout.addStretch()
        self.pages.addWidget(scroll(wrapper))
        self.pages.addWidget(scroll(overview(themes, lambda: self.navigate(0))))
        self.controls = ExportPreferences()
        self.pages.addWidget(scroll(self.controls))
        self.navigate(3)
        self.compact = None
        self.resize(
            QSize(1260, 800).boundedTo(self.screen().availableGeometry().size())
        )

    def preview(self, *values):
        self.preview_values = values
        self.toast.notify(self.tr("Settings applied to this preview."))

    def cancel(self, busy, cancel):
        if (
            QMessageBox.question(self, self.tr("Preview"), self.tr("Stop loading?"))
            == QMessageBox.StandardButton.Yes
        ):
            busy.hide()
            cancel.setText(self.tr("Preview stopped"))
            cancel.setEnabled(False)
            self.loading.hide()

    def inspect(self, index):
        if index.isValid():
            self.detail.setText(str(index.siblingAtColumn(0).data()))

    def find_project(self):
        self.navigate(0)
        self.table.search.setFocus()

    def palette_dialog(self):
        dialog = Palette(self, self.commands)
        dialog.exec()
        dialog.deleteLater()

    def navigate(self, index):
        self.pages.setCurrentIndex(index)
        self.home.setVisible(index != 3 and self.width() >= 800)
        self.title.setText(
            self.tr("Business overview") if index == 3 else self.names[index]
        )
        self.nav.button(index).setChecked(True)
        if self.width() < 800:
            self.rail.hide()

    def density(self, compact):
        self.themes.set_compact(compact)
        self.table.view.verticalHeader().setDefaultSectionSize(
            self.fontMetrics().height() + (16 if compact else 24)
        )
        for w in self.pages.findChildren(QFrame, "panel"):
            w.layout().setContentsMargins(*([12 if compact else 16] * 4))
            w.layout().setSpacing(4 if compact else 8)

    def toggle_rail(self):
        if self.width() < 800:
            self.rail.setVisible(self.rail.isHidden())
        else:
            self.collapse(not self.rail.property("collapsed"))

    def collapse(self, small):
        self.rail.setProperty("collapsed", small)
        self.rail.setMinimumWidth(RAIL if small else SIDEBAR)
        self.rail.layout().setContentsMargins(*([8, 16, 8, 16] if small else [16] * 4))
        for w in self.groups:
            w.setVisible(not small)
        for b in [self.brand, self.shortcut, *self.nav.buttons()]:
            if b.property("full") is None:
                b.setProperty("full", b.text())
            b.setText("" if small else b.property("full"))
            b.style().unpolish(b)
            b.style().polish(b)

    def resizeEvent(self, event):
        compact = self.width() < 800
        if getattr(self, "last_band", None) != (compact, self.width() < 1000):
            self.last_band = (compact, self.width() < 1000)
            self.collapse(self.width() < 1000)
        if compact != self.compact:
            self.home.setVisible(not compact and self.pages.currentIndex() != 3)
            self.rail.setVisible(not compact)
            self.compact = compact
        super().resizeEvent(event)


def create():
    app = QApplication.instance() or QApplication(sys.argv)
    app.setStyle("Fusion")
    install_font(app)
    return app, Studio(ThemeManager(app))


if __name__ == "__main__":
    app, window = create()
    window.show()
    sys.exit(app.exec())
