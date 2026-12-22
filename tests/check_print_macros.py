#!/usr/bin/env python3
"""Druck-, Lade- und Pausenmakros der Druckerkonfigurationen.

Rendert die Makros mit Klippers Jinja-Trennzeichen gegen einen nachgebildeten
Druckerzustand und prueft das erzeugte GCode. Bewegt nichts und spricht mit
keinem Drucker. Dazu Pruefungen ueber alle Dateien eines Druckers: doppelte
T-Makros, KlipperScreen-Knoepfe ohne Makro.

    ~/klippy-env/bin/python tests/check_print_macros.py [configs-Ordner]
"""
import configparser
import glob
import os
import re
import sys

import jinja2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'configs')
ENV = jinja2.Environment('{%', '%}', '{', '}', extensions=['jinja2.ext.do'])
failed = 0


def check(name, cond, extra=''):
    global failed
    if cond:
        print('  ok  ' + name)
    else:
        failed += 1
        print('FAIL: ' + name + ('  ' + str(extra) if extra else ''))


class Abbruch(Exception):
    pass


def raise_error(msg):
    raise Abbruch(msg)


def load(printer):
    """Abschnitt -> [(Datei, Optionen)]; Mehrfachdefinitionen bleiben sichtbar."""
    out = {}
    base = os.path.join(ROOT, printer)
    for f in sorted(glob.glob(os.path.join(base, '**', '*.cfg'), recursive=True)):
        cp = configparser.RawConfigParser(
            strict=False, inline_comment_prefixes=(';', '#'))
        text = open(f, encoding='utf-8').read().split('#*# <---')[0]
        try:
            cp.read_string(text)
        except configparser.Error as e:
            check('%s lesbar' % f, False, e)
            continue
        for s in cp.sections():
            out.setdefault(s, []).append((os.path.relpath(f, base), dict(cp[s])))
    return out


class Drucker:
    def __init__(self, printer, tools, state='standby', paused=False,
                 active=0, z=5.0, targets=None, temps=None):
        self.cfg = load(printer)
        targets, temps = targets or {}, temps or {}
        ext = lambda n: 'extruder' if n == 0 else 'extruder%d' % n
        p = self.p = {
            'print_stats': {'state': state},
            'pause_resume': {'is_paused': paused},
            'toolhead': {'extruder': ext(active), 'homed_axes': 'xyz',
                         'position': {'z': z}},
            'toolchanger': {'tool_number': active,
                            'tool_names': ['tool T%d' % n for n in range(tools)]},
        }
        for n in range(tools):
            p['tool T%d' % n] = {'extruder': ext(n), 'tool_number': n}
            t = temps.get(n, 25.0)
            p[ext(n)] = {'target': targets.get(n, 0.0), 'temperature': t,
                         'can_extrude': t >= 170}

    def run(self, name, _tief=0, **params):
        """Ausfuehren, eigene Untermakros dabei aufloesen."""
        body = self.cfg['gcode_macro ' + name][-1][1]['gcode']
        text = ENV.from_string(body).render(
            printer=self.p, params={k: str(v) for k, v in params.items()},
            action_raise_error=raise_error)
        out = []
        for line in text.split('\n'):
            line = line.strip()
            if not line:
                continue
            cmd = line.split()[0]
            if cmd in ('_FILAMENT_RUN', '_FILAMENT_JOG') and _tief < 3:
                sub = dict(kv.split('=', 1) for kv in line.split()[1:])
                out += self.run(cmd, _tief + 1, **sub)
            else:
                out.append(line)
        return out


def bricht_ab(d, name, **params):
    try:
        d.run(name, **params)
    except Abbruch:
        return True
    return False


