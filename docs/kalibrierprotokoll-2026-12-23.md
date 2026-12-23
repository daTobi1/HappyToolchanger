# Kalibrierprotokoll 23.12.2026

Beide Drucker, alle Kalibrierungen, die ohne Handgriffe laufen. Nicht dabei: XY-Offsets,
Dock-Positionen und Eddy-Grundeinrichtung (brauchen Handarbeit) sowie der Drive Current
(würde die Temperaturkompensation ungültig machen).

Alle Werte stehen auf den Druckern und in `configs/250` bzw. `configs/350`. Der Stand davor liegt auf
beiden Druckern in `~/kalib-sicherung-20261223/`.

## Überblick

| Kalibrierung | 250er | 350er |
|---|---|---|
| PID Bett und Hotends | neu | neu |
| Tap-Schwellwert | 220, unverändert | 266,2 (Nacht davor) |
| Verify | bestanden | bestanden |
| Axis Twist | neu | Nacht davor |
| Temperaturkompensation | Nacht davor / 23.12. | Nacht davor / 23.12. |
| Z-Offsets am Schalter | neu | neu |
| Tap-Offsets je Werkzeug | neu | neu |
| Input Shaper | neu, T0–T3 | neu, außer T3 (Sensor defekt) |
| Bed Mesh bei 100 °C | neu | neu |

## PID (Kp / Ki / Kd)

| Drucker | Heizer | Ziel | alt | neu |
|---|---|---|---|---|
| 250er | Bett | 100 °C | 58,437 / 2,347 / 363,769 | 49,668 / 2,268 / 271,930 |
| 250er | T0 | 265 °C | 41,460 / 13,820 / 31,095 | 45,745 / 12,199 / 42,886 |
| 250er | T1 | 265 °C | 34,096 / 9,471 / 30,687 | 39,174 / 11,871 / 32,319 |
| 250er | T2 | 250 °C | 38,395 / 14,220 / 25,917 | 41,025 / 17,094 / 24,615 |
| 250er | T3 | 265 °C | 37,745 / 14,802 / 24,062 | 41,004 / 16,080 / 26,140 |
| 350er | Bett | 100 °C | 50,978 / 2,517 / 258,075 | 50,522 / 2,458 / 259,555 |
| 350er | T0 | 265 °C | 43,100 / 15,123 / 30,709 | 48,285 / 16,942 / 34,403 |
| 350er | T1 | 265 °C | 32,513 / 7,200 / 36,704 | 36,532 / 8,987 / 37,126 |
| 350er | T2 | 250 °C | 35,881 / 12,559 / 25,628 | 39,576 / 14,610 / 26,801 |
| 350er | T3 | 250 °C | 35,492 / 11,232 / 28,037 | 41,129 / 14,365 / 29,438 |
| 350er | T4 | 250 °C | 28,453 / 3,858 / 52,456 | 31,868 / 4,805 / 52,841 |
| 350er | T5 | 250 °C | 33,451 / 13,118 / 21,325 | 43,278 / 16,972 / 27,590 |

Hotends mit Bauteillüfter auf 100 % und 10 mm über dem Bett gemessen.

## Eddy

- **250er Verify:** Tap 0,0062 mm, Spule 0,0011 mm. **350er:** Tap 0,0150 mm, Spule 0,0040 mm.
- **250er Axis Twist:** X 0,0070 mm (30–220), Y 0,0541 mm (30–230).

## Z-Offsets und Tap-Offsets (mm)

`gcode_z_offset` ist die Düsenhöhe gegen T0 am Z-Schalter, `z_offset` der Tap-Offset in `[tool_probe Tn]`.

| Drucker | Tool | gcode_z_offset alt | neu | z_offset alt | neu |
|---|---|---|---|---|---|
| 250er | T1 | -0,1504 | -0,0954 | -0,644 | -0,776 |
| 250er | T2 | 0,1475 | 0,1475 | -0,808 | -0,965 |
| 250er | T3 | -0,2250 | -0,1108 | -0,466 | -0,609 |
| 350er | T1 | -0,4275 | -0,3463 | -0,804 | -0,830 |
| 350er | T2 | -0,7092 | -0,6804 | -0,825 | -0,813 |
| 350er | T3 | -0,3450 | -0,3333 | -1,002 | -0,938 |
| 350er | T4 | -0,6450 | -0,6304 | -0,904 | -0,988 |
| 350er | T5 | -0,8938 | -0,9188 | -0,623 | -0,680 |

