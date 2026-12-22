#!/usr/bin/env python3
"""Z-Offset-, PID- und Dock-Lauf aus offset.py gegen Attrappen.

Geprueft wird, was ein abgebrochener oder gestoerter Lauf hinterlaesst:
alte gcode_z_offset-Werte, keine vorgemerkten PID-Werte, unveraenderte
Dockparameter. Bewegt nichts, laeuft auf dem Drucker im Repo:

    ~/klippy-env/bin/python tests/check_calibration_runs.py

Exit-Code 0 = sauber, 1 = Befunde.
"""
import configparser
import importlib
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/klipper/klippy"))
extras = importlib.import_module("extras")
# Das Repo gewinnt gegen die verlinkten Module des Druckers
extras.__path__.insert(0, os.path.join(ROOT, "klippy", "extras"))
om = importlib.import_module("extras.offset")
tcm = importlib.import_module("extras.toolchanger")

failures = 0


def check(name, ok, detail=""):
    global failures
    print(("  ok  " if ok else "FAIL: ") + name + ("" if ok else "  %s" % (detail,)))
    failures += not ok


class Err(Exception):
    pass


class GCmd:
    error = Err

    def __init__(self, **kw):
        self.kw = kw

    def get(self, k, d=None):
        return self.kw.get(k, d)

    def get_int(self, k, d=None, **_):
        return int(self.kw.get(k, d))

    def get_float(self, k, d=None, **_):
        return float(self.kw.get(k, d))


def raises(fn):
    try:
        fn()
    except Err as e:
        return str(e)
    return None


# ── Z-Offsets ─────────────────────────────────────────────────────────────

def z_setup(triggers, fail_on=None):
    o = om.Offset.__new__(om.Offset)
    log = []
    tools = {}

    class Tool:
        def __init__(self, z):
            self.gcode_z_offset, self.params = z, {}

        def set_parameter(self, name, value):
            self.gcode_z_offset = float(value)

    for n, z in ((0, 0.0), (1, -0.15), (2, 0.1475)):
        tools["tool T%d" % n] = Tool(z)
    state = {"tool": None, "n": 0}

    def script(s):
        log.append(s)
        if s.startswith("T") and s[1:].isdigit():
            state["tool"] = int(s[1:])
        elif s.startswith("SET_TOOL_PARAMETER"):
            tools["tool T%d" % state["tool"]].gcode_z_offset = 0.0
        elif s.startswith("PROBE_ZSWITCH"):
            if state["tool"] == fail_on:
                raise Err("no trigger")
            zero = tools["tool T%d" % state["tool"]].gcode_z_offset
            log.append(("offset beim Messen", zero))
            o.probe_results[str(state["tool"])] = {"z_trigger": triggers[state["n"]], "z_offset": 0.0}
            state["n"] += 1

    o.probe_results = {}
    o.samples = o.samples_max_count = 3
    o.samples_tolerance = 0.02
    o.gcode = types.SimpleNamespace(run_script_from_command=script, respond_info=log.append)
    o.gcode_move = types.SimpleNamespace(reset_last_position=lambda: log.append("resync"))
    o.printer = types.SimpleNamespace(lookup_object=lambda n, d=None: tools[n], is_shutdown=lambda: False)
    o.cmd_OFFSET_BEFORE_PICKUP_GCODE = o.cmd_OFFSET_AFTER_PICKUP_GCODE = lambda g: None
    o._save_probe_results = lambda: log.append("saved")
    return o, tools, log


o, tools, log = z_setup([1.0])
o._measure_tool_zswitch(GCmd(), 1, 150, False, {}, None, None)
check("Z: gemessen wird mit gcode_z_offset 0", ("offset beim Messen", 0.0) in log, log)
check("Z: danach steht der alte Wert wieder", tools["tool T1"].gcode_z_offset == -0.15)
check("Z: Heizung aus, Position neu gelesen", log[-2:] == ["resync", "M104 S0"], log)

o, tools, log = z_setup([], fail_on=2)
msg = raises(lambda: o._measure_tool_zswitch(GCmd(), 2, 150, False, {}, None, None))
check("Z: Abbruch stellt den alten Wert wieder her",
      msg == "no trigger" and tools["tool T2"].gcode_z_offset == 0.1475)
