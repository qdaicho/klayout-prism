# $autorun
"""Prism Canvas: reversible KLayout view styling. No database writes."""
import re
import pya

BASE = 0x14181F
SETTINGS = {
    "background-color": "#14181f", "grid-grid-color": "#303946",
    "grid-axis-color": "#303946", "grid-ruler-color": "#94a3b8",
    "grid-style1": "dots", "grid-style2": "dots", "grid-density": "5",
    "ruler-color": "#94a3b8", "inst-color": "#8296ae", "text-color": "#adbed2",
    "sel-color": "#ffffff", "sel-line-width": "2", "sel-halo": "false",
    "sel-dither-pattern": "1", "sel-vertex-size": "0",
    "transient-sel-color": "#7dd3fc", "transient-sel-line-width": "1",
    "transient-sel-vertex-size": "0", "transient-sel-dither-pattern": "1",
    "rdb-marker-color": "#ef4444", "rdb-marker-line-width": "2",
    "context-color": "auto", "context-dimming": "60",
}
FIELDS = ("frame_color", "fill_color", "dither_pattern", "width", "transparent", "visible")
RULES = [
    (r'\berror\b|violation|\bdrc\b', 0xef4444),
    (r'pinrec|devrec|label|text|floor.?plan|dicing|annotation|exclusion|marker', 0x94a3b8),
    (r'oxide|dielectric|clad|\bsio2\b|passivation', 0xa78bfa),
    (r'metal|routing|heater|electrode|contact|\b(au|al|tiw|m[0-9]+|via[0-9]*)\b', 0xeab308),
    (r'partial etch|trench|release|undercut|isolation|hole', 0x2dd4bf),
    (r'nitride|\bsin\b|\bsi3n4\b', 0x67d4ee),
    (r'silicon|waveguide|\b(si|wg|core|rib|slab)\b', 0x60a5fa),
    (r'etch', 0x2dd4bf),
]
FALLBACK = (0x60a5fa, 0xa78bfa, 0x2dd4bf, 0xeab308, 0x71bdd1, 0xb4c78c, 0xdc9abb)


def ink(node):
    name = node.name.lower().replace("_", " ")
    for pattern, color in RULES:
        if re.search(pattern, name):
            return color
    return FALLBACK[(node.source_layer - 1 + 3 * node.source_datatype) % len(FALLBACK)]