T0 am Ende nachgemessen: 250er +0,008 mm, 350er -0,013 mm. Am 250er haben sich alle Tap-Offsets
gemeinsam um 0,13–0,16 mm verschoben, die Ursache ist offen. Beim ersten Druck auf die erste Schicht achten.

## Input Shaper (Typ und Hz)

| Drucker | Tool | X alt | X neu | Y alt | Y neu |
|---|---|---|---|---|---|
| 250er | T0 | 2hump_ei 77,2 | 3hump_ei 108,2 | mzv 41,2 | mzv 40,2 |
| 250er | T1 | 2hump_ei 79,6 | 3hump_ei 98,2 | mzv 41,6 | mzv 42,2 |
| 250er | T2 | mzv 53,8 | 2hump_ei 90,0 | mzv 41,8 | mzv 41,4 |
| 250er | T3 | mzv 53,4 | mzv 59,0 | mzv 41,8 | ei 51,0 |
| 350er | T0 | 3hump_ei 94,0 | 3hump_ei 105,4 | mzv 41,6 | mzv 42,0 |
| 350er | T1 | 3hump_ei 102,4 | 3hump_ei 100,6 | mzv 42,8 | mzv 41,2 |
| 350er | T2 | 2hump_ei 84,4 | 3hump_ei 104,0 | mzv 40,0 | mzv 39,0 |
| 350er | T3 | 3hump_ei 112,0 | nicht gemessen | mzv 40,0 | nicht gemessen |
| 350er | T4 | 2hump_ei 86,4 | 3hump_ei 106,8 | mzv 40,8 | mzv 40,4 |
| 350er | T5 | 3hump_ei 103,0 | 3hump_ei 102,2 | mzv 39,6 | mzv 38,4 |

`params_max_accel: 7000` am 350er ist unverändert (Tobis Wahl).

## Bed Mesh bei 100 °C

- **350er:** 9 × 9 Punkte, -0,145 bis +0,152 mm, Spanne 0,297 mm.
- **250er:** 10 × 10 Punkte, -0,039 bis +0,055 mm, Spanne 0,093 mm.

## Fehler und Befunde

1. **250er, Abbruch bei T2 („Expected tool T2 but active is None“), zweimal, behoben.** `CLEAN_NOZZLE`
   wischte bis X 255,5 plus X-Offset des Werkzeugs. X schlägt bei etwa 255 an und verlor dort rund
   2 mm. Nachgemessen mit T2: bis 253,5 kein Versatz, bis 255,5 danach 2,38 mm. Der Wischweg endet
   jetzt bei X 252 (`variable_max_x`). Die Dock-Koordinaten waren in Ordnung.
2. **350er, Sensor von T3 antwortet nicht.** ADXL345 liefert nur `ff`, auch nach dem Stromlosmachen, mit
   Hardware-SPI und als LIS2DW abgefragt. Konfiguration identisch mit T1, T2 und T4. Wahrscheinlich
   Chip oder Lötstelle defekt. T3 behält die Shaper-Werte vom 10.10.2026.
3. **350er, einmal „Communication timeout during homing“ beim Tap.** Zweiter Lauf ohne Fehler. Vermutet,
   nicht bewiesen: KlipperScreen läuft doppelt (Display und VNC) und belegt fast zwei Kerne.
4. **250er, T3 schwingt in Y zusätzlich bei etwa 54 Hz.** Die anderen Werkzeuge zeigen das nicht so. Prüfen, ob
   an T3 etwas locker sitzt.
5. **Spule gegen Düse, kalt gegen 100 °C Bett.** Der „sensor offset“ beim Tap änderte sich am 250er von
   0,887 auf 0,819 mm, am 350er von 0,512 auf 0,366 mm. `HOMING_ROUTINE` setzt Z danach per Tap neu,
   der Druck startet also mit dem getappten Nullpunkt. Beim ersten warmen Druck mitprüfen.

## Offen

- Beide Drucker: erster Druck, erste Schicht mit mehreren Werkzeugen prüfen.
- 350er: Sensor oder Platine von T3 ersetzen, dann `CALIBRATE_TOOL_SHAPER TOOLS=3`.
- 250er: T3 auf lockere Teile prüfen, danach `CALIBRATE_TOOL_SHAPER TOOLS=3`.
- KlipperScreen läuft auf beiden Pis zweimal und braucht je Instanz rund 40–85 % eines Kerns, auch im Leerlauf.
