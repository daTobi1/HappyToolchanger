# Dock-Optimierung v1

Optimierte Werkzeug-Docks für den StealthChanger auf dem quer liegenden 2020-Profil.
Ziel: leichter montieren, selbst ausrichten, Magnete nachträglich einsetzen, gut druckbar bleiben.
Ausgangspunkt ist das heutige Dock aus Fusion (Unterteil und Rahmen). Die Lage der Magnete, der Rahmen
und alle Flächen zum Druckkopf sind unverändert, der Druckkopf dockt also genauso an wie heute.

**Stand: nur am Rechner konstruiert und geprüft, noch nichts gedruckt.**

## Am ganzen Drucker gemessen (350er und 250er)

Das Dock-Profil sitzt bündig in der vorderen Rahmenebene. Daraus folgt:

- **Vorn:** Die Türscheibe liegt direkt vor dem Profil, dort ist kein Platz für eine Leiste oder Schrauben.
  Die frühere Variante B (Leiste vorn am Profil) ist deshalb gestrichen.
- **Oben:** Genau über den Schrauben läuft das obere Rahmenprofil. Zwischen Dock-Rahmen und Profil sind
  nur 33 mm (350er) und 24 mm (250er) frei. Ein Schlüssel kommt senkrecht nicht in die 55 mm tiefe Bohrung.
- **Schräg von hinten oben:** frei, wenn das Werkzeug dieses Docks nicht eingehängt ist und die Gantry
  nach unten gefahren ist.

## Schrauben anziehen: Fenster im Rahmen

Beide Varianten haben deshalb hinten in jedem Rahmenschenkel ein **Fenster** (8 mm breit, 32 mm hoch) direkt
über dem Schraubenkopf. Ein **Kugelkopf-Inbusschlüssel 3 mm** kommt damit 15 bis 25° schräg von hinten oben
an die M4-Schraube und läuft am oberen Rahmenprofil vorbei (siehe `Dock_Zugang.png`). Die Schrauben und
Nutensteine bleiben, wo sie heute sind. Ein Schlüsselschaft bis 6 mm Dicke passt bei 15 bis 20° durch.
Nebenbei entfällt im Rahmen ein Stück der längsten Brücke beim Druck.

## Die zwei Varianten

| | A: zweiteilig | C: einteilig |
|---|---|---|
| Teile je Dock | Unterteil + Rahmen | ein Teil |
| Gewicht (gerechnet) | 37,8 g + 20,2 g | 57,9 g |
| Ausrichtung am Profil | Passkeil in der oberen Nut | Passkeil in der oberen Nut |
| Rahmen rechtwinklig zum Unterteil | über die zwei Schrauben, wie heute | fest eingedruckt |
| Platzbedarf im Drucker | wie heute | wie heute |
| Ordner | `variante-A` | `variante-C` |

**Passkeil (beide Varianten):** Unten am Dock sitzt ein 60 mm langer und 1,4 mm hoher Keil, der in die obere
Profilnut greift. Die hintere Flanke ist gerade und liegt an der Nutkante an. Vorn hat der Keil eine
45°-Schräge und vier kleine Quetschrippen, die das Dock beim Aufsetzen nach hinten an die Nutkante drücken.
Damit steht jedes Dock von selbst parallel zum Profil und alle Docks liegen in einer Flucht. Seitlich bleibt
das Dock verschiebbar, den Abstand geben wie heute die Nase und Tasche zum Nachbardock vor (68 mm).

**Einteilig (nur C):** Rahmen und Unterteil sind ein Stück. Der Rahmen kann nicht mehr schief oder verdreht
angeschraubt werden, es gibt eine Fuge weniger und ein Teil weniger. Nachteil: beim Wechsel muss immer das
ganze Dock neu gedruckt werden.

## Magnete nachträglich einsetzen

Alle acht Magnete (6x3 mm) je Dock werden nach dem Druck eingeschoben, kein Druckstopp mehr.
Zum Druckkopf hin bleibt die dünne geschlossene Haut wie heute.

- **Vier Magnete im Unterteil:** von unten in die Bohrung legen, runden Stopfen hinterher drücken.
  Der Stopfen hat drei Quetschrippen und ein 2,5-mm-Loch in der Mitte, damit man ihn mit einer Schraube
  wieder herausziehen kann. Das Profil deckt die Stopfen ab.
