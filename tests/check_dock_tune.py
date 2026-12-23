#!/usr/bin/env python3
"""POSITION_CHECK und DOCK_MEASURE gegen einen nachgebildeten Drucker.

Braucht kein Klipper und bewegt nichts:

    python3 tests/check_dock_tune.py

Exit-Code 0 = sauber, 1 = Befunde.
"""
import atexit
import shutil
import glob
import importlib
import json
import logging
import math
import os
import random
import sys
import tempfile
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
extras = types.ModuleType("extras")
extras.__path__ = [os.path.join(ROOT, "klippy", "extras")]
sys.modules["extras"] = extras
for name in ("homing", "probe", "manual_probe"):
    stub = types.ModuleType("extras." + name)
    sys.modules["extras." + name] = stub
    setattr(extras, name, stub)
homing = sys.modules["extras.homing"]
fit = importlib.import_module("extras.dock_tune_fit")
dt = importlib.import_module("extras.dock_tune")

logging.disable(logging.CRITICAL)   # die gewollten Fehler unten
failures = 0


def check(name, ok, detail=""):
    global failures
    print("%-4s %s%s" % ("ok" if ok else "FAIL", name,
                         "" if ok else "  -- %s" % (detail,)))
    failures += not ok


class CommandError(Exception):
    pass


PARK = {0: (6., -10.3, 352.), 1: (74., -9., 352.)}
SAFE_Y = 120.
PATH = [{'z': -10, 'y': 16}, {'z': -10, 'y': 0},
        {'z': 0, 'y': 0, 'f': 0.5, 'verify': 1}, {'z': 2, 'y': 0},
        {'z': 2, 'y': 9.5}, {'y': 9.5, 'z': 4}]


class Sim:
    """Drucker mit CoreXY, zwei Tools im Dock, Tap-Sensor, Accelerometer."""

    def __init__(self):
        self.t = 0.
        self.pos = [175., 175., 50.]
        self.log = []           # (t0, t1, von, nach)
        self.events = []
        self.offset_mm = [0., 0.]     # Schrittverlust: angenommen - wirklich
        self.ref = {'stepper_x': 1., 'stepper_y': 2., 'stepper_z': 3.}
        self.on_head = 0
        self.trigger_below = 1.2      # Sensor schaltet so weit unter Park
        self.stuck = False
        self.carried = False          # Tool haengt am leeren Schlitten
        self.free_z = 0.              # darunter stoesst es beim Herausziehen
        self.best = None              # wahre Mitte (x, y) fuer DOCK_XY
        self.steep = 0.               # Stoss waechst mit dem Versatz
        self.blocked = []             # (y, z), an denen es anstiess
        self.contact_below = 3.
        self.pins_below = 9.          # so weit ragen die Pins herunter
        self.homes = True
        self.qgl = True
        self.state = 'standby'
        self.homed = 'xyz'
        self.fail_homing = None
        self.fail_accel = None
        self.shutdown = False
        self.handlers = {}
        self.keep_tool = False
        self.pickup_fails = False
        self.scripts = []
        self.home_z = []
        self.too_far = 0.             # so weit vor dem Ende stoesst es an
        self.config_file = ''

    # Klipper-Objekte, alle in einem
    def lookup_object(self, name, default='raise'):
        objs = {'gcode': self, 'toolhead': self, 'toolchanger': self.tc,
                'tool_probe_endstop': self.tpe, 'offset': self.offset,
                'print_stats': NS(get_status=lambda e: {'state': self.state}),
                'quad_gantry_level': NS(
                    get_status=lambda e: {'applied': self.qgl}),
                'adxl345 T1': self, 'bed_mesh': self.mesh}
        if name in objs and objs[name] is not None:
            return objs[name]
        assert default != 'raise', name
        return default

    mesh = None
    command_error = CommandError

    def load_object(self, config, name):
        return self.gm

    def register_event_handler(self, name, cb):
        self.handlers[name] = cb

    def get_start_args(self):
        return {'config_file': self.config_file}

    def is_shutdown(self):
        return self.shutdown

    def get_reactor(self):
        return self

    def monotonic(self):
        return self.t

    def pause(self, t):
        self.t = max(self.t, t)

    def register_command(self, name, cb, desc=None):
        self.events.append(('cmd', name))

    def respond_info(self, msg):
        self.out.append(msg)

    def get_status(self, eventtime=None):
        return {'homed_axes': self.homed}

    def wait_moves(self):
        pass

    def flush_step_generation(self):
        pass

    def get_last_move_time(self):
        return self.t

    def dwell(self, d):
        self.log.append((self.t, self.t + d, tuple(self.pos),
                         tuple(self.pos)))
        self.t += d

    def get_position(self):
        return list(self.pos) + [0.]

    def manual_move(self, coord, speed):
        new = [p if c is None else c for p, c in zip(self.pos, coord)]
        dist = math.dist(self.pos, new)
        self.log.append((self.t, self.t + dist / speed, tuple(self.pos),
                         tuple(new)))
        self.t += dist / speed
        self.pos = new
        if self.on_head is None and self.docked_open(1):
            self.carried = True
        elif self.carried and abs(new[1] - PARK[1][1]) < 0.9:
            self.carried = False
        if (self.carried and new[1] - PARK[1][1] > 3.
                and new[2] - 2. < self.free_z - 1e-9):
            self.blocked.append((new[1], new[2]))

    def get_kinematics(self):
        return self

    def get_steppers(self):
        return [NS(get_name=lambda n=n: n,
                   mcu_to_commanded_position=lambda p, n=n: self.ref[n])
                for n in self.ref]

    def calc_position(self, sp):
        a, b = sp['stepper_x'], sp['stepper_y']
        return [0.5 * (a + b), 0.5 * (a - b), sp['stepper_z']]

    def run_script_from_command(self, script):
        self.scripts.append(script)
        if script.startswith("G28"):
            self.home_z.append(self.pos[2])
        if script == "G28":
            self.homed = 'xyz'
        if script == "G28 X Y" and self.homes:
            dx, dy = self.offset_mm
            self.ref['stepper_x'] -= dx + dy
            self.ref['stepper_y'] -= dx - dy
            self.offset_mm = [0., 0.]
            for _ in range(2):
                self.handlers['homing:homing_move_end'](None)

    # Tap-Sensor: offen = Tool sitzt auf dem Schlitten
    def docked_open(self, nr):
        x, y, z = PARK[nr]
        return (abs(self.pos[0] - x) < 2 and abs(self.pos[1] - y) < 2
                and (self.stuck or self.pos[2] >= z - self.trigger_below))

    def open_tools(self):
        nrs = [n for n in PARK if n == self.on_head
               or (self.on_head is None and (
                   self.docked_open(n) or (n == 1 and self.carried)))]
        return [NS(tool=n) for n in nrs]

    # Accelerometer
    def start_internal_client(self):
        if self.fail_accel:
            raise self.fail_accel
        start = self.t
        me = self

        class Client:
            def finish_measurements(self):
                self.end = me.t

            def get_samples(self):
                return me.samples(start, self.end)
        return Client()

    def samples(self, start, end, rate=1600.):
        rnd = random.Random(1)
        out = []
        moves = [m for m in self.log if m[1] > start]
        contact = PARK[1][2] - self.contact_below
        if self.best:
            contact -= 0.3 * math.hypot(
                self.pos[0] - PARK[1][0] - self.best[0],
                self.pos[1] - PARK[1][1] - self.best[1])
        hit = None
        i = 0
        for k in range(int((end - start) * rate)):
            t = start + k / rate
            while i < len(moves) - 1 and t > moves[i][1]:
                i += 1
            t0, t1, a, b = moves[i]
            f = min(1., max(0., (t - t0) / (t1 - t0))) if t1 > t0 else 1.
            z = a[2] + (b[2] - a[2]) * f
            if hit is None and z >= contact and moves[0][2][2] < contact:
                hit = t
            knock = 0.
            if hit is not None and t < hit + 0.02:
                size = 1.5
                if self.best:
                    size = 0.45 + self.steep * (
                        (a[0] - PARK[1][0] - self.best[0])**2
                        + (a[1] - PARK[1][1] - self.best[1])**2)
                knock = size * fit.FREEFALL * math.sin((t - hit) * 2500.)
            y = a[1] + (b[1] - a[1]) * f
            if (a[1] != b[1] and y < PARK[1][1] + 6.
                    and z > PARK[1][2] - self.pins_below):
                knock += 0.5 * fit.FREEFALL * math.sin(t * 2500.)
            if a[1] != b[1] and y < PARK[1][1] + self.too_far:
                knock += 0.17 * fit.FREEFALL * math.sin(t * 2500.)
            jam = (y - PARK[1][1] > 3. and z > PARK[1][2] - 5.
                   and z - 2. < self.free_z - 1e-9)
            tilt = math.radians(3. if jam else 1.) \
                if z >= PARK[1][2] - self.trigger_below or jam else 0.
            g = fit.FREEFALL
            push = 0.
            if hit is not None and self.best:
                d = a[0] - PARK[1][0] - self.best[0]
                push = 0.009 * g * (min(0., d + 0.3) + max(0., d - 0.3))
            out.append((t, g * math.sin(tilt) + knock + rnd.gauss(0, 100),
                        push + rnd.gauss(0, 100),
                        g * math.cos(tilt) + rnd.gauss(0, 100)))
        return out


