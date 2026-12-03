#!/usr/bin/env python3
"""run_tests.py -- wiringDiagram's tests.

Run from the repo root:

    python run_tests.py

No extra dependencies, no display needed. Tkinter and the widget
modules are stubbed out below, so this only exercises the logic
that does not need a window.

Each check prints [PASS] or [FAIL] next to what it does, then a
count at the end. The run exits 0 when everything passes and 1
when anything fails, so it can go in a hook or a batch file later.

Adding a check: write a small function that returns True (or just
does not raise), and add one check("what it does", fn) line in the
list at the bottom. Keep each check small and independent -- one
failing check must not stop the rest from running.
"""

import os
import sys
import traceback
import types

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

# ------------------------------------------------------------------
# Stub tkinter and the widget modules BEFORE importing app code.
# The real tkinter needs a display; these fakes are enough for the
# modules under test to import and for the logic to run.
# ------------------------------------------------------------------

class _FakeVar:
    def __init__(self, value=None):
        self._value = value

    def get(self):
        return self._value

    def set(self, value):
        self._value = value

    def trace(self, *args, **kwargs):
        pass


_tk = types.ModuleType("tkinter")
_tk.BooleanVar = _FakeVar
_tk.StringVar = _FakeVar
_tk.DoubleVar = _FakeVar
_tk.Canvas = type("Canvas", (), {})
_tk.Tk = type("Tk", (), {})  # wdTkCore subclasses Tk.Tk at import time
_tk.E = "e"
_tk.W = "w"
_tk.N = "n"
_tk.S = "s"
_tk.CENTER = "center"
_tk.NW = "nw"
_tk.DISABLED = "disabled"
sys.modules["tkinter"] = _tk

_tkmsg = types.ModuleType("tkinter.messagebox")
_tkmsg.askquestion = lambda *args, **kwargs: "yes"
sys.modules["tkinter.messagebox"] = _tkmsg
_tk.messagebox = _tkmsg

_tkfd = types.ModuleType("tkinter.filedialog")
sys.modules["tkinter.filedialog"] = _tkfd
_tk.filedialog = _tkfd

_tkttk = types.ModuleType("tkinter.ttk")
_tkttk.Notebook = object
sys.modules["tkinter.ttk"] = _tkttk
_tk.ttk = _tkttk


def _stub_module(name, **attrs):
    mod = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(mod, key, value)
    sys.modules[name] = mod
    return mod


def _stub_package(name, path):
    # A package entry so "import incs.diagram" finds the real files
    # under the repo root, and so dotted attribute access
    # (incs.conf.i18n.FONT_SMALL) works on the stubs below.
    mod = types.ModuleType(name)
    mod.__path__ = [path]
    sys.modules[name] = mod
    return mod


_stub_package("incs", os.path.join(ROOT, "incs"))
_stub_package("incs.v1", os.path.join(ROOT, "incs", "v1"))
_stub_package("widgets", os.path.join(ROOT, "widgets"))


class _DataWrapper:
    """Stand-in for incs.config.dataWrapper: holds a plain dict."""

    def __init__(self, data):
        self._data = data

    def get(self):
        return self._data


class _Local:
    def __init__(self, *args, **kwargs):
        pass

    def addOption(self, *args, **kwargs):
        pass


_stub_module("incs.config", dataWrapper=_DataWrapper)
_conf = _stub_module("incs.conf", LOCAL=_Local)
_i18n = _stub_module("incs.conf.i18n", FONT_SMALL=("Arial", 8),
                     FONT_LARGE=("Arial", 12))
# dotted access in app code (incs.conf.i18n.FONT_SMALL) needs these
# attributes set, not just the sys.modules entries.
sys.modules["incs"].conf = _conf
sys.modules["incs"].config = sys.modules["incs.config"]
_conf.i18n = _i18n
_stub_module("incs.conf.dataWrapper", dataWrapper=_DataWrapper)
_stub_module("widgets.inputDialog", inputDialog=object)
_stub_module("widgets.InteractiveCanvas", InteractiveCanvas=object)
_stub_module("widgets.connector_points", connector_points=object)
_stub_module("widgets.EntryWidget", EntryWidget=object,
              ComboEntryWidget=object, SpinEntryWidget=object)
