# KLayout Prism

An application-wide dark theme and tabbed ribbon for KLayout with 25 original SVG icons. Home groups the most common layout tools. File adds capture and Save As, Edit brings together clipboard and drawing tools, and View controls zoom, grid and panels.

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

Prism uses KLayout's own actions and omits unavailable commands at startup. A Qt timer updates visible button states every 350 ms. Narrow windows get a horizontal scrollbar. Prism sets a dark Qt palette and stylesheet for the session, including menus, panels and Qt dialogs. The canvas follows the palette when background color is set to Auto. Explicit canvas colors, layer definitions, OS window frames and native dialogs may look different.

The original toolbar is hidden at startup. Use View → Show Toolbar to access technology selection and plugin actions. KLayout can remember that visibility setting after uninstall, so use the same menu to restore it.

## Layout checks

Tested 17 GDS files from [SiEPIC-Tools](https://github.com/SiEPIC/SiEPIC-Tools/tree/2fe876ae8748289b48db628aece3a6bd759de059) in both viewer and editor modes. Checks covered loading nonempty layouts, displaying the full hierarchy, fitting the view, capturing the main window, checking toolbar visibility and closing the layout. Examples included GSiP_RingReceiver2, MZI_KLayout, openEBL_lukasc_RingMZI, YBranch_te1550 and three grating couplers. No SiEPIC installation or test layouts are included.

Independent community extension. No KLayout source changes required.
