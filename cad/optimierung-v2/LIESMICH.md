# Optimierung v2: neues Cowl für die heutigen Mounts

Stand vom 26. Dezember 2026. Alle Werte sind gerechnet. Noch nicht gedruckt und nicht am Drucker getestet, erst an einem Kopf ausprobieren.

![Cowl v2](Bild_Cowl_v2.png)

Geschlossene Front, Frontlüfter von hinten und Ringkanal um die Düse wie bei `optimierung-v1`. Hotend-Mount, Orbiter-Mount, 5-mm-Spacer, Hotend und Backplate bleiben, wie sie heute am Drucker sind. Neu gedruckt werden nur das Cowl und die Magnet-Stopfen.

| Datei | Anzahl |
|---|---|
| `Cowl_v2_T0` bis `T5` | je Kopf 1 |
| `Magnet_Sicherungen_1_Cowl` | je Cowl 1 (acht Stopfen, wie bei v1) |
| `Magnet_Teststueck` | 1, zum Testen der Klemmweite |

Die Cowls liegen mit der Vorderseite auf dem Druckbett. Material ABS oder ASA. `Druckkopf_v2_T0/T1` (STEP und SolidCraft, nur auf dem PC) zeigen den ganzen Kopf. Magnete und Stopfen: siehe `../optimierung-v1/LIESMICH.md`.

## Unterschied zum Cowl v1

- Mit den heutigen Mounts sitzt die Düse weiter hinten als bei v1: T0 0,6 mm, T1 bis T5 1,1 mm. Der Ringkanal ist um genau dieses Maß nach hinten gerückt, der Abstand zum Heizblock bleibt 4,6 mm.
- **Cowls von v1 und v2 nicht mischen:** v1 gehört zu den neuen Mounts, v2 zu den heutigen.

## Einbau

1. Lüfter von hinten gerade einschieben, bis er hinter den zwei Nasen einrastet.
2. Hotend mit dem heutigen Mount von hinten einschieben wie bisher.

- Einschubweg und Kollisionen sind im CAD für T0 und T1 geprüft. Das Lüfterkabel ist im Modell nicht enthalten.
- Die oberen Schienen sind dünner (1,3 statt 3,2 mm), damit der Lüfter durchpasst. Der Mount liegt oben auf wie heute. Nach oben hat er in der Schiene rund 2 mm Luft, bis die beiden Schrauben von vorne angezogen sind.
- Die Düse sitzt im CAD an derselben Stelle wie heute. Offsets und Z nach dem Umbau trotzdem kontrollieren.

## Vergleich (gerechnet, T1)

| | heute | v1 (neue Mounts) | v2 (heutige Mounts) |
|---|---|---|---|
| Gewicht Cowl, ABS voll | 17,5 g | 17,7 g | 17,7 g |
| Eigenfrequenz mit beiden 4010-Lüftern | 542 Hz | 682 Hz | 692 Hz |
| Verschiebung bei 10 N seitlich, vorne unten | 0,053 mm | 0,031 mm | 0,029 mm |
| Wärmeabgabe Hotend-Kühlkörper | 0,32 W/K | 0,29 W/K | 0,32 W/K |
| Luft neben dem Heizblock (nur Frontlüfter) | 1,4 m/s | 1,1 m/s | 1,4 m/s |
| Überhang vorne, bis 8 mm neben der Düse (kW/m²) | 13,0 | 12,8 | 14,5 |
| Überhang vorne, direkt an der Düse | 11,0 | 10,1 | 14,6 |
| Überhang hinten, bis 8 mm neben der Düse | 7,6 | 15,4 | 15,6 |
| Überhang hinten, direkt an der Düse | 8,0 | 14,8 | 13,8 |
| Oberfläche bis 5 mm um die Düse, Überhang vorne / hinten | 12,8 / 13,7 | 15,4 / 13,3 | 15,8 / 12,8 |

- Spalte „heute“: heutiges Cowl, heutige Mounts, Hotend in der heutigen Lage.
- Der Überhang zur Seite ist nur für v1 gerechnet, T0 bei der Kühlung gar nicht.
- Die Düse bleibt der tiefste Punkt: Backplate-Füße 1,45 mm, Eddy 1,5 mm und Cowl 1,7 mm darüber.
- Abstand Heizblock zu Eddy bleibt wie heute (T0 2,9 mm, T1 bis T5 2,4 mm). Bei v1 sind es 3,5 mm.
- Immer mit Silikonsocke drucken, PID bei laufendem Bauteillüfter neu einmessen.
- **Luftleiteinsatz verworfen:** Ein kleines Teil neben den Kühlrippen (`quellen/einsatz.py`) brächte 7 % mehr Hotend-Kühlung, aber auch etwas mehr Luft am Heizblock. Das lohnt kein weiteres Teil.
