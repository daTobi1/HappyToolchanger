# Dock-Optimierung v1

Optimierte Werkzeug-Docks für den StealthChanger auf dem quer liegenden 2020-Profil.
Ziel: leichter montieren, selbst ausrichten, Magnete nachträglich einsetzen, gut druckbar bleiben.
Ausgangspunkt ist das heutige Dock aus Fusion (Unterteil und Rahmen). Die Lage der Magnete, der Rahmen
und alle Flächen zum Druckkopf sind unverändert, der Druckkopf dockt also genauso an wie heute.

**Stand: nur am Rechner konstruiert und geprüft, noch nichts gedruckt.**

## Die drei Varianten

| | A: Passkeil | B: Passkeil + Winkelanschlag | C: einteilig |
|---|---|---|---|
| Teile je Dock | Unterteil + Rahmen | Unterteil + Rahmen | ein Teil |
| Gewicht (gerechnet) | 37,8 g + 21,8 g | 44,4 g + 21,8 g | 59,4 g |
| Ausrichtung am Profil | Passkeil in der oberen Nut | Passkeil in der Nut und Leiste vorn am Profil | Passkeil in der Nut |
| Rahmen rechtwinklig zum Unterteil | über die zwei Schrauben, wie heute | über die zwei Schrauben, wie heute | fest eingedruckt |
| Platzbedarf | wie heute | 2,5 mm vor dem Profil, 10 mm an der Profilfront nach unten | wie heute |
| Ordner | `variante-A` | `variante-B` | `variante-C` |

**Passkeil (alle Varianten):** Unten am Dock sitzt ein 60 mm langer und 1,4 mm hoher Keil, der in die obere
Profilnut greift. Die hintere Flanke ist gerade und liegt an der Nutkante an. Vorn hat der Keil eine
45°-Schräge und vier kleine Quetschrippen, die das Dock beim Aufsetzen nach hinten an die Nutkante drücken.
Damit steht jedes Dock von selbst parallel zum Profil und alle Docks liegen in einer Flucht. Seitlich bleibt
das Dock verschiebbar, den Abstand geben wie heute die Nase und Tasche zum Nachbardock vor (68 mm).

**Winkelanschlag (nur B):** Das Unterteil ist vorn 6 mm länger, reicht damit 2,5 mm über das Profil und greift mit einer 2,5 mm
starken und 10 mm hohen Leiste über die Profilfront. Das stützt das Dock zusätzlich gegen Kippen nach vorn.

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
- **Zwei Magnete unten im Rahmen:** bei A und B von unten in den Rahmen schieben, Stopfen „unten“ hinterher,
  danach Rahmen auf das Unterteil setzen. Bei C von unten durch das Unterteil schieben, langer Stopfen hinterher.
- **Polung:** wie beim heutigen Dock. Vor dem Eindrücken der Stopfen mit einem Druckkopf prüfen, dass jeder
  Magnet anzieht. Die Stopfen halten nur über die Klemmung, kein Kleber nötig.

Je Dock gibt es eine Druckplatte `Magnet_Stopfen_1_Dock.stl` mit allen acht Stopfen.

## Montage

1. Magnete und Stopfen einsetzen.
2. Zwei M4-Nutensteine in die obere Profilnut legen.
3. Dock von oben aufsetzen und andrücken, bis der Passkeil in der Nut sitzt. Es richtet sich dabei selbst aus.
4. Seitlich an das Nachbardock schieben, zwei M4-Schrauben anziehen (gleiche Stellen wie heute).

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

## Annahmen, die du vor dem Druck kurz prüfen solltest

- Die Profilnut ist oben **6,0 bis 6,3 mm** breit (normales 2020-Profil Nut 6). Bei einem anderen Profil
  passt der Keil nicht. Am besten zuerst nur ein Unterteil drucken und aufsetzen.
- Für B müssen vor dem Profil 2,5 mm und an der Profilfront 10 mm nach unten frei sein.
- Die Lage des Rahmens zum Unterteil habe ich aus deinen Fusion-Teilen übernommen und selbst zusammengesetzt.
- Die Klemmung der Quetschrippen ist für PETG/ABS mit 0,4-mm-Düse ausgelegt. Wenn der Keil zu stramm sitzt,
  die Rippen mit einem Messer leicht abziehen.

## Empfehlung

**Variante C**, wenn du die Docks ohnehin neu druckst: am wenigsten Teile, der Rahmen steht garantiert
rechtwinklig und es gibt nichts mehr auszurichten. **Variante A**, wenn Rahmen und Unterteil getrennt
bleiben sollen, zum Beispiel in zwei Farben. **Variante B** nur, wenn sich die Docks bei dir nach vorn
neigen und vor dem Profil Platz ist.

## Dateien

- `variante-X/*.stl`: Druckdateien in Drucklage, `*.step`: Einzelteile, `Dock_Variante_X_komplett.step`: Zusammenbau mit Magneten und Stopfen
- `Dock_A.png`, `Dock_B.png`, `Dock_C.png`: Bilder
- `quellen/`: Skripte, mit denen die Teile erzeugt und geprüft wurden
