# Positionsprüfung und Testmessung im Dock

Stand: Testversion, am 23.12.2026 erster Lauf am 350er mit T0. Hintergrund und die
weiteren Stufen stehen in [dock-feintuning-analyse.md](dock-feintuning-analyse.md).

| Befehl | Was er tut |
|---|---|
| `POSITION_CHECK [MAX=0.3]` | Homt X und Y neu und meldet, wie weit der Kopf neben der angenommenen Position stand. Über `MAX` bricht er mit einem Fehler ab. |
| `DOCK_MEASURE T=<n> [REPEATS=3] [X=0] [Y=0] [DEPTH=10]` | Prüft die Position, legt das montierte Tool ab, misst mit dem leeren Schlitten im Dock von `T<n>` und nimmt das alte Tool wieder auf. Ändert keinen gespeicherten Wert. |
| `DOCK_HEIGHT T=<n> [REPEATS=3] [DEPTH=<mm>]` | Misst wie `DOCK_MEASURE` und schlägt daraus Parkhöhe und Einfahrtiefe vor. Speichert nichts. |
| `DOCK_RELEASE T=<n> [Z=<Parkhöhe>] [STEP=1] [WAIT=10] [DEPTH=<mm>]` | Prüft, ob das Tool auch mit tieferer Parkhöhe frei aus dem Dock kommt. Speichert nichts. |
| `DOCK_AUTO T=<n>` oder `T=ALL` `[SAVE=1] [X=0]` | Alles in einem, ohne Hilfe von außen: misst das Tool, bestimmt Parkhöhe, Y und Einfahrtiefe, prüft sie und schreibt sie in die Config-Datei des Tools. |
| `DOCK_PREPARE` | Senkt den Kopf auf `home_height` (Z 100), falls er höher steht, dann `G28`, `QUAD_GANTRY_LEVEL` und noch einmal `G28`. Vor jeder Messreihe statt der einzelnen Befehle. |
| `DOCK_XY T=<n> [RANGE=0.8] [STEP=0.2] [REPEATS=3]` | Hebt das gedockte Tool leicht versetzt an und sucht die Mitte, an der die Pins das Tool am spätesten berühren. Speichert nichts. |

**Das Bett muss leer sein.** Alle Befehle senken den Kopf vor dem Homen von X und Y
auf höchstens Z 100, weil weiter oben die PTFE-Schläuche aneinander schleifen. Ist
der Drucker nicht gehomt, ist die Höhe unbekannt und er senkt nicht ab: dann den
Kopf vorher von Hand tief stellen.

`X` und `Y` verschieben den Schlitten absichtlich, höchstens um 0,5 mm. So
lässt sich vergleichen, wie sich Stoß und Neigung bei einem Versatz ändern.

`DEPTH` lässt den Schlitten tiefer unter dem Tool einfahren als der normale
Pfad (10 mm unter der Parkhöhe), höchstens 20 mm. Höher geht nicht. Das gilt nur
für das gemessene Tool, ein anderes montiertes behält seinen eigenen Weg.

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
   auto_skip:          # Tools, die DOCK_AUTO T=ALL auslässt, z. B. 3
   home_height: 100    # mm, höher wird X/Y nicht gehomt, 0 = egal
   seat_margin: 1.6    # mm, so weit hebt der Schlitten nach dem Schalten weiter
   entry_clearance: 1.8 # mm Luft zwischen Pins und Schlitten beim Einfahren
   height_depth: 0     # mm, Einfahrtiefe für DOCK_HEIGHT und DOCK_RELEASE, 0 = wie der Pfad
   release_speed: 5.0  # mm/s beim Herausziehen in DOCK_RELEASE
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

## Wie DOCK_AUTO arbeitet

`DOCK_AUTO T=ALL` in die Konsole von Mainsail eingeben, bei leerem Bett und
kalten Düsen. Beim ersten Lauf an einem Tool am Not-Aus bleiben. Je Tool dauert es
etwa zehn Minuten, zwischendurch steht der Kopf mehrmals kurz still.

