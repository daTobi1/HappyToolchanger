# Leichtbau am Druckkopf: Analyse (26.12.)

Frage: Wo lässt sich am Druckkopf Gewicht sparen, ohne Funktion, Stabilität und Steifigkeit zu verlieren?
Alles hier ist am CAD-Modell gerechnet, nichts gedruckt oder gewogen.

## Gewicht der gedruckten Teile (ABS, 4 Wände, 40 % Füllung)

| Teil | voll | gedruckt etwa | Anteil Füllung am Volumen |
|---|---|---|---|
| Backplate mit Eddy-Aufnahme | 25,6 g | 20,9 g | 29 % |
| Cowl v2 | 17,8 g | 16,7 g | 6 % |
| Hotend-Mount | 16,9 g | 13,1 g | etwa 45 % |
| Orbiter-Mount (Platte) | 6,8 g | 6,0 g | gering |
| Spacer 5 mm | 4,0 g | 3,7 g | 16 % |
| SHT36-Halter | 7,4 g | 6,9 g | 15 % |
| SHT36-Käfig | 5,4 g | 5,7 g | 0 % |
| Abstandshalter SHT36 | 1,0 g | 1,0 g | 0 % |
| Summe | | etwa 74 g | |

Die Stahlteile am Kopf (Zapfen, Magnete, Schrauben) wiegen laut Modell etwa 23 g, davon die zwei langen M3-Schrauben durch Cowl und Mount zusammen etwa 5,4 g.

## Steifigkeit (Vergleichsrechnung)

Backplate, Spacer, Mount und Cowl als verklebter Verbund, an den drei Zapfen gehalten, Kraft an der Düsenspitze und am Extruder. Raster 1,25 mm, daher nur als Vergleich zu lesen, nicht als absolute Werte.

- Die Backplate nimmt 69 % der Verformungsenergie auf, der Mount 17 %, der Spacer 6 %, das Cowl 8 %.
- Die Backplate ist also das weichste Glied. Dort Material wegzunehmen kostet direkt Steifigkeit.
- Der Mount-Block ist innen kaum belastet (Bilder `Belastung_Schnitte_*.png`).

## Versuch: Taschen im Hotend-Mount

Von oben (verdeckt durch die Orbiter-Platte) alle Taschen, die bei 2 mm Restwand möglich sind (`Mount_moegliche_Taschen.png`), zusammen 3,5 cm³.

| | gedruckt 40 % | 25 % | 15 % | Düse 10 N x / y |
|---|---|---|---|---|
| Mount heute | 13,1 g | 12,1 g | 11,5 g | 0,052 / 0,064 mm |
| Mount mit Taschen | 12,1 g | 11,9 g | 11,7 g | 0,054 / 0,067 mm |

Ergebnis: Taschen sparen gedruckt nur etwa 1 g, weil jede Tasche neue Wände braucht, und machen die Düse 4 % weicher. Weniger Füllung im unveränderten Teil bringt dasselbe ohne neue Geometrie. Die Taschen-Version wurde deshalb nicht als Bauteil gespeichert.

## Fazit

- Die gedruckten Teile bestehen schon überwiegend aus Wand. Über Formen und Taschen sind am ganzen Kopf nur etwa 2 bis 4 g zu holen.
- Füllung 25 % statt 40 % bei Mount und Backplate: zusammen etwa 2 g, Steifigkeit dabei nicht nachgerechnet.
- Größere Hebel liegen außerhalb der Druckteile: Extruder, Hotend, Lüfter, Platine und die Stahlteile.

## Leichterer SHT36-Halter (`SHT36_Halter_leicht.stl/.step`)

Der Halter (Platte hinter dem Extruder-Motor, trägt Platine, Käfig und die obere Lasche) wiegt gedruckt 6,9 g. Er ist ein 9 mm breiter Halbring mit einer 8 mm breiten Sehne zwischen den beiden Schraubaugen.

Änderung: Die Sehne ist auf einen 3,2 mm breiten Steg am unteren Rand verkleinert. Alle Anschlüsse (Schraubaugen, Platinenaugen, Lasche, Dicke) sind unverändert, es wurde nur Material entfernt. Dadurch gibt es keine neuen Kollisionen, und der Druck bleibt wie bisher flach auf der Vorderseite.

| | gedruckt | Lasche 10 N x / y / z | Platinenaugen 10 N x / y / z |
|---|---|---|---|
| heute | 6,9 g | 0,224 / 1,071 / 0,135 mm | 0,113 / 0,044 / 0,198 mm |
| leicht | 5,9 g | 0,240 / 1,087 / 0,140 mm | 0,126 / 0,048 / 0,202 mm |

Gerechnet mit den beiden Abstandshaltern, vorne eingespannt. Der leichte Halter spart 1,0 g und ist je nach Richtung 2 bis 12 % weicher.

