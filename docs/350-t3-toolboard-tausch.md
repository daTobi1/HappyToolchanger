# 350er: Toolboard von T3 tauschen (SHT36 V2 -> SHT36 V3)

Grund: ADXL345 auf dem alten Board antwortet nicht mehr (`kalibrierprotokoll-2026-12-23.md`).

| | alt | neu |
|---|---|---|
| Prozessor | STM32F072 (wie T1, T2, T4) | RP2040 (wie T0, T5) |
| CAN-UUID | `2fdc720db7b1` | `1126ad436d82` (aus der Chip-ID berechnet, am Bus noch nicht gesehen) |
| Beschleunigungssensor | ADXL345 (defekt) | LIS2DW, per USB geprüft: meldet sich mit der richtigen Kennung `0x44` |
| Hotend-Fühler | NTC, Generic 3950 | bleibt NTC am normalen Fühleranschluss; der PT100-Chip (MAX31865) antwortet, bleibt aber ungenutzt |

Stand 2026-12-23: Board geflasht (Katapult + Klipper v0.13.0-688-gb7c0329f1, CAN 1 Mbit, RX gpio1 / TX gpio0).
Dateien: `configs/350/firmware/sht36v3/`, Config: `configs/350/toolchanger/vorbereitet/T3-sht36v3.cfg` (nicht aktiv).

## Umbau

1. Drucker ausschalten, 24 V weg. Foto von der alten Verkabelung machen.
2. DIP-Schalter und Jumper so stellen wie auf dem Board von T0 oder T5 (CAN-Betrieb, 120-Ohm-Abschluss, Lüfterspannung).
   Der 6-fach-DIP für den PT100 auf der Rückseite bleibt ganz auf OFF.
3. Umstecken nach dem Vorbild von T5. Stecker nicht nach Lage am alten Board übernehmen, die Belegung ist anders:

| Anschluss | Pin neu | Pin alt |
|---|---|---|
| Hotend-Fühler (TH0, nicht der 4-polige PT100-Anschluss) | gpio27 | PA3 |
| Heizpatrone (HEAT0) | gpio23 | PA8 |
| Bauteillüfter (Lüfterport 0) | gpio13 | PB11 |
| Hotend-Lüfter (Lüfterport 1) | gpio21 | PB10 |
| Tap-Sensor (Probe) | gpio22 | PC15 |
| Filamentsensor vor dem Extruder (Endstop-Anschluss 0) | gpio16 | PA1 |

   Filamentsensor: nur Signal und GND anschließen, wenn es ein einfacher Schalter ist. Hat er drei Adern, vorher
   Versorgungsspannung und Reihenfolge am neuen Anschluss prüfen; sein Signal darf höchstens 3,3 V liefern.
   T5 hat diesen Sensor nicht, hier gibt es also kein Vorbild. Der Sensor am Eingang bleibt am Hexa.

4. CAN-H/CAN-L und 24 V/GND vor dem Einschalten prüfen, USB-Kabel ab.
5. Einschalten. Klipper meldet einen Fehler zu `EBBT3`, bis die neue Config aktiv ist. Das ist normal.

## Danach (Config und Prüfung)

1. UUID am Bus prüfen: `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`
2. `tools/T3.cfg` nach `backups/` sichern, prüfen, ob sie sich seit der Vorbereitung geändert hat, dann durch die
   vorbereitete Datei ersetzen und `FIRMWARE_RESTART`.
3. Kalt prüfen: Temperatur von T3 plausibel, Tap-Sensor schaltet, Filamentsensor meldet mit und ohne Filament richtig (sonst `!` ändern), beide Lüfter richtig zugeordnet,
   `ACCELEROMETER_QUERY CHIP="lis2dw lis2dw_T3"`.
4. Heizen unter Aufsicht, Drehrichtung des Extruders prüfen (falsch: `dir_pin` mit `!`).
5. `CALIBRATE_TOOL_SHAPER TOOLS=3`. PID nachmessen, Z-Offset nachmessen, falls das Hotend gelöst wurde.

Zurück zum alten Board: alte `T3.cfg` wieder einspielen.

## Board noch einmal flashen

USB ohne 24 V, BOOT halten, einstecken, dann `sht36v3-katapult+klipper-can1M.uf2` auf das Laufwerk RPI-RP2 kopieren.
Danach meldet sich das Board am USB nicht mehr, das ist bei CAN-Firmware so.
