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


# ── Temperaturlauf: ein Aufheizen fuer alle Hoehen ───────────────────────

def temp_run(start, top, noise_only=False, **params):
    """Spule erwaermt sich im Bett von start auf top; liefert Szene und Fehler."""
    s = make(spread(0))
    e = s.e
    clock[0] = 0.0
    st = {"t": start, "b": 25.0, "bed": 0, "last": 0.0, "fan": [], "z": []}

    def advance(to):
        to = max(to, clock[0] + 0.05)
        dt, clock[0] = to - clock[0], to
        goal, tau = (top, 500.0) if st["bed"] else (25.0, 900.0)
        e._coil_lagged.update(to, st["t"])
        e._bed_lagged.update(to, st["b"])
        st["b"] += (max(st["bed"], 25.0) - st["b"]) * (1 - pow(2.718281828, -dt / (60.0 if st["bed"] else 900.0)))
        st["t"] += (goal - st["t"]) * (1 - pow(2.718281828, -dt / tau))

    e._reactor = types.SimpleNamespace(monotonic=lambda: clock[0], pause=advance)
    e._get_coil_temperature = lambda: st["t"]
    e._get_bed_temperature = lambda: st["b"]
    tc = importlib.import_module("probe_eddy_ng.temperature_compensation")
    e._coil_lagged, e._bed_lagged = tc.LaggedTemperature(tc.COIL_LAG), tc.LaggedTemperature(tc.BED_LAG)

    def script(c):
        s.scripts.append(c)
        for line in c.split("\n"):
            if line.startswith("M140 S"):
                st["bed"] = float(line[6:])

    e._gcode = types.SimpleNamespace(run_script_from_command=script)
    fan = types.SimpleNamespace(heater_names=("extruder",), short_name="T0_hotend_fan", override=None)
    cfg = types.SimpleNamespace(set=lambda sec, k, v: s.saved.__setitem__(k, v),
                                get_status=lambda t: {"settings": {}})
    e._printer = types.SimpleNamespace(
        command_error=Err, is_shutdown=lambda: False, get_start_args=lambda: {}, lookup_objects=lambda m: [(m + " T0_hotend_fan", fan)],
        lookup_object=lambda n, d=None: cfg if n == "configfile" else d)
    move = e._toolhead.manual_move

    def manual_move(p, speed):
        move(p, speed)
        st["z"].append(s.pos[2])

    e._toolhead.manual_move = manual_move
    e._toolhead.get_extruder = lambda: types.SimpleNamespace(get_name=lambda: "extruder")
    e._get_bed_center = lambda: (100.0, 100.0)
    e._require_probe_tool = lambda: None
    e._temp_comp = None
    e._temp_comp_sensor = None
    e._find_coil_sensor = lambda: "temperature_sensor btt_eddy"
    e._reg_drive_current = 16
    base = lambda z: 3.2e6 - 20000.0 * z

    def freq():
        if noise_only:
            return base(s.pos[2])
        t, b = e._coil_lagged.value, e._bed_lagged.value
        return base(s.pos[2]) + 8.0 * s.pos[2] * (t - 60.0) + 15.0 * (b - 90.0)

    e._dc_to_fmap = {16: types.SimpleNamespace(
        calibrated=lambda: True, get_reference_frequency=lambda: base(0.0),
        freq_to_height=lambda f: (3.2e6 - f) / 20000.0)}
    e.start_sampler = lambda: setattr(e, "_sampler", types.SimpleNamespace(get_last_freq=freq, finish=lambda: None))
    msg = error_of(lambda: e.cmd_TEMPERATURE_CALIBRATE(GCmd(MIN_TEMP=35, MAX_TEMP=60, BED_TEMP=90, **params)))
    return s, st, msg, clock[0] / 60.0


s, st, msg, minutes = temp_run(25, 65)
check("Temperaturlauf: kalt gestartet, ohne Abkuehlen", msg is None and "M106 S255" not in "\n".join(s.scripts), (msg, s.scripts))
check("Temperaturlauf: Modell und Sensor gespeichert",
      "temperature_compensation" in s.saved and s.saved.get("temperature_compensation_sensor") == "temperature_sensor btt_eddy", s.saved)
check("Temperaturlauf: ein Aufheizen, nicht drei", "\n".join(s.scripts).count("M140 S90") == 1 and minutes < 75, (minutes, s.scripts))
check("Temperaturlauf: alle Hoehen, nie unter 1 mm", {1.0, 2.0, 3.0} <= set(st["z"]) and min(st["z"]) == 1.0, set(st["z"]))
check("Temperaturlauf: am Ende vom Bett weg, Heizungen aus", st["z"][-1] == 50.0 and st["bed"] == 0, (st["z"][-3:], st["bed"]))

s, st, msg, minutes = temp_run(60, 65)
joined = "\n".join(s.scripts)
check("Temperaturlauf: warm gestartet, beide Luefter beim Abkuehlen",
      msg is None and "M106 S255" in joined and "SET_HEATER_FAN FAN=T0_hotend_fan SPEED=1" in joined, (msg, s.scripts))
