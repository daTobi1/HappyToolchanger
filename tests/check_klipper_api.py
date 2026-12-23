#!/usr/bin/env python3
"""Verify the Klipper internals this project builds on still look as expected.

Our extras are not plugins against a stable API -- they subclass and call
Klipper internals directly. A Klipper update can move any of these without
warning, and the failure would only show up mid-print. This checks the whole
surface up front, so an update breaks the test instead of the printer.

Run on the printer:

    ~/klippy-env/bin/python check_klipper_api.py [--klipper ~/klipper]

Exit code 0 = clean, 1 = findings.
"""
import argparse
import inspect
import os
import re
import sys

FINDINGS = []
CHECKS = [0]


def ok(cond, what, detail=""):
    CHECKS[0] += 1
    if not cond:
        FINDINGS.append("%s%s" % (what, (" -- " + detail) if detail else ""))


def has_attrs(obj, names, label):
    for n in names:
        ok(hasattr(obj, n), "%s fehlt Attribut/Methode '%s'" % (label, n))


def arg_names(fn):
    try:
        return list(inspect.signature(fn).parameters)
    except (TypeError, ValueError):
        return []


def source_of(fn):
    try:
        return inspect.getsource(fn)
    except (OSError, TypeError):
        return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--klipper", default=os.path.expanduser("~/klipper"))
    args = ap.parse_args()

    klippy = os.path.join(args.klipper, "klippy")
    if not os.path.isdir(klippy):
        raise SystemExit("Klipper nicht gefunden: %s" % klippy)
    sys.path.insert(0, klippy)

    from extras import probe, manual_probe, homing, gcode_macro  # noqa: F401
    from extras import ldc1612, bulk_sensor, motion_report  # noqa: F401
    import gcode as gcode_mod

    # --- probe.py: tool_probe.py und offset.py bauen direkt darauf auf ---
    has_attrs(probe, [
        "ProbeOffsetsHelper", "ProbeParameterHelper", "ProbeEndstopWrapper",
        "SampleAveragingHelper", "HomingViaProbeHelper", "ProbeCommandHelper",
        "run_single_probe",
    ], "probe")

    if hasattr(probe, "ProbeEndstopWrapper"):
        p = arg_names(probe.ProbeEndstopWrapper.__init__)
        ok(p[:4] == ["self", "config", "probe_offsets", "param_helper"],
           "probe.ProbeEndstopWrapper.__init__ Signatur geaendert",
           "erwartet (self, config, probe_offsets, param_helper), ist %s" % p)

    if hasattr(probe, "HomingViaProbeHelper"):
        p = arg_names(probe.HomingViaProbeHelper.__init__)
        ok(p[:3] == ["self", "config", "position_endstop"],
           "probe.HomingViaProbeHelper.__init__ Signatur geaendert",
           "ist %s" % p)

    if hasattr(probe, "ProbeOffsetsHelper"):
        has_attrs(probe.ProbeOffsetsHelper, ["get_offsets"],
                  "probe.ProbeOffsetsHelper")

    # bed_z semantics: create_probe_result must subtract z_offset
    if hasattr(probe, "run_single_probe"):
        ok(len(arg_names(probe.run_single_probe)) == 2,
           "probe.run_single_probe Signatur geaendert")

    # --- ldc1612 / bulk_sensor: nozzle_locator.py baut direkt darauf auf ---
    has_attrs(ldc1612, ["LDC1612"], "ldc1612")
    if hasattr(ldc1612, "LDC1612"):
        p = arg_names(ldc1612.LDC1612.__init__)
        ok(p[:2] == ["self", "config"],
           "ldc1612.LDC1612.__init__ Signatur geaendert",
           "erwartet (self, config, calibration=None), ist %s" % p)
        ok("calibration" in p,
           "ldc1612.LDC1612 nimmt kein optionales calibration mehr",
           "nozzle_locator laesst es weg -- es gibt keine Hoehenkarte fuer "
           "einen aufwaerts gerichteten Sensor")
        has_attrs(ldc1612.LDC1612, [
            "add_client", "get_samples_per_second", "convert_raw_to_frequency",
        ], "ldc1612.LDC1612")
        # Samples sind (print_time, frequenz, dummy_z); nozzle_locator liest
        # Index 1.
        src = source_of(getattr(ldc1612.LDC1612, "_convert_samples", None))
        ok("round(freq_conv * mv, 3)" in src or "freq_conv * mv" in src,
           "ldc1612._convert_samples legt die Frequenz nicht mehr an Index 1 ab")
        # 'errors' im Batch ist der kumulierte Zaehler seit Messstart, kein
        # Wert pro Batch -- nozzle_locator nimmt deshalb den letzten Wert
        # statt aufzusummieren.
        src = source_of(getattr(ldc1612.LDC1612, "_process_batch", None))
        ok("'errors': self.last_error_count" in src,
           "ldc1612._process_batch meldet 'errors' nicht mehr als "
           "kumulierten last_error_count",
           "nozzle_locator.read_frequency() muesste dann aufsummieren")
        # NOZZLE_LOCATOR_CALIBRATE_DRIVE wiederholt Klippers
        # cmd_LDC_CALIBRATE mit denselben Registern und setzt dccal.drive_cur
        # direkt, damit der Wert ohne Neustart gilt.
        has_attrs(ldc1612, ["REG_CONFIG", "REG_DRIVE_CURRENT0",
                            "DriveCurrentCalibrate"], "ldc1612")
        if hasattr(ldc1612, "DriveCurrentCalibrate"):
            src = source_of(ldc1612.DriveCurrentCalibrate.__init__)
            ok("self.drive_cur = " in src,
               "ldc1612.DriveCurrentCalibrate haelt den Strom nicht mehr in "
               "self.drive_cur", "nozzle_locator setzt genau dieses Feld")
            src = source_of(getattr(ldc1612.DriveCurrentCalibrate,
                                    "cmd_LDC_CALIBRATE", None))
            ok("set_reg(REG_CONFIG, 0x001 | (1<<9))" in src
               and "(reg_drive_current0 >> 6) & 0x1f" in src,
               "ldc1612.cmd_LDC_CALIBRATE kalibriert anders als "
               "nozzle_locator.cmd_CALIBRATE_DRIVE es nachbaut")
        src = source_of(getattr(ldc1612.LDC1612, "_start_measurements", None))
        ok("self.dccal.get_drive_current()" in src,
           "ldc1612._start_measurements liest den Strom nicht mehr aus dccal",
           "ein geaenderter drive_cur wuerde dann nie wirksam")
        # Der Scanmodus ordnet jedes Sample ueber seinen Zeitstempel einer
        # Position zu -- der Zeitstempel muss an Index 0 liegen.
        src = source_of(getattr(ldc1612.LDC1612, "_convert_samples", None))
        ok("(round(ptime, 6), round(freq_conv * mv, 3)" in src,
           "ldc1612._convert_samples legt print_time nicht mehr an Index 0 ab",
           "nozzle_locator._scan liest sample[0] als print_time")
    # --- motion_report: der Scanmodus holt sich die Sollposition zum
    # Zeitstempel aus der Bewegungswarteschlange, wie Klippers eigener
    # Eddy-Scan (probe_eddy_current). ---
    has_attrs(motion_report, ["PrinterMotionReport", "DumpTrapQ"],
              "motion_report")
    if hasattr(motion_report, "DumpTrapQ"):
        has_attrs(motion_report.DumpTrapQ, ["get_trapq_position"],
                  "motion_report.DumpTrapQ")
        src = source_of(getattr(motion_report.DumpTrapQ,
                                "get_trapq_position", None))
        ok("return pos, velocity" in src and "return None, None" in src,
           "motion_report.DumpTrapQ.get_trapq_position liefert nicht mehr "
           "(pos, velocity) bzw. (None, None)",
           "nozzle_locator_fit.samples_to_track verlaesst sich auf beides")
    if hasattr(motion_report, "PrinterMotionReport"):
        src = source_of(getattr(motion_report.PrinterMotionReport,
                                "_connect", None))
        ok("self.dtrapqs['toolhead']" in src,
           "motion_report registriert die toolhead-Warteschlange nicht mehr "
           "unter dtrapqs['toolhead']",
           "nozzle_locator._scan greift genau darauf zu")
    has_attrs(bulk_sensor, ["BatchBulkHelper"], "bulk_sensor")
    if hasattr(bulk_sensor, "BatchBulkHelper"):
        has_attrs(bulk_sensor.BatchBulkHelper, ["add_client", "_proc_batch"],
                  "bulk_sensor.BatchBulkHelper")
        src = source_of(getattr(bulk_sensor.BatchBulkHelper,
                                "_proc_batch", None))
        ok("client_cbs" in src and ".remove(client_cb)" in src,
           "bulk_sensor._proc_batch entfernt Clients nicht mehr, wenn ihr "
           "Callback False liefert",
           "nozzle_locator meldet sich ab, indem derselbe Callback nach dem "
           "Messfenster False zurueckgibt")

    # --- manual_probe.ProbeResult: wir lesen .bed_z ---
    ok(hasattr(manual_probe, "ProbeResult"), "manual_probe.ProbeResult fehlt")
    if hasattr(manual_probe, "ProbeResult"):
        f = getattr(manual_probe.ProbeResult, "_fields", ())
        ok("bed_z" in f, "ProbeResult hat kein Feld 'bed_z'", "Felder: %s" % (f,))
    if hasattr(manual_probe, "create_probe_result"):
        src = source_of(manual_probe.create_probe_result)
        ok("test_pos[2]-z_offset" in src.replace(" ", ""),
           "create_probe_result subtrahiert z_offset nicht mehr",
           "bed_z = trigger_z - z_offset ist die Grundlage aller Offset-Formeln")

    # --- homing.py: G28 Z laeuft ueber _do_home_z_via_probe ---
    ok(hasattr(homing, "HomingMove"), "homing.HomingMove fehlt")
    hm = getattr(homing, "Homing", None)
    ok(hm is not None, "homing.Homing fehlt")
    if hm is not None:
        has_attrs(hm, ["_do_home_z_via_probe", "_probing_home",
                       "_create_probe_gcmd", "home_rails",
                       "_do_home_rails"], "homing.Homing")
        src = source_of(getattr(hm, "_probing_home", None)) or ""
        ok("curpos[2] -= ppos.bed_z" in src,
           "homing._probing_home setzt Z nicht mehr ueber bed_z",
           "davon haengt ab, dass G28 Z den Nozzle-Kontakt trifft")
        src = source_of(getattr(hm, "_create_probe_gcmd", None)) or ""
        ok("PROBE_SPEED" in src,
           "homing._create_probe_gcmd uebergibt kein PROBE_SPEED mehr",
           "beeinflusst die Tap-Ueberfahrt; siehe homing_retract_dist")
        src = source_of(getattr(hm, "home_rails", None)) or ""
        ok("home_rails_end" not in src,
           "homing.home_rails sendet jetzt evtl. doch ein Event fuer den "
           "Probe-Pfad -- der G28-Wrapper koennte dadurch ueberfluessig sein")

    # --- dock_tune.py: Schalthoehe im Dock und Versatz nach dem Homen ---
    if hasattr(homing, "HomingMove"):
        has_attrs(homing.HomingMove, ["homing_move", "check_no_movement"],
                  "homing.HomingMove")
        p = arg_names(getattr(homing.HomingMove, "homing_move", None))
        ok(all(a in p for a in ("movepos", "speed", "probe_pos",
                                "triggered")),
           "homing.HomingMove.homing_move Signatur geaendert", "ist %s" % p)
        src = source_of(getattr(homing.HomingMove, "homing_move", None))
        ok("No trigger on" in src,
           "homing_move meldet einen fehlenden Trigger anders",
           "dock_tune erkennt daran, dass der Tap-Sensor nicht schaltet")
        ok("homing:homing_move_end" in src,
           "homing_move sendet kein homing:homing_move_end mehr",
           "POSITION_CHECK zaehlt darueber, ob wirklich gehomt wurde")
    import klippy as klippy_main
    has_attrs(getattr(klippy_main, "Printer", None), ["get_start_args"],
              "klippy.Printer (DOCK_AUTO findet darueber den Config-Ordner)")
    import stepper as stepper_mod
    has_attrs(getattr(stepper_mod, "MCU_stepper", None),
              ["get_name", "mcu_to_commanded_position"],
              "stepper.MCU_stepper")
    from extras import adxl345
    has_attrs(getattr(adxl345, "AccelQueryHelper", None),
              ["finish_measurements", "get_samples"],
              "adxl345.AccelQueryHelper")

    # --- gcode.py: Parameterwerte mit Leerzeichen brauchen shlex ---
    gc = getattr(gcode_mod, "GCodeDispatch", None)
    ok(gc is not None, "gcode.GCodeDispatch fehlt")
    if gc is not None:
        src = source_of(getattr(gc, "_get_extended_params", None)) or ""
        ok("shlex" in src,
           "gcode._get_extended_params nutzt kein shlex mehr",
           'PROBE="probe_eddy_ng my_eddy" wuerde am Leerzeichen zerbrechen')

    # --- gcode_move: wir rufen reset_last_position/cmd_G1 und lesen
    #     homing_position direkt ---
    from extras import gcode_move
    gm = getattr(gcode_move, "GCodeMove", None)
    ok(gm is not None, "gcode_move.GCodeMove fehlt")
    if gm is not None:
        has_attrs(gm, ["reset_last_position", "cmd_G1", "get_status"],
                  "gcode_move.GCodeMove")
        src = source_of(gm.__init__) or ""
        ok("homing_position" in src,
           "gcode_move.homing_position fehlt",
           "_gcode_z_offset() hat aber einen get_status-Fallback")
        ok("self.last_position" in src,
           "gcode_move.last_position fehlt -- reset_last_position pruefen")

    # --- toolchanger: die Dock-Kalibrierung schaltet die Tool-Offsets ab
    #     und liest die park-Werte. Beides sind Interna von
    #     klipper-toolchanger, kein stabiles API. ---
    from extras import toolchanger as tc_mod
    tgt = getattr(tc_mod, "ToolGcodeTransform", None)
    ok(tgt is not None, "toolchanger.ToolGcodeTransform fehlt",
       "offset.py schaltet darueber die Tool-Offsets fuers Docken ab")
    if tgt is not None:
        src = source_of(tgt.move) or ""
        ok("if not self.tool" in src.replace(" ", "").replace(
               "ifnotself.tool", "if not self.tool"),
           "ToolGcodeTransform.move prueft self.tool nicht mehr",
           "tool=None muss die Offsets weiterhin ueberspringen")
    tcls = getattr(tc_mod, "Toolchanger", None)
    if tcls is not None:
        src = source_of(tcls.__init__) or ""
        ok("self.gcode_transform" in src,
           "toolchanger.gcode_transform fehlt -- Dock-Kalibrierung kann die "
           "Tool-Offsets nicht mehr abschalten")
    from extras import tool as tool_mod
    tl = getattr(tool_mod, "Tool", None)
    if tl is not None:
        src = source_of(tl.__init__) or ""
        ok("self.params" in src,
           "tool.Tool.params fehlt -- params_park_* nicht mehr lesbar")

    # --- reactor: der Spoolman-Update laeuft in einem eigenen Thread und
    #     muss seine Meldungen ueber register_async_callback zurueckgeben.
    #     gcode.respond_info gehoert dem Reactor-Thread; direkt aus dem
    #     Worker aufgerufen schreibt es in Klippers Ausgabe, waehrend der
    #     Reactor sie ebenfalls benutzt. ---
    import reactor as reactor_mod
    for cls_name in ("SelectReactor", "PollReactor", "EPollReactor"):
        cls = getattr(reactor_mod, cls_name, None)
        if cls is None:
            continue
        has_attrs(cls, ["register_async_callback"], "reactor." + cls_name)
        src = source_of(getattr(cls, "register_async_callback", None)) or ""
        ok("_async_queue" in src or "async" in src.lower(),
           "reactor.register_async_callback sieht nicht mehr nach einer "
           "threadsicheren Queue aus",
           "happy_toolchanger/core.py loggt darueber aus dem Spoolman-Thread")
        break

    # --- configfile: CALIBRATE_TOOL_PID haengt aus, was PID_CALIBRATE fuer
    #     SAVE_CONFIG vormerkt (pid_Kp liegt in der eingebundenen T<n>.cfg) ---
    import configfile as cfg_mod
    pc = getattr(cfg_mod, "PrinterConfig", None)
    ok(pc is not None, "configfile.PrinterConfig fehlt")
    if pc is not None:
        has_attrs(pc, ["set", "remove_section"], "configfile.PrinterConfig")
    autosave_cls = getattr(cfg_mod, "ConfigAutoSave", None)
    if autosave_cls is None:
        # Name variiert zwischen Versionen - Attribute am set() pruefen
        src = source_of(getattr(pc, "set", None)) or ""
        ok("autosave" in src,
           "configfile.PrinterConfig.set delegiert nicht mehr an autosave",
           "_unstage_autosave() greift auf configfile.autosave zu")
    src = ""
    for name in dir(cfg_mod):
        obj = getattr(cfg_mod, name)
        if isinstance(obj, type) and hasattr(obj, "set"):
            s2 = source_of(obj.set) or ""
            if "status_save_pending" in s2:
                src = s2
                break
    ok("status_save_pending" in src,
       "keine Klasse mit status_save_pending in configfile gefunden",
       "_unstage_autosave() raeumt genau dieses dict auf")

    # --- heaters: _current_tool_pid() liest Kp/Ki/Kd fuer die PID-Anzeige ---
    from extras import heaters
    ok(hasattr(heaters, "ControlPID"), "heaters.ControlPID fehlt")
    if hasattr(heaters, "ControlPID"):
        src = source_of(heaters.ControlPID.__init__) or ""
        ok("self.Kp" in src and "PID_PARAM_BASE" in src,
           "ControlPID speichert Kp nicht mehr als config-Wert / PID_PARAM_BASE",
           "_current_tool_pid() rechnet mit *255 zurueck")
    ok(getattr(heaters, "PID_PARAM_BASE", None) == 255.,
       "heaters.PID_PARAM_BASE ist nicht mehr 255")
    hc = getattr(heaters, "Heater", None)
    ok(hc is not None, "heaters.Heater fehlt")
    if hc is not None:
        src = source_of(hc.__init__) or ""
        ok("self.control" in src,
           "heaters.Heater.control fehlt",
           "es gibt keinen Getter, _current_tool_pid() liest das Attribut")

    # --- toolhead: manual_move/set_position umgehen gcode_move bewusst ---
    sys.path.insert(0, os.path.dirname(klippy))
    import toolhead as th_mod
    th = getattr(th_mod, "ToolHead", None)
    ok(th is not None, "toolhead.ToolHead fehlt")
    if th is not None:
        has_attrs(th, ["manual_move", "set_position", "get_position",
                       "wait_moves", "get_status"], "toolhead.ToolHead")

    # --- fan / heaters: htc_heater_fan.py baut fan.Fan direkt und liest
    #     heater.get_temp() wie Klippers eigenes heater_fan.py ---
    from extras import fan as fan_mod
    fc = getattr(fan_mod, "Fan", None)
    ok(fc is not None, "fan.Fan fehlt")
    if fc is not None:
        p = arg_names(fc.__init__)
        ok(p[:3] == ["self", "config", "default_shutdown_speed"],
           "fan.Fan.__init__ Signatur geaendert",
           "htc_heater_fan setzt default_shutdown_speed=1., ist %s" % p)
        p = arg_names(fc.set_speed)
        ok(p in (["self", "value", "print_time"], ["self", "print_time", "value"]),
           "fan.Fan.set_speed Signatur geaendert",
           "htc_heater_fan kennt (value, print_time=None) und die alte "
           "(print_time, value), ist %s" % p)
        has_attrs(fc, ["get_status", "get_mcu"], "fan.Fan")
        src = source_of(fc._apply_speed) if hasattr(fc, "_apply_speed") else ""
        ok("kick_start_time" in src,
           "fan.Fan._apply_speed macht keinen Kick-Start mehr",
           "htc_heater_fan verlaesst sich darauf, dass ein Luefter beim "
           "Einschalten kurz voll laeuft (kick_start_time)")
    if hc is not None:
        has_attrs(hc, ["get_temp"], "heaters.Heater")
    ph = getattr(heaters, "PrinterHeaters", None)
    ok(ph is not None and hasattr(ph, "lookup_heater"),
       "heaters.PrinterHeaters.lookup_heater fehlt")
    # Tool-Zuordnung ueber den Extruder: unser eigenes tool.py, aber die
    # Felder muessen fuer htc_heater_fan._find_tool() bestehen bleiben.
    from extras import tool as tool_mod, toolchanger as tc_mod
    src = source_of(getattr(tool_mod, "Tool", None).__init__) \
        if hasattr(tool_mod, "Tool") else ""
    ok("self.extruder_name = " in src,
       "tool.Tool haelt den Extruder nicht mehr in extruder_name")
    ok(hasattr(getattr(tc_mod, "Toolchanger", None), "get_selected_tool"),
       "toolchanger.Toolchanger.get_selected_tool fehlt")

    # --- Filamentsensoren + Endless Spool (htc_sensors.py, core.py) ---
    from extras import buttons as buttons_mod, pause_resume as pr_mod
    from kinematics import extruder as extruder_mod
    # register_buttons bekommt Pin-STRINGS und parst selbst
    src = source_of(buttons_mod.PrinterButtons.register_buttons)
    ok("lookup_pin(pin" in src,
       "buttons.register_buttons parst die Pins nicht mehr selbst",
       "htc_sensors uebergibt Strings")
    # Startzustand "leer": die MCU startet mit pressed=invert und klippy mit
    # last_button=0 -- gemeldet wird beim Booten nur logisch 1
    src = source_of(buttons_mod.MCU_buttons.__init__)
    ok("self.invert = self.last_button = 0" in src,
       "buttons.MCU_buttons startet nicht mehr mit last_button=0",
       "htc_sensors nimmt 'kein Filament' als Startwert an")
    # Runout: Druck sofort anhalten, GCode unter dem Mutex
    has_attrs(pr_mod.PauseResume, ["send_pause_command"], "pause_resume.PauseResume")
    ok("self.is_paused" in source_of(pr_mod.PauseResume.__init__),
       "pause_resume.PauseResume.is_paused fehlt")
    has_attrs(gcode_mod.GCodeDispatch,
              ["get_mutex", "respond_raw", "create_gcode_command",
               "run_script_from_command"], "gcode.GCodeDispatch")
    # register_command(name, None) liefert den Vorgaenger -- so haengen sich
    # M104/M109 vor Klippers Handler bzw. das M109-Makro
    src = source_of(gcode_mod.GCodeDispatch.register_command)
    ok("if func is None" in src and "return old_cmd" in src,
       "gcode.register_command(name, None) gibt den alten Handler nicht mehr zurueck")
    ok(arg_names(gcode_mod.GCodeDispatch.create_gcode_command)[1:]
       == ["command", "commandline", "params"],
       "gcode.create_gcode_command hat andere Parameter",
       str(arg_names(gcode_mod.GCodeDispatch.create_gcode_command)))
    # endless_spool_gcode: Standardkontext holen, erweitern, ausfuehren
    has_attrs(gcode_macro.TemplateWrapper, ["run_gcode_from_command"],
              "gcode_macro.TemplateWrapper")
    # create_template_context ist ein Instanz-Attribut, gesetzt in __init__
    ok("self.create_template_context = " in
       source_of(gcode_macro.TemplateWrapper.__init__),
       "gcode_macro.TemplateWrapper haelt create_template_context nicht mehr")
    # Sollwert des alten Hotends
    has_attrs(extruder_mod.PrinterExtruder, ["get_heater"],
              "extruder.PrinterExtruder")
    ok("'target'" in source_of(heaters.Heater.get_status)
       or '"target"' in source_of(heaters.Heater.get_status),
       "heaters.Heater.get_status liefert kein 'target' mehr")
    # Heizwarten ohne Mutex: reactor.pause + Ist/Soll der Heizung
    has_attrs(reactor_mod.SelectReactor, ["pause", "register_callback"],
              "reactor.SelectReactor")
    ok("return self.smoothed_temp, self.target_temp"
       in source_of(heaters.Heater.get_temp),
       "heaters.Heater.get_temp liefert nicht mehr (temp, target)")
    # Restfilament abzaehlen: print_stats fuehrt filament_used mit Vorzeichen
    from extras import print_stats as ps_mod
    src = source_of(ps_mod.PrintStats.get_status)
    ok("'filament_used'" in src and "'state'" in src,
       "print_stats.get_status liefert filament_used/state nicht mehr")
    ok("cur_epos - self.last_epos" in
       source_of(ps_mod.PrintStats._update_filament_usage),
       "print_stats zaehlt filament_used nicht mehr als Netto-E-Weg",
       "sensor_runout_distance verlaesst sich darauf, dass Retracts abgezogen werden")
    # Klippers M104 loest T ueber den Index auf
    ok("'T'" in source_of(extruder_mod.PrinterExtruder.cmd_M104),
       "extruder.cmd_M104 liest T nicht mehr")

    print("geprueft: %d Zusicherungen gegen Klipper in %s"
          % (CHECKS[0], args.klipper))
    if FINDINGS:
        print("\n%d Befund(e) -- Klipper hat sich geaendert:" % len(FINDINGS))
        for f in FINDINGS:
            print("  " + f)
        return 1
    print("OK - alle genutzten Klipper-Interna unveraendert")
    return 0


if __name__ == "__main__":
    sys.exit(main())
