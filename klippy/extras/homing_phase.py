# Homen ohne Endschalter auf den Motorschritt genau.
#
# StallGuard loest immer an derselben Stelle eines Vollschritts aus. Liegt der
# Anschlag nahe der Grenze zwischen zwei Vollschritten, springt die gehomte
# Position um einen ganzen Schritt (250er: 0,2 mm). Die Grenze wandert mit
# Temperatur und Riemen, ein fester Versatz hilft deshalb nur eine Weile.
#
# Der TMC-Treiber kennt seine Stellung im Schrittzyklus (4 Vollschritte).
# Dieses Modul merkt sich, bei welcher Achsposition der Zyklus beginnt, und
# stellt die gehomte Position danach richtig. Bewegt nichts.
#
# HOMING_PHASE_CORRECT AXIS=X       nach dem Homen, aus homing_override
# HOMING_PHASE_CALIBRATE            jetzige Position als Sollwert nehmen
#
# Copyright (C) 2026  HappyToolchanger
# This file may be distributed under the terms of the GNU GPLv3 license.
TMC_TYPES = ('tmc2130', 'tmc2208', 'tmc2209', 'tmc2240', 'tmc5160')


def wrap(value, cycle):
    """value auf -cycle/2 .. +cycle/2 zurueckholen."""
    return (value + cycle / 2.) % cycle - cycle / 2.


class HomingPhase:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.gcode = self.printer.lookup_object('gcode')
        # Achsposition der Motoren stepper_x und stepper_y am Zyklusbeginn
        self.reference = config.getfloatlist('reference', None, count=2)
        # Mehr wird nicht korrigiert: dann stimmt der Sollwert nicht mehr
        self.limit = config.getfloat('limit', 0.3, above=0.)
        self.last = None
        self.gcode.register_command(
            'HOMING_PHASE_CORRECT', self.cmd_CORRECT,
            desc="Correct a sensorless homed axis by the motor phase")
        self.gcode.register_command(
            'HOMING_PHASE_CALIBRATE', self.cmd_CALIBRATE,
            desc="Take the current homed position as the phase reference")

    def get_status(self, eventtime):
        return {'last': self.last, 'reference': self.reference}

    def _phases(self):
        """[(Position am Zyklusbeginn, Zykluslaenge)] fuer X- und Y-Motor."""
        toolhead = self.printer.lookup_object('toolhead')
        toolhead.wait_moves()
        toolhead.flush_step_generation()
        steppers = {s.get_name(): s
                    for s in toolhead.get_kinematics().get_steppers()}
        found = []
        for name in ('stepper_x', 'stepper_y'):
            drivers = [self.printer.lookup_object(t + ' ' + name, None)
                       for t in TMC_TYPES]
            driver = next((d for d in drivers if d is not None), None)
            if driver is None or name not in steppers:
                raise self.printer.command_error(
                    "homing_phase: %s has no TMC driver" % name)
            offset, phases = driver.get_phase_offset()
            if offset is None:
                raise self.printer.command_error(
                    "homing_phase: motor phase of %s is unknown, home first"
                    % name)
            stepper = steppers[name]
            cycle = phases * stepper.get_step_dist()
            found.append((stepper.mcu_to_commanded_position(-offset) % cycle,
                          cycle))
        return found

    def cmd_CORRECT(self, gcmd):
        axis = gcmd.get('AXIS', 'X').upper()
        if axis not in ('X', 'Y'):
            raise gcmd.error("AXIS must be X or Y")
        if self.reference is None:
            gcmd.respond_info("homing_phase: no reference yet, run "
                              "HOMING_PHASE_CALIBRATE")
            return
        toolhead = self.printer.lookup_object('toolhead')
        # Kein Abbruch bei Fehlern: mitten in homing_override bliebe der
        # Toolchanger sonst im Dock-Modus haengen
        try:
            phases = self._phases()
        except self.printer.command_error as e:
            self.last = {'axis': axis, 'shift': None, 'applied': False}
            gcmd.respond_raw("!! %s - %s nicht korrigiert" % (e, axis))
            return
        delta = [wrap(ref - now, cycle) for ref, (now, cycle)
                 in zip(self.reference, phases)]
        kin = toolhead.get_kinematics()
        shift = {s.get_name(): 0. for s in kin.get_steppers()}
        shift['stepper_x'], shift['stepper_y'] = delta
        index = 'XY'.index(axis)
        off = kin.calc_position(shift)[index]
        self.last = {'axis': axis, 'shift': round(off, 4),
                     'applied': abs(off) <= self.limit}
        if abs(off) > self.limit:
            gcmd.respond_raw(
                "!! homing_phase: %s liegt %.2f mm neben dem Sollwert, nicht "
                "korrigiert. Bitte neu homen, sonst HOMING_PHASE_CALIBRATE"
                % (axis, off))
            return
        pos = list(toolhead.get_position())
        pos[index] += off
        toolhead.set_position(pos)
        if abs(off) >= 0.1:
            gcmd.respond_info("homing_phase: %s um %+.3f mm berichtigt"
                              % (axis, off))

    def cmd_CALIBRATE(self, gcmd):
        homed = self.printer.lookup_object('toolhead').get_status(
            self.printer.get_reactor().monotonic())['homed_axes']
        if 'x' not in homed or 'y' not in homed:
            raise gcmd.error("Must home X and Y first")
        self.reference = [round(now, 4) for now, _cycle in self._phases()]
        gcmd.respond_info(
            "homing_phase: gilt bis zum Neustart, dauerhaft in [homing_phase]:"
            "\nreference: %.4f, %.4f" % tuple(self.reference))


def load_config(config):
    return HomingPhase(config)