check("Z: Abbruch schaltet die Heizung aus", log[-1] == "M104 S0")

for end, warn in ((1.005, False), (1.05, True)):
    o, tools, log = z_setup([end])
    o.probe_results["0"] = {"z_trigger": 1.0, "z_offset": 0.0}
    o._check_ref_drift(0, 1.0, lambda t: o._measure_tool_zswitch(GCmd(), t, 0, False, {}, None, None))
    e = o.probe_results["0"]
    check("Z: Drift %.3f wird %s" % (end - 1, "gemeldet" if warn else "als in Ordnung genannt"),
          any(isinstance(x, str) and x.startswith("WARNUNG") for x in log) == warn, log)
    check("Z: Referenz behaelt ihre erste Messung",
          e["z_trigger"] == 1.0 and abs(e["ref_drift"] - (end - 1)) < 1e-9, e)

# ── PID: SAVE_CONFIG-Vormerkung ───────────────────────────────────────────

fc = configparser.RawConfigParser()
fc.add_section("bed_mesh default")
fc.set("bed_mesh default", "version", "1")
asv = types.SimpleNamespace(fileconfig=fc, status_save_pending={}, save_config_pending=False)
o = om.Offset.__new__(om.Offset)
o.gcode = types.SimpleNamespace(respond_info=lambda m: check("PID: kein Warnhinweis", False, m))
o.printer = types.SimpleNamespace(lookup_object=lambda n: types.SimpleNamespace(autosave=asv))


def stage(section):
    if not fc.has_section(section):
        fc.add_section(section)
    fc.set(section, "pid_kp", "30.0")
    asv.status_save_pending = dict(asv.status_save_pending, **{section: {"pid_kp": "30.0"}})
    asv.save_config_pending = True


before = o._staged_config()
stage("extruder1")
o._unstage_config("extruder1", before)
check("PID: eigene Werte sind weg", not fc.has_section("extruder1") and not asv.status_save_pending)
check("PID: SAVE_CONFIG gilt nicht mehr als noetig", asv.save_config_pending is False)
check("PID: gespeicherte Werte bleiben", fc.get("bed_mesh default", "version") == "1")
stage("probe_eddy_ng my_eddy")
before = o._staged_config()
stage("extruder1")
o._unstage_config("extruder1", before)
check("PID: fremde Vormerkung bleibt erhalten",
      fc.has_section("probe_eddy_ng my_eddy") and asv.save_config_pending
      and list(asv.status_save_pending) == ["probe_eddy_ng my_eddy"])

# ── Dock-Wechseltest ──────────────────────────────────────────────────────

DROP = [{'y': 9.5, 'z': 4}, {'y': 9.5, 'z': 2}, {'y': 5.5, 'z': 0}, {'z': 0, 'y': 0, 'f': 0.5},
        {'z': -10, 'y': 0}, {'z': -10, 'y': 16}]
PICK = [{'z': -10, 'y': 16}, {'z': -10, 'y': 0}, {'z': 0, 'y': 0, 'f': 0.5, 'verify': 1},
        {'y': 5.5, 'z': 0}, {'y': 9.5, 'z': 2}, {'y': 9.5, 'z': 4}]
check("Dock: Weg bis zum Sitz", om.dock_path_points(DROP)[0][-1] == (0, 0, 0) and len(om.dock_path_points(DROP)[0]) == 4)
check("Dock: Weg nach dem Sitz", om.dock_path_points(PICK)[1] == [(0, 5.5, 0), (0, 9.5, 2), (0, 9.5, 4)])
try:
    om.dock_path_points([{'y': 5}])
    check("Dock: Weg ohne Sitz wird abgelehnt", False)
except ValueError:
    check("Dock: Weg ohne Sitz wird abgelehnt", True)