check("Temperaturlauf: Luefter vor dem Messen aus",
      joined.index("SET_HEATER_FAN FAN=T0_hotend_fan RESET=1") < joined.index("M140 S90")
      and joined.index("M106 S0") < joined.index("M140 S90"), s.scripts)

s, st, msg, minutes = temp_run(25, 65)
vals = [float(v) for v in s.saved["temperature_compensation"].split(",")]
check("Temperaturlauf: Bett- und Spulenanteil werden getrennt erkannt", len(vals) == 10 and abs(vals[6] - 15.0) < 0.5, vals)
tc = importlib.import_module("probe_eddy_ng.temperature_compensation")
loaded = tc.load_temp_comp_from_config(types.SimpleNamespace(get=lambda k, d=None: s.saved["temperature_compensation"]))
model = tc.TemperatureCompensationModel(loaded)
# 2 mm, Spule 45, Bett 70: gemessen gegen den Wert am Bezugspunkt des Modells
z = lambda t, b: 3.16e6 + 16.0 * (t - 60.0) + 15.0 * (b - 90.0)
got = model.compensate(z(45, 70), 45.0, loaded.ref_temperature, 70.0)
check("Modell: gespeichert, geladen, kompensiert auf den Bezugspunkt",
      abs(got - z(loaded.ref_temperature, loaded.ref_bed_temperature)) < 20.0, got)
check("Modell: Zeitkonstanten gespeichert", (loaded.coil_lag, loaded.bed_lag) == (tc.COIL_LAG, tc.BED_LAG), loaded)
lag = tc.LaggedTemperature(900.0)
lag.update(0.0, 20.0)
lag.update(900.0, 120.0)
lag.update(901.0, None)
check("Nachlauf: nach einer Zeitkonstante 63 %, Aussetzer aendern nichts", abs(lag.value - 83.2) < 0.1, lag.value)
sens = types.SimpleNamespace(get_temp=lambda t: (50.0, 0.0))
e = pm.ProbeEddy.__new__(pm.ProbeEddy)
e._printer = types.SimpleNamespace(lookup_object=lambda n, d=None: sens)
e._reactor = types.SimpleNamespace(monotonic=lambda: 0.0)
e._tracked_sensor = sens
e._temp_comp_sensor, e._temp_comp = "temperature_sensor btt_eddy", tc.TemperatureCompensationModel(loaded)
e._coil_lagged, e._bed_lagged = tc.LaggedTemperature(900.0), tc.LaggedTemperature(120.0)
check("Nachlauf: Zeitgeber fuellt beide Werte", e._track_temperatures(10.0) == 15.0 and e._get_compensation_temperatures() == (50.0, 50.0))
e._coil_lagged.value = 30.0
e._temp_comp = tc.TemperatureCompensationModel(tc.load_temp_comp_from_config(types.SimpleNamespace(get=lambda k, d=None: "0,0,0,10,3200000,60")))
check("Nachlauf: altes Modell bekommt weiter den direkten Fuehlerwert", e._get_compensation_temperatures() == (50.0, None))
old = tc.load_temp_comp_from_config(types.SimpleNamespace(get=lambda k, d=None: "0,0,0,10,3200000,60"))
check("Modell: 6 alte Werte gelten weiter, ohne Bett",
      old.bed is None and abs(tc.TemperatureCompensationModel(old).compensate(3.1e6, 50.0, 60.0, 20.0) - 3.1001e6) < 1e-3, old)
same = {h: [(3.2e6 + t, t, t) for t in range(30, 60)] for h in (1.0, 2.0)}
check("Modell: Bett und Spule gleichlaufend -> kein Modell", tc.fit_bed_temperature_model(same, 3.2e6, 60.0, 60.0) is None)
s, st, msg, minutes = temp_run(25, 65, COOLDOWN=0)
check("Temperaturlauf: COOLDOWN=0 misst nur beim Aufheizen, altes Modell",
      msg is None and len(s.saved["temperature_compensation"].split(",")) == 6 or bool(msg) and not s.saved, (msg, s.saved))

s, st, msg, minutes = temp_run(25, 65, COOLDOWN=60)
joined = "\n".join(s.scripts)
check("Temperaturlauf: COOLDOWN misst mit Bett aus weiter bis 40 Grad",
      msg is None and joined.index("M140 S90") < joined.rindex("M140 S0") and st["t"] <= 40.0, (msg, st["t"]))
s, st, msg, minutes = temp_run(25, 40)
check("Temperaturlauf: Spule wird nicht warm genug -> nichts gespeichert", bool(msg) and not s.saved and st["bed"] == 0, (msg, s.saved))
s, st, msg, minutes = temp_run(25, 65, noise_only=True)
check("Temperaturlauf: Modell ohne Nutzen wird nicht gespeichert", bool(msg) and not s.saved, (msg, s.saved, s.log[-3:]))
pm.time = real_time

print("\n%d FAILED" % failures if failures else "\nall ok")
sys.exit(1 if failures else 0)
