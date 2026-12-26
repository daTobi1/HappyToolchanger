# Optimierung v1: Druckkopf-Teile

Stand vom 26. Dezember 2026. Noch nicht gedruckt und nicht am Drucker getestet. Erst an einem Kopf ausprobieren. Die Drucker in `cad/original` zeigen weiter den heutigen Stand.

> **Berichtigung vom 26. Dezember 2026:** In den Kühltabellen unten steht „heute“ für das heutige Cowl mit dem Hotend in der Lage der *neuen* Mounts. Nachgerechnet mit den heutigen Mounts in ihrer heutigen Lage sind die Vergleichswerte andere: Hotend-Kühlkörper heute 0,32 statt 0,24 W/K, Überhang vorne 13,0 und direkt an der Düse 11,0, hinten 7,6 und 8,0 kW/m². v1 kühlt also hinten deutlich besser, vorne etwa wie heute, und das Hotend rund 9 % schwächer. Vergleich mit v2: `../optimierung-v2/LIESMICH.md`.

![Druckkopf](Bild_Druckkopf.png)

![Mounts](Bild_Mounts.png)

![Cowl](Bild_Cowl.png)

## Teile

| Datei | Anzahl | Was ist neu |
|---|---|---|
| `Hotend_Mount_optimiert_T0` | 1 | 5-mm-Spacer integriert, geschlossene Hotend-Tasche mit Stufe und Feder, Hotend weiter vorne, Leitkeil für den Frontlüfter, schmalere Nut passend zu den Schienen des neuen Cowls |
| `Hotend_Mount_optimiert_T1-T5` | je Kopf 1 | wie T0, Stufe und Feder für das andersherum eingebaute Hotend |
| `Orbiter_Mount_optimiert` | je Kopf 1, gleich für T0 bis T5 | 5-mm-Spacer integriert, Orbiter wandert mit nach vorne |
| `Cowl_optimiert_T0` bis `T5` | je 1 | geschlossene Front aus einem Stück, Frontlüfter kommt von hinten hinein, Ringkanal um die Düse, Magnete nachträglich einrastbar |
| `Magnet_Sicherungen_1_Cowl` | 1 je Cowl | acht Stopfen, sichern die Magnete |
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

Alle acht Magnete (6x3 mm) werden nach dem Druck eingeschoben, ohne Druckpause und ohne Kleber. Jeder rastet hinter kleinen Nasen ein und bekommt zusätzlich eine Sicherung davor. Sechs Stopfen sind nach dem Zusammenbau von anderen Teilen verdeckt und können nicht heraus, die zwei äußeren rasten ein. Der Magnet hat höchstens etwa 0,15 mm Spiel (gerechnet).

| Magnet | Einschieben | Sicherung | Was die Sicherung festhält |
|---|---|---|---|
| oben (2) | von hinten in das runde Loch | runder Stopfen `Magnet_Sicherung_oben`, schmales Ende zuerst | Hotend- und Orbiter-Mount |
| vorne unten, stehend (2) | von oben in den Schlitz | Stopfen `Magnet_Sicherung_vorn` (3,1 mm hoch), Rundung zum Magneten | 4010-Lüfter |
| vorne unten, liegend (2) | von außen nach innen | Stopfen `Magnet_Sicherung_liegend` (rechts und links gespiegelt), Rundung zum Magneten, bis er bündig einrastet | Rastnase im Stopfen |
| hinten unten, liegend (2) | von hinten | Stopfen `Magnet_Sicherung_hinten` (1,4 mm hoch), Rundung zum Magneten | Backplate |

