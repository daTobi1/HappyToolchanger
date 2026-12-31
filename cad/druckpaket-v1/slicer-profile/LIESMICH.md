# OrcaSlicer-Profile für die Druckteile

Für OrcaSlicer 2.5.4, Düse 0,4 mm, SUNLU ABS. Die Profile gelten für den 250er und den 350er und erscheinen bei allen vier vorhandenen StealthChanger-Druckerprofilen. Alle Teile sind damit probeweise gesliced. Gedruckt sind Cowl T0 (sauber, ohne Rand flach geblieben) und seine Stopfen (28.12.2026, 350er).

## Importieren

Orca: Datei, Importieren, Konfigurationen importieren, dann `Orca_Profile_HT-Teile.zip` wählen (oder die einzelnen JSON-Dateien aus `prozess` und `filament`). Vorhandene Profile bleiben unverändert.

## Welches Profil für welches Teil

| Teil | Prozess | Filament | Zeit | Gewicht |
|---|---|---|---|---|
| `Magnet_Teststueck` (zuerst) | HT 1 Cowl + Magnet-Teststueck | HT-Cowl | 16 min | 2,4 g |
| `Cowl_v2_T0` bis `T5` | HT 1 Cowl + Magnet-Teststueck | HT-Cowl | 1 h 45 | 15,5 g |
| `Dock_einteilig_mit_hinterer_Platte` | HT 2 Dock + Haltewinkel | HT-Dock | 3 h 10 | 50 g |
| `Dock_einteilig` | HT 2 Dock + Haltewinkel | HT-Dock | 2 h 49 | 44 g |
| `Haltewinkel` | HT 2 Dock + Haltewinkel | HT-Dock | 42 min | 7,9 g |
| `Magnet_Sicherungen_1_Cowl` | HT 3 Magnet-Stopfen | HT-Cowl | 7 min | 0,5 g |
| `Magnet_Stopfen_1_Dock` | HT 3 Magnet-Stopfen | HT-Cowl | 13 min | 1,5 g |
| `Z-Spanner_Gehaeuse` | HT 4 Z-Spanner | HT-Teile ohne Luefter | 1 h 05 | 15,6 g |
| `Z-Spanner_Schlitten` | HT 4 Z-Spanner | HT-Teile ohne Luefter | 28 min | 6,5 g |

Zeit je Stück laut Orca, ohne Aufheizen und `PRINT_START`. Das Teststück muss mit demselben Profil wie das Cowl gedruckt werden, sonst sagt es nichts über die Klemmung im Cowl aus.

## Was eingestellt ist und warum

Für alle: Schicht 0,2 mm, 5 Deck- und Bodenschichten, 40 % Gyroid, ohne Stützen, keine schräge Naht (Scarf), genaue Außenwand an.

| | HT 1 Cowl | HT 2 Dock | HT 3 Stopfen | HT 4 Z-Spanner |
|---|---|---|---|---|
| Wände | 4 | 4 | 4, voll gefüllt | 6 |
| Außenwand / Innenwand | 40 / 60 mm/s | 80 / 120 mm/s | 30 / 40 mm/s | 50 / 90 mm/s |
| Rand (Brim) | ohne | ohne | ohne | ohne |
| Bauteillüfter | 15 bis 40 %, Überhang 60 % | aus, Brücken 30 % | wie Cowl | aus, Brücken 30 % |
| Schwerpunkt | Kanäle und Magnettaschen ohne Stützen | wenig Verzug | Maßhaltigkeit der Quetschrippen | Festigkeit und Führungsspiel |

- Beim Z-Spanner sind es 6 statt der 4 Wände aus der Druckliste, weil der Riemen dauerhaft zieht. Außerdem 6 Deck- und Bodenschichten.
- Die hängenden Senkungen für Schrauben werden bei HT 4 erst überbrückt (Orca: Brücken für Senkbohrungen, teilweise). Bei HT 2 ist das aus: Es ließ am 31.12.2026 in der Decke der Magnettaschen einen Streifen weg.
- Düse 265 °C, Bett 110 °C (Texturplatte 105 °C), Fluss 0,95 und 20 mm³/s stammen aus dem vorhandenen Profil „SUNLU ABS - Weiß“. Die Betttemperatur ist für jeden Plattentyp gesetzt.
- Für Cowl und Stopfen (`SUNLU ABS HT-Cowl`, mit Lüfter) und für Dock und Haltewinkel (`SUNLU ABS HT-Dock`, Lüfter nur an Brücken) gelten die am 28.12.2026 am Cowl erprobten Werte: Düse 255 °C, Bett 105 °C, 1 mm Rückzug, davon 70 % vor dem Wischen, Z-Hop 0,2 mm. Das zieht weniger Fäden in den Fenstern des Ringkanals.
- Pressure Advance kommt aus der Klipper-Config des jeweiligen Tools.
- Schwindung ist nicht ausgeglichen (100 %). Erst am Teststück prüfen.

## Beim Drucken

- Kammer 20 bis 30 Minuten bei 110 °C Bett vorheizen, `PRINT_START` wartet darauf nicht. Danach geschlossen abkühlen lassen.
- Cowl ohne Rand: Platte mit Isopropanol reinigen und 30 Minuten bei 105 °C mit laufendem Nevermore vorheizen, so ist T0 flach geblieben.
- An den Magnettaschen unten kann das Cowl winzige Löcher haben. Die Wand ist dort nur 0,4 mm dick, also eine Linie. Das ist nur ein Schönheitsfehler. Dicker hieße mehr Abstand zwischen den Magneten und weniger Haltekraft im Dock.
- STL nicht drehen, sie liegen schon richtig.
- Orca meldet bei Cowl und Docks „floating regions“. Stützen trotzdem aus lassen. Schicht für Schicht nachgerechnet: Beim Cowl beginnen nur zwei Stellen von 0,2 mm² frei, je eine Schicht unter der Decke der Magnettasche. Bei den Docks sind es Brücken, dazu beim Dock mit hinterer Platte ein 0,1 mm schmaler Streifen.

## Wenn es nicht passt

| Beobachtung | Ändern |
|---|---|
| Magnete und Stopfen gehen zu streng | in HT 1 X-Y-Lochkompensation 0,05 mm und X-Y-Konturkompensation -0,05 mm (die Taschen sind teils offen), Teststück wiederholen |
| Magnete fallen durch | dieselben Werte mit umgekehrtem Vorzeichen, Teststück wiederholen |
| Schlitten klemmt | erst die Naht glätten, dann `Z-Spanner_Schlitten_mehr_Spiel` |
| Dock-Ecken heben sich | Platte reinigen, länger vorheizen, Tür nach dem Druck zu lassen (kein Rand, Wunsch vom 30.12.2026) |
| Unterseiten am Cowl hängen durch | Überhang-Lüfter auf 80 % |

Andere Werte: in `profile_erzeugen.py` ändern, ausführen, neu importieren.
