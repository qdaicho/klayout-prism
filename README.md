# KLayout Prism

A charcoal theme with 45 SVGs for KLayout’s native controls. Cells uses cyan accents, Libraries violet, Layers mint and Layer Toolbox amber. The theme keeps layout geometry and layer definitions untouched.

Prism updates the existing toolbar, including Restart klive, Show/Hide Ports, Simulation, Functional Verification and Test Coordinates when installed. A one-shot Qt callback applies artwork after startup. No polling, added controls or shortcuts.

![Native KLayout toolbar with Prism, SiEPIC and gdsfactory](toolbar.png)

**Upgrading from the ribbon edition?** Replace the previous folder and restart. If the toolbar was saved as hidden, enable it once from View → Show Toolbar. Prism respects your saved visibility settings.

## Install

1. Close KLayout. Download and extract the repository ZIP.
2. Copy the entire extracted folder to the macro directory below. Create the directory if needed.

   - Linux and macOS — `~/.klayout/pymacros/klayout-prism/`
   - Windows — `%USERPROFILE%\KLayout\pymacros\klayout-prism\`
   - Custom profile — `$KLAYOUT_HOME/pymacros/klayout-prism/`

3. Check that the installed folder directly contains `prism.py`, `prism_frame.lym` and `icons/`. Restart KLayout. Use editor mode (`klayout -e`) for drawing commands.


To remove Prism, close KLayout and remove the installed klayout-prism folder.

## Compatibility

Requires desktop KLayout with embedded Python 3, Qt and SVG support. No pip packages, fonts, downloads at runtime or build step. The palette applies for the session. Explicit canvas colors, layer styles and native OS dialogs can override theme colors.

Tested on Linux with KLayout 0.30.0 in editor mode. Compared the toolbar action names and order with and without Prism in a profile containing SiEPIC and gdsfactory. Loaded and displayed 17 [SiEPIC GDS layouts](https://github.com/SiEPIC/SiEPIC-Tools/tree/2fe876ae8748289b48db628aece3a6bd759de059). This checks layout display, not individual plugin operations. Windows and macOS are unverified.

Independent community theme.

On Qt Wayland, Prism sets the palette before window creation for client-side title bars. Restart KLayout after updating. System-managed decorations may still follow the desktop theme. The klive icon uses mint for live, orange for offline and blue for receiving when the installed plugin exposes its status images.
