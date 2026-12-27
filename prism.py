# $autorun
"""Prism ribbon for the KLayout desktop application."""
import os
import pya

GROUPS = {
    "Layout": ("file_menu", "new_layout:New open:Open save:Save"),
    "History": ("edit_menu", "undo:Undo redo:Redo"),
    "Tools": ("@toolbar", "select:Select move:Move ruler:Ruler"),
    "Draw": ("@toolbar", "box:Box polygon:Polygon path:Path text:Text instance:Instance"),
    "Clipboard": ("edit_menu", "copy:Copy paste:Paste delete:Delete"),
    "Zoom": ("zoom_menu", "zoom_fit:Fit zoom_in:In zoom_out:Out"),
    "Display": ("view_menu", "show_grid:Grid show_layer_panel:Layers show_hierarchy_panel:Cells show_navigator:Navigator"),
    "Export": ("file_menu", "save_as:Save… screenshot:Capture"),
}
PAGES = (
    ("Home", "Layout History Tools Draw Zoom"),
    ("File", "Layout Export"),
    ("Edit", "History Clipboard Tools Draw"),
    ("View", "Zoom Display"),
)
STYLE = """
QToolBar { background:#12151e; border:0; spacing:0 }
QTabWidget::pane { border:0; background:#1b202c }
QTabBar::tab { background:#12151e; color:#bdc8df; padding:5px 18px; border-bottom:2px solid transparent }
QTabBar::tab:selected { background:#22293a; color:white; border-color:#42e5ff }
QTabBar::tab:hover { background:#303a50 }
QScrollArea, QWidget#strip { background:#1b202c; border:0 }
QWidget#group { border-right:1px solid #363f53 }
QLabel { color:#9eadc7; font-size:11px }
QToolButton { color:#f5f7ff; border:1px solid transparent; padding:3px; border-radius:5px }
QToolButton:hover { background:#34405e }
QToolButton:checked, QToolButton:pressed { background:#204367; border-color:#39caff }
QToolButton:disabled { color:#808a9c }
"""


DARK = """
QWidget { background-color:#1b202c; color:#e4ebf7; selection-background-color:#24568b; selection-color:white }
QWidget:disabled { color:#838fa6 }
QMenuBar, QStatusBar, QToolBar, QTabBar, QDockWidget::title { background:#12151e }
QDockWidget::title { padding:5px; color:#cddaf1 }
QMenuBar::item { padding:4px 8px }
QMenuBar::item:selected, QMenu::item:selected, QAbstractItemView::item:selected { background:#24568b; color:white }
QMenu { border:1px solid #39465d }
QMenu::separator { height:1px; background:#39465d; margin:4px }
QMainWindow::separator, QSplitter::handle { background:#10141c; width:4px; height:4px }
QTreeView, QListView, QTableView, QTextEdit, QPlainTextEdit, QLineEdit, QAbstractSpinBox {
 background:#151924; alternate-background-color:#1c2230; border:1px solid #303949; gridline-color:#343e50 }
QLineEdit:focus, QAbstractSpinBox:focus { border-color:#42c6ff }
QHeaderView::section, QTableCornerButton::section { background:#242c3b; border:1px solid #303949; padding:3px }
QTabWidget::pane { border:0 }
QTabBar::tab { background:#171c27; color:#b8c6dd; padding:5px 10px; border-bottom:2px solid transparent }
QTabBar::tab:selected { background:#252f43; color:white; border-bottom:2px solid #42e5ff }
QPushButton, QComboBox { background:#283244; border:1px solid #445069; border-radius:3px; padding:4px 8px }
QToolButton { border:1px solid transparent; border-radius:3px }
QToolButton:hover, QPushButton:hover, QComboBox:hover, QTabBar::tab:hover { background:#35435b }
QToolButton:checked, QPushButton:pressed, QPushButton:default { background:#205587 }
QToolTip { background:#283244; color:white; border:1px solid #52637e; padding:3px }
QScrollBar { background:#171c27; border:0 }
QScrollBar::handle { background:#49556c; border-radius:4px; min-height:18px; min-width:18px }
QScrollBar::handle:hover { background:#627593 }
QScrollBar::add-line, QScrollBar::sub-line { width:0; height:0 }
QScrollBar::add-page, QScrollBar::sub-page { background:transparent }
QStatusBar::item { border:0 }
"""