class NS(types.SimpleNamespace):
    __hash__ = object.__hash__      # wie echte Klipper-Objekte


class Gcmd:
    error = CommandError

    def __init__(self, sim, **params):
        self.p = params
        self.sim = sim

    def _get(self, name, default, cast, minval, maxval):
        if name not in self.p:
            assert default is not None, name
            return default
        v = cast(self.p[name])
        if (minval is not None and v < minval) or (
                maxval is not None and v > maxval):
            raise CommandError("%s out of range" % name)
        return v

    def get(self, name, default=None):
        return str(self._get(name, default, str, None, None))

    def get_int(self, name, default=None, minval=None, maxval=None):
        return self._get(name, default, int, minval, maxval)

    def get_float(self, name, default=None, minval=None, maxval=None,
                  above=None):
        return self._get(name, default, float, minval, maxval)

    def respond_info(self, msg):
        self.sim.out.append(msg)


class Config:
    def __init__(self, sim, **values):
        self.sim, self.values = sim, values

    def get_printer(self):
        return self.sim

    def get(self, name, default=None, **kw):
        return self.values.get(name, default)
    getfloat = getint = get


def setup():
    sim = Sim()
    sim.out = []
    sim.paths = []
    sim.gm = NS(get_status=lambda e=None: {'homing_origin': [0, 0, .05, 0]},
                reset_last_position=lambda: None)
    tools = {n: NS(tool_number=n, name='T%d' % n, params=dict(
        params_park_x=p[0], params_park_y=p[1], params_park_z=p[2],
        params_safe_y=SAFE_Y, params_pickup_path=PATH,
        params_dropoff_path=DROP))
        for n, p in PARK.items()}

    def select_tool(gcmd, tool, restore):
        sim.paths.append([(t.params['params_dropoff_path'][-1]['z'],
                           t.params['params_pickup_path'][0]['z'])
                          for t in tools.values()])
        # Wechsel nur mit dem Kopf hinter der Sicherheitslinie
        sim.events.append(('select', tool and tool.name, sim.pos[1]))
        if tool is not None and sim.pickup_fails:
            raise CommandError("pickup failed")
        sim.tc.active_tool = tool
        sim.on_head = tool.tool_number if tool else (
            0 if sim.keep_tool else None)
        sim.pos = [6., SAFE_Y, 342.]
    sim.tc = NS(tools=tools, active_tool=tools[0], status='ready',
                select_tool=select_tool)
    endstop = object()
    probe = NS(mcu_endstop=endstop)
    sim.tpe = NS(tool_probes={n: NS(tool=n, mcu_probe=probe) for n in PARK},
                 mcu_probe=NS(_get_endstop=lambda o: o.mcu_endstop),
                 _query_open_tools=sim.open_tools)
    sim.offset = NS(dock_state=None, _tool_accel_chip=lambda n: 'adxl345 T1',
                    _stop_crash_detection=lambda: None)

    class HomingMove:
        def __init__(self, printer, endstops):
            assert endstops[0][0] is endstop
            self.moved = True

        def homing_move(self, target, speed, probe_pos=False,
                        triggered=True):
            assert triggered is False and probe_pos
            trig = PARK[1][2] - sim.trigger_below
            if sim.fail_homing:
                sim.manual_move([None, None, sim.pos[2] + 4.], speed)
                raise CommandError(sim.fail_homing)
            if trig > target[2]:
                sim.manual_move(target[:3], speed)
                raise CommandError("No trigger on tap after full movement")
            sim.manual_move([None, None, trig + 0.01], speed)
            return [target[0], target[1], trig, 0.]

        def check_no_movement(self):
            return None
    homing.HomingMove = HomingMove
    # Aufraeumen: jeder Lauf schreibt Rohdaten, und /tmp liegt auf dem
    # Drucker im Arbeitsspeicher (23.12.2026: 456 MB, Speicher voll)
    tmp = tempfile.mkdtemp(prefix='dock_tune_test_')
    atexit.register(shutil.rmtree, tmp, True)
    return sim, dt.load_config(Config(sim, data_dir=tmp)), tmp


