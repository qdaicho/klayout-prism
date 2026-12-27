"""Isolated KLayout editor regression test. See README for invocation."""
import os
import time
import traceback
import pya


def test_canvas():
    window = pya.MainWindow.instance()
    window.show()
    canvas = pya._prism_canvas

    def settle():
        for _ in range(12):
            pya.Application.instance().process_events()
            time.sleep(.012)

    def toggle(key):
        canvas.actions[key].trigger()
        settle()

    settle()
    assert canvas.enabled("enabled")
    toggle("enabled")
    cv = window.create_layout(1)
    view = window.current_view()
    layout = cv.layout()
    top = layout.create_cell("TEST")
    for number in (1, 2):
        top.shapes(layout.layer(number, 0)).insert(pya.Box(number, 2, 17283, 3783))
    view.select_cell(top.cell_index(), cv.index())
    view.add_missing_layers()
    view.current_layer = view.begin_layers()
    view.zoom_fit()
    settle()

    def props():
        return [(n.source, n.frame_color, n.fill_color, n.dither_pattern,
                 n.width, n.transparent, n.visible) for n in view.each_layer()]

    original = props()
    before = {k: view.get_config(k) for k in
              ("background-color", "grid-micron", "edit-grid", "bitmap-oversampling")}
    toggle("enabled")
    assert view.get_config("background-color").lower() == "#14181f"
    assert all(row[3] == 0 for row in props())
    toggle("dim")
    assert props()[1][1] != original[1][1]
    toggle("isolate")
    assert [row[-1] for row in props()] == [True, False]
    it = view.begin_layers()
    it.next()
    view.current_layer = it
    settle()
    assert [row[-1] for row in props()] == [False, True]
    toggle("outline")
    assert all(row[3] == 1 for row in props())
    toggle("smooth")
    assert view.get_config("bitmap-oversampling") == "2"
    for key in ("grid-micron", "edit-grid"):
        assert view.get_config(key) == before[key]
    toggle("enabled")
    assert props() == original
    assert all(view.get_config(k) == val for k, val in before.items())
    assert top.bbox() == pya.Box(1, 2, 17283, 3783)
    toggle("enabled")
    window.close_current_view()
    settle()
    assert not canvas.views


if os.environ.get("PRISM_ISOLATED_TEST") == "1":
    try:
        test_canvas()
        print("Prism Canvas smoke test passed", flush=True)
    except Exception:
        traceback.print_exc()
        pya.Application.instance().exit(1)
    else:
        pya.Application.instance().exit(0)