class Ribbon:
    def __init__(self, window):
        self.window = window
        self.pending_toolbar = True
        app = pya.QApplication.instance()
        palette = pya.QApplication.palette
        for role, color in (("Window", "#1b202c"), ("Base", "#10141e"),
                            ("Text", "#e4ebf7"), ("WindowText", "#e4ebf7"),
                            ("Button", "#283244"), ("ButtonText", "#e4ebf7"),
                            ("Highlight", "#24568b"), ("HighlightedText", "#ffffff")):
            palette.setColor(getattr(pya.QPalette, role), pya.QColor(color))
        pya.QApplication.setPalette(palette)
        app.setStyleSheet((app.styleSheet or "") + DARK)
        self.menu = window.menu()
        self.bar = pya.QToolBar("Prism", window)
        self.bar.objectName = "PrismRibbon"
        self.bar.movable = False
        self.bar.setStyleSheet(STYLE)
        self.tabs = pya.QTabWidget()
        self.buttons = []
        self.widgets = []
        self.icons = {}
        for title, groups in PAGES:
            scroll = pya.QScrollArea()
            strip = pya.QWidget()
            strip.objectName = "strip"
            row = pya.QHBoxLayout(strip)
            row.setContentsMargins(4, 2, 4, 2)
            for group in groups.split():
                self.add_group(row, group)
            row.addStretch(1)
            scroll.setWidget(strip)
            scroll.widgetResizable = True
            self.widgets.extend([scroll, strip, row])
            self.tabs.addTab(scroll, title)
        height = max(88, strip.sizeHint().height) + self.tabs.tabBar().sizeHint.height
        self.tabs.setFixedHeight(height + 18)
        self.bar.addWidget(self.tabs)
        window.addToolBarBreak(pya.Qt.TopToolBarArea)
        window.addToolBar(pya.Qt.TopToolBarArea, self.bar)
        self.timer = pya.QTimer(self.bar)
        self.timer.timeout.connect(self.sync)
        self.timer.start(350)
        self.sync()

    def add_group(self, row, name):
        prefix, entries = GROUPS[name]
        panel = pya.QWidget()
        panel.objectName = "group"
        column = pya.QVBoxLayout(panel)
        column.setContentsMargins(4, 2, 7, 2)
        column.setSpacing(1)
        tools = pya.QHBoxLayout()
        tools.setSpacing(2)
        column.addLayout(tools)
        for entry in entries.split():
            key, label = entry.split(":")
            path = prefix + "." + key
            if not self.menu.is_valid(path):
                continue
            action = self.menu.action(path)
            if not action.visible:
                continue
            button = pya.QToolButton()
            button.text = label
            button.toolTip = action.title.replace("&", "")
            button.setToolButtonStyle(pya.Qt.ToolButtonTextUnderIcon)
            button.setMinimumWidth(55)
            if key not in self.icons:
                filename = os.path.join(os.path.dirname(__file__), "icons", key + ".svg")
                self.icons[key] = pya.QIcon(filename)
            button.icon = self.icons[key]
            button.iconSize = pya.QSize(30, 30)
            button.clicked.connect(lambda *args, a=action: a.trigger() if a.enabled and a.visible else None)
            tools.addWidget(button)
            self.buttons.append((button, action))
        if tools.count():
            caption = pya.QLabel(name.upper())
            caption.setAlignment(pya.Qt.AlignCenter)
            column.addWidget(caption)
            row.addWidget(panel)
            self.widgets.extend([panel, column, tools, caption])

    def sync(self):
        if self.pending_toolbar:
            for child in self.window.children():
                if child.objectName == "toolbar" and hasattr(child, "hide"):
                    action = self.menu.action("view_menu.show_toolbar")
                    if action.checked:
                        action.trigger()
                    child.hide()
                    self.pending_toolbar = False
                    break
        for button, action in self.buttons:
            if button.isVisible():
                button.enabled = action.enabled and action.visible
                button.checkable = action.checkable
                button.checked = action.checked


window = pya.MainWindow.instance()
if window and not hasattr(pya, "_prism_ribbon"):
    pya._prism_ribbon = Ribbon(window)
