# Optimierte Druckkopf-Teile

Noch nicht gedruckt und nicht am Drucker getestet. Erst an einem Kopf ausprobieren. Die Drucker in `cad/original` zeigen weiter den heutigen Stand.

![Bauteile](Bauteile_optimiert.png)

## Teile

| Datei | Anzahl | Was ist neu |
|---|---|---|
| `Hotend_Mount_optimiert_T0` | 1 | 5-mm-Spacer integriert, geschlossene Hotend-Tasche mit Stufe und Feder, Hotend weiter vorne |
| `Hotend_Mount_optimiert_T1-T5` | je Kopf 1 | wie T0, Stufe und Feder für das andersherum eingebaute Hotend |
| `Orbiter_Mount_optimiert` | je Kopf 1, gleich für T0 bis T5 | 5-mm-Spacer integriert, Orbiter wandert mit nach vorne |
| `Cowl_optimiert_T0` bis `T5` | je 1 | Luftkanäle bis kurz vor die Düse verlängert, größerer Winkel nach unten |

Die STL liegen mit der Vorderseite auf dem Druckbett, die Hotend-Mounts mit der Oberseite. So wird die Hotend-Tasche ohne Stützen und maßhaltig gedruckt, außen sind Stützen nötig. `Druckkopf_optimiert_T0/T1` (STEP und SolidCraft, nur auf dem PC) zeigen den ganzen Kopf.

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

## Bauteilkühlung

![Vorher und nachher](Kuehlung_vorher_nachher.png)

Strömungssimulation (OpenFOAM, halber Kopf, stationär, Düse über einer Bauteilkante). Lüfterkennlinie 4010 angenommen: 3,62 CFM frei blasend (Herstellerangabe Gdstime 9500 U/min), 120 Pa Druck (Schätzung).

| Luftgeschwindigkeit im Mittel | heute | neu |
|---|---|---|
| direkt um die Düsenspitze (1 bis 4 mm) | 5,2 m/s | 6,4 m/s |
| Oberfläche rundum (bis 8 mm) | 4,8 m/s | 5,8 m/s |
| Seitenflächen, bis 3 mm unter der Kante | 2,5 m/s | 3,8 m/s |
| Vorderseite, 0,3 mm vor der Wand, Mitte | 3,3 m/s | 1,7 m/s |
| Heizblock seitlich | 0,9 m/s | 4,6 m/s |

- Nachteile: An der Vorderseite treffen sich die beiden Luftströme, direkt an der Wand ist es dort langsamer. Am Heizblock kommt mehr Luft an: Silikonsocke nötig, PID mit laufendem Bauteillüfter neu einstellen.
- Die Werte schwanken in der Simulation um etwa 5 bis 10 %. Gemessen ist nichts.
- Der Druck der 4010-Lüfter begrenzt: Heute und neu kommt nur etwa ein Drittel der freien Luftmenge durch. Die Version mit 12000 U/min bringt laut Hersteller 4,17 statt 3,62 CFM.
