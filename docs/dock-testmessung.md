# Positionsprüfung und Testmessung im Dock

Stand: Testversion, noch auf keinem Drucker gelaufen. Hintergrund und die
weiteren Stufen stehen in [dock-feintuning-analyse.md](dock-feintuning-analyse.md).

| Befehl | Was er tut |
|---|---|
| `POSITION_CHECK [MAX=0.3]` | Homt X und Y neu und meldet, wie weit der Kopf neben der angenommenen Position stand. Über `MAX` bricht er mit einem Fehler ab. |
| `DOCK_MEASURE T=<n> [REPEATS=3] [X=0] [Y=0]` | Prüft die Position, legt das montierte Tool ab, misst mit dem leeren Schlitten im Dock von `T<n>` und nimmt das alte Tool wieder auf. Ändert keinen gespeicherten Wert. |

`X` und `Y` verschieben den Schlitten absichtlich, höchstens um 0,5 mm. So
lässt sich vergleichen, wie sich Stoß und Neigung bei einem Versatz ändern.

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
  während der Schlitten von unten einfährt. Rauschen und Motorbrummen werden
  aus dem freien Stück des Hubs bestimmt.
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
