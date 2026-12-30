# Prüfung der Leitbleche im Cowl

Stand vom 31. Dezember 2026, gerechnet am `Cowl_v3_T1`. Nichts davon ist gemessen.

**Umgesetzt:** Seit Commit d5d46e3f haben die Cowls v3 T0 bis T5 keine Leitbleche und keine Leitstege mehr, die Schlitzkante hat innen 45 Grad. Die erste Tabelle und das Bild zeigen die Voruntersuchung an der alten Form ("wie gebaut"), der Abschnitt "Fahrtrichtungen" vergleicht alt und neu.

![Vergleich](Leitbleche_Vergleich.png)

**Ergebnis:** Die vier vorderen Leitbleche bringen der Kühlung nichts Messbares. Sie verengen den Schlitz um 16 %, bremsen die Luft insgesamt aber kaum. Ihr Nutzen ist nur das Stützen der Schlitzkante beim Druck. Eine 45-Grad-Schräge an dieser Kante kann das übernehmen.

| | wie gebaut | ohne vordere Bleche | ohne vordere Bleche, Kante 45 Grad | zusätzlich ohne vorderen Leitsteg | vordere Bleche, ohne beide Leitstege |
|---|---|---|---|---|---|
| Luft aus dem Schlitz je Seite (l/s) | 0,071 | 0,074 | 0,074 | 0,077 | 0,077 |
| Druckverlust bei gleicher Luftmenge | 100 % | 98 % | 98 % | 94 % | 96 % |
| Luft dicht über dem Bauteil, bis 5 mm um die Düse, vorne / hinten (m/s) | 5,5 / 5,4 | 5,4 / 5,4 | 5,3 / 5,4 | 5,3 / 5,3 | 5,7 / 5,4 |

Die Schlitzmenge schwankt im Lauf um rund 3 %. Unterschiede dieser Größe zählen nicht.

## Fahrtrichtungen, alte und neue Form

Ganzer Kopf ohne Symmetrie, Fahrt mit rund 500 mm/s über dem Bauteil. Luftgeschwindigkeit relativ zum Bauteil, 0,15 bis 0,4 mm darüber, bis 5 mm um die Düse, in m/s:

| Fahrt | Form | vorne | hinten | rechts | links | Mittel |
|---|---|---|---|---|---|---|
| Stand | alt | 5,8 | 5,8 | 5,0 | 5,1 | 5,4 |
| | neu | 5,9 | 5,8 | 5,2 | 5,3 | 5,5 |
| nach vorne | alt | 6,0 | 5,3 | 5,0 | 5,1 | 5,4 |
| | neu | 6,1 | 5,2 | 5,2 | 5,2 | 5,4 |
| nach hinten | alt | 5,5 | 6,0 | 5,1 | 5,0 | 5,4 |
| | neu | 5,4 | 6,1 | 5,3 | 5,4 | 5,5 |
| nach rechts | alt | 5,7 | 5,8 | 4,3 | 5,7 | 5,4 |
| | neu | 6,0 | 5,8 | 4,3 | 5,8 | 5,5 |

- Aus dem Schlitz kommen je Seite 0,081 statt 0,071 l/s, rund 14 % mehr, bei jeder Fahrtrichtung. Der Druckverlust ist rund 7 % kleiner.
- Am Bauteil direkt um die Düse ändert das fast nichts, die Unterschiede liegen in der Schwankung der Rechnung.
- Die Fahrt verschiebt die Luft um bis zu 0,9 m/s je Seite, bei alter und neuer Form gleich. Am schwächsten ist mit 4,3 m/s die Seite, in die der Kopf seitlich fährt. Nach links gilt dasselbe gespiegelt, das ist nicht eigens gerechnet.

## Druck (Schichten 0,2 mm, Vorderseite auf dem Bett)

- Wie gebaut: Jedes vordere Blech beginnt in 3 mm Höhe als freie Brücke, 0,8 mm breit und rund 4 mm lang.
- Bleche ersatzlos weg: Die obere Schlitzkante hängt auf 20 mm Länge rund 1 mm frei über.
- Kante mit 45 Grad: Dieser Überhang entfällt. Es bleibt eine kurze Brücke an beiden Schlitzenden, die es heute auch gibt.
- Ohne die seitlichen Leitstege: Ihre schrägen Überhänge in 7 bis 18 mm Höhe entfallen. Am fertigen Cowl hängt rund ein Sechstel weniger Fläche frei. Neu ist nur ein 0,4 mm schmaler Streifen (0,9 mm²) an T1 bis T5.

## Grenzen der Rechnung

Eigenes Gitter-Boltzmann-Programm (`quellen/stroemung.rs`) mit 0,25 mm Raster, halber Kopf mit Symmetrie. Für die Fahrtrichtungen ganzer Kopf mit bewegtem Bauteil und Fahrtwind (`quellen/stroemung_fahrt.rs`, `lauf_fahrt.sh`, `auswertung_fahrt.py`). Hotend und Eddy sind vereinfacht, das Bauteil ist eine ebene Platte 20 x 20 mm. Lüfterkennlinie wie bei v1 angenommen (120 Pa, 1,71 l/s). Überhänge und Wärmeübergang sind nicht gerechnet. Der Vergleich zählt, nicht der Absolutwert.
