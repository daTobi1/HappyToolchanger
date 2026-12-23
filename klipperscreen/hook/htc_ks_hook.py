"""Filament-Anzeige auf der KlipperScreen-Startseite, ohne KlipperScreen zu patchen.

KlipperScreen laedt seine Startseite fest als panels/main_menu.py; eigene
Panels koennen dort nichts ergaenzen. Eine Aenderung an der Datei selbst wuerde
das git-Checkout verschmutzen und beim naechsten Update verloren gehen.
Deshalb liegt in der KlipperScreen-venv eine htc_klipperscreen.pth (legt
install.sh an), die dieses Modul beim Python-Start importiert. Es haengt sich
an den Import einiger KlipperScreen-Module und ergaenzt deren Klassen.

Jeder Fehler hier wird nur geloggt: KlipperScreen muss immer starten, notfalls
ohne die Filament-Zeile.
"""
import functools
import importlib.abc
import importlib.machinery
import logging
import sys

SENSOR_OBJECT = "htc_sensor_manager"

# Moonraker ersetzt das Abo einer Verbindung bei jedem neuen subscribe. Unsere
# Objekte muessen darum mit in KlipperScreens eigenes Abo -- ein zweites wuerde
# die Temperaturen abbestellen.
SUBSCRIPTIONS = {
    SENSOR_OBJECT: None,
    "happy_toolchanger": [
        "num_tools", "active_tool", "ttg_map", "gate_status", "gate_colors",
        "gate_materials", "gate_filament_names", "gate_spool_ids",
        "endless_spool"],
}

# sensor_states: 1 = Filament da, 0 = leer, -1 = kein Sensor. Nicht nur die
# Farbe, auch das Symbol unterscheidet die Zustaende.
_LOADED = '<span foreground="#4CAF50">●</span> <b>T%d</b>'
_EMPTY = '<span foreground="#EF5350">○</span> <span alpha="60%%">T%d</span>'
_NO_SENSOR = '<span alpha="40%%">– T%d</span>'


def tool_markup(tool, state):
    if state == 1:
        return _LOADED % tool
    if state == 0:
        return _EMPTY % tool
    return _NO_SENSOR % tool


def _safe(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception:
            logging.exception("HTC: Filament-Anzeige")
    return wrapper


# --- KlippyWebsocket: unsere Objekte mit abonnieren ---

def patch_websocket(module):
    cls = module.MoonrakerApi
    original = cls.object_subscription

    @functools.wraps(original)
    def object_subscription(self, updates):
        if isinstance(updates, dict) and isinstance(updates.get("objects"), dict):
            updates = {**updates, "objects": {**SUBSCRIPTIONS, **updates["objects"]}}
        return original(self, updates)

    cls.object_subscription = object_subscription


# --- main_menu: Zeile ueber der Temperaturliste ---

@_safe
def _fetch(panel):
    # Das Abo meldet nur Aenderungen, den Anfangswert muessen wir selbst holen.
    result = panel._screen.apiclient.send_request(
        "printer/objects/query?" + SENSOR_OBJECT)
    if result and "status" in result:
        panel._printer.process_update(
            {SENSOR_OBJECT: result["status"].get(SENSOR_OBJECT, {})})


@_safe
def _add_row(panel, left_panel):
    from gi.repository import Gtk
    row = Gtk.Box(homogeneous=True, hexpand=True,
                  margin_top=4, margin_bottom=4)
    panel.htc_row = row
    panel.htc_labels = []
    left_panel.pack_start(row, False, False, 0)
    left_panel.reorder_child(row, 0)


@_safe
def _update_row(panel):
    from gi.repository import Gtk
    row = getattr(panel, "htc_row", None)
    if row is None:
        return
    states = panel._printer.get_stat(SENSOR_OBJECT, "sensor_states") or []
    if all(state == -1 for state in states):
        states = []     # kein einziger Sensor: Zeile bleibt leer
    while len(panel.htc_labels) > len(states):
        row.remove(panel.htc_labels.pop())
    while len(panel.htc_labels) < len(states):
        label = Gtk.Label()
        panel.htc_labels.append(label)
        row.add(label)
        label.show()
    for tool, (label, state) in enumerate(zip(panel.htc_labels, states)):
        label.set_markup(tool_markup(tool, state))


def patch_main_menu(module):
    cls = module.Panel
    create_left_panel = cls.create_left_panel
    activate = cls.activate
    process_update = cls.process_update

    @functools.wraps(create_left_panel)
    def new_create_left_panel(self):
        left_panel = create_left_panel(self)
        _add_row(self, left_panel)
        return left_panel

    @functools.wraps(activate)
    def new_activate(self):
        activate(self)
        _fetch(self)
        _update_row(self)

    @functools.wraps(process_update)
    def new_process_update(self, action, data):
        process_update(self, action, data)
        if action == "notify_status_update" and SENSOR_OBJECT in data:
            _update_row(self)

    cls.create_left_panel = new_create_left_panel
    cls.activate = new_activate
    cls.process_update = new_process_update


# --- Meldungsfenster nach dem Schliessen wegraeumen ---

# KlipperScreen blendet ein Meldungsfenster nur aus. Das unsichtbare Fenster
# laesst GTK danach die ganze Seite samt Temperaturkurve pausenlos neu
# zeichnen: rund 90 % eines Kerns je Instanz, bis zum naechsten Neustart von
# KlipperScreen (gemessen am 350er, 2026-12-23). Hier wird es entfernt, sobald
# es ausgeblendet ist.
_POPUP_FADE_S = 1


def _destroy_popup(popup):
    popup.destroy()
    return False


@_safe
def _destroy_later(popup):
    from gi.repository import GLib
    GLib.timeout_add_seconds(_POPUP_FADE_S, _destroy_popup, popup)


def patch_screen_class(cls):
    if getattr(cls, "htc_popup_patched", False):
        return
    original = cls.close_popup_message

    @functools.wraps(original)
    def close_popup_message(self, *args, **kwargs):
        popup = self.popup_message
        result = original(self, *args, **kwargs)
        if popup is not None:
            _destroy_later(popup)
        return result

    cls.close_popup_message = close_popup_message
    cls.htc_popup_patched = True


def patch_screen_panel(module):
    # screen.py laeuft als __main__ und kommt nie durch den Import-Hook. Jedes
    # Panel bekommt den Bildschirm uebergeben, das erste schon beim Start.
    cls = module.ScreenPanel
    original = cls.__init__

    @functools.wraps(original)
    def new_init(self, screen, *args, **kwargs):
        _safe(patch_screen_class)(type(screen))
        original(self, screen, *args, **kwargs)

    cls.__init__ = new_init


# --- Import-Hook ---

PATCHES = {
    "ks_includes.KlippyWebsocket": patch_websocket,
    "ks_includes.screen_panel": patch_screen_panel,
    "panels.main_menu": patch_main_menu,
}


class _Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        patch = PATCHES.get(name)
        if patch is None:
            return None
        spec = importlib.machinery.PathFinder.find_spec(name, path, target)
        if spec is None or spec.loader is None:
            return spec
        exec_module = spec.loader.exec_module

        def patched_exec_module(module):
            exec_module(module)
            _safe(patch)(module)

        spec.loader.exec_module = patched_exec_module
        return spec


def install():
    if not any(type(f).__name__ == "_Finder" and type(f).__module__ == __name__
               for f in sys.meta_path):
        sys.meta_path.insert(0, _Finder())


install()