1. Ist der Drucker nicht gehomt oder das Portal nicht gelevelt, läuft zuerst
   `DOCK_PREPARE`. Dann prüft der Befehl einmal die Position (X und Y neu homen)
   und legt das montierte Tool ab. Der Schlitten bleibt leer, bis alle Tools
   durch sind, erst am Ende kommt das Tool zurück. Gehomt wird sonst nur noch
   einmal je geändertem Tool, direkt vor dem Speichern: weicht die Position dann
   um mehr als `max_shift` ab, gab es Schrittverlust, und nichts wird gespeichert.
2. Messung mit den bisherigen Werten: Schaltpunkt des Tap-Sensors, erste
   Berührung, Stoß am Ende der Einfahrt.
3. Neue Parkhöhe = Schaltpunkt + `seat_margin`. Weicht sie weniger als
   `auto_tolerance` (0,15 mm) ab und stößt nichts an, bleibt alles, wie es ist.
4. Stößt der Schlitten am Ende der Einfahrt an, hält er `auto_y_step` (0,15 mm)
   früher an, höchstens `auto_y_max` (0,6 mm). Wird dadurch das Anheben deutlich
   rauer als vorher, bleibt Y beim alten Wert.
5. Mit dem neuen Y fährt er auf der neuen Tiefe ein und zieht das Tool von der
   alten Höhe schrittweise bis zur neuen aus dem Dock. Bleibt es hängen, wird
   nichts geändert.
6. Mit allen neuen Werten: noch eine Messung (Einfahren ruhig, Tool sitzt, Tap-
   Sensor schaltet `seat_margin` unter der Parkhöhe), dann ein echter Wechsel
   auf das Tool und zurück.
7. Erst danach schreibt der Befehl `params_park_y`, `params_park_z` und beide
   Pfade in die Datei mit dem Abschnitt des Tools. Gesucht wird nur in Dateien,
   die über `[include ...]` wirklich geladen werden. Die alte Datei liegt in
   `backups/dock_tune-<Zeit>/` im Config-Ordner. Ein Neustart ist nicht nötig.

Während des Laufs steht in der Konsole und auf dem Display, welches Tool und
welcher Schritt gerade läuft und wie lange es höchstens noch dauert, zum Beispiel
`Dock T1 2/5 S3/5 ~25min`. Passt ein Tool schon, entfallen Schritte, und es geht
schneller.

Klappt ein Schritt nicht, gelten für dieses Tool wieder die alten Werte, und bei
`T=ALL` geht es mit dem nächsten weiter. Bei einem echten Fehler (Tool hängt am
Schlitten, Sensor meldet etwas Unerwartetes) bricht der ganze Lauf ab. `SAVE=0`
testet nur, die Werte gelten dann bis zum Neustart.

`T=ALL` lässt Tools ohne Beschleunigungssensor aus, dazu alle aus `auto_skip` in
`[dock_tune]`, zum Beispiel `auto_skip: 3` für ein Tool mit defektem Sensor.

Mit `X=1` (oder `auto_x: 1` in `[dock_tune]`) stellt der Befehl nach Höhe und Y
auch X ein, über den seitlichen Schub wie bei `DOCK_XY`. Das dauert je Tool etwa
fünf Minuten länger. Findet er keine klare Mitte, bleibt X.

Die Werte stehen danach nur auf dem Drucker. Ins Repo kommen sie mit dem nächsten
Abgleich.

## Wie DOCK_HEIGHT rechnet

- **Stoß am Ende der Einfahrt**: `DOCK_MEASURE` vergleicht die letzten 0,3 mm in Y
  mit dem Weg davor. Meldet es dort einen Stoß, fährt der Schlitten vermutlich zu
  weit hinein, mit `Y=0.3` gegenprüfen.
- **Parkhöhe** = Schalthöhe des Tap-Sensors + `seat_margin`.
- Geht die erste Berührung im Sensorrauschen unter, wird sie aus der Schalthöhe
  geschätzt (`contact_gap`, 5,05 mm, an T0 des 350ers gemessen). Das setzt gleich
  gebaute Tools voraus, den Weg danach mit `DOCK_MEASURE` prüfen.
- **Einfahrtiefe** = Abstand von der neuen Parkhöhe bis zum ersten Kontakt
  + `entry_clearance`. Sie steht in der Config für alle Tools gemeinsam, dort
  gehört also der größte Wert aller Tools hin.
- Ablegen und Aufnehmen fahren während der Messung ebenfalls so tief wie die
  Messung. Danach gelten wieder die Werte aus der Config.
