# Positionsprüfung und Testmessung im Dock

Stand: Testversion, am 23.12.2026 erster Lauf am 350er mit T0. Hintergrund und die
weiteren Stufen stehen in [dock-feintuning-analyse.md](dock-feintuning-analyse.md).

| Befehl | Was er tut |
|---|---|
| `POSITION_CHECK [MAX=0.3]` | Homt X und Y neu und meldet, wie weit der Kopf neben der angenommenen Position stand. Über `MAX` bricht er mit einem Fehler ab. |
| `DOCK_MEASURE T=<n> [REPEATS=3] [X=0] [Y=0] [DEPTH=10]` | Prüft die Position, legt das montierte Tool ab, misst mit dem leeren Schlitten im Dock von `T<n>` und nimmt das alte Tool wieder auf. Ändert keinen gespeicherten Wert. |

`X` und `Y` verschieben den Schlitten absichtlich, höchstens um 0,5 mm. So
lässt sich vergleichen, wie sich Stoß und Neigung bei einem Versatz ändern.

`DEPTH` lässt den Schlitten tiefer unter dem Tool einfahren als der normale
Pfad (10 mm unter der Parkhöhe), höchstens 20 mm. Höher geht nicht.

## Einbau

1. Beide Dateien `klippy/extras/dock_tune.py` und `dock_tune_fit.py` nach
   Klipper verlinken (`install.sh` macht das).
2. In die `printer.cfg`, erst nach dem Verlinken, sonst startet Klipper nicht:

   ```ini
   [dock_tune]
   max_shift: 0.3      # mm, ab hier meldet POSITION_CHECK einen Fehler
   lift_speed: 3.0     # mm/s für den Messhub
   dock_speed: 10.0    # mm/s im Dock außerhalb des Messhubs
   travel_speed: 100.0 # mm/s für die Anfahrt
   repeats: 3
   max_offset: 0.5     # mm, Grenze für X und Y bei DOCK_MEASURE
   ```
3. Klipper neu starten.

## Erster Lauf (jemand steht am Drucker, Not-Aus griffbereit)

1. `G28`, `QUAD_GANTRY_LEVEL`, `G28 Z`, ein Tool montiert, Düsen kalt.
2. `POSITION_CHECK` zwei- bis dreimal. Das zeigt, wie stark das Homen selbst
   streut. Der 250er homt ohne Endschalter, dort sind etwa 0,2 mm zu erwarten.
3. `DOCK_MEASURE T=1 REPEATS=1`, danach mit drei Wiederholungen.
4. Erst wenn das ruhig läuft: `DOCK_MEASURE T=1 X=0.2`, dann `X=-0.2`.

## Was gemessen wird

- **Schalthöhe:** Höhe unter der Parkposition, ab der der Tap-Sensor das Tool
  als aufgesetzt meldet. Ein kleiner Wert bedeutet wenig Reserve in Z.
- **Stoß und Energie:** schneller Anteil der Beschleunigung am gedockten Tool,
  während der Schlitten von unten einfährt. Das Rauschen kommt aus der
  Ruhe vor dem Hub.
- **Einfahren:** dieselbe Auswertung, während der Schlitten waagerecht unter
  das Tool fährt. Schleifen die Pins, sieht man es hier.
- **Neigung:** Winkel zwischen der Schwerkraftrichtung im Dock und auf dem
  Schlitten.

Die Rohdaten liegen als `dock_measure_T<n>_<Zeit>.jsonl` in
`~/printer_data/logs`. Grenzwerte für gut und schlecht gibt es noch nicht, die
sollen aus diesen Läufen kommen.

## Verhalten bei Fehlern

- Vor der ersten Bewegung wird geprüft: kein Druck, alles gehomt, Gantry
  gelevelt, Kopf nicht vor den Docks, montiertes Tool passt zum Tap-Sensor.
- Sieht der Tap-Sensor nach dem Ablegen noch ein Tool, fährt der Schlitten in
  kein Dock.
- Bei einem Fehler im Dock senkt der Schlitten ab, fährt heraus und nimmt das
  alte Tool wieder auf. Hängt das gemessene Tool noch am Schlitten, bleibt er
  stehen, statt es gegen das Dock zu ziehen.

## Erster Lauf am 350er mit T0 (23.12.2026)

- `POSITION_CHECK` viermal bestanden (drei einzeln, eine im Messlauf), größter Versatz X 0,056 und Y 0,130 mm.
- T0 saß oben, der Tap-Sensor schaltet 4,8 mm unter der Parkhöhe, Neigung
  1,39 Grad.
- Am Drucker beobachtet: Die Pins schleifen beim Docken am Schlitten, Z steht
  zu hoch. Dazu passt ein Stoß von 0,48 g etwa 9 bis 9,5 mm unter der Parkhöhe,
  gleich nach Beginn des Hubs. Es schleift, wenn der leere Schlitten unter
  T0 einfährt.
- Zwei mögliche Ursachen: Die Einfahrtiefe von 10 mm reicht nicht, oder die
  Parkhöhe (Z 352) ist zu hoch. Für die zweite spricht die Schalthöhe: 4,8 mm
  statt der angestrebten rund 1 mm. Nächster Schritt: `DEPTH=14` gegen den
  normalen Pfad.
- Die erste Fassung wertete diesen Stoß als Rauschen. Energie und erster
  Kontakt aus dieser Datei sind deshalb unbrauchbar.

## Zweiter Lauf am 350er mit T0 (23.12.2026, `DEPTH=12`)

Auch der normale Ablege- und Aufnahmeweg lief für diesen Test mit 12 mm.

| | 10 mm | 12 mm |
|---|---|---|
| Einfahren unter das Tool | Schleifen gesehen, nicht gemessen | kein Kontakt, höchstens 0,04 g |
| Erster Kontakt im Hub, unter Park | etwa 9,5 mm | 9,55 mm |
| Tap-Sensor schaltet, unter Park | 4,80 mm | 4,71 mm |
| Neigung | 1,39 Grad | 1,41 Grad |

- 10 mm Einfahrtiefe lassen nur rund 0,5 mm Luft, 12 mm etwa 2,5 mm.
- Die Parkhöhe Z 352 ist für T0 vermutlich 3 bis 4 mm höher als nötig. Vor
  einer Änderung prüfen, ob das Tool noch frei aus dem Dock kommt.
- Homing: Von fünf Positionsprüfungen lagen zwei in Y bei 0,12 bis 0,13 mm,
  die übrigen unter 0,01 mm. Die Ursache ist offen. Für ein Feintuning in Y
  unter 0,1 mm muss das zuerst geklärt sein.
