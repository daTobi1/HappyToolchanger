# Z-Riemenspanner: Spannen von oben, Rolle geführt

Ersatz für Halter und Rollenblock der vier oberen Z-Umlenkrollen, für 250er und 350er gleich. Stand: CAD-Entwurf, noch nicht gedruckt oder am Drucker getestet.

![Einbau](Spanner_Einbau.png)
![Schnitt](Spanner_Schnitt.png)
![Teile](Spanner_Explosion.png)

## Warum neu
Bisher sitzt der Kopf der M3-Spannschraube direkt über der Rolle und ist nur schräg von unten erreichbar. Der Rollenblock hängt an zwei M5 in offenen senkrechten Langlöchern. Er ist nicht geführt, die Rolle steht also so gerade, wie man den Block beim Festziehen hält.

## Funktion
- **Eine** M4-Schraube von oben (Inbus 3 mm), genau über der Mitte der Rolle. Rechtsherum spannt. Deckel oder Haube abnehmen reicht.
- Die Rolle sitzt in einem Schlitten, der links, rechts, vorne und hinten im Gehäuse geführt ist. Bei 0,12 mm Spiel je Seite kann er rechnerisch höchstens 0,32 Grad kippen, das sind 0,05 mm über die 9 mm Riemenbreite.
- Das Gehäuse bleibt fest am Profil. Stege in der Profilnut richten es aus. Beim Spannen wird nichts gelöst.
- Die Stoppmutter hält die Einstellung.
- Rollenposition wie bisher. Spannweg 3 mm nach oben und 4 mm nach unten (1 mm Rolle = 2 mm Riemen). Oben schlägt der Schlitten am Gehäuse an, bevor die Schraube den Riemen erreicht (dann noch ca. 1 mm Luft).
- Oben bündig mit dem Profil, der Schraubenkopf steht nicht vor.

## Druckteile je Ecke
| Datei | Anzahl für einen Drucker |
|---|---|
| `Z-Spanner_Gehaeuse.stl` | 4 |
| `Z-Spanner_Schlitten.stl` | 4 |
| `Z-Spanner_Schlitten_mehr_Spiel.stl` | nur falls der normale klemmt (0,20 statt 0,12 mm je Seite) |

ABS oder ASA, 4 Wände, 40 % Füllung, ohne Stütze. Die STL liegen richtig: Oberseite auf dem Bett. Erst eine Ecke drucken und den Schlitten probieren, er soll ohne Wackeln von selbst gleiten.

## Normteile je Ecke
- 1x M4x20 Zylinderkopf (DIN 912), 1x Scheibe M4 (9 mm), 1x Stoppmutter M4 (DIN 985)
- 1x Zylinderstift 5x28 als Achse. Eine Schraube als Achse passt nicht, ihr Kopf würde im Gehäuse klemmen.
- 2x M5x16 Linsenkopf in die vorhandenen Nutensteine (auf 34,4 mm Abstand schieben)
- vorhandene Rolle 20T für 9-mm-Riemen, mit den vorhandenen 1-mm-Scheiben. Die Tasche ist wie bisher 15 mm breit.

## Einbau
1. Gantry nach unten fahren und abstützen, Drucker ausschalten. Immer nur eine Ecke umbauen.
2. Alten Halter und Block abnehmen. Gehäuse mit den Stegen in die Nut setzen, M5 festziehen.
3. Stoppmutter von unten in den Schlitten drücken, Nylonring nach unten. Rolle mit Riemen einsetzen, Stift durchstecken.
4. Schlitten von unten ins Gehäuse schieben, M4 von oben eindrehen. Das Gehäuse sichert den Stift.
5. Alle vier Riemen gleich spannen, danach Quad Gantry Level.

## Geprüft
- Keine Überschneidung über den ganzen Spannweg mit Rolle, Riemen, Schrauben, Profilen und Nachbarteilen, alle vier Ecken, beide Drucker (Modelle aus `cad/neu`)
- Nicht enthalten in diesen Modellen und daher noch offen: die Eckabdeckungen (Corner Cable Hide). Die Führungswangen reichen 24 mm unter das obere Profil und halten 4 mm Abstand zum senkrechten Profil.
- Nicht geprüft: Festigkeit und Dauerverhalten bei Kammertemperatur

Maße stehen in `quellen/zspanner.py`, `quellen/export.py` erzeugt alle Dateien.