def error_of(fn, *args):
    try:
        fn(*args)
    except CommandError as e:
        return str(e)
    return None


def moves(sim):
    return [m for m in sim.log if m[2] != m[3]]


# --- Rechenteil -----------------------------------------------------------
check("Versatztext nennt die Richtung",
      fit.describe_error(2.38, -0.5)
      == "2.38 mm weiter links und 0.50 mm weiter hinten",
      fit.describe_error(2.38, -0.5))
check("Winkel zwischen Schwerkraftvektoren",
      abs(fit.angle_deg([0, 0, 1], [0, math.sin(.01), math.cos(.01)])
          - math.degrees(.01)) < 1e-9)
check("Konstante Beschleunigung ist kein Stoss",
      max(fit.highpass([(i / 1000., 1., 2., 9806.) for i in range(500)]))
      < 1e-6)
try:
    fit.split_pickup_path([(0., 16., 0.), (0., 0., 0.)])
    check("Pfad ohne senkrechten Hub wird abgelehnt", False)
except ValueError:
    check("Pfad ohne senkrechten Hub wird abgelehnt", True)

# Echte Werte der beiden Laeufe mit T0 am 350er, 23.12.2026
prop = fit.propose_height(352., [-4.666, -4.661, -4.661],
                          [-9.707, -9.713, -9.711], -12., [True] * 3,
                          1.6, 1.8)
check("Weg aus dem Dock: 350er erst hoch, 250er gleich nach hinten",
      fit.split_release_path([(0., 0., 4.), (0., 9.5, 4.)]) == (4., 9.5)
      and fit.split_release_path(
          [(0., 5.5, 0.), (0., 9.5, 2.), (0., 9.5, 4.)]) == (0., 5.5))
try:
    fit.split_release_path([(0., 5.5, 1.), (0., 9.5, 2.)])
    check("Schraeger Weg aus dem Dock wird abgelehnt", False)
except ValueError:
    check("Schraeger Weg aus dem Dock wird abgelehnt", True)
check("T0 am 350er: Parkhoehe rund 348,94, Tiefe 8,5 mm",
      abs(prop['park_z'] - 348.94) < 0.01 and prop['depth'] == 8.5
      and prop['depth_old_park'] == 11.6, prop)
for name, args in (
        ("Kontakt am Hubbeginn", ([-4.8] * 2, [-9.5] * 2, -10., [1, 1])),
        ("Streuung zu gross", ([-4.8, -4.4], [-9.5] * 2, -13., [1, 1])),
        ("Tool sass nicht", ([-4.8] * 2, [-9.5] * 2, -13., [1, 0])),
        ("Sensor ohne Signal", ([-4.8, None], [-9.5] * 2, -13., [1, 1])),
        ("Kein Kontakt", ([-4.8] * 2, [-9.5, None], -13., [1, 1]))):
    try:
        fit.propose_height(352., *args, 1., 2.5)
        check("Kein Vorschlag: " + name, False)
    except ValueError:
        check("Kein Vorschlag: " + name, True)
DROP = [{'y': 9.5, 'z': 4}, {'y': 0, 'z': 0, 'f': 0.5}, {'z': -10, 'y': 0},
        {'z': -10, 'y': 16}]
check("Pfad vertiefen aendert nur die unterste Ebene",
      fit.deepen_path(DROP, 13.) == DROP[:2] + [{'z': -13., 'y': 0},
                                               {'z': -13., 'y': 16}]
      and fit.deepen_path(DROP, 8.) == DROP and DROP[2]['z'] == -10)

# --- POSITION_CHECK -------------------------------------------------------
sim, obj, tmp = setup()
check("Position stimmt: kein Fehler",
      error_of(obj.cmd_POSITION_CHECK, Gcmd(sim)) is None)
check("Babystep nach dem Homen wiederhergestellt",
      sim.scripts[-1] == "SET_GCODE_OFFSET X=0.0000 Y=0.0000 Z=0.0500",
      sim.scripts)
sim.offset_mm = [2.38, -0.1]
err = error_of(obj.cmd_POSITION_CHECK, Gcmd(sim))
check("2,38 mm Schrittverlust gemeldet",
      err and "2.38 mm weiter links" in err, err)
check("Versatz steht im Status", obj.last_shift == {'x': 2.38, 'y': -0.1},
      obj.last_shift)
check("Zweite Pruefung wieder sauber",
      error_of(obj.cmd_POSITION_CHECK, Gcmd(sim)) is None)
sim.offset_mm = [0.4, 0.]
check("MAX hebt die Grenze an",
      error_of(obj.cmd_POSITION_CHECK, Gcmd(sim, MAX=0.5)) is None)
sim.homes = False
err = error_of(obj.cmd_POSITION_CHECK, Gcmd(sim))
check("Ausgelassenes Homen gilt nicht als in Ordnung",
      err and "not homed" in err, err)

# --- Sperren vor der ersten Bewegung --------------------------------------
for name, change in (
        ("Druck laeuft", lambda s: setattr(s, 'state', 'printing')),
        ("Z nicht gehomt", lambda s: setattr(s, 'homed', 'xy')),
        ("Gantry nicht gelevelt", lambda s: setattr(s, 'qgl', False)),
        ("Kopf vor den Docks", lambda s: setattr(s, 'pos', [74., 0., 342.])),
        ("Dock-Kalibrierung laeuft",
         lambda s: setattr(s.offset, 'dock_state', {'step': 'x'})),
        ("Kein Tool montiert",
         lambda s: setattr(s.tc, 'active_tool', None)),
        ("Sensor sieht anderes Tool", lambda s: setattr(s, 'on_head', 1)),
        ("Kein Beschleunigungssensor",
         lambda s: setattr(s.offset, '_tool_accel_chip', lambda n: None))):
    sim, obj, tmp = setup()
    change(sim)
    err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1))
    check("Gesperrt: " + name, err and not sim.log and not sim.scripts
          and ('select', None, 175.) not in sim.events, err)
