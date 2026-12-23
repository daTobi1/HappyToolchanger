# Positionspruefung und Testmessung im Dock (Vorstufe zum automatischen
# Dock-Feintuning, siehe docs/dock-feintuning-analyse.md).
#
# POSITION_CHECK  homt X und Y neu und meldet, wie weit der Kopf neben der
#                 angenommenen Position stand (Schrittverlust, falsches
#                 Homing).
# DOCK_MEASURE    legt das Tool ab, faehrt mit dem leeren Schlitten von unten
#                 in das gedockte Tool bis zur Parkhoehe und wieder herunter.
#                 Misst die Schalthoehe des Tap-Sensors und die Stoesse am
#                 Beschleunigungssensor des Tools. Aendert keine Position.
# DOCK_HEIGHT     misst wie DOCK_MEASURE, faehrt dabei tiefer ein und rechnet
#                 daraus Parkhoehe und Einfahrtiefe. Nur ein Vorschlag.
# DOCK_RELEASE    prueft, ob das Tool auch mit tieferer Parkhoehe frei aus dem
#                 Dock kommt: schrittweise tiefer, jeweils langsam heraus und
#                 wieder hinein. Kehrt um, sobald es anstoesst.
# DOCK_XY         hebt das gedockte Tool leicht versetzt an und sucht die
#                 Mitte, an der die Pins das Tool am spaetesten beruehren.
# DOCK_AUTO       misst ein Tool oder alle, prueft neue Werte und schreibt
#                 sie in die Config des Tools. Laeuft ganz auf dem Drucker.
# DOCK_PREPARE    absenken, homen, Portal leveln, Z homen: danach kann eine
#                 Messung starten.
#
# Copyright (C) 2026  HappyToolchanger
# This file may be distributed under the terms of the GNU GPLv3 license.
import glob
import json
import logging
import os
import time

from . import dock_tune_fit as fit
from . import homing
from . import offset as offset_mod
from . import toolchanger as toolchanger_mod


