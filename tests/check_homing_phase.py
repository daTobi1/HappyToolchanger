#!/usr/bin/env python3
"""homing_phase gegen einen nachgebildeten CoreXY. Bewegt nichts.
Exit-Code 0 = sauber."""
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), 'klippy', 'extras'))
import homing_phase as hp

SD, N = 39.7 / 6400, 128
FULL = 32 * SD
bad = 0


def check(name, ok, detail=''):
    global bad
    print("%-4s %s %s" % ("ok" if ok else "FAIL", name, '' if ok else detail))
    bad += not ok


class Err(Exception):
    pass


class Stepper:
    def __init__(self, name, off):
        self.name, self.off, self.m, self.c = name, off, 0, 0.

    def get_name(self): return self.name
    def get_step_dist(self): return SD
    def mcu_to_commanded_position(self, m): return m * SD + self.c
    def get_phase_offset(self): return self.off, N


class Sim:
    """phys = wahre Position; pos = was Klipper glaubt."""
    command_error = Err

    def __init__(self, off=(17, 93)):
        self.sx, self.sy = Stepper('stepper_x', off[0]), Stepper(
            'stepper_y', off[1])
        self.z = Stepper('stepper_z', 0)
        self.phys = [0., 0.]
        self.pos = [0., 0., 50., 0.]
        self.said, self.cmds, self.homed = [], {}, 'xyz'

    def lookup_object(self, name, default=None):
        return {'gcode': self, 'toolhead': self, 'tmc2209 stepper_x': self.sx,
                'tmc2209 stepper_y': self.sy}.get(name, default)

    def register_command(self, name, func, desc=None): self.cmds[name] = func
    def get_reactor(self): return self
    def monotonic(self): return 0.
    def get_status(self, t): return {'homed_axes': self.homed}
    def wait_moves(self): pass
    def flush_step_generation(self): pass
    def get_kinematics(self): return self
    def get_steppers(self): return [self.sx, self.sy, self.z]
    def get_position(self): return self.pos

    def calc_position(self, p):
        a, b = p['stepper_x'], p['stepper_y']
        return [(a + b) / 2, (a - b) / 2, p['stepper_z']]

    def set_position(self, pos):
        self.pos = list(pos)
        x, y = self.phys
        for s, phys, cmd in ((self.sx, x + y, pos[0] + pos[1]),
                             (self.sy, x - y, pos[0] - pos[1])):
            s.m = int(round(phys / SD))
            s.c = cmd - s.m * SD

    def home(self, dx=0., dy=0.):
        """Anschlag dx daneben gefunden, trotzdem 255/210 angenommen."""
        self.phys = [255. + dx, 210. + dy]
        self.set_position([255., 210., 50., 0.])

    def err(self): return self.pos[0] - self.phys[0]


class Config:
    def __init__(self, sim, ref=None): self.sim, self.ref = sim, ref
    def get_printer(self): return self.sim
    def getfloatlist(self, k, d=None, count=None): return self.ref
    def getfloat(self, k, d, above=None): return d


class G:
    error = Err

    def __init__(self, sim, **p): self.sim, self.p = sim, p
    def get(self, k, d=None): return self.p.get(k, d)
    def respond_info(self, m): self.sim.said.append(m)
    respond_raw = respond_info


sim = Sim()
obj = hp.HomingPhase(Config(sim))
sim.home()
sim.cmds['HOMING_PHASE_CORRECT'](G(sim))
check("ohne Sollwert keine Aenderung", sim.pos[0] == 255. and sim.said)
sim.cmds['HOMING_PHASE_CALIBRATE'](G(sim))
ref = obj.reference
random.seed(1)
worst = 0.
for i in range(3000):
    # Sprung um +-1 Vollschritt, dazu Drift des Anschlags und Streuung in Y
    sim.home(random.choice((-FULL, 0., FULL)) + random.uniform(-.09, .09),
             random.uniform(-.02, .02))
    sim.cmds['HOMING_PHASE_CORRECT'](G(sim))
    worst = max(worst, abs(sim.err()))
check("Sprung und Drift weg, Rest hoechstens ein Mikroschritt",
      worst <= SD * 1.2, worst)
check("Y bleibt, wie gehomt", sim.pos[1] == 210.)
sim.said = []
sim.home(0.35)
sim.cmds['HOMING_PHASE_CORRECT'](G(sim))
check("zu weit daneben: Meldung, keine Aenderung",
      sim.pos[0] == 255. and '!!' in sim.said[0], sim.said)
sim2 = Sim()
obj2 = hp.HomingPhase(Config(sim2, ref))
sim2.home(FULL)
sim2.cmds['HOMING_PHASE_CORRECT'](G(sim2))
check("Sollwert gilt nach Neustart weiter", abs(sim2.err()) <= SD * 1.2,
      sim2.err())
sim2.sx.off = None
sim2.said = []
sim2.home(0.05)
sim2.cmds['HOMING_PHASE_CORRECT'](G(sim2))
check("unbekannte Phase: Meldung ohne Abbruch, keine Aenderung",
      sim2.pos[0] == 255. and '!!' in sim2.said[0], sim2.said)
sim2.homed = 'z'
try:
    sim2.cmds['HOMING_PHASE_CALIBRATE'](G(sim2))
    check("CALIBRATE nur gehomt", False)
except Err:
    check("CALIBRATE nur gehomt", True)
sys.exit(1 if bad else 0)
