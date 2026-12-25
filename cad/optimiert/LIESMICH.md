# Optimierte Druckkopf-Teile

Noch nicht gedruckt und nicht am Drucker getestet. Erst an einem Kopf ausprobieren. Die Drucker in `cad/original` zeigen weiter den heutigen Stand.

![Druckkopf](Bild_Druckkopf.png)

![Mounts](Bild_Mounts.png)

![Cowl](Bild_Cowl.png)

## Teile

| Datei | Anzahl | Was ist neu |
|---|---|---|
| `Hotend_Mount_optimiert_T0` | 1 | 5-mm-Spacer integriert, geschlossene Hotend-Tasche mit Stufe und Feder, Hotend weiter vorne, Leitkeil für den Frontlüfter |
| `Hotend_Mount_optimiert_T1-T5` | je Kopf 1 | wie T0, Stufe und Feder für das andersherum eingebaute Hotend |
| `Orbiter_Mount_optimiert` | je Kopf 1, gleich für T0 bis T5 | 5-mm-Spacer integriert, Orbiter wandert mit nach vorne |
| `Cowl_optimiert_T0` bis `T5` | je 1 | Magnete nachträglich einrastbar, Luftkanäle wie heute |
| `Magnet_Sicherungen_1_Cowl` | 1 je Cowl | sechs Stopfen, sichern die Magnete |
| `Magnet_Teststueck` | 1 | nur zum Testen, wie fest die Magnete klemmen |

Die STL der Cowls und des Orbiter-Mounts liegen mit der Vorderseite auf dem Druckbett, die Hotend-Mounts mit der Oberseite. So wird die Hotend-Tasche ohne Stützen und maßhaltig gedruckt, außen sind Stützen nötig. `Druckkopf_optimiert_T0/T1` (STEP und SolidCraft, nur auf dem PC) zeigen den ganzen Kopf.

## Hotend-Aufnahme

![Nut und Stufe](Nut_und_Stufe.png)

- Die Tasche hat das Gegenstück zur Form des Hotend-Zapfens: oben die Querstufe (1,35 mm tief), an der Stirnseite eine Feder für die senkrechte Nut (4,3 mm breit, 0,5 mm tief). Spiel: Stufe 0,08 bis 0,12 mm, Feder seitlich 0,02 bis 0,08 mm. Die Maße stammen vom Kühlkörper-Modell in `Bambu_Mount`. Das Modell `Hotend v1` in `DragonBurner` hat nur die Stufe.
- Bei T0 ist das Hotend um 180° gedreht, deshalb gibt es zwei Ausführungen. Die falsche passt nicht auf das Hotend.
- Abstand Heizblock zu Eddy-Sensor: 3,5 mm an allen Köpfen (vorher 2,9 mm bei T0 und 2,4 mm bei T1 bis T5). Mehr geht mit dem 10 mm dicken 3010-Lüfter nicht, zwischen Kühlkörper und Lüfter bleiben 0,3 mm.
- Das Hotend liegt oben mit der ganzen Kühlkörper-Oberseite an, vorne und rechts in der Tasche. Drei Quetschrippen links drücken es gegen die rechte Wand.
- Die beiden Löcher für die Hotend-Schrauben sitzen 0,1 mm höher und weiter vorne als die Löcher im Hotend. Beim Anziehen wird das Hotend dadurch nach oben und vorne in die Anlage gezogen.
- Für die Hotend-Schrauben: 2x M3-Einschmelzgewinde (Loch 4,7 mm) und 2x M3x20. Die beiden kleinen Einlegeteile der alten Aufnahme entfallen.
- Orbiter und Filamentbohrung sitzen genau über dem Hotend.
- Düse gegenüber vorher: T0 0,6 mm und T1 bis T5 1,1 mm weiter vorne. **Danach Düsen-Offsets (Y) und Z neu einmessen.**
- Material: ABS oder ASA.

## Magnete im Cowl

![Magnete](Magnete_gesichert.png)

Alle acht Magnete (6x3 mm) werden nach dem Druck eingeschoben, ohne Druckpause und ohne Kleber. Jeder rastet hinter kleinen Nasen ein und bekommt zusätzlich eine Sicherung davor. Nach dem Zusammenbau kann keine Sicherung mehr heraus, der Magnet hat höchstens etwa 0,15 mm Spiel (gerechnet).

| Magnet | Einschieben | Sicherung | Was die Sicherung festhält |
|---|---|---|---|
| oben (2) | von hinten in das runde Loch | runder Stopfen `Magnet_Sicherung_oben`, schmales Ende zuerst | Hotend- und Orbiter-Mount |
| vorne unten, stehend (2) | von oben in den Schlitz | Stopfen `Magnet_Sicherung_vorn` (3,1 mm hoch), Rundung zum Magneten | 4010-Lüfter |
| vorne unten, liegend (2) | von der Innenseite nach außen | 1,75er Filament aus ABS, etwa 11 mm lang, von oben in die schräge Bohrung | 4010-Lüfter |
| hinten unten, liegend (2) | von hinten | Stopfen `Magnet_Sicherung_hinten` (1,4 mm hoch), Rundung zum Magneten | Backplate |