_stub_module("widgets.megaMenu", megaMenu=object)

# The real modules under test. (incs has no __init__.py; it loads
# as a namespace package from the repo root.)
from incs.diagram import diagram
from incs.wdCore import wdCore
from incs.v1.unification import wdTkUnification

# ------------------------------------------------------------------
# Check runner: [PASS] / [FAIL] next to each check, one failure
# never stops the rest. A check passes when its function returns
# a true value and raises nothing.
# ------------------------------------------------------------------

_results = []


def check(name, fn):
    try:
        ok = bool(fn())
    except Exception as exc:  # noqa: BLE001 -- a crash is a FAIL
        ok = False
        print("[FAIL] %s -- %s: %s" % (name, type(exc).__name__, exc))
    else:
        print("[%s] %s" % ("PASS" if ok else "FAIL", name))
    _results.append(ok)
    return ok


# ------------------------------------------------------------------
# Fakes shared by the checks: a tiny diagram, two devices, one wire,
# one waypoint -- no file, no window.
# ------------------------------------------------------------------

class _FakeMaster:
    def getConfVar(self, key):
        if key == "connector_context":
            return {"In": {"colour": "red"}, "Out": {"colour": "red"},
                    "None": {"colour": "red"}, "Both": {"colour": "red"}}
        if key == "colours":
            return {"red": {"hex": "#FF0000", "rgb": (255, 0, 0)}}
        return {}


class _FakeDev:
    def __init__(self, name, connectors):
        self.name = name
        self.machName = name
        self.connectors = connectors
        self.drwConnPos = None


class _FakeOpConfig:
    def __init__(self, func):
        self._func = func

    def fetch(self, *args, **kwargs):
        return {"func": self._func}


class _FakeLocal:
    def __init__(self, dia):
        self.op_config = _FakeOpConfig(dia.objMk)
        self.conf = types.SimpleNamespace(policy={"objMk": _FakeVar("builtin")})
        self.conn_labelling = _FakeVar(False)
        self.waypointing = _FakeVar(True)
        self.wp_labels = _FakeVar(True)


def _make_diagram():
    dia = diagram(_FakeMaster())
    dev_a = _FakeDev("DevA", {"Out1": {"direction": "Out", "connected": None},
                              "In1": {"direction": "In", "connected": None}})
    dev_b = _FakeDev("DevB", {"In1": {"direction": "In", "connected": None},
                              "Out1": {"direction": "Out", "connected": None}})
    dia.dev = {"DevA": dev_a, "DevB": dev_b}
    dia.locs = {"DevA": (100, 100, 50, 50), "DevB": (300, 100, 50, 50)}
    dia.conns = {1: (("DevA", "Out1"), ("DevB", "In1"))}
    dia.wp = {1: {"name": "wp1", "loc": (200, 150)}}
    dia.cwps = {1: [{"wpid": 1, "order": 0}]}
    dia.waypointing = _FakeVar(True)
    dia.wp_labelling = _FakeVar(True)
    return dia


def _make_events():
    # cueEvts/registerEvt only touch self.events, so a bare object
    # stands in for the app window -- no Tk window is built.
    return types.SimpleNamespace(events={})


# ------------------------------------------------------------------
# The checks.
# ------------------------------------------------------------------

def _cue_no_listener_returns_empty():
    return wdTkUnification.cueEvts(_make_events(), "onNothing") == []


def _cue_exec_runs_handler():
    events = _make_events()
    ran = []
    wdTkUnification.registerEvt(
        events, "onTest", lambda self, **kwargs: ran.append("ran") or 42)
    return (wdTkUnification.cueEvts(events, "onTest") == [42]
            and ran == ["ran"])


