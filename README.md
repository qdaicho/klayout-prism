# KLayout Prism

A dark, tabbed ribbon for KLayout with 25 original SVG icons. Home groups the most common layout tools. File adds capture and Save As, Edit brings together clipboard and drawing tools, and View controls zoom, grid and panels.

![Prism Home in KLayout editor mode](ribbon.png)

## Install

1. Close KLayout. Download and extract the repository ZIP.
2. Copy the entire extracted folder to the macro directory below. Create the directory if needed.

   - Linux and macOS — `~/.klayout/pymacros/klayout-prism/`
   - Windows — `%USERPROFILE%\KLayout\pymacros\klayout-prism\`
   - Custom profile — `$KLAYOUT_HOME/pymacros/klayout-prism/`

3. Check that the installed folder directly contains `prism.py` and `icons/`. Restart KLayout. Use editor mode (`klayout -e`) for drawing commands.


To remove Prism, close KLayout and remove the installed klayout-prism folder.

## Compatibility

Tested on Linux with KLayout 0.30.0 in viewer and editor modes. Requires the desktop build with embedded Python 3 and Qt bindings. Qt SVG support renders the artwork. Buttons retain text labels. No pip packages, external fonts, network requests or build step. Other platforms and versions are unverified.

Prism uses KLayout's own actions and omits unavailable commands at startup. A Qt timer updates visible button states every 350 ms. Narrow windows get a horizontal scrollbar. Styling stays inside the ribbon. The native toolbar remains available for technology selection and plugin actions. Toggle it from View if you prefer a single toolbar.

Independent community extension. No KLayout source changes required.