for printer, tools in (('250', 4), ('350', 6)):
    print('== %s' % printer)
    cfg = load(printer)
    mk = lambda **kw: Drucker(printer, tools, **kw)

    # -- T-Makros: genau einmal und ueber HappyToolchanger --------------------
    for n in range(tools):
        defs = cfg.get('gcode_macro T%d' % n, [])
        check('T%d genau einmal definiert, ueber HTC_CHANGE_TOOL' % n,
              len(defs) == 1 and 'HTC_CHANGE_TOOL' in defs[0][1]['gcode'],
              [d[0] for d in defs])

    # -- KlipperScreen: jeder Knopf mit eigenem Makro hat eines ---------------
    ks = open(os.path.join(ROOT, printer, 'KlipperScreen.conf'),
              encoding='utf-8').read()
    fehlt = []
    makros = {s.split(None, 1)[1].upper() for s in cfg if s.startswith('gcode_macro ')}
    for script in re.findall(r'"script"\s*:\s*"([^"]+)"', ks):
        cmd = script.split()[0].upper()
        m = re.search(r'MACRO=(\S+)', script)
        if m and m.group(1).upper() not in makros:
            fehlt.append(script)
        if (re.match(r'(HTC_|UNLOAD|LOAD|CLEAN|TOOLCH|TOOL_|DOCK_|CALIBRATE_(NOZZLE|OFFSETS))', cmd)
                and cmd not in makros and cmd not in ('HTC_STATUS', 'HTC_SYNC')):
            fehlt.append(script)
    check('KlipperScreen-Knoepfe zeigen auf vorhandene Makros', not fehlt, fehlt)

    # -- Laden/Entladen --------------------------------------------------------
    d = mk(state='paused', paused=True, active=0, z=80.0,
           targets={0: 250.0, 1: 210.0}, temps={0: 250.0, 1: 210.0})
    g = d.run('HTC_LOAD_FILAMENT', T=1)
    check('Pause, Laden T1: keine Kopfbewegung',
          not [l for l in g if re.match(r'G[01] .*[XYZ]', l)], g)
    check('Pause, Laden T1: nutzt und behaelt das Druckziel 210',
          [l for l in g if l.startswith('SET_HEATER')] ==
          ['SET_HEATER_TEMPERATURE HEATER=extruder1 TARGET=210.0'] * 2, g)
    acts = [l for l in g if l.startswith('ACTIVATE')]
    check('Pause, Laden T1: Extruder danach zurueck auf T0',
          acts == ['ACTIVATE_EXTRUDER EXTRUDER=extruder1',
                   'ACTIVATE_EXTRUDER EXTRUDER=extruder'], acts)
    check('GCode-Zustand wird gesichert und zurueckgeholt',
          g.index('SAVE_GCODE_STATE NAME=filament_run')
          < g.index('M83') < g.index('RESTORE_GCODE_STATE NAME=filament_run'))
    g = d.run('LOAD_FILAMENT')
    check('Pause, Laden aktives Tool: nur 1 mm Rueckzug (RESUME gibt 1 mm)',
          'G1 E-1 F1800' in g, g)

    for name in ('LOAD_FILAMENT', 'UNLOAD_FILAMENT', 'HTC_LOAD_FILAMENT',
                 'HTC_UNLOAD_FILAMENT', 'UNLOAD_ONE_FILAMENT', 'UNLOAD_ALL_FILAMENT'):
        g = mk().run(name)
        check('%s laesst das Bett in Ruhe' % name,
              not [l for l in g if re.match(r'TURN_OFF_HEATERS|M140|M190', l)], g)
        check('%s stellt Ziel 0 wieder her' % name,
              [l for l in g if l.startswith('SET_HEATER')][-1].endswith('TARGET=0.0'), g)
        check('%s verweigert waehrend des Drucks' % name,
              bricht_ab(mk(state='printing'), name))
    g = mk(z=0.3).run('LOAD_FILAMENT')
    check('Laden dicht am Bett hebt erst an',
          'G1 Z50 F900' in g and g.index('G1 Z50 F900') < g.index('G1 E50 F300'), g)
    check('Entladen bewegt nie Achsen',
          not [l for l in mk(z=0.3).run('UNLOAD_FILAMENT') if re.search(r'G1 .*[XYZ]', l)])
    g = mk(targets={1: 150.0}).run('UNLOAD_ALL_FILAMENT')
    check('Alle entladen: jedes Tool bekommt sein altes Ziel zurueck',
          'SET_HEATER_TEMPERATURE HEATER=extruder1 TARGET=150.0' in g
          and g.count('G1 E5 F500') == tools, g)
    g = mk(active=2, temps={2: 240.0}).run('HTC_RETRACT', E=5)
    check('Retract ohne T nimmt das aktive Tool', 'G1 E-5.0 F300' in g
          and not [l for l in g if l.startswith('ACTIVATE')], g)
    check('Extrude kalt bricht vor dem Umschalten ab',
          bricht_ab(mk(), 'HTC_EXTRUDE', T=1))
    check('Unbekanntes Tool bricht ab', bricht_ab(mk(), 'HTC_LOAD_FILAMENT', T=9))
    check('CHANGE_NOZZLE in der Pause verboten',
          bricht_ab(mk(state='paused', paused=True), 'CHANGE_NOZZLE'))

    # -- PRINT_START ------------------------------------------------------------
    par = dict(TOOL=3, TOOL_TEMP=265, BED_TEMP=110, T0_TEMP=265, T1_TEMP=250,
               T2_TEMP=240, T3_TEMP=265, CLEAN=0)
    g = mk().run('PRINT_START', STANDBY=1, **par)
    i = lambda l: g.index(l)
    check('PRINT_START: Nevermore-Nachlauf verworfen',
          'UPDATE_DELAYED_GCODE ID=STOP_NEVERMORE DURATION=0' in g)
    try:
        ok = (i('T1') < i('PRIME_LINE TOOL=1') < i('M104 T1 S210.0')
              < i('T2') < i('PRIME_LINE TOOL=2') < i('M104 T2 S200.0') < g.index('T3'))
        ok = ok and i('M104 T2 S240.0') < i('T1') and i('M104 T3 S265.0') < i('T2')
        ok = ok and i('M104 T0 S225.0') > i('M109 S0')
    except ValueError as e:
        ok = False
        print(e)
    check('PRINT_START STANDBY=1: naechstes vorheizen, geprimtes absenken', ok, g)
    check('PRINT_START: Init-Tool wird nicht abgesenkt', 'M104 T3 S225.0' not in g)
    g = mk().run('PRINT_START', **par)
    check('PRINT_START ohne STANDBY: Tools bleiben auf Drucktemperatur',
          'M104 T0 S265.0' in g and 'M104 T1 S210.0' not in g
          and not [l for l in g if re.match(r'M104 T\d S2[0-3]\d', l)], g)
    g = mk().run('PRINT_START', TOOL=0, TOOL_TEMP=240, BED_TEMP=80, T0_TEMP=240)
    check('PRINT_START mit nur T0: kein Werkzeugwechsel ausser T0',
          [l for l in g if re.match(r'T\d$', l)] == ['T0'], g)

    # -- printer.cfg ------------------------------------------------------------
    cl = cfg['gcode_macro _CLIENT_VARIABLE'][-1][1]
    check('Pause-Timeout gesetzt', int(cl['variable_idle_timeout']) >= 3600)
    check('Abbruch parkt und stoppt den Nevermore',
          cl['variable_park_at_cancel'] == 'True'
          and 'STOP_NEVERMORE' in cl['variable_user_cancel_macro'])
    it = cfg['idle_timeout'][-1][1].get('gcode', '')
    g = ENV.from_string(it).render(printer={'pause_resume': {'is_paused': True}})
    check('Leerlauf in der Pause: Motoren und Bett bleiben an',
          'M104 S0' in g and 'M84' not in g and 'TURN_OFF' not in g, g)
    halt = [s for s in cfg if re.match(r'tmc\w+ stepper_', s)
            for _, o in cfg[s] if 'hold_current' in o]
    check('Kein hold_current an X/Y/Z', not halt, halt)

print('\n%s' % ('ALLES OK' if not failed else '%d FEHLER' % failed))
sys.exit(1 if failed else 0)