class DockTune:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.gcode = self.printer.lookup_object('gcode')
        self.gcode_move = self.printer.load_object(config, 'gcode_move')
        # Versatz, ab dem POSITION_CHECK einen Fehler meldet. Das Homing
        # ohne Endschalter streut am 250er selbst um bis zu 0,2 mm.
        self.max_shift = config.getfloat('max_shift', 0.3, above=0.)
        # Hoeher wird X/Y nicht gehomt: weit oben schleifen beim Homen am
        # 350er die PTFE-Schlaeuche aneinander. 0 = Hoehe egal
        self.home_height = config.getfloat('home_height', 100., minval=0.)
        # DOCK_AUTO: kleinere Hoehenaenderungen bleiben, wie sie sind
        self.auto_tolerance = config.getfloat('auto_tolerance', 0.15,
                                              minval=0.05)
        # Stoesst der Schlitten am Ende der Einfahrt an, haelt er um so
        # viel frueher an, hoechstens auto_y_max
        self.auto_y_step = config.getfloat('auto_y_step', 0.15, above=0.)
        self.auto_y_max = config.getfloat('auto_y_max', 0.6, minval=0.)
        self.auto_max_change = config.getfloat('auto_max_change', 5.,
                                               above=0.)
        # Tools, die DOCK_AUTO T=ALL auslaesst, z.B. "3"
        self.auto_skip = [int(n) for n in str(
            config.get('auto_skip', '') or '').replace(',', ' ').split()]
        # DOCK_AUTO stellt auch X ein, ueber den seitlichen Schub
        self.auto_x = int(config.getint('auto_x', 0, minval=0, maxval=1))
        self._entry = None
        self._auto_state = {}
        self._auto_base = None
        self._session = False
        self.lift_speed = config.getfloat('lift_speed', 3., above=0.,
                                          maxval=10.)
        self.dock_speed = config.getfloat('dock_speed', 10., above=0.,
                                          maxval=50.)
        self.travel_speed = config.getfloat('travel_speed', 100., above=0.)
        self.repeats = config.getint('repeats', 3, minval=1, maxval=10)
        # Weiter daneben wird ein Tool schief angehoben und kann aus dem
        # Dock fallen.
        self.max_offset = config.getfloat('max_offset', 0.5, minval=0.,
                                          maxval=1.)
        # DOCK_HEIGHT: so weit hebt der Schlitten nach dem Schalten des
        # Tap-Sensors weiter, und so viel Luft bleibt beim Einfahren. Mehr
        # Luft ist nicht besser: am 350er streift der Schlitten 3,3 mm
        # unter den Pins von T0 schon wieder etwas, bei 2,3 mm nicht.
        self.seat_margin = config.getfloat('seat_margin', 1.6, minval=0.3,
                                           maxval=5.)
        # Beruehrung bis Schalten, an T0 des 350ers gemessen (5,05 mm)
        self.contact_gap = config.getfloat('contact_gap', 5.05, minval=0.)
        self.entry_clearance = config.getfloat('entry_clearance', 1.8,
                                               minval=1., maxval=6.)
        # 0 = so tief wie der Pfad des Tools
        self.height_depth = config.getfloat('height_depth', 0., minval=0.,
                                            maxval=20.)
        self.release_speed = config.getfloat('release_speed', 5., above=0.,
                                             maxval=20.)
        self.data_dir = os.path.expanduser(
            config.get('data_dir', '~/printer_data/logs'))
        self.last_shift = None
        self.results = {}
        self._homing_moves = 0
        self.printer.register_event_handler('homing:homing_move_end',
                                            self._count_homing_move)
        self.gcode.register_command(
            'POSITION_CHECK', self.cmd_POSITION_CHECK,
            desc=self.cmd_POSITION_CHECK_help)
        self.gcode.register_command(
            'DOCK_MEASURE', self.cmd_DOCK_MEASURE,
            desc=self.cmd_DOCK_MEASURE_help)
        self.gcode.register_command(
            'DOCK_HEIGHT', self.cmd_DOCK_HEIGHT,
            desc=self.cmd_DOCK_HEIGHT_help)
        self.gcode.register_command(
            'DOCK_RELEASE', self.cmd_DOCK_RELEASE,
            desc=self.cmd_DOCK_RELEASE_help)
        self.gcode.register_command(
            'DOCK_XY', self.cmd_DOCK_XY, desc=self.cmd_DOCK_XY_help)
        self.gcode.register_command(
            'DOCK_AUTO', self.cmd_DOCK_AUTO, desc=self.cmd_DOCK_AUTO_help)
        self.gcode.register_command(
            'DOCK_PREPARE', self.cmd_DOCK_PREPARE,
            desc=self.cmd_DOCK_PREPARE_help)

    def get_status(self, eventtime):
        return {'last_shift': self.last_shift, 'results': self.results}

    def _count_homing_move(self, hmove):
        self._homing_moves += 1

    # --- Helfer ---------------------------------------------------------

    def _now(self):
        return self.printer.get_reactor().monotonic()

    def _move(self, x=None, y=None, z=None, speed=None):
        # Wie die Dock-Kalibrierung in offset.py: rohe Schlittenkoordinaten,
        # vorbei an Tool-Offsets, Babystep und Bettmesh.
        toolhead = self.printer.lookup_object('toolhead')
        toolhead.manual_move([x, y, z], speed or self.dock_speed)

    def _lower_for_homing(self):
        toolhead = self.printer.lookup_object('toolhead')
        toolhead.wait_moves()
        if self.home_height and toolhead.get_position()[2] > self.home_height:
            self._move(z=self.home_height, speed=self.travel_speed)
            toolhead.wait_moves()

    def _check_idle(self, gcmd):
        stats = self.printer.lookup_object('print_stats', None)
        if stats is not None and stats.get_status(self._now())['state'] in (
                'printing', 'paused'):
            raise gcmd.error("Not during a print")
        offset = self.printer.lookup_object('offset', None)
        if offset is not None and getattr(offset, 'dock_state', None):
            raise gcmd.error("Dock calibration is running - finish it or "
                             "run DOCK_CALIBRATE_ABORT")

    def _check_ready(self, gcmd):
        """Gemeinsame Bedingungen. Bewegt nichts."""
        self._check_idle(gcmd)
        toolhead = self.printer.lookup_object('toolhead')
        status = toolhead.get_status(self._now())
        if any(a not in status['homed_axes'] for a in 'xyz'):
            raise gcmd.error("Must home first")
        qgl = self.printer.lookup_object('quad_gantry_level', None)
        if qgl is not None and not qgl.get_status(self._now())['applied']:
            raise gcmd.error("Run QUAD_GANTRY_LEVEL and G28 Z first - the "
                             "dock height is only right with a level gantry")
        self._check_clear_of_docks(gcmd)

    def _check_clear_of_docks(self, gcmd):
        toolhead = self.printer.lookup_object('toolhead')
        toolhead.wait_moves()
        pos = toolhead.get_position()
        tc = self.printer.lookup_object('toolchanger')
        zones = []
        for tool in tc.tools.values():
            try:
                zones.append((float(tool.params['params_safe_y']),
                              float(tool.params['params_park_z'])))
            except (KeyError, TypeError, ValueError):
                continue
        if fit.in_dock_zone(pos[1], pos[2], zones):
            raise gcmd.error(
                "The head is at Y%.1f Z%.1f, close to the docks - move it "
                "back behind params_safe_y first" % (pos[1], pos[2]))

    cmd_DOCK_PREPARE_help = (
        "Lower the head to home_height if it is higher, then G28, "
        "QUAD_GANTRY_LEVEL and G28 again. The bed must be empty")

    def cmd_DOCK_PREPARE(self, gcmd):
        self._prepare(gcmd)

    def _prepare(self, gcmd):
        self._check_idle(gcmd)
        homed = self.printer.lookup_object('toolhead').get_status(
            self._now())['homed_axes']
        if all(a in homed for a in 'xyz'):
            self._check_clear_of_docks(gcmd)
            self._lower_for_homing()
        else:
            gcmd.respond_info(
                "DOCK_PREPARE: Drucker nicht gehomt, die Hoehe ist unbekannt. "
                "Der Kopf wird vor dem Homen nicht abgesenkt.")
        self.gcode.run_script_from_command("G28")
        if self.printer.lookup_object('quad_gantry_level', None) is not None:
            self.gcode.run_script_from_command("QUAD_GANTRY_LEVEL")
            # Alle Achsen, damit X/Y und Z vom gelevelten Portal stammen.
            # (Der Y-Sprung von 0,11 bis 0,16 mm am 350er kam nicht vom
            # Leveln: Y landete je nach X-Position beim Start anders. Seit
            # 23.12.2026 homt homing.cfg deshalb zweimal.)
            self._lower_for_homing()
            self.gcode.run_script_from_command("G28")

    # --- Positionspruefung ----------------------------------------------

    def _step_reference(self):
        kin = self.printer.lookup_object('toolhead').get_kinematics()
        return {s.get_name(): s.mcu_to_commanded_position(0)
                for s in kin.get_steppers()}

    def _check_position(self):
        """X und Y neu homen, Rueckgabe (dx, dy) = angenommen - wirklich."""
        toolhead = self.printer.lookup_object('toolhead')
        kin = toolhead.get_kinematics()
        self._lower_for_homing()
        # homing_override setzt den Babystep auf 0, hier geht es nur um X/Y
        origin = self.gcode_move.get_status(self._now())['homing_origin']
        toolhead.flush_step_generation()
        before = self._step_reference()
        self._homing_moves = 0
        try:
            self.gcode.run_script_from_command("G28 X Y")
        finally:
            self.gcode.run_script_from_command(
                "SET_GCODE_OFFSET X=%.4f Y=%.4f Z=%.4f" % tuple(origin[:3]))
        toolhead.wait_moves()
        # homing_override kann das Homen auslassen und nur eine Meldung
        # ausgeben. Ohne diese Pruefung hiesse das "Versatz 0, in Ordnung".
        if self._homing_moves < 2:
            raise self.printer.command_error(
                "X and Y were not homed - see the console message above")
        toolhead.flush_step_generation()
        after = self._step_reference()
        dx, dy = fit.position_error(before, after, kin.calc_position)
        self.last_shift = {'x': round(dx, 3), 'y': round(dy, 3)}
        return dx, dy

    cmd_POSITION_CHECK_help = (
        "Home X and Y again and report how far off the head was. "
        "MAX=<mm> sets the limit for an error")

    def cmd_POSITION_CHECK(self, gcmd):
        limit = gcmd.get_float('MAX', self.max_shift, above=0.)
        self._check_ready(gcmd)
        self._run_position_check(gcmd, limit)

    def _run_position_check(self, gcmd, limit):
        dx, dy = self._check_position()
        text = "Versatz X %+.3f mm, Y %+.3f mm" % (dx, dy)
        if max(abs(dx), abs(dy)) > limit:
            raise gcmd.error(
                "POSITION_CHECK: %s. Der Kopf stand %s als angenommen. "
                "X und Y sind jetzt neu gehomt, die Position stimmt wieder. "
                "Vorher gemessene Werte pruefen."
                % (text, fit.describe_error(dx, dy)))
        gcmd.respond_info("POSITION_CHECK: %s, in Ordnung (Grenze %.2f mm)"
                          % (text, limit))

    # --- Testmessung im Dock --------------------------------------------

    def _seated(self, tool_nr):
        """Sieht der Tap-Sensor das Tool auf dem Schlitten?"""
        return tool_nr in self._open_tools()

    def _open_tools(self):
        tpe = self.printer.lookup_object('tool_probe_endstop')
        self.printer.lookup_object('toolhead').wait_moves()
        reactor = self.printer.get_reactor()
        reactor.pause(reactor.monotonic() + 0.3)
        return sorted(p.tool for p in tpe._query_open_tools())

    def _geometry(self, gcmd, tool, depth):
        try:
            points, after = offset_mod.dock_path_points(
                tool.params['params_pickup_path'])
            try:
                release = fit.split_release_path(after)
            except ValueError:
                release = None      # nur DOCK_RELEASE braucht den Weg
            return {
                'release': release,
                'park': tuple(float(tool.params['params_park_' + a])
                              for a in 'xyz'),
                'safe_y': float(tool.params['params_safe_y']),
                'approach': fit.deepen(fit.split_pickup_path(points),
                                       depth),
            }
        except KeyError as e:
            raise gcmd.error("T%d has no %s" % (tool.tool_number, e))
        except (TypeError, ValueError) as e:
            raise gcmd.error("Dock path of T%d: %s" % (tool.tool_number, e))

    def _line_up(self, geo, dx, dy):
        """Leerer Schlitten vor das Dock, noch auf der Sicherheitslinie."""
        x, y, z = geo['park']
        first = geo['approach'][0]
        self._move(y=geo['safe_y'], speed=self.travel_speed)
        self._move(z=z + first[2], speed=self.travel_speed)
        self._move(x=x + dx + first[0], speed=self.travel_speed)
        self.printer.lookup_object('toolhead').wait_moves()

    def _enter(self, geo, dx, dy, chip):
        """Von der Sicherheitslinie bis unter das Tool. Das letzte Stueck
        wird aufgezeichnet: dort koennen die Pins am Schlitten schleifen."""
        x, y, z = geo['park']
        first = geo['approach'][0]
        toolhead = self.printer.lookup_object('toolhead')
        self._move(y=y + dy + first[1], speed=self.travel_speed)
        times = {}
        client = chip.start_internal_client()
        try:
            toolhead.dwell(0.4)
            times['quiet'] = toolhead.get_last_move_time()
            toolhead.dwell(0.4)
            times['move'] = toolhead.get_last_move_time()
            for p in geo['approach'][1:]:
                self._move(x + dx + p[0], y + dy + p[1], z + p[2])
            times['end'] = toolhead.get_last_move_time()
            toolhead.dwell(0.2)
            toolhead.wait_moves()
        finally:
            client.finish_measurements()
        samples = [tuple(s) for s in client.get_samples()]
        try:
            entry = fit.analyse_entry(
                samples, times, first[1] - geo['approach'][-1][1])
        except ValueError as e:
            raise self.printer.command_error(str(e))
        return entry, times, samples

    def _leave(self, gcmd, tool_nr, geo, dx, dy):
        """Absenken und raus. Haengt das Tool noch am Schlitten, bleibt er
        stehen: herausfahren wuerde es gegen das Dock ziehen."""
        x, y, z = geo['park']
        low = geo['approach'][-1]
        self._move(z=z + low[2])
        if self._seated(tool_nr):
            raise gcmd.error(
                "T%d is still on the shuttle after lowering it. The head "
                "stays where it is - check the dock by hand" % tool_nr)
        for p in reversed(geo['approach'][:-1]):
            self._move(x + dx + p[0], y + dy + p[1], z + p[2])
        self._move(y=geo['safe_y'], speed=self.travel_speed)
        self.printer.lookup_object('toolhead').wait_moves()

    def _mesh_shift(self):
        """Um so viel hebt ein geladenes Bettmesh die G0-Zuege im Dock.
        Die Testmessung faehrt daran vorbei, ein Werkzeugwechsel nicht."""
        mesh = self.printer.lookup_object('bed_mesh', None)
        if mesh is None or getattr(mesh, 'z_mesh', None) is None:
            return 0.
        return float(getattr(mesh, 'fade_target', 0.) or 0.)

    def _measure_trigger(self, tool_nr, geo):
        """Hoehe relativ zur Parkposition, ab der der Tap-Sensor das Tool
        als aufgesetzt meldet. None: schaltet bis zur Parkhoehe nicht."""
        tpe = self.printer.lookup_object('tool_probe_endstop')
        toolhead = self.printer.lookup_object('toolhead')
        endstop = tpe.mcu_probe._get_endstop(
            tpe.tool_probes[tool_nr].mcu_probe)
        park_z = geo['park'][2]
        target = list(toolhead.get_position())
        target[2] = park_z
        move = homing.HomingMove(self.printer, [(endstop, 'tap')])
        try:
            # Der Sensor ist im Dock betaetigt und wird frei, sobald das
            # Tool sitzt, deshalb triggered=False
            pos = move.homing_move(target, self.lift_speed, probe_pos=True,
                                   triggered=False)
        except self.printer.command_error as e:
            if 'No trigger on' not in str(e):
                raise
            pos = None
        self._move(z=park_z + geo['approach'][-1][2])
        toolhead.wait_moves()
        if pos is None:
            return None
        if move.check_no_movement() is not None:
            raise self.printer.command_error(
                "Tap sensor of T%d was already free below the tool" % tool_nr)
        return pos[2] - park_z

    def _measure_lift(self, tool_nr, geo, chip):
        """Ein Hub bis zur Parkhoehe mit laufendem Beschleunigungssensor."""
        toolhead = self.printer.lookup_object('toolhead')
        park_z = geo['park'][2]
        low = geo['approach'][-1][2]
        times = {}
        client = chip.start_internal_client()
        try:
            toolhead.dwell(0.2)
            times['quiet'] = toolhead.get_last_move_time()
            toolhead.dwell(0.4)
            times['up'] = toolhead.get_last_move_time()
            self._move(z=park_z, speed=self.lift_speed)
            times['top'] = toolhead.get_last_move_time()
            toolhead.dwell(0.5)
            seated = self._seated(tool_nr)
            times['down'] = toolhead.get_last_move_time()
            self._move(z=park_z + low)
            times['end'] = toolhead.get_last_move_time()
            toolhead.dwell(0.2)
            toolhead.wait_moves()
        finally:
            client.finish_measurements()
        samples = [tuple(s) for s in client.get_samples()]
        lift = {'seated': seated}
        try:
            lift.update(fit.analyse_lift(samples, times, low, 0.))
        except ValueError as e:
            raise self.printer.command_error("T%d: %s" % (tool_nr, e))
        return lift, times, samples

    def _write_line(self, path, data):
        """Rohdaten zeilenweise, damit das Schreiben Klipper nicht lange
        aufhaelt."""
        try:
            with open(path, 'a') as f:
                f.write(json.dumps(data, separators=(',', ':')) + '\n')
        except OSError as e:
            logging.warning("dock_tune: %s", e)
            self.gcode.respond_info("Rohdaten nicht gespeichert: %s" % e)
        reactor = self.printer.get_reactor()
        reactor.pause(reactor.monotonic() + 0.05)

    def _write_samples(self, path, key, result, times, samples):
        self._write_line(path, {
            key: result, 'times': times,
            'samples': [[round(s[0], 5)] + [round(v) for v in s[1:4]]
                        for s in samples]})

    cmd_DOCK_MEASURE_help = (
        "Test measurement in the dock of one tool, changes nothing. "
        "T=<n> [REPEATS=3] [X=0 Y=0 deliberate offset in mm] "
        "[DEPTH=<mm below the seat for the approach>]")

    def cmd_DOCK_MEASURE(self, gcmd):
        tool_nr = gcmd.get_int('T')
        repeats = gcmd.get_int('REPEATS', self.repeats, minval=1, maxval=10)
        dx = gcmd.get_float('X', 0., minval=-self.max_offset,
                            maxval=self.max_offset)
        dy = gcmd.get_float('Y', 0., minval=-self.max_offset,
                            maxval=self.max_offset)
        # Nur tiefer als der Pfad, nie hoeher
        depth = gcmd.get_float('DEPTH', 0., minval=0., maxval=20.)
        self._measure(gcmd, tool_nr, repeats, dx, dy, depth)

    cmd_DOCK_HEIGHT_help = (
        "Measure one docked tool and work out its park height and approach "
        "depth. Saves nothing. T=<n> [REPEATS=3] [DEPTH=<mm>]")

    def cmd_DOCK_HEIGHT(self, gcmd):
        tool_nr = gcmd.get_int('T')
        repeats = gcmd.get_int('REPEATS', self.repeats, minval=2, maxval=10)
        depth = gcmd.get_float('DEPTH', self.height_depth, minval=0.,
                               maxval=20.)
        geo, triggers, lifts = self._measure(gcmd, tool_nr, repeats, 0., 0.,
                                             depth, free_entry=True)
        park_z = geo['park'][2]
        try:
            prop = fit.propose_height(
                park_z, triggers, [lift['contact_z'] for lift in lifts],
                geo['approach'][-1][2], [lift['seated'] for lift in lifts],
                self.seat_margin, self.entry_clearance,
                reference_gap=self.contact_gap)
        except ValueError as e:
            # Kein gcmd.error: der Lauf selbst war in Ordnung, und ein
            # Fehler wuerde den Toolchanger als nicht initialisiert melden.
            gcmd.respond_info("DOCK_HEIGHT T%d: kein Vorschlag, %s"
                              % (tool_nr, e))
            return
        if prop['contact_estimated']:
            gcmd.respond_info(
                "Erste Beruehrung bei T%d nicht sicher messbar. Einfahrtiefe "
                "aus der Schalthoehe geschaetzt, vor dem Uebernehmen mit "
                "DOCK_MEASURE pruefen." % tool_nr)
        result = dict(self.results[str(tool_nr)], proposal=prop)
        self.results = dict(self.results, **{str(tool_nr): result})
        gcmd.respond_info(
            "=== DOCK_HEIGHT T%d: Vorschlag, nichts gespeichert ===\n"
            "Parkhoehe %.2f statt %.2f mm (%+.2f mm), dazu Einfahrtiefe "
            "%.1f mm\n"
            "Bleibt die Parkhoehe, wie sie ist: Einfahrtiefe %.1f mm\n"
            "Vor dem Uebernehmen der Parkhoehe mit DOCK_RELEASE pruefen, "
            "ob das Tool noch frei aus dem Dock kommt."
            % (tool_nr, prop['park_z'], park_z, prop['park_change'],
               prop['depth'], prop['depth_old_park']))

    def _measure(self, gcmd, tool_nr, repeats, dx, dy, depth,
                 free_entry=False):
        triggers, lifts = [], []

        def work(geo, chip, path):
            for _i in range(repeats):
                triggers.append(self._measure_trigger(tool_nr, geo))
            for _i in range(repeats):
                lift, times, samples = self._measure_lift(tool_nr, geo, chip)
                lifts.append(lift)
                self._write_samples(path, 'result', lift, times, samples)
        geo, entry, path = self._with_docked_tool(
            gcmd, tool_nr, dx, dy, depth, free_entry, work)
        self._write_line(path, {'triggers': triggers})
        self._report(gcmd, tool_nr, dx, dy, geo, entry, triggers, lifts, path)
        return geo, triggers, lifts

    # --- Alles in einem -------------------------------------------------

    cmd_DOCK_AUTO_help = (
        "Measure a docked tool, test new dock values and save them to the "
        "tool's config file. T=<n> or T=ALL [SAVE=1] [X=<0|1>: also centre "
        "X by the side push]. The bed must be empty")

    # Schritte je Tool und ihre Dauer in Minuten, bis der Lauf eigene
    # Zeiten gemessen hat
    # Der erste Lauf ueber fuenf Tools brauchte im alten Ablauf 26 min
    AUTO_STEPS = (('measure', "messen", 1.),
                  ('check', "neue Werte pruefen, Tool herausziehen", 2.),
                  ('x', "X abtasten", 3.),
                  ('verify', "Kontrollmessung", 1.),
                  ('change', "echter Wechsel und Positionspruefung", 1.))

    def _auto_step(self, gcmd, nr, key):
        """Fortschritt in Konsole und Display: Tool, Schritt, Restzeit.
        key None schliesst den Lauf ab."""
        state = self._auto_state
        now = self._now()
        if state.get('key'):
            # Gemessene Dauer ersetzt die Schaetzung fuer die naechsten Tools
            state['minutes'][state['key']] = (now - state['since']) / 60.
        state.update(key=key, since=now)
        show = self.printer.lookup_object('display_status', None) is not None
        if key is None:
            if show:
                self.gcode.run_script_from_command("M117")
            return
        steps = [s for s in self.AUTO_STEPS if s[0] != 'x' or state['x']]
        pos = [s[0] for s in steps].index(key)
        per_tool = sum(state['minutes'][s[0]] for s in steps)
        left = (sum(state['minutes'][s[0]] for s in steps[pos:])
                + per_tool * (state['tools'] - state['index'] - 1))
        gcmd.respond_info(
            "DOCK_AUTO T%d (Tool %d von %d), Schritt %d von %d: %s. Noch "
            "hoechstens etwa %d min" % (
                nr, state['index'] + 1, state['tools'], pos + 1, len(steps),
                steps[pos][1], int(left + 0.999)))
        if show:
            self.gcode.run_script_from_command(
                "M117 Dock T%d %d/%d S%d/%d ~%dmin" % (
                    nr, state['index'] + 1, state['tools'], pos + 1,
                    len(steps), int(left + 0.999)))

    AUTO_KEYS = ('params_park_x', 'params_park_y', 'params_park_z',
                 'params_dropoff_path', 'params_pickup_path')

    def cmd_DOCK_AUTO(self, gcmd):
        which = gcmd.get('T').strip().upper()
        save = gcmd.get_int('SAVE', 1, minval=0, maxval=1)
        with_x = gcmd.get_int('X', self.auto_x, minval=0, maxval=1)
        tc = self.printer.lookup_object('toolchanger')
        offset = self.printer.lookup_object('offset')
        lines = []
        if which == 'ALL':
            numbers = []
            for nr in sorted(tc.tools):
                if nr in self.auto_skip:
                    lines.append("T%d: ausgelassen (auto_skip)" % nr)
                elif offset._tool_accel_chip(nr) is None:
                    lines.append("T%d: ausgelassen, kein "
                                 "Beschleunigungssensor" % nr)
                else:
                    numbers.append(nr)
        else:
            try:
                numbers = [int(which.lstrip('T'))]
            except ValueError:
                raise gcmd.error("T must be a tool number or ALL")
        self._check_idle(gcmd)
        for nr in list(numbers) if save else []:
            # Vor der ersten Bewegung: laesst sich nachher speichern?
            try:
                if nr in tc.tools:
                    self._auto_file(tc.tools[nr])
            except (OSError, ValueError) as e:
                numbers.remove(nr)
                lines.append("T%d: nicht gemessen, die Werte liessen sich "
                             "nicht speichern (%s)" % (nr, e))
        if not numbers:
            gcmd.respond_info("=== DOCK_AUTO: nichts zu tun ===\n"
                              + '\n'.join(lines))
            return
        status = self.printer.lookup_object('toolhead').get_status(
            self._now())
        qgl = self.printer.lookup_object('quad_gantry_level', None)
        if (any(a not in status['homed_axes'] for a in 'xyz') or (
                qgl is not None
                and not qgl.get_status(self._now())['applied'])):
            self._prepare(gcmd)
        self._auto_state = {
            'tools': len(numbers), 'index': 0, 'x': with_x,
            'minutes': {s[0]: s[2] for s in self.AUTO_STEPS}}
        # Einmal pruefen und ablegen statt vor jeder Messung: der Schlitten
        # bleibt leer, bis alle Tools durch sind. Gehomt wird nur mit einem
        # Tool auf dem Schlitten, sonst verweigert es der Toolchanger.
        self._check_ready(gcmd)
        mounted = self._mounted_tool(gcmd, tc)
        offset._stop_crash_detection()
        self._run_position_check(gcmd, self.max_shift)
        tc.select_tool(gcmd, None, '')
        self._session = True
        finished = False
        try:
            for index, nr in enumerate(numbers):
                self._auto_state['index'] = index
                text = self._auto_tool(gcmd, nr, save, with_x)
                lines.append("T%d: %s" % (nr, text))
                gcmd.respond_info(lines[-1])
            finished = True
        finally:
            self._session = False
            self._auto_step(gcmd, None, None)
            if not self.printer.is_shutdown():
                try:
                    if not self._open_tools():
                        tc.select_tool(gcmd, mounted, '')
                except self.printer.command_error:
                    # Der eigentliche Fehler soll sichtbar bleiben
                    if finished:
                        raise
        self._run_position_check(gcmd, self.max_shift)
        gcmd.respond_info("=== DOCK_AUTO fertig ===\n" + '\n'.join(lines))

    def _auto_tool(self, gcmd, nr, save, with_x):
        """Rueckgabe: Ergebnis in einem Satz. Ohne Erfolg gelten danach
        wieder die alten Werte."""
        tc = self.printer.lookup_object('toolchanger')
        tool = tc.tools.get(nr)
        if tool is None:
            raise gcmd.error("T%d is not configured" % nr)
        old = {k: tool.params[k] for k in self.AUTO_KEYS if k in tool.params}
        if len(old) != len(self.AUTO_KEYS):
            raise gcmd.error("T%d lacks one of %s" % (
                nr, ', '.join(self.AUTO_KEYS)))
        done = False
        try:
            self._auto_step(gcmd, nr, 'measure')
            new, parts = self._auto_find(gcmd, nr, tool, old)
            before = self._auto_base
            if with_x:
                self._auto_step(gcmd, nr, 'x')
                self._auto_x(gcmd, nr, tool, new, parts)
            if new == old:
                done = True
                return ', '.join(["passt schon, nichts geaendert"] + parts)
            self._auto_step(gcmd, nr, 'verify')
            same_height = new['params_park_z'] == old['params_park_z']
            self._auto_verify(gcmd, nr, tool, tc,
                              before if same_height else None)
            done = True
        except _AutoFailed as e:
            return "nichts geaendert, %s" % e
        finally:
            if not done:
                tool.params.update(old)
        text = ', '.join(parts)
        if not save:
            return text + ". Nicht gespeichert (SAVE=0), gilt bis zum Neustart"
        try:
            path = self._auto_save(tool, new)
        except (OSError, ValueError) as e:
            return text + (". NICHT gespeichert (%s). Die Werte gelten bis "
                           "zum Neustart, bitte von Hand eintragen" % e)
        return text + ". Gespeichert in %s" % path

    def _auto_x(self, gcmd, nr, tool, new, parts):
        """Mitte in X aus dem seitlichen Schub. Aendert new und parts."""
        state = {}

        def work(geo, chip, path):
            try:
                state['axis'] = self._scan_axis(
                    nr, geo, chip, path, 0, [0., 0.], 0.8, 0.2,
                    self.repeats, by_push=True)
            finally:
                self._recentre(nr, geo)
        geo, _entry, _path = self._with_docked_tool(
            gcmd, nr, 0., 0., 0., False, work)
        park_x = geo['park'][0]
        centre = state['axis']['centre']
        if centre is None:
            parts.append("X bleibt %.2f (keine klare Mitte: %s)" % (
                park_x, state['axis']['reason']))
        elif abs(centre) < 0.05:
            parts.append("X %.2f passt" % park_x)
        elif abs(centre) > self.max_offset:
            parts.append("X bleibt %.2f (die Mitte laege %+.2f mm daneben, "
                         "mehr als max_offset)" % (park_x, centre))
        else:
            new['params_park_x'] = round(park_x + centre, 2)
            tool.params['params_park_x'] = new['params_park_x']
            parts.append("X %.2f -> %.2f" % (park_x, new['params_park_x']))

    def _recentre(self, tool_nr, geo):
        """Nach versetzten Hueben zurueck unter die Parkposition. Seitlich
        nur unter dem Tool, dort sind die Pins frei."""
        self._move(z=geo['park'][2] + geo['approach'][-1][2])
        if not self._seated(tool_nr):
            self._move(geo['park'][0], geo['park'][1])

    def _auto_find(self, gcmd, nr, tool, old):
        """Messen, neue Werte bestimmen und pruefen, ob das Tool damit frei
        kommt. Setzt die neuen Werte zur Laufzeit.
        Rueckgabe (alle Werte, Liste der Aenderungen als Text)."""
        geo, triggers, lifts = self._measure(
            gcmd, nr, self.repeats, 0., 0., 0.)
        entry = self.results[str(nr)]['entry']
        self._auto_base = fit.median([lift['energy'] for lift in lifts])
        park_y, park_z = geo['park'][1], geo['park'][2]
        old_depth = fit.path_depth(old['params_pickup_path'])
        try:
            prop = fit.propose_height(
                park_z, triggers, [lift['contact_z'] for lift in lifts],
                geo['approach'][-1][2], [lift['seated'] for lift in lifts],
                self.seat_margin, self.entry_clearance,
                reference_gap=self.contact_gap)
        except ValueError as e:
            raise _AutoFailed("kein Hoehenvorschlag (%s)" % e)
        change = prop['park_change']
        if abs(change) > self.auto_max_change:
            raise _AutoFailed("die Hoehe muesste sich um %+.2f mm aendern, "
                              "das ist mehr als auto_max_change" % change)
        new_z, depth = prop['park_z'], prop['depth']
        if abs(change) < self.auto_tolerance:
            new_z, depth, change = park_z, old_depth, 0.
        knock = entry['end_knock']
        if not change and not knock:
            if entry['contact_y'] is not None:
                raise _AutoFailed(
                    "die Hoehe passt, der Schlitten beruehrt beim Einfahren "
                    "aber etwas (%.1f mm vor dem Dock)" % entry['contact_y'])
            return dict(old), []
        self._auto_step(gcmd, nr, 'check')
        # Vom Dock weg zeigt der Einfahrweg
        away = 1. if geo['approach'][0][1] >= 0. else -1.
        shift = self.auto_y_step if knock else 0.
        # So tief unter der bisherigen Parkhoehe liegt der neue Einfahrweg
        rel_depth = park_z - new_z + depth
        while True:
            tool.params['params_park_y'] = park_y + away * shift
            state = {}

            def work(geo, chip, path):
                found = self._entry
                if found['contact_y'] is not None or found['end_knock']:
                    state['knock'] = True
                elif change < 0.:
                    state['release'] = self._release_test(
                        gcmd, nr, geo, chip, new_z, 1., 0., path)
            self._with_docked_tool(gcmd, nr, 0., 0., rel_depth, False, work)
            if not state.get('knock'):
                break
            shift += self.auto_y_step
            if shift > self.auto_y_max + 1e-6:
                raise _AutoFailed(
                    "der Schlitten stoesst beim Einfahren auch %.1f mm "
                    "frueher noch an" % (shift - self.auto_y_step))
        release = state.get('release')
        if release and release['lowest_free'] > new_z + 1e-6:
            raise _AutoFailed("das Tool kommt auf %.2f mm nicht frei aus dem "
                              "Dock (frei bis %.2f mm)"
                              % (new_z, release['lowest_free']))
        new = dict(old, **{
            'params_park_y': round(park_y + away * shift, 3),
            'params_park_z': new_z,
            'params_dropoff_path': fit.set_path_depth(
                old['params_dropoff_path'], depth),
            'params_pickup_path': fit.set_path_depth(
                old['params_pickup_path'], depth),
        })
        tool.params.update(new)
        return new, [("Parkhoehe %.2f -> %.2f, Y %.2f -> %.2f, Einfahrtiefe "
                     "%.1f -> %.1f mm" % (
                         park_z, new_z, park_y, new['params_park_y'],
                         old_depth, depth))]

    def _auto_verify(self, gcmd, nr, tool, tc, before=None):
        """Mit den neuen Werten: messen, dann ein echter Wechsel.
        before: Energie der Huebe vorher, wenn nur Y geaendert wurde."""
        _geo, triggers, lifts = self._measure(
            gcmd, nr, self.repeats, 0., 0., 0.)
        entry = self.results[str(nr)]['entry']
        if entry['contact_y'] is not None or entry['end_knock']:
            raise _AutoFailed("mit den neuen Werten stoesst der Schlitten "
                              "beim Einfahren an")
        trigger = fit.median(triggers)
        if not all(lift['seated'] for lift in lifts) or trigger is None:
            raise _AutoFailed("mit den neuen Werten sitzt das Tool nicht "
                              "bei jedem Hub")
        if abs(trigger + self.seat_margin) > 0.4:
            raise _AutoFailed(
                "der Tap-Sensor schaltet mit den neuen Werten %.2f mm unter "
                "der Parkhoehe statt %.1f mm" % (-trigger, self.seat_margin))
        energy = fit.median([lift['energy'] for lift in lifts])
        if before is not None and energy > max(5. * before, 0.02):
            # T2 am 350er: 0,3 mm in Y machten die Einfahrt ruhig, aber die
            # Pins trafen das Tool 5 mm frueher und 30-mal so stark
            raise _AutoFailed(
                "mit dem neuen Y faehrt der Schlitten ruhig ein, das "
                "Anheben ist aber deutlich rauer als vorher (%.3f statt "
                "%.3f)" % (energy, before))
        # _measure hat das Tool nur angehoben, noch nicht gewechselt
        self._auto_step(gcmd, nr, 'change')
        tc.select_tool(gcmd, tool, '')
        found = self._open_tools()
        if found != [nr]:
            raise gcmd.error("After picking up T%d the tap sensors see "
                             "%s - stopped" % (nr, found or 'none'))
        # Schrittverlust waehrend der Messungen? Dann gilt nichts davon.
        # Erst jetzt, weil nur mit einem Tool gehomt werden kann.
        self._run_position_check(gcmd, self.max_shift)
        tc.select_tool(gcmd, None, '')
        found = self._open_tools()
        if found:
            raise gcmd.error("After dropping T%d the tap sensors see %s "
                             "- stopped" % (nr, found))

    def _auto_file(self, tool):
        """(Config-Ordner, Datei mit dem Abschnitt des Tools, ihr Text)"""
        start = os.path.abspath(os.path.expanduser(
            self.printer.get_start_args().get('config_file', '')))
        root = os.path.dirname(start)
        head = '[%s]' % tool.name
        # Nur Dateien, die Klipper wirklich laedt: neben dem Tool-Ordner
        # lag am 350er eine alte Kopie mit denselben Abschnitten.
        hits, todo, seen = [], [start], set()
        while todo:
            path = todo.pop()
            if path in seen or not os.path.isfile(path):
                continue
            seen.add(path)
            with open(path) as f:
                text = f.read()
            lines = [line.strip() for line in text.split('\n')]
            if head in lines:
                hits.append((path, text))
            for line in lines:
                if line.startswith('[include ') and line.endswith(']'):
                    todo.extend(sorted(glob.glob(os.path.join(
                        os.path.dirname(path), line[9:-1].strip()))))
        if len(hits) != 1:
            raise ValueError("%s found in %d config files" % (
                head, len(hits)))
        return (root,) + hits[0]

    def _auto_save(self, tool, new):
        """Schreibt die Werte in die Datei mit dem Abschnitt des Tools.
        Die alte Datei kommt nach backups/dock_tune-<Zeit>/."""
        root, path, text = self._auto_file(tool)
        values = {
            'params_park_x': "%.2f" % new['params_park_x'],
            'params_park_y': "%.2f" % new['params_park_y'],
            'params_park_z': "%.3f" % new['params_park_z'],
            'params_dropoff_path': repr(new['params_dropoff_path']),
            'params_pickup_path': repr(new['params_pickup_path']),
        }
        changed = fit.update_section(
            text, tool.name, values,
            "# DOCK_AUTO: Dockwerte gemessen am %s"
            % time.strftime("%Y-%m-%d %H:%M"))
        backup = os.path.join(root, 'backups',
                              'dock_tune-' + time.strftime("%Y%m%d-%H%M%S"))
        os.makedirs(backup, exist_ok=True)
        with open(os.path.join(backup, os.path.basename(path)), 'w') as f:
            f.write(text)
        with open(path + '.tmp', 'w') as f:
            f.write(changed)
        os.replace(path + '.tmp', path)
        return path

    cmd_DOCK_RELEASE_help = (
        "Check that a docked tool still comes free with a lower park height. "
        "Saves nothing. T=<n> [Z=<park height>] [STEP=1] [WAIT=10] "
        "[DEPTH=<mm>]")

    def cmd_DOCK_RELEASE(self, gcmd):
        tool_nr = gcmd.get_int('T')
        wanted = gcmd.get_float('Z', 0., minval=0.)
        step = gcmd.get_float('STEP', 1., minval=0.2, maxval=2.)
        depth = gcmd.get_float('DEPTH', self.height_depth, minval=0.,
                               maxval=20.)
        wait = gcmd.get_float('WAIT', 10., minval=0., maxval=60.)
        result = {}

        def work(geo, chip, path):
            result.update(self._release_test(gcmd, tool_nr, geo, chip,
                                             wanted, step, wait, path))
            self._write_line(path, {'release': result})
        _geo, _entry, path = self._with_docked_tool(
            gcmd, tool_nr, 0., 0., depth, True, work)
        old = dict(self.results.get(str(tool_nr), {}), release=result)
        self.results = dict(self.results, **{str(tool_nr): old})
        lines = ["=== DOCK_RELEASE T%d: nichts gespeichert ===" % tool_nr]
        ref_peak = result['heights'][0]['peak_g']
        if ref_peak > 0.3:
            lines.append("Achtung: Schon auf der bisherigen Hoehe Stoesse "
                         "bis %.2f g. Leichtes Anstossen faellt damit nicht "
                         "auf." % ref_peak)
        for h in result['heights']:
            lines.append("Parkhoehe %.2f: %s (Stoss bis %.2f g, Neigung bis "
                         "%.2f Grad anders)" % (
                             h['park_z'], "frei" if h['free'] else
                             "ANGESTOSSEN %.1f mm nach dem Losfahren"
                             % h['contact_y'], h['peak_g'], h['tilt_deg']))
        lines.append("Tiefste freie Parkhoehe: %.2f mm%s" % (
            result['lowest_free'],
            ", Ziel %.2f mm erreicht" % result['target']
            if result['lowest_free'] == result['target'] else
            ", Ziel war %.2f mm" % result['target']))
        lines.append("Rohdaten: %s" % path)
        gcmd.respond_info('\n'.join(lines))

    cmd_DOCK_XY_help = (
        "Lift a docked tool with small X/Y offsets and look for the position "
        "where the pins slide in without a side push (X) and touch latest "
        "(Y). Saves nothing. T=<n> "
        "[RANGE=0.8] [STEP=0.2] [REPEATS=3]")

    def cmd_DOCK_XY(self, gcmd):
        tool_nr = gcmd.get_int('T')
        # Weiter als max_offset: die Suche bleibt um die beste Stelle und
        # geht nicht weiter, wo es rauer wird oder das Tool nicht sitzt
        reach = gcmd.get_float('RANGE', 0.8, minval=0.1, maxval=0.8)
        step = gcmd.get_float('STEP', 0.2, minval=0.05, maxval=0.25)
        if step * 2. > reach + 1e-6:
            raise gcmd.error("RANGE must be at least twice STEP")
        repeats = gcmd.get_int('REPEATS', 3, minval=2, maxval=5)
        # Versuch: schneller heben, damit die Fase der Pins auch in Y einen
        # messbaren seitlichen Schub gibt. PUSH_Y=1 wertet Y wie X aus.
        speed = gcmd.get_float('SPEED', self.lift_speed, minval=1.,
                               maxval=10.)
        push_y = gcmd.get_int('PUSH_Y', 0, minval=0, maxval=1)
        axes = {}
        centre = [0., 0.]

        def work(geo, chip, path):
            x, y, _z = geo['park']
            try:
                for i, name in enumerate('xy'):
                    axes[name] = self._scan_axis(
                        tool_nr, geo, chip, path, i, centre, reach, step,
                        repeats, by_push=(name == 'x' or bool(push_y)))
                    if axes[name]['centre'] is not None:
                        centre[i] = axes[name]['centre']
            finally:
                self._recentre(tool_nr, geo)
        normal_speed = self.lift_speed
        self.lift_speed = speed
        try:
            geo, _entry, path = self._with_docked_tool(
                gcmd, tool_nr, 0., 0., 0., True, work)
        finally:
            self.lift_speed = normal_speed
        old = dict(self.results.get(str(tool_nr), {}), xy=axes)
        self.results = dict(self.results, **{str(tool_nr): old})
        lines = ["=== DOCK_XY T%d: Vorschlag, nichts gespeichert ===" % (
            tool_nr,)]
        for i, name in enumerate('xy'):
            axis = axes[name]
            lines.append("%s: " % name.upper() + ', '.join(
                "%+.2f mm %s" % (p['offset'], "-" if p['contact_z'] is None
                                 else "%.3f" % p['contact_z'])
                for p in axis['points']) + " (erste Beruehrung relativ zur "
                         "Parkhoehe, hoechster Wert = Mitte)")
            if axis.get('sensor_axis') is not None:
                k = axis['sensor_axis']
                lines.append("%s: " % name.upper() + ', '.join(
                    "%+.2f mm %+.1f" % (p['offset'], p['push'][k] * 1000.)
                    for p in axis['points'] if p['push']) + " (seitlicher "
                    "Schub in mg, Sensorachse %s, Ebene %+.2f bis %+.2f mm)"
                    % ('xyz'[k], axis['plateau'][0], axis['plateau'][1]))
            lines.append("%s: Stoss hoechstens %.2f g, Tool sass %s" % (
                name.upper(), max(p['peak_g'] for p in axis['points']),
                "ueberall" if all(p['seated'] for p in axis['points'])
                else "nicht ueberall"))
            if axis['centre'] is None:
                lines.append("%s: kein Vorschlag, %s" % (name.upper(),
                                                         axis['reason']))
            else:
                lines.append("%s: Mitte bei %+.2f mm, params_park_%s %.2f "
                             "statt %.2f" % (
                                 name.upper(), axis['centre'], name,
                                 geo['park'][i] + axis['centre'],
                                 geo['park'][i]))
        lines.append("Rohdaten: %s" % path)
        gcmd.respond_info('\n'.join(lines))

    def _scan_axis(self, tool_nr, geo, chip, path, index, centre, reach,
                   step, repeats, by_push=False):
        """Eine Achse abtasten. Wo es deutlich rauer wird oder das Tool
        nicht sitzt, geht es nicht weiter.
        by_push: die ganze Breite, Mitte aus dem seitlichen Schub.
        Sonst: zur spaetesten Beruehrung klettern und um sie herum messen."""
        x, y, _z = geo['park']
        values, points, heights, pushes = {}, [], {}, {}
        hard = [float('inf')]      # Grenze fuer "zu rau", ab dem 1. Punkt

        def lift_at(offset):
            pos = [x + centre[0], y + centre[1]]
            pos[index] = (x, y)[index] + offset
            if self._seated(tool_nr):
                raise self.printer.command_error(
                    "T%d is still on the shuttle after lowering it, not "
                    "moving sideways" % tool_nr)
            self._move(pos[0], pos[1])
            lifts = []
            for _i in range(repeats):
                lift, times, samples = self._measure_lift(tool_nr, geo, chip)
                lift['offset'] = [round(pos[0] - x, 3), round(pos[1] - y, 3)]
                self._write_samples(path, 'xy', lift, times, samples)
                lifts.append(lift)
                # Ein harter Schlag reicht: nicht noch zweimal dagegen
                # (T4 am 350er: 10 g beim ersten Hub 0,2 mm daneben)
                if not lift['seated'] or lift['peak_g'] > hard[0]:
                    break
            seated = all(lift['seated'] for lift in lifts)
            contacts = [lift['contact_z'] for lift in lifts]
            points.append({
                'offset': offset, 'seated': seated,
                'contact_z': fit.median(contacts),
                'push': None,
                'energy': fit.median([lift['energy'] for lift in lifts]),
                'peak_g': max(lift['peak_g'] for lift in lifts),
                'tilt_deg': fit.median([lift['tilt_deg'] for lift in lifts])})
            if seated and None not in contacts:
                values[offset] = contacts
            vectors = [lift['push'] for lift in lifts]
            if seated and None not in vectors:
                pushes[offset] = vectors
                points[-1]['push'] = [fit.median([v[k] for v in vectors])
                                      for k in range(3)]
            return points[-1]
        middle = lift_at(0.)
        if not middle['seated']:
            raise self.printer.command_error(
                "T%d does not seat at its current position" % tool_nr)
        limit = hard[0] = max(1., 2. * middle['peak_g'])
        heights[0.] = middle['contact_z']
        count = int(reach / step + 1e-6)
        open_sides = [1., -1.] if by_push else []
        for n in range(1, count + 1):
            # Abwechselnd nach beiden Seiten, damit Drift beide gleich trifft
            for side in list(open_sides):
                point = lift_at(round(side * n * step, 3))
                if not point['seated'] or point['peak_g'] > limit:
                    open_sides.remove(side)
        while not by_push:
            offset = fit.next_offset(heights, step, reach)
            if offset is None:
                break
            point = lift_at(offset)
            rough = not point['seated'] or point['peak_g'] > limit
            heights[offset] = None if rough else point['contact_z']
        points.sort(key=lambda p: p['offset'])
        result = {'points': points, 'centre': None, 'reason': None}
        if by_push:
            return self._push_centre(result, pushes)
        try:
            found, quality = fit.find_centre(values, 2. * step)
            result.update(centre=round(found, 2), quality=round(quality, 3))
        except ValueError as e:
            result['reason'] = str(e)
        return result

    def _push_centre(self, result, pushes):
        """Welche Sensorachse zur Maschinenachse gehoert, haengt vom Einbau
        ab: die mit der klarsten Ebene zaehlt."""
        best = None
        for k in range(3):
            try:
                found = fit.find_plateau(
                    {x: [v[k] for v in vectors]
                     for x, vectors in pushes.items()})
            except ValueError as e:
                result['reason'] = result['reason'] or str(e)
                continue
            if best is None or found[3] > best[1][3]:
                best = (k, found)
        if best is not None:
            k, (centre, left, right, quality) = best
            result.update(centre=round(centre, 2), quality=round(quality, 3),
                          sensor_axis=k, reason=None,
                          plateau=[round(left, 2), round(right, 2)])
        return result

    def _release_test(self, gcmd, tool_nr, geo, chip, wanted, step, wait,
                      path):
        """Der Schlitten steht unter dem Tool. Hebt es an und zieht es auf
        immer tieferen Hoehen heraus und wieder hinein."""
        if geo['release'] is None:
            raise gcmd.error("The pickup path of T%d has no straight way out "
                             "of the dock" % tool_nr)
        up, out = geo['release']
        park_z = geo['park'][2]
        trigger = self._measure_trigger(tool_nr, geo)
        if trigger is None:
            raise gcmd.error("Tap sensor of T%d does not switch" % tool_nr)
        target = wanted or round(park_z + trigger + self.seat_margin, 2)
        # Darunter saesse das Tool nicht mehr sicher auf dem Schlitten
        if not park_z + trigger + 0.5 <= target < park_z:
            raise gcmd.error(
                "Z=%.2f is not between %.2f (tool barely seated) and the "
                "current park height %.2f"
                % (target, park_z + trigger + 0.5, park_z))
        ref_peak, ref_tilts, heights = 0., [], []
        lowest = park_z
        self._move(z=park_z + up, speed=self.lift_speed)
        for height in [park_z] + fit.height_steps(park_z, target, step):
            self._move(z=height + up, speed=self.lift_speed)
            if height == target and wait:
                gcmd.respond_info(
                    "T%d haengt auf der Zielhoehe %.2f mm, noch %.0f s bis "
                    "zum Herausziehen. Jetzt nachsehen." % (
                        tool_nr, height, wait))
                self.printer.lookup_object('toolhead').wait_moves()
                reactor = self.printer.get_reactor()
                reactor.pause(reactor.monotonic() + wait)
            self.printer.lookup_object('toolhead').dwell(0.5)
            steps = []
            found = self._pull_out(tool_nr, geo, chip, out, steps,
                                   ref_peak, ref_tilts, height == park_z)
            for way, samples in steps:
                self._write_samples(path, 'pull', [height, way], {}, samples)
            heights.append(dict(found, park_z=height))
            if height == park_z:
                ref_peak, ref_tilts = found['peak_g'], found['vectors']
            heights[-1].pop('vectors')
            if not found['free']:
                break
            lowest = height
        return {'target': target, 'lowest_free': lowest, 'heights': heights,
                'trigger_z': trigger}

    def _pull_out(self, tool_nr, geo, chip, out, steps, ref_peak,
                  ref_vectors, is_reference):
        """Auf der aktuellen Hoehe in 1-mm-Schritten heraus und denselben Weg
        zurueck. Bei Beruehrung sofort umkehren."""
        park_y = geo['park'][1]
        count = max(1, int(round(out)))
        ways = [out * i / count for i in range(1, count + 1)]
        ways += ways[-2::-1] + [0.]
        found = {'free': True, 'contact_y': None, 'peak_g': 0.,
                 'tilt_deg': 0., 'vectors': []}
        try:
            for i, way in enumerate(ways):
                peak, vector, samples = self._record_step(chip, park_y + way)
                steps.append((way, samples))
                found['vectors'].append(vector)
                found['peak_g'] = max(found['peak_g'], peak)
                tilt = 0.
                if not is_reference:
                    tilt = fit.angle_deg(vector, ref_vectors[i])
                    found['tilt_deg'] = max(found['tilt_deg'],
                                            round(tilt, 3))
                if self._open_tools() != [tool_nr]:
                    raise self.printer.command_error(
                        "T%d lost its seat on the shuttle" % tool_nr)
                if not is_reference and fit.release_contact(
                        peak, tilt, ref_peak):
                    found.update(free=False, contact_y=way)
                    break
        finally:
            # Auch nach einem Fehler zuerst zurueck ueber den Dockplatz:
            # nur dort darf das Tool wieder abgesenkt werden.
            self._move(y=park_y, speed=self.release_speed)
            self.printer.lookup_object('toolhead').wait_moves()
        return found

    def _record_step(self, chip, y):
        toolhead = self.printer.lookup_object('toolhead')
        client = chip.start_internal_client()
        try:
            toolhead.dwell(0.2)
            start = toolhead.get_last_move_time()
            self._move(y=y, speed=self.release_speed)
            still = toolhead.get_last_move_time() + 0.1
            toolhead.dwell(0.4)
            end = toolhead.get_last_move_time()
            toolhead.dwell(0.1)
            toolhead.wait_moves()
        finally:
            client.finish_measurements()
        samples = [tuple(s) for s in client.get_samples()]
        vector = fit.mean_vector(samples, still, end)
        if vector is None:
            raise self.printer.command_error(
                "Not enough accelerometer samples while pulling out")
        # Erst ab dem Losfahren: davor schwingt das Tool noch vom Heben nach
        peak = max([r for s, r in zip(samples, fit.highpass(samples))
                    if s[0] >= start] or [0.])
        return round(peak, 3), vector, samples

    def _with_docked_tool(self, gcmd, tool_nr, dx, dy, depth, free_entry,
                          work):
        """Rahmen fuer jede Messung: pruefen, Tool ablegen, leer unter
        T<tool_nr> fahren, work(geo, chip, path), heraus, altes Tool holen.
        work muss den Schlitten ueber dem Dockplatz zuruecklassen."""
        # Erst alles pruefen, was ohne Bewegung geht
        tc = self.printer.lookup_object('toolchanger')
        tpe = self.printer.lookup_object('tool_probe_endstop')
        offset = self.printer.lookup_object('offset')
        tool = tc.tools.get(tool_nr)
        if tool is None or tool_nr not in tpe.tool_probes:
            raise gcmd.error("T%d is not configured or has no tap sensor"
                             % tool_nr)
        geo = self._geometry(gcmd, tool, depth)
        chip_name = offset._tool_accel_chip(tool_nr)
        if chip_name is None:
            raise gcmd.error("T%d has no accelerometer" % tool_nr)
        chip = self.printer.lookup_object(chip_name)
        self._check_ready(gcmd)
        if self._session:
            # DOCK_AUTO hat das Tool schon abgelegt und die Position
            # geprueft: nicht vor jeder Messung neu homen und wechseln
            mounted = None
            found = self._open_tools()
            if found:
                raise gcmd.error("The shuttle should be empty, but the tap "
                                 "sensors see %s - stopped" % found)
        else:
            mounted = self._mounted_tool(gcmd, tc)
            offset._stop_crash_detection()
            self._run_position_check(gcmd, self.max_shift)
        # Nur das gemessene Tool: ein anderes montiertes hat seine eigene
        # Parkhoehe, dort waere dieselbe Tiefe womoeglich zu tief.
        saved = self._deepen_change_paths((tool,), depth)
        try:
            return self._run_measurement(
                gcmd, tc, tool_nr, mounted, geo, chip_name, chip, dx, dy,
                free_entry, work)
        finally:
            for params, name, value in saved:
                params[name] = value

    def _mounted_tool(self, gcmd, tc):
        mounted = tc.active_tool
        if tc.status != toolchanger_mod.STATUS_READY or mounted is None:
            raise gcmd.error("No active tool - mount one and run "
                             "INITIALIZE_TOOLCHANGER first")
        found = self._open_tools()
        if found != [mounted.tool_number]:
            raise gcmd.error(
                "T%d is active, but the tap sensors see %s on the head - "
                "nothing was moved" % (mounted.tool_number, found or 'none'))
        return mounted

    def _deepen_change_paths(self, tools, depth):
        """Nur im Speicher. Rueckgabe: was danach zurueckzusetzen ist."""
        saved = []
        for tool in dict.fromkeys(tools):
            for name in ('params_dropoff_path', 'params_pickup_path'):
                path = tool.params.get(name)
                if path:
                    saved.append((tool.params, name, path))
                    tool.params[name] = fit.deepen_path(path, depth)
        return saved

    def _run_measurement(self, gcmd, tc, tool_nr, mounted, geo, chip_name,
                         chip, dx, dy, free_entry, work):
        # G28 kann den Toolchanger neu initialisieren, das Tool bleibt
        if mounted is not None:
            gcmd.respond_info("DOCK_MEASURE: T%d ablegen, dann T%d messen"
                              % (mounted.tool_number, tool_nr))
            tc.select_tool(gcmd, None, '')
            found = self._open_tools()
            if found:
                raise gcmd.error("The shuttle should be empty, but the tap "
                                 "sensors see %s - stopped" % found)

        path = os.path.join(self.data_dir, "dock_measure_T%d_%s.jsonl" % (
            tool_nr, time.strftime("%Y%m%d_%H%M%S")))
        head = {'tool': tool_nr, 'offset': [dx, dy], 'park': geo['park'],
                'depth': -geo['approach'][-1][2],
                'chip': chip_name, 'lift_speed': self.lift_speed,
                'position_check': self.last_shift}
        self._write_line(path, head)
        # Der hohe Z-Strom aus before_change_gcode gilt noch: erst
        # after_change_gcode beim Aufnehmen nimmt ihn zurueck.
        in_dock = False
        failure = None
        try:
            self._line_up(geo, dx, dy)
            in_dock = True
            entry, times, samples = self._enter(geo, dx, dy, chip)
            self._write_samples(path, 'entry', entry, times, samples)
            self._entry = entry
            if free_entry and entry['contact_y'] is not None:
                raise self.printer.command_error(
                    "Contact while moving in %.1f mm below the park height - "
                    "too high (pins) or too deep. Compare with another DEPTH, "
                    "1 mm at a time"
                    % -geo['approach'][-1][2])
            work(geo, chip, path)
        except Exception as e:
            # Auch ein Programmfehler darf den Schlitten nicht im Dock
            # stehen lassen: Klipper schaltet dann die Motoren ab.
            logging.exception("dock_tune: DOCK_MEASURE T%d", tool_nr)
            if self.printer.is_shutdown():
                raise
            failure = str(e) or repr(e)
        try:
            if in_dock:
                self._leave(gcmd, tool_nr, geo, dx, dy)
            self.gcode_move.reset_last_position()
            if mounted is not None:
                tc.select_tool(gcmd, mounted, '')
        except self.printer.command_error as e:
            if failure is not None:
                raise gcmd.error("%s | before that: %s" % (e, failure))
            raise
        if failure is not None:
            raise gcmd.error("Measuring T%d stopped: %s"
                             % (tool_nr, failure))
        return geo, entry, path

    def _report(self, gcmd, tool_nr, dx, dy, geo, entry, triggers, lifts,
                path):
        def med(key):
            return fit.median([lift[key] for lift in lifts])

        def num(value, fmt):
            return '-' if value is None else fmt % value
        trigger = fit.median(triggers)
        depth = -geo['approach'][-1][2]
        result = {
            'offset': [dx, dy],
            'depth': depth,
            'entry': entry,
            'trigger_z': trigger,
            'trigger_spread': fit.spread(triggers),
            'trigger_missed': triggers.count(None),
            'seated': sum(1 for lift in lifts if lift['seated']),
            'repeats': len(lifts),
            'file': os.path.basename(path),
        }
        for key in ('noise_g', 'peak_g', 'peak_z', 'contact_z', 'energy',
                    'release_g', 'tilt_deg'):
            result[key] = med(key)
        # Neues dict: get_status darf ein schon gemeldetes nicht aendern
        self.results = dict(self.results, **{str(tool_nr): result})
        lines = [
            "=== DOCK_MEASURE T%d, Versatz X %+.2f Y %+.2f ===" % (
                tool_nr, dx, dy),
            "Einfahren %.1f mm unter der Parkhoehe: Spitze %.2f g, Mittel "
            "%.3f g, %s" % (
                depth, entry['peak_g'], entry['rms_g'],
                "kein Kontakt" if entry['contact_y'] is None
                else "erster Kontakt %.1f mm vor dem Dock"
                % entry['contact_y']),
            "Letzte 0,3 mm in Y: %.3f g%s" % (
                entry['end_rms_g'],
                ", stoesst am Ende an. Der Schlitten faehrt in Y vermutlich "
                "zu weit hinein" if entry['end_knock'] else ", ruhig"),
            "Tap-Sensor schaltet %s mm unter der Parkhoehe (Streuung %s mm, "
            "%d von %d ohne Signal)" % (
                num(None if trigger is None else -trigger, '%.3f'),
                num(result['trigger_spread'], '%.3f'),
                result['trigger_missed'], len(triggers)),
            "Tool sitzt oben: %d von %d Hueben" % (
                result['seated'], len(lifts)),
        ]
        for i, lift in enumerate(lifts):
            lines.append(
                "Hub %d: Stoss %.2f g bei Z %+.2f, erster Kontakt %s, "
                "Energie %.4f, Neigung %s Grad, Rauschen %.3f g" % (
                    i + 1, lift['peak_g'], lift['peak_z'],
                    num(lift['contact_z'], 'Z %+.2f'), lift['energy'],
                    num(lift['tilt_deg'], '%.2f'), lift['noise_g']))
        shift = self._mesh_shift()
        if abs(shift) >= 0.01:
            lines.append(
                "Hinweis: Das geladene Bettmesh verschiebt beim normalen "
                "Wechsel die Dockhoehe um %+.3f mm, hier nicht." % shift)
        lines.append("Rohdaten: %s. Keine Position geaendert." % path)
        gcmd.respond_info('\n'.join(lines))


class _AutoFailed(Exception):
    """DOCK_AUTO: dieses Tool bekommt keine neuen Werte, der Lauf geht
    aber weiter."""


def load_config(config):
    return DockTune(config)