def _cue_no_exec_returns_handler_without_running():
    events = _make_events()
    ran = []
    wdTkUnification.registerEvt(
        events, "onTest", lambda self, **kwargs: ran.append("ran"))
    handlers = wdTkUnification.cueEvts(events, "onTest", False)
    return len(handlers) == 1 and callable(handlers[0]) and ran == []


def _cue_two_handlers_both_run_in_order():
    events = _make_events()
    wdTkUnification.registerEvt(events, "onTest", lambda self, **k: "first")
    wdTkUnification.registerEvt(events, "onTest", lambda self, **k: "second")
    return wdTkUnification.cueEvts(events, "onTest") == ["first", "second"]


def _bbox_covers_devices_and_waypoint():
    # DevA spans x 75..125, y 75..125; DevB x 275..325; wp at (200, 150).
    # bbox starts at [0, 0, 0, 0], so the left/top stay 0.
    return _make_diagram().bbox() == [0, 0, 325, 150]


def _delete_device_with_no_file_is_a_no_op():
    core = wdCore(_FakeMaster())  # struct starts as None: no file open
    core.deleteDevice("Nope")     # must not raise
    return core.struct is None


def _update_missing_waypoint_returns_false():
    core = wdCore(_FakeMaster())
    return core.updateWaypoint(999, (0, 0)) is False


def _traceback_dialog_names_crashing_function():
    # wd.py launches the app on import, so only the handler is loaded,
    # straight from the file, with a fake Tk -- same shape as the app.
    src = open(os.path.join(ROOT, "wd.py")).read()
    start = src.index("def report_callback_exception")
    end = src.index("#sys.stderr")
    fake_tk = types.ModuleType("Tk")
    fake_tk.WORD = "word"

    class FakeText:
        def __init__(self, *args, **kwargs):
            self.inserted = ""

        def insert(self, idx, text):
            self.inserted = text

        def grid(self, *args, **kwargs):
            pass

    class FakeTop:
        def __init__(self, *args, **kwargs):
            pass

        def rowconfigure(self, *args, **kwargs):
            pass

        def columnconfigure(self, *args, **kwargs):
            pass

    captured = {}
    fake_tk.Toplevel = FakeTop
    fake_tk.Text = lambda *a, **k: captured.setdefault(
        "widget", FakeText(*a, **k))
    ns = {"Tk": fake_tk, "traceback": traceback}
    exec(src[start:end], ns)
    handler = ns["report_callback_exception"]

    def crashing_function():
        return None.nonexistent_attr

    try:
        crashing_function()
    except AttributeError:
        exc, val, tb = sys.exc_info()
        handler(None, exc, val, tb)
    text = captured["widget"].inserted
    return "crashing_function" in text and "AttributeError" in text


def _traceback_handler_is_enabled():
    src = open(os.path.join(ROOT, "wd.py")).read()
    return ("Tk.Tk.report_callback_exception = report_callback_exception"
            in src)


CHECKS = [
    ("cueEvts with no listeners returns an empty list",
     _cue_no_listener_returns_empty),
    ("cueEvts runs a registered handler and returns its result",
     _cue_exec_runs_handler),
    ("cueEvts with exec=False returns the handler without running it",
     _cue_no_exec_returns_handler_without_running),
    ("two handlers on one event both run, in order",
     _cue_two_handlers_both_run_in_order),
    ("diagram bbox covers devices and waypoint",
     _bbox_covers_devices_and_waypoint),
    ("deleteDevice with no file open does nothing and raises nothing",
     _delete_device_with_no_file_is_a_no_op),
    ("updateWaypoint for a missing waypoint returns False",
     _update_missing_waypoint_returns_false),
    ("traceback dialog names the crashing function and the error",
     _traceback_dialog_names_crashing_function),
    ("traceback handler is enabled in wd.py",
     _traceback_handler_is_enabled),
]


def main():
    for name, fn in CHECKS:
        check(name, fn)
    failed = _results.count(False)
    print()
    print("%d/%d passed" % (len(_results) - failed, len(_results)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
