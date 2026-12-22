#!/usr/bin/env python3
"""Threshold-Suche, Verify und Duesenvorbereitung von eddy-ng gegen Attrappen.

Bewegt nichts, laeuft auf dem Drucker im Repo:

    ~/klippy-env/bin/python tests/check_tap_calibration.py

Exit-Code 0 = sauber, 1 = Befunde.
"""
import importlib
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/klipper/klippy"))
sys.path.insert(0, os.path.join(ROOT, "eddy-ng"))
importlib.import_module("extras")
from probe_eddy_ng import probe as pm  # noqa: E402
from probe_eddy_ng.params import ProbeEddyParams  # noqa: E402

failures = 0


def check(name, ok, detail=""):
    global failures
    print(("  ok  " if ok else "FAIL: ") + name + ("" if ok else "  %s" % (detail,)))
    failures += not ok


class Err(Exception):
    pass


class GCmd:
    def __init__(self, **kw):
        self.kw = kw

    def get(self, k, d=None, **_):
        return self.kw.get(k, d)

    def get_int(self, k, d=None, **_):
        return int(self.kw.get(k, d))

    def get_float(self, k, d=None, **_):
        return float(self.kw.get(k, d))


def make(noise, coil=(0.0,), prep_ends_at=(100.0, 100.0), prep_error=False):
    """noise(threshold, n) -> Abweichung in mm oder None fuer Fehl-Tap"""
    e = pm.ProbeEddy.__new__(pm.ProbeEddy)
    s = types.SimpleNamespace(e=e, log=[], scripts=[], saved={}, taps=[], hot=False, pos=[100.0, 100.0, 5.0, 0.0])
    e.params = ProbeEddyParams()
    e.params.tap_mode, e.params.tap_threshold = "wma", 200.0
    e._name = e._full_name = "probe_eddy_ng my_eddy"
    e._tap_drive_current = 16

    def manual_move(p, speed):
        s.pos = [n if n is not None else c for n, c in zip(list(p) + [None] * (4 - len(p)), s.pos)]

    e._toolhead = types.SimpleNamespace(
        manual_move=manual_move, get_position=lambda: list(s.pos), wait_moves=lambda: None, dwell=lambda t: None)

    def script(c):
        s.scripts.append(c)
        if c == "PREP":
            s.pos[:2] = prep_ends_at
            s.hot = True
            if prep_error:
                raise Err("brush missing")
        elif c == "M104 S0":
            s.hot = False

    e._gcode = types.SimpleNamespace(run_script_from_command=script)
    cfg = types.SimpleNamespace(set=lambda sec, k, v: s.saved.__setitem__(k, v))
    e._printer = types.SimpleNamespace(command_error=Err, is_shutdown=lambda: False, lookup_object=lambda n, d=None: cfg)
    e._sensor = types.SimpleNamespace(get_drive_current=lambda: 15, set_drive_current=lambda d: None)
    e.reset_drive_current = lambda tap=False: None
    e._require_probe_tool = lambda: None
    e._xy_homed = e._z_homed = lambda: True
    e._log_msg = e._log_error = s.log.append
    e._log_debug = e._log_info = lambda m: None
    e._build_tap_config = lambda mode, threshold: threshold
    counts = {}

    def tap(tapcfg=None, **kw):
        n = counts[tapcfg] = counts.get(tapcfg, -1) + 1
        s.taps.append((tapcfg, s.hot))
        d = noise(tapcfg, n)
        err = Err("completed movement") if d is None else None
        return pm.ProbeEddy.TapResult(err, d or 0.0, d or 0.0, 0.0, 0, 0, 0)

    reads = [0]

    def static(duration=0.1):
        reads[0] += 1
        return pm.ProbeEddyProbeResult.make([0.0], [2.0 + coil[reads[0] % len(coil)]])

    e.do_one_tap, e.probe_static_height = tap, static
    return s


def error_of(fn):
    try:
        fn()
    except Err as err:
        return str(err)
    return None


def spread(limit_ok, bad=0.06, good=0.01):
    """Ab limit_ok streuen die Taps nur noch um good."""
    return lambda t, n: (n % 3) * (good if t >= limit_ok else bad) / 2.0


def threshold_of(s):
    return float(s.saved.get("tap_threshold", "nan"))


s = make(spread(250))
s.e.cmd_CALIBRATE_THRESHOLD(GCmd(START=200, MAX=1000, STEP=10, PREP="PREP"))
check("Threshold: 10 % Reserve auf den ersten guten Wert", threshold_of(s) == 275.0, s.saved)
check("Threshold: alle Taps mit vorbereiteter Duese, danach aus", all(h for _, h in s.taps) and not s.hot)

s = make(spread(250))
s.e.cmd_CALIBRATE_THRESHOLD(GCmd(START=200, MAX=1000, STEP=10, RESERVE=0))
check("Threshold: RESERVE=0 nimmt den ersten guten Wert", threshold_of(s) == 250.0, s.saved)
check("Threshold: ohne PREP keine Kommandos", not s.scripts, s.scripts)

s = make(lambda t, n: (n % 3) * (0.005 if t == 200 or t >= 300 else 0.03))
s.e.cmd_CALIBRATE_THRESHOLD(GCmd(START=200, MAX=1000, STEP=10))
check("Threshold: ein Gluckstreffer ohne Reserve reicht nicht", threshold_of(s) >= 330.0, s.saved)

