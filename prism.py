# $autorun
"""Charcoal palette and artwork for KLayout's existing desktop actions."""
import pya


def apply_theme(window):
    import os
    directory = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")
    app = pya.QApplication.instance()
    palette = pya.QApplication.palette
    colors = {
        "Window": "#222329", "Base": "#18191d", "AlternateBase": "#202228",
        "Button": "#30323b", "Text": "#e6ebf6", "WindowText": "#e6ebf6",
        "ButtonText": "#e6ebf6", "Highlight": "#21567c", "HighlightedText": "#ffffff",
        "ToolTipBase": "#323232", "ToolTipText": "#ffffff", "Link": "#66caff",
        "Light": "#494e5c", "Mid": "#363943", "Dark": "#111216",
    }
    for role, color in colors.items():
        palette.setColor(getattr(pya.QPalette, role), pya.QColor(color))
    for role in ("Text", "WindowText", "ButtonText"):
        palette.setColor(pya.QPalette.Disabled, getattr(pya.QPalette, role),
                         pya.QColor("#929292"))
    pya.QApplication.setPalette(palette)
    url = directory.replace(os.sep, "/")
    app.setStyleSheet((app.styleSheet or "") + """
        QMenuBar, QStatusBar { background:#18191d; color:#dee3ef }
        QMenuBar::item { padding:5px 8px }
        QMenuBar::item:selected, QMenu::item:selected { background:#314963 }
        QToolBar { background:#24252b; border:0; border-bottom:1px solid #111216; spacing:3px; padding:3px }
        QToolBar QToolButton:hover { background:#3a404d }
        QToolBar QToolButton:checked, QToolBar QToolButton:pressed { background:#254966 }
        QMainWindow::separator { background:#101115; width:4px; height:4px }
        QTabBar::tab:selected { background:#30333c; border-bottom:2px solid #57dcff; padding:5px }
        QDockWidget { color:#eef1fa; font-weight:600 }
        QDockWidget::title { background:#282a32; padding:6px 8px; border-left:3px solid #50ddff }
        QDockWidget#hp_dock_widget::title { color:#77e5ff }
        QDockWidget#libs_dock_widget::title { color:#ceacff; border-left-color:#b98aff }
        QDockWidget#lp_dock_widget::title { color:#65f4c4; border-left-color:#32e6ae }
        QDockWidget#lt_dock_widget::title { color:#ffc47d; border-left-color:#ffa658 }
        QDockWidget QTreeView { background:#191a20; color:#e4e8f4; border:0; padding:3px; selection-background-color:#284969 }
        QDockWidget QTreeView::item { padding:3px 0 }
        QDockWidget QTreeView::item:hover { background:#303646 }
        QDockWidget QTreeView::item:selected { background:#244b68; color:white }
        QFrame#lvl_frame, QFrame#lcp_buttons { background:#22242b; color:#cbd5ee }
        QDockWidget { titlebar-close-icon:url("ICONS/close.svg"); titlebar-normal-icon:url("ICONS/float.svg") }
        QDockWidget::close-button:hover, QDockWidget::float-button:hover { background:#46516a }
        QDockWidget#hp_dock_widget { color:#77e5ff }
        QDockWidget#libs_dock_widget { color:#ceacff }
        QDockWidget#lp_dock_widget { color:#65f4c4 }
        QDockWidget#lt_dock_widget { color:#ffc47d }
        QFrame#libs QComboBox { padding:4px; background:#302d41; color:#e8dcff }
        QFrame#lvl_frame QSpinBox { padding:2px; color:#9ceaff }
        QWidget#lt QCheckBox::indicator { width:11px; height:11px; border:1px solid #7a869e; border-radius:3px; background:#17191f }
        QWidget#lt QCheckBox::indicator:checked { background:#15755f; border-color:#50e1ba; image:url("ICONS/check.svg") }
        QWidget#lt QCheckBox::indicator:indeterminate { background:#97663b; border-color:#ffb272 }
        QFrame#panel { background:#262932; border-bottom:1px solid #16171c }
        QWidget#lt QCheckBox { color:#d7dff0; padding:3px 5px; background:#252832 }
        QWidget#lt QCheckBox:hover { background:#35425a; color:white }
        QFrame#lcp_buttons QToolButton:hover { background:#394354 }
    """.replace("ICONS", url) + "".join(
        "QToolButton#%s { qproperty-icon: url(\"%s\"); border:0; padding:2px; }"
        % (name, url + "/" + name + ".svg")
        for name in ("lcp_dd", "lcp_d", "lcp_u", "lcp_uu")
    ))

    menu = window.menu()
    # Resolve native actions without replacing commands or shortcuts.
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
            icon = os.path.join(directory, key + ".svg")
            if menu.is_valid(path) and os.path.isfile(icon):
                menu.action(path).icon = icon


    def refresh():
        icons = {}

        def artwork(key):
            if key not in icons:
                icons[key] = pya.QIcon(os.path.join(directory, key + ".svg"))
            return icons[key]

        # klive publishes status through its artwork. Compare rendered images
        # only when its action changes, without importing or starting klive.
        import sys
        server = sys.modules.get("klive_server")
        states = {}
        for attr, name in (("off", "offline"), ("recv", "receiving"), ("live", "reset_server")):
            source = getattr(server, attr, None)
            if isinstance(source, str) and os.path.isfile(source):
                states[name] = pya.QIcon(source).pixmap(24, 24).toImage()

        def decorate(action, key):
            if key == "reset_server":
                if any(action.icon.cacheKey() == artwork(n).cacheKey() for n in states):
                    return
                current = action.icon.pixmap(24, 24).toImage()
                key = next((n for n, image in states.items() if image == current), key)
            if key == "metaports" and "Hide" in action.iconText:
                key = "ports_on"
            if key == "combine_mode" and action.text != "Add":
                return
            icon = artwork(key)
            if not icon.pixmap(24, 24).isNull() and action.icon.cacheKey() != icon.cacheKey():
                action.icon = icon

        for widget in window.children():
            if widget.objectName == "toolbar":
                for action in widget.actions():
                    key = action.objectName
                    if key in ("reset_server", "metaports", "cir_sim", "verification",
                               "coordinates", "technology_selector", "combine_mode"):
                        decorate(action, key)
                        if key in ("reset_server", "metaports", "combine_mode", "technology_selector"):
                            action.changed.connect(lambda *args, a=action, k=key: decorate(a, k))

    # Plugins register their toolbar items during startup.
    timer = pya.QTimer(window)
    timer.setSingleShot(True)
    timer.timeout.connect(refresh)
    timer.start(0)
    pya._prism_startup = timer


window = pya.MainWindow.instance()
if window:
    apply_theme(window)