- Keinen Vorschlag gibt es, wenn es beim Einfahren noch schleift, das Tool
  nicht jedes Mal sitzt oder die Hübe um mehr als 0,2 mm streuen.
- Nicht geprüft wird, ob das Tool mit der neuen Parkhöhe nach oben frei aus dem
  Dock kommt. Dafür gibt es `DOCK_RELEASE`.

**Tiefer ist nicht automatisch besser.** Am 350er streifte der Schlitten unter
T0 bei Z 339 etwas anderes, bei Z 340 nicht, und die Pins liegen bei etwa
Z 342,3. Eine neue Tiefe deshalb in 1-mm-Schritten ausprobieren.

Aus dem Lauf mit T0 am 350er ergibt sich mit den heutigen Vorgaben eine
Parkhöhe von 348,94 mm mit 8,5 mm Einfahrtiefe.

## Wie DOCK_RELEASE prüft

1. Der leere Schlitten nimmt das Tool auf der bisherigen Parkhöhe auf, hebt es
   wie beim Wechsel 2 mm an und zieht es in 1-mm-Schritten 9,5 mm heraus und
   wieder hinein. Stoß und Neigung dieses Wegs sind der Vergleich.
2. Dasselbe folgt auf immer tieferen Höhen (`STEP`) bis zur Zielhöhe. Ohne `Z`
   ist das die Schalthöhe des Tap-Sensors + `seat_margin`.
3. Auf der Zielhöhe wartet er `WAIT` Sekunden, damit man nachsehen kann.
4. Ist ein Stoß doppelt so stark wie im Vergleich (mindestens 0,25 g) oder
   weicht die Neigung mehr als 0,5 Grad ab, fährt er zurück über den Dockplatz
   und hört auf. Gemeldet wird die tiefste freie Höhe.

Gezogen wird nur in kleinen Schritten, weil der Sensor erst nach jedem Schritt
ausgewertet wird. Ein leichtes Streifen unter diesen Schwellen fällt nicht auf,
deshalb gehört beim ersten Mal jemand daneben.

## Wie DOCK_XY sucht

**X über den seitlichen Schub.** Stehen die Pins mittig vor den Ösen, schiebt
beim Hineingleiten nichts zur Seite. Daneben drücken die Fasen das Tool weg,
links und rechts in entgegengesetzte Richtung. Der Befehl tastet die ganze Breite
ab (`RANGE`, 0,8 mm nach jeder Seite), bildet je Hub den Mittelwert jeder
Sensorachse über die oberen 70 % des Hubs minus Ruhe und sucht die Ebene
zwischen den beiden Flanken. Ihre Mitte ist der Vorschlag. Keinen gibt es, wenn
nicht beide Flanken klar zu sehen sind oder der Schub gleichmäßig ansteigt.
Gemessen an T0 (86 Hübe aus drei Läufen): Ebene von −0,5 bis +0,1 mm, Mitte bei
−0,2 mm. In Y stieg der Schub ohne Ebene an, deshalb gilt dort weiter:

**Y über die Berührungshöhe.**

1. Y wird auf der gefundenen Mitte von X gemessen. Gemessen wird die Höhe der
   ersten Berührung: mittig gleiten die Pins am weitesten in die Ösen, daneben
   treffen sie früher auf den Rand.
2. Ab der bisherigen Position klettert die Suche in Schritten von `STEP` zur
   spätesten Berührung und misst um sie herum je zwei Schritte, höchstens
   `RANGE` (0,8 mm) weit. An jeder Stelle `REPEATS` Hübe, es zählt der Median.
   Verschoben wird nur ganz unten.
3. Wird der Stoß doppelt so stark wie am Anfang (mindestens 1 g) oder sitzt das
   Tool nicht, geht es dort nicht weiter.
4. Um die beste Stelle wird eine Parabel gerechnet, ihr Scheitel ist der
   Vorschlag. Keinen gibt es, wenn die beste Stelle am Rand liegt, der Versatz
   kaum mehr ändert als eine Wiederholung oder die Kurve nicht passt.

Ein schräg hängendes Tool kann die späteste Berührung verschieben. Ein Vorschlag
gilt deshalb erst, wenn ein Lauf mit den neuen Werten ihn bestätigt.

