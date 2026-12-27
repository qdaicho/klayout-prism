"""Run only with the isolated profile described in README.md."""
import os
import time
import traceback
import pya


def check():
    window = pya.MainWindow.instance()
    window.show()
    window.resize(1280, 800)
    assist = pya._prism_assist
    menu = window.menu()

    def wait():
        for _ in range(24):
            pya.Application.instance().process_events()
            time.sleep(.02)

    def trigger(path):
        menu.action(path).trigger()
        wait()

    assert assist.toggle.checked
    cv = window.create_layout(1)
    layout = cv.layout()
    top = layout.create_cell("TOP")
    leaf = layout.create_cell("CHILD")
    leaf.shapes(layout.layer(1, 0)).insert(pya.Box(0, 0, 1000, 1000))
    top.insert(pya.CellInstArray(leaf.cell_index(), pya.Trans()))
    view = window.current_view()
    view.select_cell(top.cell_index(), cv.index())
    view.add_missing_layers()
    view.zoom_fit()
    trigger("zoom_menu.max_hier_1")
    assert assist.last[0:2] == ("warning", "Top level only")
    trigger("zoom_menu.max_hier")
    assert assist.last[0] != "warning"
    trigger("edit_menu.select_menu.select_all")
    assert "CHILD" in assist.last[1]
    view.clear_selection()
    view.current_layer = view.begin_layers()
    trigger("@toolbar.box")
    assert assist.last[0] == "layer"
    view.current_layer.current().visible = False
    wait()
    assert assist.last[0] == "warning"
    trigger("view_menu.prism_assist")
    assert not assist.timer.isActive() and assist.label.isHidden()
    assert assist.highlight is None
    trigger("view_menu.prism_assist")
    assert assist.timer.isActive() and not assist.label.isHidden()
    assert not view.current_layer.current().visible
    assert layout.cells() == 2 and top.bbox() == pya.Box(0, 0, 1000, 1000)
    assert not getattr(assist, "reported", False)


if os.environ.get("PRISM_ISOLATED_TEST") == "1":
    try:
        check()
        print("Prism Assist smoke test passed", flush=True)
    except Exception:
        traceback.print_exc()
        pya.Application.instance().exit(1)
    else:
        pya.Application.instance().exit(0)