sim, obj, tmp = setup()
check("Versatz ueber 0,5 mm abgelehnt",
      error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1, X=0.6)) and not sim.log)
sim.offset_mm = [2., 0.]
err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1))
check("Schrittverlust stoppt vor dem Ablegen",
      err and sim.on_head == 0 and not sim.log, err)
sim, obj, tmp = setup()
sim.keep_tool = True
err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1))
check("Tool noch am Schlitten: kein Dock angefahren",
      err and "should be empty" in err and not sim.log, err)

# --- Ganzer Messlauf ------------------------------------------------------
sim, obj, tmp = setup()
sim.mesh = NS(z_mesh=object(), fade_target=0.12)
err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1, X=0.2))
check("Messlauf ohne Fehler", err is None, err)
res = obj.results.get('1', {})
check("Schalthoehe 1,2 mm unter Park",
      abs(res['trigger_z'] + 1.2) < 1e-6, res)
check("Kontakt bei -3 mm erkannt", abs(res['contact_z'] + 3.) < 0.1, res)
check("Stoss etwa 1,5 g", 1.2 < res['peak_g'] < 1.9, res)
check("Neigung etwa 1 Grad", abs(res['tilt_deg'] - 1.) < 0.1, res)
check("Tool sass in allen Hueben", res['seated'] == 3, res)
check("Nie ueber die Parkhoehe",
      max(m[3][2] for m in moves(sim)) <= PARK[1][2] + 1e-9)
check("X im Dock um 0,2 mm versetzt",
      all(abs(m[3][0] - 74.2) < 1e-9 for m in moves(sim) if m[3][1] < 60))
check("Seitlich nur hinter der Sicherheitslinie",
      all(m[2][1] >= SAFE_Y and m[3][1] >= SAFE_Y for m in moves(sim)
          if abs(m[2][0] - m[3][0]) > 1e-9))
check("Vor und zurueck nur unter dem Tool",
      all(m[3][2] <= PARK[1][2] - 10 for m in moves(sim)
          if abs(m[2][1] - m[3][1]) > 1e-9))
check("Altes Tool hinter der Sicherheitslinie wieder geholt",
      [e for e in sim.events if e[0] == 'select'][-1]
      == ('select', 'T0', SAFE_Y) and sim.on_head == 0, sim.events)
text = '\n'.join(sim.out)
check("Bericht nennt Schalthoehe und Mesh",
      "1.200 mm unter der Parkhoehe" in text and "+0.120 mm" in text, text)
check("Freies Einfahren: kein Kontakt",
      res['entry']['contact_y'] is None and res['depth'] == 10.
      and "kein Kontakt" in text, res['entry'])
files = glob.glob(os.path.join(tmp, '*.jsonl'))
lines = [json.loads(ln) for ln in open(files[0])] if files else []
check("Rohdaten: Kopf, Einfahren, drei Huebe, Schalthoehen",
      len(files) == 1 and len(lines) == 6 and len(lines[1]['samples']) > 1000,
      len(lines))

sim, obj, tmp = setup()
sim.trigger_below = -1.
err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1, REPEATS=1))
check("Sensor schaltet nie: gemeldet statt abgebrochen",
      err is None and obj.results['1']['trigger_missed'] == 1
      and obj.results['1']['seated'] == 0, err)

# Befund 350er, 23.12.2026: Pins ragen bis zur Einfahrhoehe herunter
sim, obj, tmp = setup()
sim.pins_below, sim.contact_below = 11., 9.5
err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1, REPEATS=1))
res = obj.results['1']
check("Schleifen beim Einfahren erkannt",
      err is None and abs(res['entry']['contact_y'] - 6.) < 0.5, res)
check("Stoss gleich nach Hubbeginn ist kein Rauschen",
      abs(res['contact_z'] + 9.5) < 0.1 and res['noise_g'] < 0.05, res)
sim, obj, tmp = setup()
sim.pins_below, sim.contact_below = 11., 9.5
err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1, REPEATS=1, DEPTH=13))
res = obj.results['1']
check("DEPTH=13 faehrt frei ein und wieder heraus",
      err is None and res['entry']['contact_y'] is None
      and res['depth'] == 13. and abs(res['contact_z'] + 9.5) < 0.1
      and all(m[3][2] <= PARK[1][2] - 13 for m in moves(sim)
              if abs(m[2][1] - m[3][1]) > 1e-9), (err, res))
sim, obj, tmp = setup()
err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1, REPEATS=1, DEPTH=5))
check("DEPTH kleiner als der Pfad faehrt nicht hoeher",
      err is None and obj.results['1']['depth'] == 10., err)

# --- DOCK_HEIGHT ----------------------------------------------------------
sim, obj, tmp = setup()
sim.pins_below, sim.contact_below, sim.trigger_below = 9.5, 9.5, 4.7
err = error_of(obj.cmd_DOCK_HEIGHT, Gcmd(sim, T=1, DEPTH=12))
prop = obj.results['1'].get('proposal', {})
check("DOCK_HEIGHT schlaegt Parkhoehe und Tiefe vor",
      err is None and abs(prop['park_z'] - 348.9) < 0.02
      and abs(prop['depth'] - 8.2) < 0.11, (err, prop))
check("Nur der Weg des gemessenen Tools wird 12 mm tief",
      sim.paths == [[(-10, -10), (-12., -12.)]] * 2, sim.paths)
check("Pfade und Parkhoehe danach unveraendert",
      all(t.params['params_dropoff_path'] is DROP
          and t.params['params_pickup_path'] is PATH
          and t.params['params_park_z'] == 352.
          for t in sim.tc.tools.values()))
sim, obj, tmp = setup()
sim.pins_below = 14.
err = error_of(obj.cmd_DOCK_HEIGHT, Gcmd(sim, T=1, DEPTH=12))
check("Schleift es auch bei 12 mm: kein Hub, kein Vorschlag",
      err and "another DEPTH" in err and sim.on_head == 0
      and max(m[3][2] for m in moves(sim)) <= 342. + 1e-9
      and '1' not in obj.results, err)
check("Pfade auch nach einem Fehler zurueck",
      sim.tc.tools[0].params['params_pickup_path'] is PATH)