- **Zwei Magnete oben im Rahmen:** von oben in den Schlitz schieben, Stopfen „oben“ hinterher.
- **Zwei Magnete unten im Rahmen:** bei A von unten in den Rahmen schieben, Stopfen „unten“ hinterher,
  danach Rahmen auf das Unterteil setzen. Bei C von unten durch das Unterteil schieben, langer Stopfen hinterher.
- **Polung:** wie beim heutigen Dock. Vor dem Eindrücken der Stopfen mit einem Druckkopf prüfen, dass jeder
  Magnet anzieht. Die Stopfen halten nur über die Klemmung, kein Kleber nötig.

Je Dock gibt es eine Druckplatte `Magnet_Stopfen_1_Dock.stl` mit allen acht Stopfen.

## Montage

1. Magnete und Stopfen einsetzen.
2. Zwei M4-Nutensteine in die obere Profilnut legen.
3. Dock von oben aufsetzen und andrücken, bis der Passkeil in der Nut sitzt. Es richtet sich dabei selbst aus.
4. Seitlich an das Nachbardock schieben. Gantry nach unten fahren, Werkzeug dieses Docks draußen lassen und die
   zwei M4-Schrauben mit dem Kugelkopfschlüssel schräg von hinten durch das Fenster anziehen.

## Druck

- Lage: **Vorderseite auf dem Druckbett**, so liegen die STL-Dateien schon. Ohne Stützen.
- Die längsten Brücken sind dieselben wie beim heutigen Dock (Schraubenbohrung im Rahmen 7,9 mm,
  Unterteil 5 mm). Die neuen Magnetschlitze überbrücken höchstens 3,3 mm.
- Stopfen stehend drucken, der lange Stopfen von C liegt.

## Was geprüft wurde

- Alle Teile sind ein geschlossener Körper, die STL-Netze sind fehlerfrei.
- Keine Berührung mit Cowl v2, Backplate, Hotend und Eddy im angedockten Zustand.
- Alle Magnete liegen frei in ihren Taschen. Die Stopfen überschneiden das Teil nur mit den Quetschrippen.
- Das Dock lässt sich gerade von oben auf das Profil setzen. Die einzige Überschneidung mit dem Profil
  sind die Quetschrippen (0,25 mm³).
- Druckbarkeit Schicht für Schicht in der genannten Lage.
- Schlüsselweg am ganzen Drucker: bei 10 bis 25° trifft die Linie vom Schraubenkopf nur das eigene eingehängte
  Werkzeug und die Riemen der hochgefahrenen Gantry, sonst nichts. Senkrecht trifft sie das obere Rahmenprofil.

## Annahmen, die du vor dem Druck kurz prüfen solltest

- Die Profilnut ist oben **6,0 bis 6,3 mm** breit (normales 2020-Profil Nut 6). Bei einem anderen Profil
  passt der Keil nicht. Am besten zuerst nur ein Unterteil drucken und aufsetzen.
- Zum Anziehen braucht es einen Inbusschlüssel 3 mm **mit Kugelkopf**, ein gerader greift schräg nicht.
- Die Lage des Rahmens zum Unterteil habe ich aus deinen Fusion-Teilen übernommen und selbst zusammengesetzt.
- Die Klemmung der Quetschrippen ist für PETG/ABS mit 0,4-mm-Düse ausgelegt. Wenn der Keil zu stramm sitzt,
  die Rippen mit einem Messer leicht abziehen.

## Empfehlung

**Variante C**, wenn du die Docks ohnehin neu druckst: am wenigsten Teile, der Rahmen steht garantiert
rechtwinklig und es gibt nichts mehr auszurichten. **Variante A**, wenn Rahmen und Unterteil getrennt
bleiben sollen, zum Beispiel in zwei Farben.

## Dateien

- `variante-X/*.stl`: Druckdateien in Drucklage, `*.step`: Einzelteile, `Dock_Variante_X_komplett.step`: Zusammenbau mit Magneten und Stopfen
- `Dock_A.png`, `Dock_C.png`, `Dock_Zugang.png`: Bilder
- `quellen/`: Skripte, mit denen die Teile erzeugt und geprüft wurden