def dock_setup(sticks=False, lost=False, on_head=True, status=tcm.STATUS_READY):
    o = om.Offset.__new__(om.Offset)
    s = types.SimpleNamespace(pos=[100.0, 5.0, 200.0], moves=[], runs=[], head=on_head)
    tool = types.SimpleNamespace(
        name="tool T1", params={'params_pickup_path': PICK, 'params_dropoff_path': DROP, 'params_safe_y': 80,
                                'params_park_x': 1.0, 'params_park_y': 2.0, 'params_park_z': 3.0,
                                'params_path_speed': 6000},
        before_change_gcode="before", dropoff_gcode="drop", pickup_gcode="pick", after_change_gcode="after")

    def move(x=None, y=None, z=None, speed=None):
        s.pos = [n if n is not None else c for n, c in zip((x, y, z), s.pos)]
        s.moves.append(tuple(s.pos))

    def run(name, template, ctx):
        p = tool.params
        s.runs.append((template, p['params_park_x'], p['params_park_y'], p['params_park_z'], p['params_path_speed']))
        if template == "drop":
            s.head = sticks
        elif template == "pick":
            s.head = not lost

    tc = types.SimpleNamespace(
        status=status, has_detection=True, active_tool=None, gcode_transform=types.SimpleNamespace(tool=None),
        require_detected_tool=lambda r: tool if s.head else None, run_gcode=run)
    tc._configure_toolhead_for_tool = lambda t: setattr(tc, "active_tool", t)
    th = types.SimpleNamespace(wait_moves=lambda: None, get_position=lambda: s.pos + [0.0])
    o.toolchanger = tc
    o.dock_state = {'mode': 'RECAL', 'tools': [1], 'index': 0, 'step': 'jog', 'start_z': 100}
    o.dock_results = {}
    o.dock_test_speed = 5.0
    o._dock_saved_transform = None
    o._dock_move = move
    o._stop_crash_detection = lambda: None
    o.gcode = types.SimpleNamespace(run_script_from_command=lambda c: None, respond_info=lambda m: None)
    o.gcode_move = types.SimpleNamespace(reset_last_position=lambda: None)
    reactor = types.SimpleNamespace(monotonic=lambda: 0.0, pause=lambda t: None)
    o.printer = types.SimpleNamespace(
        get_reactor=lambda: reactor, lookup_object=lambda n, d=None: th if n == "toolhead" else tool)
    return o, tool, tc, s


for status in (tcm.STATUS_READY, tcm.STATUS_UNINITALIZED):
    o, tool, tc, s = dock_setup(status=status)
    o._dock_cycle(GCmd(), 1, 5.0)
    check("Dock (%s): Reihenfolge wie im Druck" % status, [r[0] for r in s.runs] == ["before", "drop", "pick", "after"])
    check("Dock (%s): faehrt die neue Position, langsam" % status,
          all(r[1:] == (100.0, 5.0, 200.0, 300.0) for r in s.runs), s.runs)
    check("Dock (%s): endet im Dock" % status, s.pos == [100.0, 5.0, 200.0], s.pos)
    check("Dock (%s): Parameter unveraendert" % status,
          tool.params['params_park_x'] == 1.0 and tool.params['params_path_speed'] == 6000)
    check("Dock (%s): Toolchanger bereit mit T1" % status, tc.status == tcm.STATUS_READY and tc.active_tool is tool)
check("Dock: verlaesst den Sitz auf dem Aufnahmeweg",
      s.moves[:4] == [(100, 10.5, 200), (100, 14.5, 202), (100, 14.5, 204), (100, 80, 204)], s.moves[:4])

for kw, text in ((dict(sticks=True), "still on the head"), (dict(lost=True), "not picked up")):
    o, tool, tc, s = dock_setup(**kw)
    msg = raises(lambda: o.cmd_DOCK_CALIBRATE_ACCEPT(GCmd()))
    check("Dock: '%s' bricht ab" % text, bool(msg) and text in msg, msg)
    check("Dock: '%s' speichert nichts" % text, not o.dock_results and tool.params['params_park_x'] == 1.0)
    check("Dock: '%s' sperrt den Toolchanger" % text, tc.status == tcm.STATUS_UNINITALIZED)
o, tool, tc, s = dock_setup(on_head=False)
msg = raises(lambda: o._dock_cycle(GCmd(), 1, 5.0))
check("Dock: ohne erkanntes Tool keine Bewegung", bool(msg) and "nothing" in msg and not s.moves, msg)

print("\n%d FAILED" % failures if failures else "\nall ok")
sys.exit(1 if failures else 0)