sim, obj, tmp = setup()
sim.trigger_below = -1.
err = error_of(obj.cmd_DOCK_HEIGHT, Gcmd(sim, T=1, DEPTH=12))
check("Kein Vorschlag ist kein Fehler (Toolchanger bleibt initialisiert)",
      err is None and "kein Vorschlag" in sim.out[-1]
      and 'proposal' not in obj.results['1'], (err, sim.out[-1:]))

# --- DOCK_RELEASE ---------------------------------------------------------
def pulled(sim):
    """Hoehen, auf denen das Tool herausgezogen wurde."""
    return sorted({round(m[3][2] - 2., 2) for m in moves(sim)
                   if 3. < m[3][1] - PARK[1][1] < 9.6
                   and m[3][2] > PARK[1][2] - 5.}, reverse=True)


sim, obj, tmp = setup()
sim.pins_below, sim.contact_below, sim.trigger_below = 9.5, 9.5, 4.66
err = error_of(obj.cmd_DOCK_RELEASE, Gcmd(sim, T=1, DEPTH=12))
rel = obj.results.get('1', {}).get('release', {})
check("Freies Dock: Zielhoehe 348,94 erreicht",
      err is None and rel['lowest_free'] == rel['target'] == 348.94
      and all(h['free'] for h in rel['heights']), (err, rel))
check("Schrittweise tiefer, zuerst die bisherige Hoehe",
      pulled(sim) == [352., 351., 350., 349., 348.94], pulled(sim))
files = glob.glob(os.path.join(tmp, '*.jsonl'))
check("Rohdaten jedes Schritts gespeichert",
      sum('"pull"' in ln for ln in open(files[0])) == 5 * 20, files)
check("Absenken nur ueber dem Dockplatz",
      all(abs(m[2][1] - PARK[1][1]) < 1e-6 for m in moves(sim)
          if m[2][2] - m[3][2] > 1e-9 and m[2][1] < 60), moves(sim))
check("Altes Tool wieder montiert", sim.on_head == 0 and not sim.carried)
check("Keine Parkhoehe veraendert",
      sim.tc.tools[1].params['params_park_z'] == 352.)

sim, obj, tmp = setup()
sim.pins_below, sim.contact_below, sim.trigger_below = 9.5, 9.5, 4.66
sim.free_z = 350.
err = error_of(obj.cmd_DOCK_RELEASE, Gcmd(sim, T=1, DEPTH=12))
rel = obj.results.get('1', {}).get('release', {})
check("Anstossen bei 349: tiefste freie Hoehe 350",
      err is None and rel['lowest_free'] == 350.
      and [h['free'] for h in rel['heights']] == [True, True, True, False],
      (err, rel))
check("Beim ersten Kontakt umgekehrt, nicht weiter gezogen",
      len(sim.blocked) == 1 and pulled(sim)[-1] == 349.
      and sim.on_head == 0, (sim.blocked, pulled(sim)))

sim, obj, tmp = setup()
sim.pins_below, sim.contact_below, sim.trigger_below = 9.5, 9.5, 4.66
for z in (347.5, 352., 353.):
    err = error_of(obj.cmd_DOCK_RELEASE, Gcmd(sim, T=1, DEPTH=12, Z=z))
    check("Z=%.1f abgelehnt, Tool nicht herausgezogen" % z,
          err and "is not between" in err and not pulled(sim)
          and sim.on_head == 0, err)

sim, obj, tmp = setup()
sim.pins_below, sim.contact_below, sim.trigger_below = 9.5, 9.5, 4.66
real, calls = sim.samples, [0]


def failing(start, end, rate=1600.):
    calls[0] += 1
    return [] if calls[0] == 8 else real(start, end, rate)


sim.samples = failing
err = error_of(obj.cmd_DOCK_RELEASE, Gcmd(sim, T=1, DEPTH=12))
check("Sensorausfall beim Herausziehen: zurueck, absenken, altes Tool",
      err and "accelerometer" in err and sim.on_head == 0
      and not sim.carried and sim.events[-1] == ('select', 'T0', SAFE_Y),
      err)

# Werte von T1 am 350er: Kontakt im Rauschen, erst nach dem Schalten
prop = fit.propose_height(352., [-4.520, -4.529, -4.530],
                          [-3.3, -3.4, -3.52], -12., [True] * 3, 1.6, 1.8,
                          reference_gap=5.05)
check("Kontakt im Rauschen: Hoehe ueber den Tap-Sensor",
      prop['contact_estimated'] and abs(prop['park_z'] - 349.07) < 0.011
      and 8.4 < prop['depth'] < 8.6, prop)
sim, obj, tmp = setup()
want = {n: dict(t.params) for n, t in sim.tc.tools.items()}
seen = []
real_run = obj._run_measurement
obj._run_measurement = lambda *a: (seen.append(
    {n: dict(t.params) for n, t in sim.tc.tools.items()}), real_run(*a))[1]
err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1, DEPTH=12.))
check("DEPTH aendert nur den Weg des gemessenen Tools",
      err is None and seen and seen[0][0] == want[0]
      and seen[0][1] != want[1]
      and sim.tc.tools[1].params == want[1], (err, seen, want))

def entry_samples(knock_g):
    """1 s Ruhe, 1 s Fahrt ueber 5 mm, Stoss auf den letzten 0,2 mm"""
    rnd, g = random.Random(3), fit.FREEFALL
    return [(k / 1600., rnd.gauss(0, .02 * g) + (
        knock_g * g * math.sin(k * 1.5) if k >= 1600 + 1536 else 0.),
        rnd.gauss(0, .02 * g), g + rnd.gauss(0, .02 * g))
        for k in range(3200)]


span = {'quiet': 0., 'move': 1., 'end': 2.}
quiet_end = fit.analyse_entry(entry_samples(0.), span, 5.)
knock_end = fit.analyse_entry(entry_samples(0.17), span, 5.)
check("Stoss am Ende unter der Kontaktschwelle wird gemeldet",
      not quiet_end['end_knock'] and knock_end['end_knock']
      and knock_end['contact_y'] is None, (quiet_end, knock_end))

# --- Homen hoechstens auf Z 100 ---
sim, obj, tmp = setup()
sim.pos = [175., 175., 353.]
err = error_of(obj.cmd_POSITION_CHECK, Gcmd(sim))
check("X/Y-Homen aus grosser Hoehe erst auf Z 100",
      err is None and sim.home_z == [100.], (err, sim.home_z))
