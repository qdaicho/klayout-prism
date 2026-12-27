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


class Ribbon:
    def __init__(self, window):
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
        native = next((x for x in window.children() if isinstance(x, pya.QToolBar)
                       and x.objectName == "toolbar"), None)
        if native and window.toolBarArea(native) == pya.Qt.TopToolBarArea:
            window.insertToolBar(native, self.bar)
            window.insertToolBarBreak(native)
        else:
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
        for button, action in self.buttons:
            if button.isVisible():
                button.enabled = action.enabled and action.visible
                button.checkable = action.checkable
                button.checked = action.checked


window = pya.MainWindow.instance()
if window and not hasattr(pya, "_prism_ribbon"):
    pya._prism_ribbon = Ribbon(window)
