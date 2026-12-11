import importlib.util
import os
import sys
import FreeCAD as App
import FreeCADGui as Gui

try:
    from PySide6 import QtCore, QtGui, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtGui, QtWidgets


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


def _load_selector_module():
    mod_path = os.path.join(_package_dir(), "AutoPathSelector.py")
    spec = importlib.util.spec_from_file_location("auto_path_selector_logic", mod_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module from {mod_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_selector_mod = _load_selector_module()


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
        _selector_mod.select_connected_loop()


def _ensure_shortcut(cmd_name, shortcut):
    # Only set shortcut if no custom shortcut is already configured
    grp = App.ParamGet("User parameter:BaseApp/Preferences/Shortcut")
    if not grp.GetString(cmd_name, ""):
        grp.SetString(cmd_name, shortcut)


def _ensure_partdesign_toolbar(cmd_name, toolbar_name):
    # Create custom toolbar entry under PartDesign if not yet defined
    wb_grp = App.ParamGet("User parameter:BaseApp/Workbench/PartDesignWorkbench/Toolbar")
    tb_grp = wb_grp.GetGroup(toolbar_name)
    existing_keys = set(tb_grp.GetStrings())
    if "Name" not in existing_keys:
        tb_grp.SetString("Name", toolbar_name)
    if cmd_name not in existing_keys:
        tb_grp.SetString(cmd_name, "FreeCAD")


def _find_command_action(mw, cmd_name):
    for act in mw.findChildren(QtGui.QAction):
        if act.objectName() == cmd_name or act.data() == cmd_name:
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


log_term("InitGui loaded")
Gui.addCommand(CMD_NAME, SelectConnectedChainCommand())
_ensure_shortcut(CMD_NAME, DEFAULT_SHORTCUT)
_ensure_partdesign_toolbar(CMD_NAME, TOOLBAR_NAME)
QtCore.QTimer.singleShot(500, lambda: _attach_toolbar_live(CMD_NAME, TOOLBAR_NAME))