s = make(spread(9999, bad=0.04))
msg = error_of(lambda: s.e.cmd_CALIBRATE_THRESHOLD(GCmd(START=200, MAX=260, STEP=20, PREP="PREP")))
check("Threshold: 0,04 mm Streuung wird nicht mehr akzeptiert", bool(msg) and not s.saved, s.saved)
check("Threshold: Fehlschlag nennt die beste Streuung", any("Closest was" in m for m in s.log), s.log[-3:])
check("Threshold: Fehlschlag schaltet die Duese aus", not s.hot and s.scripts[-1] == "M104 S0")
check("Threshold: der alte Wert gilt weiter", s.e.params.tap_threshold == 200.0)

s = make(spread(0))
msg = error_of(lambda: s.e.cmd_CALIBRATE_THRESHOLD(GCmd(START=200, MAX=300, PREP="PREP")))
s2 = make(spread(0), prep_ends_at=(290.0, -8.0))
msg = error_of(lambda: s2.e.cmd_CALIBRATE_THRESHOLD(GCmd(START=200, MAX=300, PREP="PREP")))
check("PREP: endet das Makro ueber der Buerste, wird nicht getappt",
      bool(msg) and "not tapping" in msg and not s2.taps and not s2.hot, msg)
s = make(spread(0), prep_error=True)
msg = error_of(lambda: s.e.cmd_VERIFY(GCmd(PREP="PREP")))
check("PREP: Fehler im Makro schaltet die Duese aus", msg == "brush missing" and not s.hot and not s.taps)


def verdict(s):
    s.e.cmd_VERIFY(GCmd(PREP="PREP"))
    return s.log[-1].split("\n")[0]


s = make(spread(0))
check("Verify: gute Sonde -> PASSED", verdict(s).startswith("Verification PASSED") and not s.hot, s.log)
s = make(spread(9999))
check("Verify: streuende Taps -> FAILED", verdict(s) == "Verification FAILED" and "THRESHOLD" in s.log[0], s.log)
s = make(lambda t, n: None)
check("Verify: Fehl-Taps -> FAILED", verdict(s) == "Verification FAILED", s.log)
s = make(spread(0), coil=(0.0, 0.05))
check("Verify: springende Spule -> FAILED", verdict(s) == "Verification FAILED" and "coil" in s.log[0], s.log)
s = make(lambda t, n: 0.2 if n == 0 else 0.0)
check("Verify: ein Ausreisser ist erlaubt", verdict(s).startswith("Verification PASSED"), s.log)
s = make(lambda t, n: 0.2 if n < 2 else 0.0)
check("Verify: zwei Ausreisser nicht", verdict(s) == "Verification FAILED", s.log)

# ── Drive Current: reinigen zwischen Sweep und Taps ───────────────────────

for noise, name in ((spread(0), "Taps"), (lambda t, n: 1 / 0, "Tap-Fehler")):
    s = make(noise)
    e = s.e
    e._reg_drive_current, e._dc_to_fmap = 15, {}
    order = []
    fmap = types.SimpleNamespace(freq_spread=lambda: 1.0, height_range=(0.0, 5.5))
    e._create_mapping = lambda *a, **k: (order.append(s.hot), (fmap, 0.005, 0.005))[1]
    e.current_drive_current = lambda: 15
    e.save_config = lambda: None
    e.cmd_OPTIMIZE_DRIVE_CURRENT(GCmd(START_DC=14, END_DC=16, PREP="PREP"))
    check("Drive Current (%s): Sweep kalt, Taps mit sauberer warmer Duese, danach aus" % name,
          order == [False] * 3 and s.taps and all(h for _, h in s.taps) and not s.hot,
          (order, s.taps[:3], s.hot))

# ── Temperaturlauf: Abkuehlen im geschlossenen Bauraum ───────────────────

clock = [0.0]
real_time = pm.time
pm.time = types.SimpleNamespace(time=lambda: clock[0])


def cool(start, rate, floor):
    """Kuehlt mit rate Grad/min bis floor; liefert Endtemperatur, Minuten."""
    s = make(spread(0))
    clock[0] = 0.0
    now = lambda: max(floor, start - rate * clock[0] / 60.0)
    s.e._reactor = types.SimpleNamespace(
        monotonic=lambda: clock[0], pause=lambda t: clock.__setitem__(0, clock[0] + 2.0))
    s.e._get_coil_temperature = now
    msg = error_of(lambda: s.e._wait_for_temperature(37, "cool", 3600.0, settle_for=45, settle_after=1200.0))
    return msg, now(), clock[0] / 60.0


msg, temp, minutes = cool(60, 2.0, 25)
check("Abkuehlen: schnell -> bis zum Ziel", msg is None and temp <= 37 and minutes < 13, (msg, temp, minutes))
msg, temp, minutes = cool(60, 0.8, 39)
check("Abkuehlen: langsam -> nach 20 min reichen 45 Grad", msg is None and 43 < temp <= 45 and 19 < minutes < 21, (msg, temp, minutes))
msg, temp, minutes = cool(60, 0.8, 50)
check("Abkuehlen: bleibt es heiss, bricht der Lauf ab", bool(msg) and "timeout" in msg, msg)
pm.time = real_time

print("\n%d FAILED" % failures if failures else "\nall ok")
sys.exit(1 if failures else 0)
