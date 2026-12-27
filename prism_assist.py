# $autorun
"""Read-only context hints for the KLayout desktop. No external packages."""
import pya


def value(obj, name, default=None):
    # KLayout exposes some getters as methods and others as properties.
    item = getattr(obj, name, default)
    return item() if callable(item) else item


COLORS = {
    "tool": ("#73dcff", "#203b4a"),
    "layer": ("#69edc2", "#163e38"),
    "cell": ("#c9afff", "#382e50"),
    "warning": ("#ffca75", "#493622"),
    "selection": ("#97caff", "#233b59"),
}
DRAW = {"box", "polygon", "path", "text"}
GUIDE = {
    "move": "Pick an object to move",
    "partial": "Select an edge or vertex to edit",
    "ruler": "Measure between points",
    "instance": "Choose a cell in Tool Options or Libraries",
    "select": "Select an object to inspect it",
}


class PrismAssist:
    def __init__(self, window):
        self.window = window
        self.menu = window.menu()
        self.bar = value(window, "statusBar")
        self.label = pya.QLabel(self.bar)
        self.label.objectName = "PrismAssist"
        self.label.setTextFormat(pya.Qt.PlainText)
        self.label.setFocusPolicy(pya.Qt.NoFocus)
        self.label.setMinimumWidth(0)
        self.label.hide()
        # Position before the coordinate readout on the standard status bar.
        self.bar.insertWidget(4, self.label)
        self.highlight = None
        self.last = None
        self.settings = pya.QSettings("KLayoutPrism", "Assist")
        self.toggle = pya.Action()
        self.toggle.title = "Prism Assist"
        self.toggle.checkable = True
        self.toggle.checked = str(self.settings.value("enabled", "1")) not in ("0", "false")
        self.toggle.on_triggered = self.switch
        self.menu.insert_item("view_menu.end", "prism_assist", self.toggle)
        # Hierarchy depth and tool mode have no dedicated change signal.
        # Sample only the active view, never walk the layout or selection.
        self.timer = pya.QTimer(self.label)
        self.timer.timeout.connect(self.update)
        if self.toggle.checked:
            self.timer.start(350)

    def switch(self, *args):
        enabled = self.toggle.checked
        self.settings.setValue("enabled", "1" if enabled else "0")
        self.settings.sync()
        if enabled:
            self.timer.start(350)
            self.update()
        else:
            self.timer.stop()
            self.clear()

    def command(self, path, title):
        if self.menu.is_valid(path):
            shortcut = value(self.menu.action(path), "effective_shortcut", "")
            if shortcut:
                return title + "  " + str(shortcut)
        return title

    def destination(self, view, mode):
        it = view.current_layer
        if it is None or value(it, "at_end", True) or value(it, "is_null", False):
            return "warning", mode, "Choose a drawing layer", "lp"
        node = value(it, "current")
        if node is None or value(node, "has_children", False) or node.source_layer < 0:
            return "warning", mode, "Choose a layer instead of a group", "lp"
        number = "%s/%s" % (node.source_layer, node.source_datatype)
        name = (node.name or "").strip()
        target = name if number in name else (name + "  " + number).strip()
        if not node.visible_(True):
            return "warning", mode, "Hidden layer  " + target + "  ·  Check visibility", "lp"
        if node.source_cellview >= 0 and node.source_cellview != value(view, "active_cellview_index"):
            return "warning", mode, "Check the target layout  ·  " + target, "lp"
        return "layer", mode, target, "lp"

    def context(self):
        view = self.window.current_view()
        if not view or not view.active_cellview().is_valid():
            return "tool", "Start", "File → Open a layout", None
        cv = view.active_cellview()
        cell = cv.cell
        if not cell:
            return "cell", "Cells", "Choose a top cell", "hp"
        mode = view.mode_name()
        tool = mode.replace("_", " ").title()
        count = view.selection_size()
        editable = view.is_editable()
        if editable and mode in DRAW:
            return self.destination(view, tool)
        if mode in ("ruler", "instance"):
            return "tool", tool, GUIDE[mode], "libs" if mode == "instance" else None
        if mode in ("move", "partial") and editable:
            hint = ("%d selected" % count) if count else GUIDE[mode]
            return "tool", tool, hint + "  ·  " + self.command("edit_menu.cancel", "Cancel"), None
        hidden = view.max_hier_levels == 0 or (view.max_hier_levels == 1 and not cell.is_leaf())
        if view.min_hier_levels > 0:
            return "warning", "Upper levels hidden", "Check Levels in Cells", "hp"
        if hidden:
            title = "Boxes only" if view.max_hier_levels == 0 else "Top level only"
            if count:
                title += "  ·  %d selected" % count
            return "warning", title, self.command("zoom_menu.max_hier", "Full Hierarchy"), "hp"
        if count:
            name = "%d selected" % count
            if count == 1 and view.has_object_selection():
                obj = next(iter(view.each_object_selected()), None)
                if obj and obj.is_cell_inst():
                    target = obj.inst().cell
                    kind = "PCell" if target.is_pcell_variant() else "Instance"
                    name = kind + "  " + target.name
                elif obj:
                    info = view.cellview(obj.cv_index).layout().get_info(obj.layer)
                    name = "Shape  %s/%s" % (info.layer, info.datatype)
                    owner = value(obj, "cell")
                    if owner and owner.name != cv.cell_name:
                        name += "  ·  " + owner.name
            return "selection", name, self.command("edit_menu.show_properties", "Properties"), None
        if not editable:
            return "tool", "Viewer", "Read-only layout", None
        if value(cv, "ctx_cell_index") != cv.cell_index:
            return "cell", "Editing inside", cv.cell_name, "hp"
        return "tool", tool, GUIDE.get(mode, "Active tool"), None

    def focus(self, dock, tone):
        key = (dock, tone) if dock else None
        if self.highlight and self.highlight[0] == key:
            return
        if self.highlight:
            _, widget, previous, applied = self.highlight
            self.highlight = None
            if widget.styleSheet == applied:
                widget.setStyleSheet(previous)
        if dock:
            name = dock + "_dock_widget"
            widget = next((x for x in self.window.children() if x.objectName == name), None)
            if widget:
                previous = widget.styleSheet or ""
                fg, bg = COLORS[tone]
                applied = previous + "\nQDockWidget#%s::title { background:%s; border-left:4px solid %s }" % (name, bg, fg)
                widget.setStyleSheet(applied)
                self.highlight = (key, widget, previous, applied)

    def clear(self):
        self.last = None
        self.label.hide()
        self.focus(None, None)

    def update(self):
        if not self.toggle.checked:
            return
        try:
            if not self.window.isVisible() or self.window.isMinimized():
                return
            tone, title, hint, dock = self.context()
            view = self.window.current_view()
            cell = view.active_cellview().cell_name if view and view.active_cellview().is_valid() else ""
            if cell == hint:
                cell = ""
            elif cell:
                cell = "In " + cell
            if view and not view.is_editable() and title != "Viewer":
                title = "Viewer  ·  " + title
            width = self.bar.width
            transient = bool(value(self.bar, "currentMessage", ""))
            state = (tone, title, hint, dock, cell, width, transient)
            if state == self.last:
                return
            self.focus(dock, tone)
            fg, bg = COLORS[tone]
            text = "  ·  ".join(x for x in (title, hint, cell) if x)
            self.label.setStyleSheet("QLabel#PrismAssist {color:%s; background:%s; border-left:3px solid %s; padding:1px 7px}" % (fg, bg, fg))
            space = min(550, int(width * .43), width - 530)
            self.label.setMaximumWidth(max(0, space))
            self.label.setText(self.label.fontMetrics().elidedText(text, pya.Qt.ElideRight, max(0, space - 20)))
            self.label.setToolTip("<qt>" + escape_tooltip(text) + "</qt>")
            self.label.setVisible(space >= 125 and not transient)
            self.last = state
        except Exception as error:
            # A view may be closing, or optional bindings may be absent.
            self.clear()
            if not getattr(self, "reported", False):
                print("Prism Assist: %s" % error)
                self.reported = True


def escape_tooltip(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


if getattr(pya, "MainWindow", None) and not hasattr(pya, "_prism_assist"):
    try:
        if pya.MainWindow.instance():
            pya._prism_assist = PrismAssist(pya.MainWindow.instance())
    except Exception as error:
        print("Prism Assist unavailable: %s" % error)