def tint(rgb, percent):
    # Native transparency on dark backgrounds is OR, not alpha compositing.
    return sum(((((rgb >> i) & 255) * percent + ((BASE >> i) & 255) *
                 (100 - percent) + 50) // 100) << i for i in (0, 8, 16))


def signature(n):
    return tuple(getattr(n, f) for f in FIELDS)


class CanvasView:
    def __init__(self, owner, view):
        self.owner = owner
        self.view = view
        # Keep one snapshot per leaf, independent of the number of polygons.
        self.layers = {}
        self.config = {}
        self.busy = False
        self.pending = pya.QTimer(owner.window)
        self.pending.setSingleShot(True)
        self.pending.timeout.connect(self.apply)
        view.on_layer_list_changed += self.changed
        view.on_current_layer_changed += self.current
        view.on_current_layer_list_changed += self.schedule
        view.on_cellviews_changed += self.schedule
        view.on_close += self.close
        self.schedule()

    def close(self, *args):
        self.pending.stop()
        self.pending.deleteLater()
        self.owner.views.discard(self)

    def current(self, *args):
        if self.owner.enabled("dim") or self.owner.enabled("isolate"):
            self.schedule()

    def changed(self, flags):
        # Only structural and naming changes need a fresh palette pass.
        if flags & 6:
            self.schedule()

    def schedule(self, *args):
        if not self.busy and self.owner.enabled("enabled"):
            self.pending.start(25)

    def configure(self, wanted):
        view = self.view
        for key in list(self.config):
            before, after = self.config[key]
            if key not in wanted:
                if view.get_config(key) == after:
                    view.set_config(key, before)
                del self.config[key]
        for key, val in wanted.items():
            if key not in self.config:
                before = view.get_config(key)
                if before is not None:
                    view.set_config(key, val)
                    self.config[key] = before, view.get_config(key)

    def paint(self, index, it, node, current, enabled):
        ident = (node.id(), node.source)
        previous = self.layers.get(ident)
        style = node.dup()
        if previous:
            old, applied = previous
            # Restore only attributes still owned by Prism. Preserve manual edits.
            for field, last in zip(FIELDS, applied):
                if getattr(node, field) == last:
                    has = getattr(old, "has_" + field, None)
                    clear = getattr(style, "clear_" + field, None)
                    if has and clear and not has():
                        clear()
                    else:
                        setattr(style, field, getattr(old, field))
        if enabled:
            original = style.dup()
            inactive = current is not None and node.id() != current
            dim = inactive and self.owner.enabled("dim")
            color = ink(node)
            style.frame_color = tint(color, 30) if dim else color
            style.fill_color = tint(color, 7 if dim else 25)
            style.dither_pattern = 1 if self.owner.enabled("outline") else 0
            style.width = 1
            style.transparent = True
            if inactive and self.owner.enabled("isolate"):
                style.visible = False
            self.layers[ident] = original, signature(style)
        if signature(node) != signature(style):
            self.view.set_layer_properties(index, it, style)
        return ident

    def apply(self):
        if self.busy or self.view.destroyed():
            return
        self.busy = True
        try:
            enabled = self.owner.enabled("enabled")
            wanted = dict(SETTINGS) if enabled else {}
            if enabled and self.owner.enabled("smooth"):
                wanted["bitmap-oversampling"] = "2"
            if enabled and self.owner.enabled("cell"):
                wanted.update({"child-context-enabled": "true", "child-context-dimming": "65",
                               "child-context-color": "auto", "context-hollow": "true"})
            self.configure(wanted)
            v = self.view
            active = v.current_layer
            current = None
            if active is not None and not active.at_end():
                n = active.current()
                if n and not n.has_children():
                    current = n.id()
            keep = set()
            for index in range(v.num_layer_lists()):
                it = v.begin_layers(index)
                while not it.at_end():
                    node = it.current()
                    if not node.has_children():
                        key = (node.id(), node.source)
                        if enabled or key in self.layers:
                            focus = current if index == v.current_layer_list else None
                            keep.add(self.paint(index, it, node, focus, enabled))
                    it.next()
            self.layers = {k: val for k, val in self.layers.items() if enabled and k in keep}
        except Exception as exc:
            print("Prism Canvas: %s" % exc)
        finally:
            self.busy = False


class PrismCanvas:
    def __init__(self, window):
        self.window = window
        self.views = set()
        self.actions = {}
        self.settings = pya.QSettings("KLayoutPrism", "Canvas")
        menu = window.menu()
        path = "view_menu.prism_canvas"
        menu.insert_menu("view_menu.end", "prism_canvas", "Prism Canvas")
        for key, title in (("enabled", "Use Prism Canvas"), ("outline", "Outlines only"),
                           ("dim", "Dim inactive layers"), ("isolate", "Only active layer"),
                           ("cell", "Focus active cell"), ("smooth", "Smooth edges (2×)")):
            action = pya.Action()
            action.title = title
            action.checkable = True
            action.checked = key == "enabled" and str(self.settings.value(key, "1")) != "0"
            action.on_triggered = lambda *args, k=key: self.change(k)
            menu.insert_item(path + ".end", key, action)
            self.actions[key] = action
        self.change(None)
        # Subscribe after startup plugins have installed their view callbacks.
        self.ready = pya.QTimer(window)
        self.ready.setSingleShot(True)
        self.ready.timeout.connect(self.start)
        self.ready.start(0)

    def start(self):
        window = self.window
        window.on_view_created += self.attach
        for index in range(window.views()):
            self.attach(index)

    def enabled(self, key):
        return self.actions[key].checked

    def attach(self, index):
        self.views.add(CanvasView(self, self.window.view(index)))

    def change(self, key):
        if key == "enabled":
            if not self.enabled(key):
                for name, action in self.actions.items():
                    if name != key:
                        action.checked = False
            self.settings.setValue(key, "1" if self.enabled(key) else "0")
        if key in ("dim", "isolate") and self.enabled(key):
            self.actions["dim" if key == "isolate" else "isolate"].checked = False
        for name, action in self.actions.items():
            action.enabled = name == "enabled" or self.enabled("enabled")
        for view in list(self.views):
            view.apply()


if getattr(pya, "MainWindow", None) and not hasattr(pya, "_prism_canvas"):
    try:
        if pya.MainWindow.instance():
            pya._prism_canvas = PrismCanvas(pya.MainWindow.instance())
    except Exception as exc:
        print("Prism Canvas unavailable: %s" % exc)