sim, obj, tmp = setup()
err = error_of(obj.cmd_POSITION_CHECK, Gcmd(sim))
check("Schon tiefer: Hoehe bleibt", sim.home_z == [50.], sim.home_z)
sim, obj, tmp = setup()
sim.pos = [175., 175., 353.]
err = error_of(obj.cmd_DOCK_PREPARE, Gcmd(sim))
check("DOCK_PREPARE senkt ab, homt, levelt",
      err is None and sim.home_z[0] == 100.
      and sim.scripts == ["G28", "QUAD_GANTRY_LEVEL", "G28"],
      (err, sim.scripts, sim.home_z))
sim, obj, tmp = setup()
sim.homed = ''
err = error_of(obj.cmd_DOCK_PREPARE, Gcmd(sim))
check("DOCK_PREPARE ungehomt: kein Absenken, aber ein Hinweis",
      err is None and not moves(sim) and any('unbekannt' in o
                                             for o in sim.out), sim.out)
for name, change in (
        ("im Druck", lambda s: setattr(s, 'state', 'printing')),
        ("im Dock", lambda s: setattr(s, 'pos', list(PARK[1])))):
    sim, obj, tmp = setup()
    change(sim)
    err = error_of(obj.cmd_DOCK_PREPARE, Gcmd(sim))
    check("DOCK_PREPARE %s abgelehnt" % name,
          err and not sim.log and not sim.scripts, err)

# Seitlicher Schub von T0 am 350er, 23.12.2026, in mg (86 Huebe)
T0_PUSH_X = {-.8: -.2, -.6: -1.9, -.4: -2.7, -.2: -3., 0.: -2.8, .2: -3.2,
             .4: -4.5, .6: -5.5, .8: -6.}
T0_PUSH_Y = {-.8: 12.4, -.6: 13.4, -.4: 14.1, -.2: 14.6, 0.: 14.6, .2: 15.3,
             .4: 16.2, .6: 17.5, .8: 17.4}


def spread_out(table):
    return {x: [(v - .2) / 1000., v / 1000., (v + .2) / 1000.]
            for x, v in table.items()}


centre, left, right, _q = fit.find_plateau(spread_out(T0_PUSH_X))
check("Schub von T0 in X: Ebene von -0,5 bis +0,1, Mitte -0,2",
      abs(centre + 0.2) < 0.03 and abs(left + 0.5) < 0.06
      and abs(right - 0.1) < 0.06, (centre, left, right))
for name, pts in (
        ("gleichmaessiger Anstieg (Y von T0)", spread_out(T0_PUSH_Y)),
        ("nur eine Flanke", spread_out({x: v for x, v in T0_PUSH_X.items()
                                        if x <= 0.2})),
        ("flach", {x: [0.001, 0.0012] for x in T0_PUSH_X})):
    try:
        fit.find_plateau(pts)
        check("Keine Ebene: " + name, False)
    except ValueError:
        check("Keine Ebene: " + name, True)

# --- DOCK_AUTO ------------------------------------------------------------
CFG = """[tool T0]
params_park_z: 352.0

[T1]
tool_number: 1
params_park_x: 74.00
params_park_y: -9.0
#params_park_z: 1
params_park_z: 352.000
# alt
extruder: extruder1

[fan x]
params_park_z: 7
"""
new_text = fit.update_section(
    CFG, 'T1', {'params_park_y': '-8.70', 'params_park_z': '348.900',
                'params_pickup_path': '[1]'}, "# DOCK_AUTO: heute")
check("Config: nur der Abschnitt des Tools aendert sich",
      new_text == CFG.replace("params_park_y: -9.0", "# DOCK_AUTO: heute\n"
                              "params_park_y: -8.70").replace(
          "params_park_z: 352.000", "params_park_z: 348.900\n"
          "params_pickup_path: [1]"), new_text)
again = fit.update_section(new_text, 'T1', {'params_park_y': '-8.40'},
                           "# DOCK_AUTO: morgen")
check("Config: alter Vermerk wird ersetzt",
      again.count("DOCK_AUTO") == 1 and "morgen\nparams_park_y: -8.40"
      in again, again)
try:
    fit.update_section(CFG, 'T9', {'a': '1'})
    check("Config: fehlender Abschnitt ist ein Fehler", False)
except ValueError:
    check("Config: fehlender Abschnitt ist ein Fehler", True)
check("Pfadtiefe setzen, auch flacher",
      fit.set_path_depth(DROP, 8.5)[2:] == [{'z': -8.5, 'y': 0},
                                            {'z': -8.5, 'y': 16}]
      and fit.path_depth(DROP) == 10.)


def auto_setup(**change):
    sim, obj, tmp = setup()
    sim.pins_below, sim.contact_below, sim.trigger_below = 9.5, 9.5, 4.7
    for key, value in change.items():
        setattr(sim, key, value)
    folder = os.path.join(tmp, 'cfg')
    os.makedirs(os.path.join(folder, 'tools'))
    os.makedirs(os.path.join(folder, 'backups', 'alt'))
    sim.config_file = os.path.join(folder, 'printer.cfg')
    for name in (sim.config_file, os.path.join(folder, 'backups', 'alt',
                                               'T1.cfg')):
        with open(name, 'w') as f:
            f.write(CFG if 'alt' in name else "[include sub.cfg]\n")
    with open(os.path.join(folder, 'sub.cfg'), 'w') as f:
        f.write("# [include tools.bak-alt/*.cfg]\n[include tools/*.cfg]\n")
    # Alte Kopie daneben, die Klipper nicht laedt
    os.makedirs(os.path.join(folder, 'tools.bak-alt'))
    for sub in ('tools', 'tools.bak-alt'):
        with open(os.path.join(folder, sub, 'T1.cfg'), 'w') as f:
            f.write(CFG)
    return sim, obj, os.path.join(folder, 'tools', 'T1.cfg')


sim, obj, cfg = auto_setup(too_far=0.2)
err = error_of(obj.cmd_DOCK_AUTO, Gcmd(sim, T='1'))
params = sim.tc.tools[1].params
saved = open(cfg).read()
check("DOCK_AUTO: neue Hoehe, Y und Tiefe gelten",
      err is None and abs(params['params_park_z'] - 348.9) < 0.02
      and abs(params['params_park_y'] + 8.7) < 1e-6
      and params['params_pickup_path'][0]['z'] == -8.5,
      (err, params, sim.out[-1]))
