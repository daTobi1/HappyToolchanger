# Z-Riemenspanner: Spannen von oben, Rolle geführt

Ersatz für Halter und Rollenblock der vier oberen Z-Umlenkrollen, für 250er und 350er gleich. Stand: CAD-Entwurf, noch nicht gedruckt oder am Drucker getestet.

![Einbau](Spanner_Einbau.png)
![Schnitt](Spanner_Schnitt.png)
![Teile](Spanner_Explosion.png)

## Warum neu
Bisher sitzt der Kopf der M3-Spannschraube direkt über der Rolle und ist nur schräg von unten erreichbar. Der Rollenblock hängt an zwei M5 in offenen senkrechten Langlöchern. Er ist nicht geführt, die Rolle steht also so gerade, wie man den Block beim Festziehen hält.

## Funktion
- Eine M4-Sechskantschraube steckt fest im Schlitten, genau über der Mitte der Rolle. Oben im Gehäuse sitzt die **Mutter (SW 7)**. Rechtsherum spannt. Deckel oder Haube abnehmen reicht. Werkzeug: Rohrsteckschlüssel oder tiefe 7er Nuss, außen höchstens 10,5 mm.
- **Die Schraube kann den Riemen nicht erreichen:** Sie wandert mit der Rolle mit, ihr Kopf hat in jeder Stellung 1 mm Luft zum Riemen. Eine längere Schraube steht nur oben weiter heraus.
- **Spannweg mit M4x20:** 4,3 mm nach oben und 3,2 mm nach unten, zusammen 7,5 mm (1 mm Rolle = 2 mm Riemen). In diesem Bereich greift die Stoppmutter ganz. Zum Einfädeln fasst sie schon bei 6 mm unter der heutigen Position. Die Schraube bleibt dabei unter der Profiloberkante (am Anschlag bündig, rechnerisch 0,2 mm darüber).
- **Mit M4x25:** 4,3 mm nach oben und 8,2 mm nach unten, zusammen 12,5 mm. Die Schraube steht bei heutiger Rollenposition 0,7 mm und am oberen Anschlag 5,2 mm über das Profil. Nur nehmen, wenn dort Platz ist.
- Der Schlitten ist links, rechts, vorne und hinten im Gehäuse geführt, oben mit zwei Armen neben der Mutter. Bei 0,12 mm Spiel je Seite kann er rechnerisch höchstens 0,23 Grad kippen, das sind 0,04 mm über die 9 mm Riemenbreite.
- Das Gehäuse bleibt fest am Profil, Stege in der Nut richten es aus. Beim Spannen wird sonst nichts gelöst.
- Hinten seitlich ausgespart für die Eckabdeckungen (Corner Cable Hide), rechnerisch 0,3 mm Luft am Gehäuse und 0,5 mm am Schlitten.

## Druckteile je Ecke
| Datei | Anzahl für einen Drucker |
|---|---|
| `Z-Spanner_Gehaeuse.stl` | 4 |
| `Z-Spanner_Schlitten.stl` | 4 |
| `Z-Spanner_Schlitten_mehr_Spiel.stl` | nur falls der normale klemmt (0,20 statt 0,12 mm je Seite) |

ABS oder ASA, 4 Wände, 40 % Füllung, ohne Stütze. Die STL liegen richtig: Gehäuse auf der Vorderseite, Schlitten auf der Rückseite. Erst eine Ecke drucken und den Schlitten probieren, er soll ohne Wackeln von selbst gleiten.

## Normteile je Ecke
Stückliste für beide Drucker mit Einkaufsliste: `STUECKLISTE.md`.

- 1x Sechskantschraube M4x20 mit Gewinde bis zum Kopf (DIN 933 / ISO 4017), 1x Scheibe M4 (9 mm), 1x Stoppmutter M4 (DIN 985)
- 1x Zylinderstift 5x28 als Achse. Eine Schraube als Achse passt nicht, ihr Kopf würde im Gehäuse klemmen.
- 2x M5x16 Linsenkopf in die vorhandenen Nutensteine (auf 35,2 mm Abstand schieben)
- vorhandene Rolle 20T für 9-mm-Riemen, mit den vorhandenen 1-mm-Scheiben. Die Tasche ist wie bisher 15 mm breit.

## Einbau
1. Gantry nach unten fahren und abstützen, Drucker ausschalten. Immer nur eine Ecke umbauen.
2. Alten Halter und Block abnehmen. Gehäuse mit den Stegen in die Nut setzen, M5 festziehen.
3. M4-Schraube von unten in den Schlitten stecken, der Sechskant sitzt im Steg. Das muss vor der Rolle passieren. Dann Rolle mit Riemen einsetzen und den Stift durchstecken, er soll stramm sitzen.
4. Schlitten von unten ins Gehäuse schieben, oben Scheibe und Stoppmutter auf die Schraube setzen (Nylonring nach oben) und spannen.
5. Alle vier Riemen gleich spannen, danach Quad Gantry Level.

## Geprüft
- Keine Überschneidung über den ganzen Spannweg mit Rolle, Riemen, Schrauben, Profilen und Nachbarteilen, alle vier Ecken, beide Drucker (Modelle aus `cad/neu`)
- Eckabdeckungen: Lage am vollständigen Modell gemessen (Fassung 1 stieß dort an). Fassung 2 ist gegen den Hüllquader dieser Überschneidung geprüft und frei
- 250er hinten rechts: Im Modell steht das Cable Cover des A-Antriebs sehr nah unter der Rolle, auch der alte Block berührt es dort. Gehäuse und Schlitten sind deshalb unten 1,4 mm kürzer als der alte Block. Am Drucker bei Z max den Abstand ansehen
- Nicht geprüft: Festigkeit und Dauerverhalten bei Kammertemperatur

Maße stehen in `quellen/zspanner.py`, `quellen/export.py` erzeugt alle Dateien.
