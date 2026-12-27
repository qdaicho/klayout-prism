# $autorun
"""Charcoal palette and artwork for KLayout's existing desktop actions."""
import pya


def apply_theme(window):
    import os
    app = pya.QApplication.instance()
    palette = pya.QApplication.palette
    colors = {
        "Window": "#262626", "Base": "#171717", "AlternateBase": "#202020",
        "Button": "#303030", "Text": "#ededed", "WindowText": "#ededed",
        "ButtonText": "#ededed", "Highlight": "#365c72", "HighlightedText": "#ffffff",
        "ToolTipBase": "#323232", "ToolTipText": "#ffffff", "Link": "#66caff",
        "Light": "#484848", "Mid": "#353535", "Dark": "#121212",
    }
    for role, color in colors.items():
        palette.setColor(getattr(pya.QPalette, role), pya.QColor(color))
    for role in ("Text", "WindowText", "ButtonText"):
        palette.setColor(pya.QPalette.Disabled, getattr(pya.QPalette, role),
                         pya.QColor("#929292"))
    pya.QApplication.setPalette(palette)
    app.setStyleSheet((app.styleSheet or "") + """
        QMenuBar, QStatusBar, QDockWidget::title { background:#202020 }
        QToolBar { background:#282828; border:0; border-bottom:1px solid #101010 }
        QToolBar QToolButton:hover { background:#404040 }
        QToolBar QToolButton:checked, QToolBar QToolButton:pressed {
            background:#304655 }
        QMainWindow::separator { background:#151515 }
        QTabBar::tab:selected { background:#343434; border-bottom:2px solid #60caff }
    """)

    menu = window.menu()
    # Leave dynamic mode, technology and extension artwork under their owners' control.
    groups = {
        "@toolbar": "prev_display_state next_display_state select move ruler polygon box text path instance partial",
        "file_menu": "new_layout open save save_as screenshot",
        "edit_menu": "undo redo copy paste delete",
        "zoom_menu": "zoom_fit zoom_in zoom_out",
        "view_menu": "show_grid show_layer_panel show_hierarchy_panel show_navigator",
    }
    for prefix, keys in groups.items():
        for key in keys.split():
            path = prefix + "." + key
            icon = os.path.join(os.path.dirname(__file__), "icons", key + ".svg")
            if menu.is_valid(path) and os.path.isfile(icon):
                menu.action(path).icon = icon


window = pya.MainWindow.instance()
if window:
    apply_theme(window)