check("DOCK_AUTO: in die Datei des Tools geschrieben, mit Sicherung",
      "params_park_x: 74.00" in saved and "params_park_y: -8.70" in saved
      and "params_park_z: 348.9" in saved
      and "params_dropoff_path: [" in saved and "[fan x]\nparams_park_z: 7"
      in saved and len(glob.glob(os.path.join(
          os.path.dirname(cfg), '..', 'backups', 'dock_tune-*', 'T1.cfg')))
      == 1, saved)
steps = [o for o in sim.out
         if o.startswith("DOCK_AUTO T1 (Tool 1 von 1)")]
check("DOCK_AUTO meldet Schritt und Restzeit",
      len(steps) == 4 and "Schritt 1 von 4: messen" in steps[0]
      and "Noch hoechstens etwa 5 min" in steps[0]
      and "Schritt 4 von 4" in steps[-1], steps)
check("DOCK_AUTO: Tool nur einmal abgelegt, X/Y dreimal gehomt",
      [e for e in sim.events if e[0] == 'select'][:2]
      == [('select', None, 175.0), ('select', 'T1', SAFE_Y)]
      and sim.scripts.count("G28 X Y") == 3, (sim.events, sim.scripts))
check("DOCK_AUTO: echter Wechsel mit dem Tool, altes wieder montiert",
      ('select', 'T1', SAFE_Y) in sim.events and sim.on_head == 0,
      sim.events)
err = error_of(obj.cmd_DOCK_AUTO, Gcmd(sim, T='1'))
check("DOCK_AUTO: zweiter Lauf aendert nichts mehr",
      err is None and "passt schon" in sim.out[-1]
      and open(cfg).read() == saved, (err, sim.out[-1]))
sim, obj, cfg = auto_setup(too_far=0.2)
err = error_of(obj.cmd_DOCK_AUTO, Gcmd(sim, T='1', SAVE=0))
check("SAVE=0 schreibt nichts",
      err is None and open(cfg).read() == CFG
      and sim.tc.tools[1].params['params_park_z'] < 350., err)
sim, obj, cfg = auto_setup(too_far=1.5)
before = dict(sim.tc.tools[1].params)
err = error_of(obj.cmd_DOCK_AUTO, Gcmd(sim, T='1'))
check("Stoss bleibt: alte Werte, nichts gespeichert, kein Abbruch",
      err is None and sim.tc.tools[1].params == before
      and open(cfg).read() == CFG and "nichts geaendert" in sim.out[-1]
      and sim.on_head == 0, (err, sim.out[-1]))
sim, obj, cfg = auto_setup(free_z=350.)
before = dict(sim.tc.tools[1].params)
err = error_of(obj.cmd_DOCK_AUTO, Gcmd(sim, T='1'))
check("Kommt tiefer nicht frei: alte Werte, nichts gespeichert",
      sim.tc.tools[1].params == before and open(cfg).read() == CFG,
      (err, sim.out[-1]))
sim, obj, cfg = auto_setup()
sim.homed = ''
sim.offset._tool_accel_chip = lambda nr: 'adxl345 T1' if nr == 1 else None
err = error_of(obj.cmd_DOCK_AUTO, Gcmd(sim, T='all'))
check("T=ALL: bereitet vor, laesst Tools ohne Sensor aus",
      sim.scripts[:3] == ["G28", "QUAD_GANTRY_LEVEL", "G28"]
      and any("T0: ausgelassen" in o for o in sim.out), (err, sim.scripts))
sim, obj, cfg = auto_setup(too_far=0.2, best=(-0.2, 0.))
err = error_of(obj.cmd_DOCK_AUTO, Gcmd(sim, T='1', X=1))
check("X=1: stellt auch X ueber den seitlichen Schub ein",
      err is None
      and abs(sim.tc.tools[1].params['params_park_x'] - 73.8) < 0.03
      and "params_park_x: 73.8" in open(cfg).read(),
      (err, sim.out[-1]))
err = error_of(obj.cmd_DOCK_AUTO, Gcmd(sim, T='1', X=1))
check("X=1: zweiter Lauf laesst alles, wie es ist",
      err is None and "passt schon" in sim.out[-1]
      and "passt" in sim.out[-1].split("passt schon")[1], sim.out[-1])
sim, obj, cfg = auto_setup()
os.remove(cfg)
err = error_of(obj.cmd_DOCK_AUTO, Gcmd(sim, T='1'))
check("Datei des Tools fehlt: gar nicht erst losfahren",
      err is None and not sim.log and "nicht gemessen" in sim.out[-1],
      (err, sim.out[-1]))
sim, obj, cfg = auto_setup()
sim.state = 'printing'
err = error_of(obj.cmd_DOCK_AUTO, Gcmd(sim, T='1'))
check("DOCK_AUTO nicht im Druck", err and not sim.log, err)

# --- DOCK_XY --------------------------------------------------------------
SCAN = (-.4, -.2, 0., .2, .4)
centre, _q = fit.find_centre({x: [-6.5 - 2. * (x - 0.1)**2] * 2
                              for x in SCAN})
check("Scheitel der Parabel gefunden", abs(centre - 0.1) < 1e-6, centre)
for name, pts in (
        ("flach", {x: [-6.5, -6.51 - x * x / 50.] for x in SCAN}),
        ("umgekehrt", {x: [x * x] * 2 for x in SCAN}),
        ("nur steigend", {x: [x] * 2 for x in SCAN}),
        ("Mitte ausserhalb", {x: [-(x - 1.)**2] * 2 for x in SCAN}),
        ("eine Seite fehlt", {x: [-x * x] * 2 for x in (0., .1, .2, .4)}),
        # Medianwerte des Laufs mit T0 am 350er, 23.12.2026
        ("Y von T0", {-.4: [-6.51] * 2, -.2: [-6.56] * 2, 0.: [-6.60] * 2,
                      .2: [-6.76] * 2, .4: [-6.81] * 2})):
    try:
        fit.find_centre(pts)
        check("Keine Mitte: " + name, False)
    except ValueError:
        check("Keine Mitte: " + name, True)
# Zweiter Lauf mit T0 am 350er, 23.12.2026: Einzelwerte in Y
T0_Y = {-.6: [-6.627, -6.618], -.4: [-6.518, -6.487], -.2: [-6.591, -6.553],
        0.: [-6.695, -6.676], .2: [-6.757, -6.761], .4: [-6.356, -6.813],
        .6: [-6.381, -6.861], .8: [-6.976, -6.981]}