Verworfene Varianten: Sehne ganz weg und Bogen 2 mm schmaler spart 2,1 g, die Platinenaugen werden seitlich aber 66 % weicher. Versteifungsrippen nach hinten wurden nicht eingebaut, weil die Platine und ihre Bauteile nicht im Modell sind und der Platz dort unbekannt ist.

## Druckeinstellungen durchgerechnet

Verbund aus Backplate, Hotend-Mount mit Orbiter-Platte, Spacer und Cowl. Wände voll gerechnet (0,45 mm je Wand), Kern mit Füllgrad. Annahme für die Kernsteifigkeit: E mal Füllgrad im Quadrat (Gyroid, nicht gemessen). Deckel und Böden sind wie Wände behandelt. Verschiebung der Düsenspitze bei 10 N, kleiner ist steifer.

### Alle Teile gleich

| Wände | Füllung | Gewicht | Düse x | Düse y | Düse z | Eigenfrequenz 2 / 3 |
|---|---|---|---|---|---|---|
| 4 | 40 % (heute) | 59,0 g | 0,067 | 0,080 | 0,019 | 178 / 218 Hz |
| 4 | 25 % | 56,1 g | 0,073 | 0,087 | 0,020 | 174 / 210 Hz |
| 4 | 15 % | 54,0 g | 0,078 | 0,094 | 0,021 | 170 / 205 Hz |
| 3 | 40 % | 55,1 g | 0,075 | 0,089 | 0,021 | 170 / 208 Hz |
| 3 | 25 % | 51,0 g | 0,085 | 0,100 | 0,023 | 163 / 199 Hz |
| 3 | 15 % | 48,4 g | 0,094 | 0,111 | 0,024 | 158 / 192 Hz |
| 2 | 40 % | 46,3 g | 0,108 | 0,125 | 0,030 | 143 / 177 Hz |
| 2 | 25 % | 40,1 g | 0,139 | 0,159 | 0,038 | 132 / 160 Hz |
| 2 | 15 % | 35,9 g | 0,172 | 0,196 | 0,045 | 131 / 149 Hz (erste 119 Hz) |
| voll | 100 % | 71,4 g | 0,052 | 0,064 | 0,016 | 193 / 241 Hz |

Die erste Eigenfrequenz liegt sonst immer bei etwa 130 Hz und hängt kaum von den Einstellungen ab.

### Je Teil getrennt

| Backplate | Mount | Spacer | Cowl | Gewicht | Düse x / y / z |
|---|---|---|---|---|---|
| 4 W, 40 % | 2 W, 15 % | 4 W, 40 % | 4 W, 40 % | 50,6 g | 0,103 / 0,120 / 0,021 |
| voll | 2 W, 15 % | 4 W, 40 % | 4 W, 40 % | 55,6 g | 0,094 / 0,113 / 0,019 |
| 6 W, 40 % | 2 W, 15 %, mit Taschen | 4 W, 40 % | 4 W, 40 % | 54,4 g | 0,087 / 0,106 / 0,019 |
| 6 W, 40 % | 2 W, 15 % | 2 W, 40 % | 2 W, 40 % | 49,8 g | 0,102 / 0,120 / 0,020 |
| 6 W, 60 % | 3 W, 25 % | 4 W, 40 % | 3 W, 40 % | 58,7 g | 0,067 / 0,082 / 0,017 |

### Ergebnis

- Gewicht und Steifigkeit hängen fast direkt zusammen. Jede Einstellung, die Gewicht spart, macht die Düse weicher: 3 g weniger kosten etwa 9 %, 8 g weniger etwa 27 %.
- Der Mount ist für die Düse wichtiger als die Energieverteilung oben vermuten ließ: Mount mit 2 Wänden und 15 % macht die Düse über 50 % weicher, auch wenn die Backplate voll gedruckt wird.
- Material umverteilen (Backplate fester, Mount und Cowl leichter) kommt bei gleicher Steifigkeit auf 58,7 g statt 59,0 g, also praktisch kein Gewinn.
- Taschen im Mount bringen auch mit dünnen Wänden nichts: das Teil wird durch die zusätzlichen Wände schwerer (10,4 g statt 9,4 g).
- Die heutige Einstellung (4 Wände, 40 %) ist damit schon ein guter Punkt. Gewicht sparen ohne Steifigkeitsverlust geht über Einstellungen und Taschen nicht.
- Einziger rechnerischer Hebel bei gleicher Form wäre ein steiferes Material (zum Beispiel faserverstärktes ABS oder ASA). Mit 1,5-fachem E-Modul wären 3 Wände und 25 % (etwa 51 g) steifer als heute. Das ist nur überschlagen, Dichte, Schichthaftung und Temperaturfestigkeit sind nicht geprüft.