- Von außen ist nach dem Zusammenbau kein Magnet mehr zu sehen. Nur die beiden liegenden vorderen Stopfen liegen außen. Sie schließen bündig mit der schrägen Seitenfläche ab, sichtbar bleibt eine feine Fuge. In der Farbe des Cowls drucken. Sie halten nur über Rastnase und Klemmung.
- `Magnet_Sicherungen_1_Cowl.stl` enthält alle acht Stopfen für einen Cowl. Sie klemmen über kleine Rippen.
- Zum Ausbauen der runden Stopfen eine M3-Schraube in das Loch drehen und ziehen.
- Der 4010-Lüfter fehlt im CAD-Modell. Dass er die Stopfen `vorn` abdeckt, ergibt sich aus der Auflagefläche im Cowl. Beim ersten Zusammenbau prüfen.
- Polung vor dem Einschieben prüfen.
- Zuerst `Magnet_Teststueck` drucken: drei Klemmweiten, 5,7 mm (1 Punkt), 5,8 mm (2 Punkte) und 5,9 mm (3 Punkte), dazu das runde Loch. In die Schlitze passt der Stopfen `vorn`. Im Cowl steckt 5,8 mm. Zum Ändern `NECK` in `quellen/magnet.py` anpassen.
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
- Die Lippen der neuen Cowls sitzen deshalb so weit vom Heizblock weg wie heute, der Cowl wird rechnerisch gleich warm (139 statt 140 °C). Immer mit Silikonsocke drucken.

## Geschlossene Front, Lüfter von hinten

Die Front ist ein Stück mit rundem Loch. Es gibt keine Blende und keine Fugen, auch der Schlitz über dem Ringkanal ist zu.

Einbau, bevor Hotend und Mount ins Cowl kommen:

1. Kabel nach hinten legen, Lüfter von hinten gerade auf den beiden unteren Leisten nach vorne schieben, bis er seitlich hinter den zwei Nasen einrastet. Vier kleine Quetschrippen halten ihn gegen Klappern.
2. Hotend mit Mount wie bisher von hinten einschieben. Der Mount steht dann hinter dem Lüfter, er kann nicht mehr heraus.

Zum Ausbauen Hotend und Mount herausnehmen und den Lüfter nach hinten ziehen.

- **Von oben** geht der Lüfter nicht hinein: Dort sitzen die Rohre der beiden Schrauben, die Cowl und Mounts halten.
- Damit der 30 mm breite Lüfter durchpasst, sind die Seitenwände innen gerade statt eingezogen, die unteren Schienen entfallen und die oberen sind 1,3 statt 3,2 mm dick. Der Lüfter sitzt 0,3 mm tiefer als bisher.
- Der neue Hotend-Mount passt nur zu diesem Cowl, nicht zum alten.
- Kollisionen und Einschubweg sind im CAD für T0 und T1 geprüft. Das Lüfterkabel ist im Modell nicht enthalten.
- Druck: Vorderseite auf dem Druckbett. Die Überhangfläche ist kleiner als beim heutigen Cowl.

Vergleich (gerechnet, T1):

| | heute | Version mit Blende | geschlossene Front |
|---|---|---|---|
| Teile je Cowl ohne Stopfen | 1 | 2 | 1 |
| Gewicht, ABS voll gedruckt | 17,5 g | 18,7 g | 17,7 g |
| Eigenfrequenz mit beiden 4010-Lüftern | 542 Hz | 603 Hz ohne Blende | 682 Hz |
| Verschiebung bei 10 N seitlich, vorne unten | 0,053 mm | 0,035 mm ohne Blende | 0,031 mm |
| Wärmeabgabe Hotend-Kühlkörper | 0,24 W/K | 0,29 W/K | 0,29 W/K |
| Luft neben dem Heizblock (nur Frontlüfter) | 1,1 m/s | 1,1 m/s | 1,1 m/s |

Die Eigenfrequenzen gelten für das Cowl allein, oben am Mount und hinten unten an der Backplate verschraubt, mit angenommenen 22 g je 4010-Lüfter. Sie liegen in allen Fällen weit über dem Bereich, den der Drucker anregt. Das Cowl ist also nicht die Ursache für Schwingungen, eher das Spiel an Pins und Hülsen.

## Tiefster Punkt

| | Höhe über der Düsenspitze |
|---|---|
| Eddy-Gehäuse (CAD, am Drucker gemessen ca. 1,5 mm) | 1,5 mm |
| Backplate-Füße | 1,45 mm |
| Cowl | 1,7 mm |

