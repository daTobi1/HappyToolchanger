"""Prueft den KlipperScreen-Hook ohne KlipperScreen und ohne GTK.

Aufruf: python3 tests/check_klipperscreen_hook.py
"""
import os
import sys
import tempfile
import textwrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "klipperscreen", "hook"))
sys.modules["gi"] = None     # GTK auch dort abklemmen, wo es installiert ist
checks = 0


def check(cond, text):
    global checks
    checks += 1
    if not cond:
        print("FEHLER:", text)
        sys.exit(1)


def write(base, rel, text):
    path = os.path.join(base, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(textwrap.dedent(text))


with tempfile.TemporaryDirectory() as tmp:
    write(tmp, "ks_includes/__init__.py", "")
    write(tmp, "ks_includes/KlippyWebsocket.py", """
        class MoonrakerApi:
            def object_subscription(self, updates):
                return updates
        """)
    write(tmp, "ks_includes/screen_panel.py", """
        class ScreenPanel:
            def __init__(self, screen, title, **kwargs):
                self.title = title
        """)
    write(tmp, "panels/__init__.py", "")
    write(tmp, "panels/main_menu.py", """
        class Panel:
            log = []
            def create_left_panel(self):
                return "left"
            def activate(self):
                self.log.append("activate")
            def process_update(self, action, data):
                self.log.append(action)
        """)
    sys.path.insert(0, tmp)
    import htc_ks_hook as hook
    from ks_includes.KlippyWebsocket import MoonrakerApi
    from panels.main_menu import Panel

    sent = {"objects": {"toolhead": ["position"]}}
    got = MoonrakerApi().object_subscription(sent)
    check(got["objects"]["toolhead"] == ["position"], "eigenes Abo bleibt")
    check("htc_sensor_manager" in got["objects"], "Sensoren abonniert")
    check("happy_toolchanger" in got["objects"], "HTC abonniert")
    check(sent == {"objects": {"toolhead": ["position"]}}, "Eingabe unveraendert")
    check(MoonrakerApi().object_subscription(None) is None, "fremde Form bleibt")

    # Ohne GTK/Drucker schlaegt unser Teil fehl -- das Original muss trotzdem laufen
    import logging
    logging.disable(logging.CRITICAL)
    panel = Panel()
    check(panel.create_left_panel() == "left", "Original-Rueckgabe")
    panel.activate()
    panel.process_update("notify_status_update", {"htc_sensor_manager": {}})
    check(Panel.log == ["activate", "notify_status_update"], "Original laeuft")

    marks = [hook.tool_markup(3, s) for s in (1, 0, -1)]
    check(len(set(marks)) == 3 and all("T3" in m for m in marks), "drei Zustaende")

    # Meldungsfenster: nach dem Schliessen genau einmal wegraeumen
    from ks_includes.screen_panel import ScreenPanel

    class Screen:
        popup_message = None
        def close_popup_message(self, widget=None):
            self.popup_message = None
            return False

    class Popup:
        destroyed = 0
        def destroy(self):
            self.destroyed += 1

    screen, popup, waiting = Screen(), Popup(), []
    check(ScreenPanel(screen, "a").title == "a", "Panel-Aufbau laeuft")
    ScreenPanel(screen, "b")
    hook._destroy_later = waiting.append
    screen.popup_message = popup
    check(screen.close_popup_message(None) is False, "Rueckgabe bleibt")
    check(screen.popup_message is None and waiting == [popup],
          "Fenster einmal zum Wegraeumen vorgemerkt")
    screen.close_popup_message()
    check(waiting == [popup], "ohne Fenster nichts zu tun")
    check(hook._destroy_popup(popup) is False and popup.destroyed == 1,
          "Fenster entfernt, Zeitgeber endet")

print("OK, %d Pruefungen" % checks)
