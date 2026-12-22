#!/usr/bin/env python3
"""Prueft die Twist-Messung und ihre Anwendung gegen einen simulierten Drucker.

Der alte Ablauf hat nur mit der Duese getappt und damit die Bettform statt des
Twists gespeichert. Der Test simuliert ein welliges Bett, einen bekannten Twist
und Sensordrift und verlangt, dass nur der Twist uebrig bleibt.

Laeuft auf dem Drucker im Repo, bewegt nichts:

    ~/klippy-env/bin/python tests/check_axis_twist.py

Exit-Code 0 = sauber, 1 = Befunde.
"""
import math
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/klipper/klippy"))
sys.path.insert(0, os.path.join(ROOT, "eddy-ng"))
import importlib

importlib.import_module("extras")
from probe_eddy_ng import probe as pm  # noqa: E402
from probe_eddy_ng import scanning as sm  # noqa: E402
from probe_eddy_ng.axis_twist import AxisTwistModel, reachable_range  # noqa: E402

failures = []


def check(name, ok, detail=""):
    print(("OK   " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        failures.append(name)


class Err(Exception):
    pass


def bed_shape(x, y):
    return 0.10 * math.sin(x / 60.0) + 0.08 * math.cos(y / 50.0)


def twist(x, y):
    return 0.0006 * (x - 175) + 0.05 * math.sin(y / 70.0)


OFF = (0.0, 16.0)


class Toolhead:
    def __init__(self):
        self.pos = [0.0, 0.0, 10.0, 0.0]
        self.low_xy = []

    def manual_move(self, p, speed):
        new = [n if n is not None else o for n, o in zip(list(p) + [None] * (4 - len(p)), self.pos)]
        if new[:2] != self.pos[:2] and self.pos[2] < 2.5:
            self.low_xy.append(new)
        self.pos = new

    def get_position(self):
        return list(self.pos)

    def wait_moves(self):
        pass

    def dwell(self, t):
        pass

    def get_kinematics(self):
        rail = lambda lo, hi: types.SimpleNamespace(get_range=lambda: (lo, hi))
        return types.SimpleNamespace(rails=[rail(0, 350), rail(-100, 330)])


def make(drift_per_s=0.0, noise=(0.0,), carries=True, tap_errors=False):
    e = object.__new__(pm.ProbeEddy)
    log, scripts, clock, taps = [], [], [0.0], [0]
    th = Toolhead()
    e.params = pm.ProbeEddyParams()
    e.params.x_offset, e.params.y_offset = OFF
    e.params.tap_samples_stddev = 0.005
    e._full_name = "probe_eddy_ng my_eddy"
    e._toolhead = th
    e._log_msg = log.append
    e._reactor = types.SimpleNamespace(monotonic=lambda: clock[0], pause=lambda t: None)

    def script(s):
        if s == "BOOM":
            raise Err("prep failed")
        scripts.append(s)

    e._gcode = types.SimpleNamespace(run_script_from_command=script)
    tool = types.SimpleNamespace(tool=0 if carries else 3, get_z_probe_for=lambda op: e if carries else None)
    objs = {"tool_probe_endstop": types.SimpleNamespace(active_probe=tool), "toolhead": th}
    e._printer = types.SimpleNamespace(
        command_error=Err, is_shutdown=lambda: False, lookup_object=lambda n, d=None: objs.get(n, d)
    )
    e._bed_mesh_helper = types.SimpleNamespace(_x_min=20.0, _x_max=320.0, _y_min=30.0, _y_max=270.0)
    e._get_bed_center = lambda: (175.0, 150.0)
    e._xy_homed = e._z_homed = lambda: True
    e.reset_drive_current = lambda tap=False: None
    e._build_tap_config = lambda m, t: None
    e._axis_twist = AxisTwistModel()
    e._twist_result = None
    e._temp_comp_sensor = None

    def static(duration=0.1):
        clock[0] += 20.0
        bx, by = th.pos[0] + OFF[0], th.pos[1] + OFF[1]
        h = th.pos[2] - (bed_shape(bx, by) + twist(bx, by) + 0.35 + drift_per_s * clock[0])
        return pm.ProbeEddyProbeResult.make([0.0], [h])

    def tap(**kw):
        taps[0] += 1
        z = bed_shape(th.pos[0], th.pos[1]) + noise[taps[0] % len(noise)]
        return pm.ProbeEddy.TapResult(Err("no tap") if tap_errors else None, z, z, 0.0, 0, 0, 0)

    e.probe_static_height, e.do_one_tap = static, tap
    return types.SimpleNamespace(e=e, log=log, scripts=scripts, th=th, taps=taps)


class GCmd:
    def __init__(self, **kw):
        self.kw = kw

    def get(self, k, d=None, **_):
        return self.kw.get(k, d)

    def get_float(self, k, d=None, **_):
        return float(self.kw.get(k, d))

    def get_int(self, k, d=None, **_):
        return int(self.kw.get(k, d))


def error_of(fn):
    try:
        fn()
    except Err as ex:
        return str(ex)
    return None


# 1) Nur der Twist bleibt uebrig, trotz Bettform und Drift
s = make(drift_per_s=0.0001)
s.e.cmd_AXIS_TWIST_CALIBRATE(GCmd(SAMPLE_COUNT=13, BED_TEMP=60, SOAK=0, HOTEND_TEMP=150, PREP="PREP"))
m = s.e._twist_result
worst = 0.0
for x in range(20, 321, 20):
    for y in range(30, 271, 20):
        want = -(twist(x, y) - twist(175, 150))
        worst = max(worst, abs(m.correction(x, y) - want))
check("Korrektur entspricht dem Twist", worst < 0.003, f"groesster Fehler {worst*1000:.1f} um")
check("Korrektur in der Bettmitte ist 0", abs(m.correction(175, 150)) < 1e-6)
check("keine XY-Fahrt unter 2.5 mm", not s.th.low_xy)
check("Bereich am 350er: X bis 320", m.axes["X"].end == 320.0 and m.axes["Y"].start == 30.0)
order = [x for x in s.scripts if x != "DETECT_ACTIVE_TOOL_PROBE"]
check("Reihenfolge Bett, Vorbereitung, Duese, aus", order == ["M190 S60", "PREP", "M109 S150", "M140 S0\nM104 S0"], str(order))
check("Messen allein aendert nichts", not s.e._axis_twist.axes)
check("4 Taps je Punkt bei sauberer Messung", s.taps[0] == 4 * 2 * 14, str(s.taps[0]))

# 2) Speichern und Laden
saved = {}
s.e._printer.lookup_object = lambda n, d=None: types.SimpleNamespace(set=lambda sec, k, v: saved.__setitem__(k, v))
s.e.cmd_AXIS_TWIST_SAVE(GCmd())


class Cfg:
    error = Err

    def getfloatlist(self, k, d=None, count=None):
        return [float(v) for v in saved[k].split(",")] if k in saved else d


loaded = AxisTwistModel.load(Cfg())
check("gespeicherte Werte laden sich identisch", abs(loaded.correction(80, 200) - m.correction(80, 200)) < 1e-4)

# 3) Anwendung: nach der Korrektur meldet die Spule das, was die Duese sieht
s.e._get_trapq_position = None
sp = object.__new__(sm.ProbeEddyScanningProbe)
sp.eddy, sp._scan_z, sp._tap_offset, sp._sample_time, sp._is_rapid = s.e, 2.0, 0.0, 0.1, False
sp._printer = types.SimpleNamespace(send_event=lambda *a: None, command_error=Err)
s.e._print_time_now = lambda: 0.0
devs = []
for bx, by in ((60, 80), (175, 150), (300, 250)):
    h = 2.0 - (bed_shape(bx, by) + twist(bx, by) - twist(175, 150))
    sp._sampler = types.SimpleNamespace(
        times=[0.0], raw_count=1, error_count=0, wait_for_sample_at_time=lambda *a, **k: None,
        find_height_at_time=lambda a, b, h=h: h)
    sp._notes = [(0.0, 0.0, [bx - OFF[0], by - OFF[1], 2.0, 0.0])]
    r = sp.pull_probed_results()[0]
    devs.append(abs((r.bed_z if hasattr(r, "bed_z") else r[2] - 2.0) - bed_shape(bx, by)))
check("Mesh/QGL-Werte sind korrigiert", max(devs) < 0.003, f"{max(devs)*1000:.1f} um")

# 4) Abbrueche: falsches Tool, streuende Taps, Drift, Fehler in der Vorbereitung
s = make(carries=False)
msg = error_of(lambda: s.e.cmd_AXIS_TWIST_CALIBRATE(GCmd(BED_TEMP=60)))
check("falsches Tool wird abgelehnt, ohne zu heizen", bool(msg) and "T3" in msg and not any("M190" in x for x in s.scripts), msg or "")
s = make(noise=(0.0, 0.04, -0.05, 0.09, 0.02, -0.08, 0.06))
msg = error_of(lambda: s.e.cmd_AXIS_TWIST_CALIBRATE(GCmd(BED_TEMP=60, SOAK=0)))
check("streuende Taps brechen ab, Heizungen aus", bool(msg) and "inconsistent" in msg and s.scripts[-1] == "M140 S0\nM104 S0" and s.e._twist_result is None, msg or "")
s = make(tap_errors=True)
msg = error_of(lambda: s.e.cmd_AXIS_TWIST_CALIBRATE(GCmd()))
check("nur fehlgeschlagene Taps brechen ab", bool(msg) and "0 usable" in msg)
s = make(drift_per_s=0.001)
msg = error_of(lambda: s.e.cmd_AXIS_TWIST_CALIBRATE(GCmd()))
check("zu viel Drift bricht ab", bool(msg) and "drifted" in msg)
s = make()
msg = error_of(lambda: s.e.cmd_AXIS_TWIST_CALIBRATE(GCmd(BED_TEMP=60, SOAK=0, PREP="BOOM")))
check("Fehler in der Vorbereitung schaltet Heizungen aus", msg == "prep failed" and s.scripts[-1] == "M140 S0\nM104 S0")
s = make()
check("Speichern ohne Messung wird abgelehnt", bool(error_of(lambda: s.e.cmd_AXIS_TWIST_SAVE(GCmd()))))
check("250er: Y-Bereich bleibt erreichbar", reachable_range(30, 230, -85, 230, 16.0) == (30, 230))

# 5) Temperaturquelle: Thermistor der Sonde, alte Modelle weiter ueber das Bett
s = make()
settings = {
    "probe_eddy_ng my_eddy": {"i2c_mcu": "eddy"},
    "temperature_sensor btt_eddy_mcu": {"sensor_type": "temperature_mcu"},
    "temperature_sensor pi": {"sensor_pin": "pi:x"},
    "temperature_sensor btt_eddy": {"sensor_pin": "eddy:gpio26"},
}
objs = {
    "configfile": types.SimpleNamespace(get_status=lambda t: {"settings": settings}),
    "temperature_sensor btt_eddy": types.SimpleNamespace(get_temp=lambda t: (41.0, 0.0)),
    "heater_bed": types.SimpleNamespace(get_temp=lambda t: (90.0, 90.0)),
}
s.e._printer.lookup_object = lambda n, d=None: objs.get(n, d)
check("Spulenthermistor gefunden", s.e._find_coil_sensor() == "temperature_sensor btt_eddy")
check("altes Modell nutzt weiter das Bett", s.e._get_coil_temperature() == 90.0)
s.e._temp_comp_sensor = "temperature_sensor btt_eddy"
check("neues Modell nutzt die Spule", s.e._get_coil_temperature() == 41.0)

print(f"\n{len(failures)} Befunde")
sys.exit(1 if failures else 0)
