# Prüfung der Leitbleche im Cowl

Stand vom 30. Dezember 2026, gerechnet am `Cowl_v3_T1` (Kanäle wie v2). Nichts davon ist gemessen, am Cowl wurde nichts geändert.

![Vergleich](Leitbleche_Vergleich.png)

**Ergebnis:** Die vier vorderen Leitbleche bringen der Kühlung nichts Messbares. Sie verengen den Schlitz um 16 %, bremsen die Luft insgesamt aber kaum. Ihr Nutzen ist nur das Stützen der Schlitzkante beim Druck. Eine 45-Grad-Schräge an dieser Kante kann das übernehmen.

| | wie gebaut | ohne vordere Bleche | ohne vordere Bleche, Kante 45 Grad | zusätzlich ohne vorderen Leitsteg | vordere Bleche, ohne beide Leitstege |
|---|---|---|---|---|---|
| Luft aus dem Schlitz je Seite (l/s) | 0,071 | 0,074 | 0,074 | 0,077 | 0,077 |
| Druckverlust bei gleicher Luftmenge | 100 % | 98 % | 98 % | 94 % | 96 % |
| Luft dicht über dem Bauteil, bis 5 mm um die Düse, vorne / hinten (m/s) | 5,5 / 5,4 | 5,4 / 5,4 | 5,3 / 5,4 | 5,3 / 5,3 | 5,7 / 5,4 |

Die Schlitzmenge schwankt im Lauf um rund 3 %. Unterschiede dieser Größe zählen nicht.

## Druck (Schichten 0,2 mm, Vorderseite auf dem Bett)

- Wie gebaut: Jedes vordere Blech beginnt in 3 mm Höhe als freie Brücke, 0,8 mm breit und rund 4 mm lang.
- Bleche ersatzlos weg: Die obere Schlitzkante hängt auf 20 mm Länge rund 1 mm frei über.
- Kante mit 45 Grad: Dieser Überhang entfällt. Es bleibt eine kurze Brücke an beiden Schlitzenden, die es heute auch gibt.
- Ohne die seitlichen Leitstege ist der Druck nicht geprüft.

## Grenzen der Rechnung

Eigenes Gitter-Boltzmann-Programm (`quellen/stroemung.rs`) mit 0,25 mm Raster, halber Kopf mit Symmetrie. Hotend und Eddy sind vereinfacht, das Bauteil ist eine ebene Platte 20 x 20 mm. Lüfterkennlinie wie bei v1 angenommen (120 Pa, 1,71 l/s). Überhänge und Wärmeübergang sind nicht gerechnet. Der Vergleich zählt, nicht der Absolutwert.
