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
- Rollenposition wie bisher. Spannweg 2,5 mm nach oben und 4 mm nach unten (1 mm Rolle = 2 mm Riemen). Im Betrieb die Rolle höchstens 0,9 mm tiefer stehen lassen als heute: Erst ab dort greift die Stoppmutter über ihre ganze Höhe. Der Weg darunter ist nur zum Einfädeln. Steht die gespannte Rolle tiefer, den Riemen an der Klemme nachsetzen.
- **Die Schraube kann Riemen und Rolle nicht erreichen:** Unter der Mutter ist der Schlitten geschlossen (1,8 mm Boden). Mit M4x16 schlägt der Schlitten bei 2,9 mm am Gehäuse an, bis zum Riemen bleiben 5,1 mm. Eine längere Schraube setzt vorher am Boden auf (M4x20 schon 0,9 mm unter der heutigen Rollenposition), dann lässt sich der Riemen nicht richtig spannen. In dem Fall nicht mit Kraft weiterdrehen, sondern M4x16 nehmen.
- M4x16 ist die längste passende Schraube: Zwischen Rolle und Profiloberkante sind 25,8 mm Platz, davon gehen Kopf, Scheibe, Spannweg und Boden ab.
- Hinten seitlich ausgespart für die Eckabdeckungen (Corner Cable Hide), rechnerisch 0,3 mm Luft am Gehäuse und 0,5 mm am Schlitten.
- Oben bündig mit dem Profil, der Schraubenkopf steht nicht vor.

## Druckteile je Ecke
| Datei | Anzahl für einen Drucker |
|---|---|
| `Z-Spanner_Gehaeuse.stl` | 4 |
| `Z-Spanner_Schlitten.stl` | 4 |
| `Z-Spanner_Schlitten_mehr_Spiel.stl` | nur falls der normale klemmt (0,20 statt 0,12 mm je Seite) |

ABS oder ASA, 4 Wände, 40 % Füllung, ohne Stütze. Die STL liegen richtig: Gehäuse auf der Vorderseite, Schlitten auf dem Kopf. Erst eine Ecke drucken und den Schlitten probieren, er soll ohne Wackeln von selbst gleiten.

## Normteile je Ecke
- 1x M4x16 Zylinderkopf (DIN 912), 1x Scheibe M4 (9 mm), 1x Stoppmutter M4 (DIN 985)
- 1x Zylinderstift 5x28 als Achse. Eine Schraube als Achse passt nicht, ihr Kopf würde im Gehäuse klemmen.
- 2x M5x16 Linsenkopf in die vorhandenen Nutensteine (auf 34,4 mm Abstand schieben)
- vorhandene Rolle 20T für 9-mm-Riemen, mit den vorhandenen 1-mm-Scheiben. Die Tasche ist wie bisher 15 mm breit.

## Einbau
1. Gantry nach unten fahren und abstützen, Drucker ausschalten. Immer nur eine Ecke umbauen.
2. Alten Halter und Block abnehmen. Gehäuse mit den Stegen in die Nut setzen, M5 festziehen.
3. Stoppmutter von vorne in den Schlitz im Schlitten schieben, Nylonring nach unten. Rolle mit Riemen einsetzen, Stift durchstecken.
4. Schlitten von unten ins Gehäuse schieben, M4 von oben eindrehen. Das Gehäuse sichert den Stift.
5. Alle vier Riemen gleich spannen, danach Quad Gantry Level.

## Geprüft
- Keine Überschneidung über den ganzen Spannweg mit Rolle, Riemen, Schrauben, Profilen und Nachbarteilen, alle vier Ecken, beide Drucker (Modelle aus `cad/neu`)
- Eckabdeckungen: Lage am vollständigen Modell gemessen (Fassung 1 stieß dort an). Fassung 2 ist gegen den Hüllquader dieser Überschneidung geprüft und frei
- 250er hinten rechts: Im Modell steht das Cable Cover des A-Antriebs sehr nah unter der Rolle, auch der alte Block berührt es dort. Gehäuse und Schlitten sind deshalb unten 1,4 mm kürzer als der alte Block. Am Drucker bei Z max den Abstand ansehen
- Nicht geprüft: Festigkeit und Dauerverhalten bei Kammertemperatur

Maße stehen in `quellen/zspanner.py`, `quellen/export.py` erzeugt alle Dateien.