- Den Filamentstift bis zum Anschlag schieben und oben bündig abschneiden, sonst sitzt der 4010-Lüfter nicht auf.
- `Magnet_Sicherungen_1_Cowl.stl` enthält alle sechs Stopfen für einen Cowl. Sie klemmen über kleine Rippen.
- Zum Ausbauen der runden Stopfen eine M3-Schraube in das Loch drehen und ziehen.
- Der 4010-Lüfter fehlt im CAD-Modell. Dass er Stopfen und Stift abdeckt, ergibt sich aus der Auflagefläche im Cowl. Beim ersten Zusammenbau prüfen.
- Polung vor dem Einschieben prüfen.
- Zuerst `Magnet_Teststueck` drucken: drei Klemmweiten, 5,7 mm (1 Punkt), 5,8 mm (2 Punkte) und 5,9 mm (3 Punkte), dazu das runde Loch und die Stiftbohrung (1,95 mm). In die Schlitze passt der Stopfen `vorn`. Im Cowl steckt 5,8 mm. Zum Ändern `NECK` in `quellen/magnet.py` anpassen.
- Die stehenden Magnete vorne unten sitzen 0,4 bis 0,6 mm höher als bisher, damit zwischen den Taschen eine Wand bleibt.

## Frontlüfter und Heatbreak

![Leitkeil](Frontluefter_Teile.png)

![Strömung](Frontluefter_vorher_nachher.png)

- **Leitkeil** am Hotend-Mount: Der Kühlkörper ist auf einer Seite 5 mm schmaler als der Lüfter. Dort strömte ein Drittel der Luft ungenutzt vorbei. Der Keil schließt die Lücke und lenkt die Luft in die Rippen.
- Die Hotend-Kabel sind im Modell nicht enthalten. Vor dem Zusammenbau prüfen, ob sie am Keil frei liegen.

Strömungssimulation (OpenFOAM, ganzer Kopf T1 bis T5, stationär). Lüfterkennlinie 3010 angenommen: 4,6 CFM frei blasend (Sunon MF3010V2), 35 Pa Druck (Schätzung). Im Bild und in der Tabelle saß der Keil noch am Cowl statt am Mount. Eine Rechnung mit Keil am Mount und einem Trennblech ergab die gleiche Wärmeabgabe (0,29 W/K).

| | ohne | mit Keil |
|---|---|---|
| Luft durch die Kühlrippen | 0,24 l/s | 0,34 l/s |
| Luft, die seitlich am Kühlkörper vorbeigeht | 0,22 l/s | unter 0,01 l/s |
| Wärmeabgabe des Kühlkörpers | 0,24 W/K | 0,29 W/K |
| Luftgeschwindigkeit am Heizblock | 0,9 m/s | 0,9 m/s |
| rund um die Düsenspitze | 0,2 m/s | 0,4 m/s |

## Wärme: was aus ABS geht und was nicht

![Hitze](Simulation_Hitze.png)

Modell: Strahlung vom Heizblock, warme Luft aus der Strömungsrechnung, beim Blech auch Wärmeleitung. Düse 270 °C, Bauraum 60 °C, Bauteillüfter aus. Oberfläche mit Silikonsocke mit 225 °C geschätzt. Das Modell rechnet eher zu heiß, wichtig ist der Vergleich mit dem heutigen Cowl. ABS wird ab etwa 105 °C weich.

| Stelle | mit Socke | ohne Socke |
|---|---|---|
| Heutiger Cowl, Innenseite neben dem Heizblock | 140 °C | 164 °C |
| Verlängerte Luftlippen (Abstand 3 mm) | 171 °C | 204 °C |
| Kürzere Luftlippen (Abstand 5,5 mm) | 149 °C | 175 °C |
| Trennblech unter dem Frontlüfter | 101 °C | 115 °C |
| Hotend-Mount mit Leitkeil, heißeste Stelle | 96 °C | 106 °C |

- **Trennblech verworfen:** aus ABS zu nah an der Erweichung.
- **Verlängerte Luftkanäle verworfen:** zu heiß. Die kürzeren Varianten brachten mehr Luft rund um die Düse (6,8 statt 5,4 m/s), aber nur halb so viel vorne am Überhang (2,8 statt 6,0 m/s) und deutlich mehr Wind am Heizblock (5,4 statt 0,9 m/s).
![Bauteilkühlung](Simulation_Bauteilkuehlung.png)

- Die Cowls behalten deshalb die heutigen Luftkanäle. Immer mit Silikonsocke drucken.

Gedruckt und gemessen ist nichts davon.
