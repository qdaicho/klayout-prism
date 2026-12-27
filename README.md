# KLayout Prism

A charcoal theme with 45 SVGs for KLayout’s native controls. Cells uses cyan accents, Libraries violet, Layers mint and Layer Toolbox amber. The theme keeps layout geometry and layer definitions untouched.

Prism updates the existing toolbar, including Restart klive, Show/Hide Ports, Simulation, Functional Verification and Test Coordinates when installed. A one-shot Qt callback applies artwork after startup. Prism Assist adds a status hint and a View menu toggle. Native controls, shortcuts and editing behavior stay in place.

![Native KLayout toolbar with Prism, SiEPIC and gdsfactory](toolbar.png)

**Upgrading from the ribbon edition?** Replace the previous folder and restart. If the toolbar was saved as hidden, enable it once from View → Show Toolbar. Prism respects your saved visibility settings.

## Prism Canvas

![Synthetic three-ring layout rendered by KLayout with 2× smoothing](canvas.png)

**View → Prism Canvas → Use Prism Canvas** switches the canvas independently of the interface theme and Assist. It starts on and remembers that setting. The other controls are temporary and affect all open layout views. Turning Canvas off resets those modes.

| Mode | Use |
| --- | --- |
| Outlines only | Inspect stacked layers without any fill |
| Dim inactive layers | Emphasize the current layer while keeping the rest in view |
| Only active layer | Temporarily hide other layers. Pick a visible leaf in Layers first |
| Focus active cell | Dim child geometry and show surrounding context as outlines |
| Smooth edges (2×) | Use KLayout oversampling for detailed inspection at higher rendering cost |

Use KLayout’s native **Display → Box Only** for hierarchy previews and **Full Hierarchy** to return. Selection uses white two-pixel outlines. Transient selection uses blue when enabled. The grid uses native zoom-dependent dot spacing without changing snap resolution. Layer names suggest display colors, with a numeric fallback for unnamed layers. Colors are visual hints, never process definitions.

The native dark-background compositor uses bitwise OR for transparent layers. Solid fills use a 25% foreground tint against charcoal and retain native overlap blending. This approximates translucency. It does not provide independent per-pixel alpha. See [KLayout’s layer compositor](https://github.com/KLayout/klayout/blob/v0.30.14/src/laybasic/laybasic/layLayoutViewBase.cc#L4562) and [adaptive grid](https://github.com/KLayout/klayout/blob/v0.30.14/src/layview/layview/layGridNet.cc#L286).

Canvas changes in-memory display properties. Turn it off before saving a layer-properties file or session if you want the original display styles. It never writes PDK files or edits geometry. Refreshes are coalesced on view and layer events. There is no extra rendering backend or GPU dependency.

## Prism Assist

Choose **View → Prism Assist** to toggle guidance independently of the theme. It starts enabled and remembers your choice in a separate Qt setting. Hover over a shortened hint to see the full text.

| In KLayout | What Assist shows |
| --- | --- |
| Instances appear as boxes at the top level | Amber Cells header and the current Full Hierarchy shortcut |
| Drawing a box, path, polygon or text | Destination name and layer/datatype, with a warning for hidden or missing layers |
| Placing an instance | Libraries header and a reminder about Tool Options |
| Selecting shapes or cells | Layer, instance or PCell name, selection count and the Properties shortcut |
| Moving, editing vertices or measuring | Current tool and a short prompt |
| Browsing in viewer mode | Read-only context and the active cell |

Assist reads the current view every 350 ms because tool and hierarchy changes lack dedicated events. It skips hidden or minimized windows, reads at most one selected object and updates the UI only on changes. Disabling it stops the timer and clears the highlights. The status hint hides when space is tight. No canvas scanning, geometry changes, automatic tool switches or network access.

Hints describe KLayout state, not foundry rules. A hierarchy warning means the display depth is limited. Other visibility settings, collapsed groups and plugin-specific workflows may also affect what you see.

## Install

1. Close KLayout. Download and extract the repository ZIP.
2. Copy the entire extracted folder to the macro directory below. Create the directory if needed.

   - Linux and macOS — `~/.klayout/pymacros/klayout-prism/`
   - Windows — `%USERPROFILE%\KLayout\pymacros\klayout-prism\`
   - Custom profile — `$KLAYOUT_HOME/pymacros/klayout-prism/`

3. Check that the installed folder directly contains `prism.py`, `prism_assist.py`, `prism_canvas.py`, `prism_frame.lym` and `icons/`. Restart KLayout. Use editor mode (`klayout -e`) for drawing commands.


To remove Prism, close KLayout and remove the installed klayout-prism folder.

## Compatibility

Requires desktop KLayout with embedded Python 3, Qt and SVG support. No pip packages, fonts, downloads at runtime or build step. The palette applies for the session. Explicit canvas colors, layer styles and native OS dialogs can override theme colors.

Prism Assist was tested on Linux with KLayout 0.30.14 in editor and viewer modes. The base theme was also tested on 0.30.0. Compared the toolbar action names and order with and without Prism in a profile containing SiEPIC and gdsfactory. Loaded and displayed 17 [SiEPIC GDS layouts](https://github.com/SiEPIC/SiEPIC-Tools/tree/2fe876ae8748289b48db628aece3a6bd759de059). This checks layout display, not individual plugin operations. Windows and macOS are unverified.

Independent community theme.

On Qt Wayland, Prism sets the palette before window creation for client-side title bars. Restart KLayout after updating. System-managed decorations may still follow the desktop theme. The klive icon uses mint for live, orange for offline and blue for receiving when the installed plugin exposes its status images.


## Testing

On Linux, run this from the repository root with a display available. The test builds a synthetic parent and child, checks hierarchy, selection, drawing and hidden layers, and toggles Assist. It exits its own KLayout process. Use a fresh test profile.

```sh
profile=$(mktemp -d)
mkdir -p "$profile/pymacros/prism"
cp -r prism.py prism_assist.py prism_canvas.py prism_frame.lym icons "$profile/pymacros/prism/"
KLAYOUT_HOME="$profile" XDG_CONFIG_HOME="$profile/config" PRISM_ISOLATED_TEST=1 klayout -e -z -r tests/smoke.py
KLAYOUT_HOME="$profile" XDG_CONFIG_HOME="$profile/config" PRISM_ISOLATED_TEST=1 klayout -e -z -r tests/canvas.py
```

Additional local checks covered SiEPIC path conversion, EBeam, GSiP, NanoSOI 8.0 and gdsfactory generic technology. The alternate SiEPIC 0.5.31 `path_to_waveguide2` test logged an open Insert crossings transaction with and without Assist. Standard conversion completed without that warning. No third-party PDK or layout files ship with Prism.


Canvas was tested on Linux with KLayout 0.30.14. In a nine-waveguide test, timestamp-free GDS output was byte-identical with styling enabled and disabled. Three NanoSOI rule decks produced matching report items. This comparison checks display independence, not fabrication readiness.