Vor dem Übernehmen den Lauf wiederholen: Am 350er weicht das Homen in Y manchmal
um 0,11 bis 0,16 mm ab, ein Vorschlag in dieser Größe kann daher kommen.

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

## Höhenmessung am 350er mit T0 (23.12.2026, `DOCK_HEIGHT`, 12 mm)

- Der Tap-Sensor schaltet 4,66 mm unter der Parkhöhe, dreimal auf 0,005 mm
  genau. Mit 1 mm Sitz ergibt das eine Parkhöhe von 348,34 statt 352 mm.
- Der Befehl gab noch keinen Vorschlag aus: Mit der Schwelle 0,2 g streute der
  erste Kontakt um 0,25 mm. Mit 0,08 g liegen alle fünf Hübe des Tages zwischen
  9,71 und 9,78 mm. Die Schwelle ist seitdem 0,08 g.

## Herausziehen am 350er mit T0 (23.12.2026, `DOCK_RELEASE`)

| Parkhöhe | Ergebnis | Stoß bis | Neigung anders bis |
|---|---|---|---|
| 352,00 (bisher) | Vergleich | 0,33 g | 0,00 Grad |
| 351,00 | frei | 0,37 g | 0,06 Grad |
| 350,00 | frei | 0,33 g | 0,07 Grad |
| 349,00 | frei | 0,39 g | 0,06 Grad |
| 348,34 | frei | 0,21 g | 0,07 Grad |

- Die Stöße über 0,22 g liegen immer in den ersten Hundertstelsekunden des
  ersten Schritts, vermutlich Nachschwingen vom Heben. Nach 30 Sekunden Warten
  auf 348,34 mm fehlten sie. Seitdem wartet der Befehl nach dem Heben
  0,5 s und wertet Stöße erst ab dem Losfahren aus.
- Alle Läufe waren nur mit dem Eddy gehomt. Nach dem Tap lag der Kopf an diesem
  Tag 0,4 bis 0,5 mm tiefer. Als Parkhöhe ist deshalb 349,0 mm vorgesehen statt
  der gerechneten 348,34.

## Normaler Wechsel mit 349 mm Parkhöhe, 10 mm Einfahrtiefe (23.12.2026)

- Zweimal in voller Geschwindigkeit abgelegt und aufgenommen, ohne Fehler.
- Beim leeren Einfahren (Z 339) beide Male ein kurzer Stoß an derselben Stelle,
  0,93 und 0,95 mm vor dem Dock, mit 0,33 und 0,28 g. Bei Z 340 war dort
  dreimal nichts. Was der Schlitten streift, ist nicht bekannt.
- Der zweite Lauf brach beim Tasten mit „Communication timeout during homing“
  ab. Der Schlitten fuhr selbst heraus und nahm T0 wieder auf.
- 349 mm mit 8,5 mm Einfahrtiefe (Z 340,5), nur für T0: kein Kontakt beim
  Einfahren (höchstens 0,03 g), Tap-Sensor 1,646 mm unter der Parkhöhe
  (Streuung 0,003 mm), T0 saß dreimal, Ablegen und Aufnehmen ohne Fehler. Diese
  Werte sind seit dem 23.12.2026 fest in `T0.cfg` eingetragen.
- Erster Lauf mit `DOCK_XY` bei diesen Werten, 20 Hübe bis 0,4 mm neben der
  Parkposition: T0 saß jedes Mal, Stoß 0,33 bis 0,54 g, Einfahren ohne Kontakt.
  Der Versatz änderte die Energie um 0,0028 (X) und 0,0023 (Y), Wiederholungen
  allein um 0,0019 und 0,0017. Deshalb kein Vorschlag, X und Y bleiben. Bei T0
  zeigt der Sensor also bis 0,4 mm keine Mitte; ob die Pins dabei leicht reiben,
  lässt sich daraus nicht ablesen. Größere Versätze und X und Y zugleich sind
  nicht gemessen.
- Derselbe Lauf, Höhe der ersten Berührung bei −0,4 / −0,2 / 0 / +0,2 / +0,4 mm:
  X −6,60 / −6,55 / −6,69 / −6,73 / −6,78, Y −6,51 / −6,56 / −6,60 / −6,76 /
  −6,81. Das reagiert deutlich auf den Versatz und deutet auf eine Mitte in
  Richtung Minus. `DOCK_XY` wertet seitdem diese Höhe aus statt der Energie.
