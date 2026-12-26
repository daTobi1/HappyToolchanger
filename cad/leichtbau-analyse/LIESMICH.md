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
