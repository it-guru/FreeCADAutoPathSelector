import os
import sys
import FreeCAD as App
import FreeCADGui as Gui

try:
    from PySide6 import QtCore, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtWidgets

import AutoPathSelector


CMD_NAME = "AutoPathSelector_SelectChain"
TOOLBAR_NAME = "custom1"
DEFAULT_SHORTCUT = "Alt+A"


def log_term(msg):
    text = f"[AutoPathSelector] {msg}\n"
    App.Console.PrintMessage(text)
    try:
        sys.stdout.write(text)
        sys.stdout.flush()
    except Exception:
        pass



def _package_dir():
    return os.path.dirname(os.path.abspath(__file__))


def _icon_path():
    return os.path.join(_package_dir(), "resources", "AutoPathSelektor3Dview.svg")


class SelectConnectedChainCommand:
    def GetResources(self):
        return {
            "Pixmap": _icon_path(),
            "MenuText": "Select Connected Sketch Edges",
            "ToolTip": "Select connected coplanar sketch edges in 3D view",
            "Accel": DEFAULT_SHORTCUT,
        }

    def IsActive(self):
        return App.ActiveDocument is not None

    def Activated(self):
        AutoPathSelector.select_connected_loop()


def _ensure_shortcut(cmd_name, shortcut):
    # Only set shortcut if no custom shortcut is already configured for this command
    grp = App.ParamGet("User parameter:BaseApp/Preferences/Shortcut")
    if not grp.HasGroup(cmd_name):
        pass
    existing = grp.GetString(cmd_name, "")
    if not existing:
        grp.SetString(cmd_name, shortcut)


def _ensure_partdesign_toolbar(cmd_name, toolbar_name):
    # Configure custom toolbar in PartDesign user workbench parameters if absent
    wb_grp = App.ParamGet("User parameter:BaseApp/Workbench/PartDesignWorkbench/Toolbar")
    tb_grp = wb_grp.GetGroup(toolbar_name)
    existing_keys = {k for k, _ in tb_grp.GetStrings()}
    if "Name" not in existing_keys:
        tb_grp.SetString("Name", toolbar_name)
    if cmd_name not in existing_keys:
        tb_grp.SetString(cmd_name, "FreeCAD")

def _find_command_action(mw, cmd_name):
    for act in mw.findChildren(QtWidgets.QAction):
        if act.objectName() == cmd_name or act.data() == cmd_name:
            return act
    # Fallback: match by MenuText if objectName/data is not set
    cmd_obj = Gui.Command.get(cmd_name)
    if cmd_obj is not None:
        menu_text = getattr(cmd_obj, "getMenuText", lambda: "")()
        if menu_text:
            for act in mw.findChildren(QtWidgets.QAction):
                if act.text().replace("&", "") == menu_text:
                    return act
    return None


def _attach_toolbar_live(cmd_name, toolbar_name):
    mw = Gui.getMainWindow()
    if mw is None:
        return

    tb = mw.findChild(QtWidgets.QToolBar, toolbar_name)
    if tb is None:
        tb = mw.addToolBar(toolbar_name)
        tb.setObjectName(toolbar_name)
        tb.setWindowTitle(toolbar_name)

    action = _find_command_action(mw, cmd_name)
    if action is not None and action not in tb.actions():
        tb.addAction(action)


log_term("Hello")
Gui.addCommand(CMD_NAME, SelectConnectedChainCommand())
_ensure_shortcut(CMD_NAME, DEFAULT_SHORTCUT)
_ensure_partdesign_toolbar(CMD_NAME, TOOLBAR_NAME)
QtCore.QTimer.singleShot(500, lambda: _attach_toolbar_live(CMD_NAME, TOOLBAR_NAME))