- `DOCK_HEIGHT` für T1 und T2 mit Einfahrt auf Z 340: T1 streifte am Ende (0,15 g),
  T2 stieß an (0,33 g), der Lauf brach dort ab. Z 340 ist für beide zu tief. T1
  schaltet 4,53 mm unter der Parkhöhe (Streuung 0,010 mm). Ihre ADXL345 rauschen
  mit 0,035 g, der LIS2DW von T0 mit 0,008 g, die erste Berührung ist deshalb bei
  T1 nicht messbar.
- Zweiter Lauf mit `DOCK_XY` (T0, 30 Hübe, überall gesessen, Stoß bis 0,81 g):
  Y-Mitte bei −0,34 mm, also −10,64 statt −10,30, passend zum ersten Lauf. X
  ohne Vorschlag, am besten bei −0,2 mm, ab +0,6 mm streuen die Werte bis
  0,55 mm. Deshalb sucht `DOCK_XY` jetzt nur noch rund um die beste Stelle.
- T1 mit Einfahrt auf Z 341: wieder ein Stoß (0,23 g) auf den letzten Zehnteln in
  Y, bei Z 340 waren es 0,15 g. Die Tiefe ist also eher nicht die Ursache.
- `DOCK_MEASURE T=<n> Y=0.3 DEPTH=11` (Einfahrt auf Z 341, 0,3 mm weniger weit
  hinein), alle Tools saßen 3 von 3 Mal. T1 stieß ohne diesen Abstand mit 0,23 g
  an, bei T2 waren es auf Z 340 0,33 g. Der Schlitten fährt dort also in Y zu
  weit hinein:

  | Tool | Spitze beim Einfahren | Tap-Sensor unter Parkhöhe 352 | + 1,6 mm |
  |---|---|---|---|
  | T1 | 0,13 g | 4,680 mm | 348,92 |
  | T2 | 0,11 g | 4,750 mm | 348,85 |
  | T4 | 0,17 g | 4,265 mm | 349,34 |
  | T5 | 0,27 g, Kontakt 0,1 mm vor dem Ende | 5,553 mm | 348,05 |
- `DOCK_XY` mit T0, Suche zur besten Stelle, drei Hübe: Y-Mitte bei −0,36 mm
  (davor −0,34). X ohne Vorschlag, die Werte ändern sich dort kaum. Beide Läufe
  hatten fast dieselbe Homing-Abweichung in Y (+0,118 und +0,114 mm). T0 bleibt
  bei Y −10,30: es läuft dort sauber, und weiter hinten stießen T1 bis T5 an.
- T1, T2, T4 und T5 mit neuen Werten, nur zur Laufzeit gesetzt, Einfahrtiefe
  8,5 mm. Alle saßen 3 von 3 Mal, `DOCK_RELEASE` meldete alle frei (erkennt
  Stöße erst ab 0,25 g):

  | Tool | Parkhöhe | Y | Spitze Einfahren | Tap-Sensor unter Parkhöhe |
  |---|---|---|---|---|
  | T1 | 348,90 | −8,70 | 0,12 g | 1,520 mm |
  | T2 | 348,85 | −9,00 | 0,12 g | 1,611 mm |
  | T4 | 349,30 | −8,50 | 0,12 g | 1,613 mm |
  | T5 | 348,05 | −8,50 | 0,08 g, leichte Berührung am Ende | 1,648 mm |
- 13 echte Werkzeugwechsel in normaler Geschwindigkeit mit diesen Werten, ohne
  Heizung und ohne Fehler. Die Werte stehen seit dem 23.12.2026 fest in den
  Dateien von T1, T2, T4 und T5. T3 hat noch die alten (Beschleunigungssensor
  defekt).
- Test des Homings auf Z 100: `DOCK_PREPARE` lief durch, `POSITION_CHECK` senkte
  von Z 350 auf Z 100 ab. Beim Homen danach schaltete die Hauptplatine mit
  "Timer too close" ab. Vermutlich war der Rechner überlastet (Last 4,9 bei vier
  Kernen, KlipperScreen lief doppelt, dazu dauernde Positionsabfragen). Der Test
  von `POSITION_CHECK` steht damit noch aus.