centre, _q = fit.find_centre(T0_Y)
check("Y von T0 aus dem zweiten Lauf", -0.42 < centre < -0.28, centre)


def search(truth, step=0.2, reach=0.8):
    heights = {}
    while len(heights) < 20:
        x = fit.next_offset(heights, step, reach)
        if x is None:
            break
        heights[x] = truth(x)
    return sorted(heights)


order = search(lambda x: fit.median(T0_Y.get(x, [-9.])))
check("Suche klettert zur Mitte und bleibt dort",
      order == [-.8, -.6, -.4, -.2, 0., .2], order)
order = search(lambda x: None if x > 0.1 else -abs(x))
check("Suche geht nicht ueber eine raue Stelle hinaus",
      order == [-.4, -.2, 0., .2], order)
order = search(lambda x: x)
check("Suche endet an RANGE", max(order) == 0.8, order)
sim, obj, tmp = setup()
sim.best = (0.12, -0.08)
err = error_of(obj.cmd_DOCK_XY, Gcmd(sim, T=1))
xy = obj.results.get('1', {}).get('xy', {})
check("DOCK_XY findet die Mitte in X und Y",
      err is None and abs(xy['x']['centre'] - 0.12) < 0.05
      and abs(xy['y']['centre'] + 0.08) < 0.05, (err, xy))
check("Seitlich im Dock nur ganz unten",
      all(m[2][2] <= PARK[1][2] - 10. + 1e-9 for m in moves(sim)
          if m[2][1] < 60 and (abs(m[2][0] - m[3][0]) > 1e-9
                               or abs(m[2][1] - m[3][1]) > 1e-9)))
check("Nie weiter als 0,8 mm daneben",
      all(abs(m[3][0] - PARK[1][0]) <= 0.8 + 1e-9 for m in moves(sim)
          if m[3][1] < 60))
check("Altes Tool wieder montiert, nichts gespeichert",
      sim.on_head == 0 and sim.tc.tools[1].params['params_park_x']
      == PARK[1][0])
sim, obj, tmp = setup()
sim.best = (-0.35, 0.)
err = error_of(obj.cmd_DOCK_XY, Gcmd(sim, T=1))
xy = obj.results.get('1', {}).get('xy', {})
check("Mitte weit daneben wird gefunden",
      err is None and abs(xy['x']['centre'] + 0.35) < 0.06, (err, xy))
sim, obj, tmp = setup()
sim.best = (-1.2, 0.)
err = error_of(obj.cmd_DOCK_XY, Gcmd(sim, T=1))
xy = obj.results.get('1', {}).get('xy', {})
check("Mitte ausserhalb: X ohne Vorschlag statt eines falschen",
      err is None and xy['x']['centre'] is None and xy['x']['reason'],
      (err, xy))
sim, obj, tmp = setup()
sim.best, sim.steep = (-0.3, 0.), 12.
err = error_of(obj.cmd_DOCK_XY, Gcmd(sim, T=1))
xy = obj.results.get('1', {}).get('xy', {})
hard_lifts = [json.loads(line)['xy'] for line
              in open(max(glob.glob(os.path.join(tmp, '*.jsonl'))))
              if line.startswith('{"xy"')]
sim2, obj2, _tmp2 = setup()
err2 = error_of(obj2.cmd_DOCK_XY, Gcmd(sim2, T=1, SPEED=8, PUSH_Y=1))
check("DOCK_XY SPEED/PUSH_Y: laeuft, Hubgeschwindigkeit danach wie vorher",
      err2 is None and obj2.lift_speed == 3.
      and 'y' in obj2.results['1']['xy'], (err2, obj2.lift_speed))
check("Raue Stelle: nach dem ersten harten Schlag kein weiterer Hub dort",
      [l['offset'] for l in hard_lifts].count([0.2, 0.0]) == 1
      and [l['offset'] for l in hard_lifts].count([-0.2, 0.0]) == 3,
      [l['offset'] for l in hard_lifts])
check("Raue Seite: nicht weiter hinaus",
      err is None and max(p['offset'] for p in xy['x']['points']) == 0.2,
      (err, xy))
sim, obj, tmp = setup()
real_lift = obj._measure_lift


def lift_and_stick(*args):
    result = real_lift(*args)
    sim.stuck = True
    return result


obj._measure_lift = lift_and_stick
err = error_of(obj.cmd_DOCK_XY, Gcmd(sim, T=1))
check("Haengendes Tool: DOCK_XY faehrt nicht seitlich",
      err and 'still on the shuttle' in err
      and all(abs(m[3][0] - PARK[1][0]) < 1e-9 for m in moves(sim)
              if m[3][1] < 60), err)
sim, obj, tmp = setup()
err = error_of(obj.cmd_DOCK_XY, Gcmd(sim, T=1, RANGE=0.9))
check("RANGE ueber 0,8 mm abgelehnt", err and not sim.log, err)

# --- Fehler im Dock -------------------------------------------------------
for name, change in (
        ("Timeout beim Homing-Zug", lambda s: setattr(
            s, 'fail_homing', "Communication timeout during homing")),
        ("Fehler am Beschleunigungssensor", lambda s: setattr(
            s, 'fail_accel', CommandError("adxl"))),
        ("Programmfehler", lambda s: setattr(
            s, 'fail_accel', KeyError("x")))):
    sim, obj, tmp = setup()
    change(sim)
    err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1))
    check(name + ": aus dem Dock, altes Tool montiert",
          err and "stopped" in err and sim.on_head == 0
          and sim.events[-1] == ('select', 'T0', SAFE_Y), (err, sim.events))
sim, obj, tmp = setup()
sim.stuck = True
err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1, REPEATS=1))
check("Tool haengt am Schlitten: bleibt stehen",
      err and "still on the shuttle" in err and sim.pos[1] == PARK[1][1]
      and sim.on_head is None, (err, sim.pos))
sim, obj, tmp = setup()
sim.fail_accel, sim.pickup_fails = CommandError("adxl"), True
err = error_of(obj.cmd_DOCK_MEASURE, Gcmd(sim, T=1))
check("Zweiter Fehler verdeckt den ersten nicht",
      err and "pickup failed" in err and "adxl" in err, err)

print("\n%s" % ("Alles in Ordnung." if not failures
                else "%d Befunde." % failures))
sys.exit(1 if failures else 0)