Die Düsenspitze ist der tiefste Punkt. Das gilt mit der ersten Version der Backplate mit Eddy-Halter, wie sie am Drucker verbaut ist (Messung und Foto). **Die Backplate `eddy V2` nicht drucken:** Ihre beiden Eddy-Löcher sitzen 1,5 mm tiefer, damit läge das Eddy-Gehäuse auf Höhe der Düsenspitze. Sonst sind beide Versionen gleich. Die Druckkopf-Modelle hier enthalten die erste Version, die kompletten Drucker in `cad/original` noch die V2.

## Bauteilkühlung

![Kühlwirkung](Simulation_Kuehlwirkung.png)

![Luftströmung](Simulation_Bauteilkuehlung.png)

Der Kanal ist hinten geschlossen, damit die Luft nicht mehr auf den Eddy bläst. Ein Teil der Luft läuft durch den Ringkanal vorne um die Düse und tritt dort aus einem Schlitz aus.

Verglichen wird die Wärme, die die Luft dem Bauteil abnimmt, nicht nur die Luftgeschwindigkeit. Simulation (OpenFOAM, stationär, feines Netz, zwei 4010-Radiallüfter mit angenommenen 120 Pa und 1,71 l/s je Lüfter, Bauteil 150 °C, Luft 60 °C, Heizblock 225 °C), Werte in kW/m²:

| Stelle | heute | nur neue Leitstege | mit Ringkanal (gebaut) |
|---|---|---|---|
| Überhang nach vorne, bis 8 mm neben der Düse | 10,0 | 15,9 | 12,8 |
| Überhang nach vorne, direkt an der Düse | 8,3 | 14,5 | 10,5 |
| Überhang nach hinten, bis 8 mm neben der Düse | 9,1 | 10,9 | 15,8 |
| Überhang nach hinten, direkt an der Düse | 10,6 | 5,6 | 14,7 |
| Oberfläche bis 5 mm um die Düse, Überhang vorne / hinten | 11,1 / 10,7 | 13,9 / 9,3 | 14,0 / 14,2 |
| Luft am Heizblock seitlich | 0,8 m/s | 2,0 m/s | 1,3 m/s |

- Nur mit den Leitstegen bleibt hinten direkt an der Düse ein Loch. Mit dem Ringkanal ist jede dieser Stellen besser als heute.
- Ein kürzerer Ringkanal (Fangkante y = -43,4 statt -39,2) kühlt vorne stärker (16,2), hinten direkt an der Düse aber etwas schlechter als heute (10,2). Verworfen.
- Überhang zur Seite (heute / neu, eigenes Rechennetz, nicht mit der Tabelle vergleichbar): Kante 14,5 / 15,5, direkt an der Düse 15,6 / 14,6, Oberfläche bis 5 mm um die Düse 10,0 / 13,6 kW/m². Die Seite war schon heute gut gekühlt und bleibt es. Direkt an der Düse ist es dort rund 6 % weniger, und am Heizblock vorbei strömt in diesem Fall mehr Luft (2,2 statt 0,8 m/s). Deshalb Silikonsocke und neues PID.
- Die absoluten Werte hängen stark vom Rechennetz ab (grobes Netz rund ein Drittel niedriger). Aussagekräftig ist nur der Vergleich.
- Der Ringkanal wird im selben Hitzemodell höchstens 103 °C warm, das heutige Cowl 163 °C (das Modell rechnet zu heiß). Abstand zum Hotend 4,6 mm. Mit Silikonsocke drucken und danach PID bei laufendem Bauteillüfter neu einmessen.
- In der Tabelle war die Front noch offen. Mit geschlossener Front: vorne 12,8 und direkt an der Düse 10,1, hinten 15,4 und 14,8. Drei weitere Kanalformen (Schlitz näher an der Düse, schräg nach unten gerichtet, kürzerer Kanal) waren insgesamt nicht besser.
- Größere Öffnungen und eine andere Düsenhöhe brachten nichts und wurden verworfen.

Gedruckt und gemessen ist nichts davon.