- Erster Lauf von `DOCK_AUTO T=0 X=1 SAVE=0`: etwa 6 Minuten, ohne Fehler. Höhe,
  Y und Tiefe blieben, X-Vorschlag 5,77 statt 6,00 (aus den alten Rohdaten: −0,20).
- Sprung beim Homen in Y gefunden: `homing.cfg` homt Y zuerst, egal wo der Kopf
  in X steht. Von X 175 aus landete Y etwa 0,10 bis 0,12 mm anders als von X 6, 90
  oder 345. Leveln dazwischen, Höhe und Antastgeschwindigkeit änderten höchstens
  0,027 mm. Seitdem homt `homing.cfg` nach dem Zurückfahren auf X 345 Y 325 beide
  Achsen noch einmal: danach höchstens 0,012 mm, `max_shift` steht auf 0,1. Alle
  Y-Werte von davor können um diese 0,1 mm daneben liegen.
- `DOCK_AUTO T=ALL X=1` mit Speichern, noch im alten Ablauf: 26 Minuten, ohne
  Fehler. T0: X 6,00 auf 5,65 (der Probelauf davor schlug 5,77 vor, dazwischen lag
  die Änderung am Homing). T1, T2, T4, T5: Höhe, Y und Tiefe passten, in X keine
  klare Ebene, nichts geändert. T4 schlug beim Abtasten 0,2 mm neben seinem X-Wert
  (bei 278,2) mit etwa 10 g an, auf 278,0 war es ruhig. Positionsprüfungen im
  ganzen Lauf höchstens 0,025 mm.
- Probelauf in einem Zug (`T=ALL X=0 SAVE=0`): 412 s statt 26 Minuten, vier
  Positionsprüfungen, höchstens 0,022 mm. T1 und T2 stießen diesmal am Ende der
  Einfahrt an (0,110 g und 0,195 g, im Lauf davor 0,041 g und 0,053 g): beide
  liegen in Y an der Kante. T2 mit 0,3 mm früherem Halt: Einfahrt ruhig, aber
  erster Kontakt beim Anheben 4,9 mm tiefer und rund 30-fache Energie. Deshalb
  kleinerer Schritt (0,15 mm) und Vergleich des Anhebens vorher und nachher.
- T1 Y -8,70 auf -8,40, T2 Y -9,00 auf -8,85, je zweimal gemessen (Ende der
  Einfahrt rund 0,04 g, Anheben so sanft wie vorher), je zwei echte Wechsel.
- Versuch schnellerer Hub an T0 (`DOCK_XY T=0 PUSH_Y=1`, 3 und 6 mm/s): in Y nur
  ein Rand, etwa 0,5 mm Richtung Dock, zur anderen Seite bis 0,8 mm nichts. Keine
  Mitte, mit 6 mm/s dasselbe Bild. X bestätigt: 5,68 und 5,65. Y wird deshalb
  weiter über den Stoß am Ende der Einfahrt eingestellt.

## 250er

- Eingerichtet am 23.12.2026: Modul, `[dock_tune]` (max_shift 0,1, home_height 50),
  zweites Homing von Y und X aus der Mitte. X homt dort ohne Endschalter und sprang
  in 5 von 15 Fällen um einen ganzen Motorschritt (0,2 mm), mit `homing_rebound_y`
  19,9 statt 20 in 11 Durchgängen nicht mehr.
- Die Docks sind anders gebaut: Nach dem Sitz fährt der Kopf ohne Anheben gerade
  nach hinten heraus. `seat_margin` muss dort deshalb größer sein als am 350er
  (1,6 mm plus 2 mm Anheben vor dem Herausfahren). T0 dockt mit dem Schaltpunkt
  4,52 mm unter der Parkhöhe sauber, das ist der Ausgangswert für `seat_margin`
  am 250er. Die erste Berührung liegt dort erst nach dem Schaltpunkt und taugt
  nicht für die Einfahrtiefe.
- Erste Messung T0: Einfahrt ruhig (0,05 g auf den letzten 0,3 mm), 3 von 3 sitzen,
  Stoß höchstens 0,38 g, Rauschen 0,007 g, Position höchstens 0,012 mm.
- T0 fährt seit dem 23.12.2026 den Weg des 350ers: Parkhöhe 255,5 statt 257,5, im
  Dock erst 2 mm anheben, dann nach hinten. Einfahrhöhe (247,5) und Herausfahrhöhe
  (257,5) sind unverändert. Geprüft: langsam (10 mm/s) abgelegt und geholt, in
  1-mm-Schritten herausgezogen (Stoß höchstens 0,13 g, auch auf den neuen 4 mm
  zwischen Y +5,5 und +9,5), dann 3 Wechsel mit 100 mm/s. Schaltpunkt 2,52 mm unter
  der Parkhöhe, alle Hübe sitzen, Position höchstens 0,034 mm (Grenze 0,1).
  Tiefer als 255,4 ist nicht geprüft. T1 bis T3 fahren noch den alten Weg.
- Der Sprung in X ist damit nur seltener, nicht weg: Bei 21 Positionsprüfungen am
  Abend des 23.12.2026 kam er noch zweimal vor (-0,174 und +0,180 mm), einmal davon
  beim reinen Homen ohne Dockfahrt. Es ist also kein Schrittverlust. Offen.
- T1: alter Weg sauber (Schaltpunkt 4,29 mm unter der Parkhöhe, 3 von 3 sitzen, Stoß
  bis 0,96 g). Neuer Weg nur im Speicher geprüft: Schaltpunkt 2,30 mm, 3 von 3
  sitzen, Herausziehen frei (bis 0,23 g). Die Wechsel auf dem neuen Weg fehlen, der
  Sprung in X hat den Test vorher beendet. T1 bis T3 fahren weiter den alten Weg.
- Ursache des X-Sprungs: StallGuard rastet auf Vollschritte ein, und die Sprungstelle
  wandert (erst bei `homing_rebound_y` 20,0, zwei Stunden später bei 19,9). Behoben
  mit `[homing_phase]`: nach dem Homen wird X nach der Stellung der Motortreiber
  berichtigt. 30 von 30 Durchgängen auf demselben Motorschritt, 18 Sprünge berichtigt.
  Neu einmessen nach Arbeiten an Riemen, Riemenrädern oder Motoren.
- T1, T2 und T3 fahren seit dem 23.12.2026 auch den Weg des 350ers (Parkhöhe 255,5).
  Je Tool: alter Weg gemessen, langsam herausgezogen, 1 langsamer und 3 normale
  Wechsel, danach X höchstens 0,001 und Y höchstens 0,025 mm daneben.

  | Tool | Schaltpunkt alt | neu | Herausziehen bis | Stoß beim Anheben |
  |---|---|---|---|---|
  | T0 | 4,52 | 2,52 | 0,13 g | 0,40 g |
  | T1 | 4,29 | 2,28 | 0,23 g | 1,2 g |
  | T2 | 4,68 | 2,68 | 0,20 g | 0,54 g |
  | T3 | 4,18 | 2,20 | 0,60 g (einmal, erster mm) | 4,0 g |

  T3 schnappt beim Anheben mit rund 4 g ein, auf dem alten Weg genauso. Offen.
  `DOCK_AUTO` mit `SAVE=1` ist am 250er noch nicht gefahren.
- `DOCK_XY T=3` am 250er (23.12.2026, 36 Hübe, nichts gespeichert). X gegen den
  jetzigen Platz (229,5): bei 0 und +0,2 mm Stoß 2,4 bis 3,5 g, bei +0,4 mm sitzt
  das Tool nicht, von −0,2 bis −0,8 mm überall höchstens 0,56 g und richtig gesessen.
  Einen Vorschlag für X gab es nicht (keine linke Flanke bis −0,8 mm). Gegenprobe mit
  `DOCK_MEASURE T=3 X=-0.4`: 0,54 bis 0,58 g, 3 von 3 gesessen, Schaltpunkt 2,19 mm.
  Kandidat ist deshalb `params_park_x: 229.1`, Wechsel damit stehen noch aus.
  Den Vorschlag für Y (−18,33) nicht übernehmen: die erste Berührung streut an
  derselben Stelle um bis zu 6 mm.
- T3 am 250er steht seit dem 23.12.2026 auf `params_park_x: 229.1` (vorher 229.5).
  Langsam herausgezogen bis 0,21 g, danach 1 langsamer und 3 normale Wechsel ohne
  Fehler, Versatz X 0,000 und Y −0,006 mm. Y unverändert.
