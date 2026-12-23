# Dock-Feintuning automatisieren: Analyse für 250er und 350er

Stand: 2026-12-23

## Ergebnis

**Ein automatisches Feintuning ist machbar, und zwar ohne neue Hardware.** Der beste Sensor steckt schon in jedem eurer zehn Druckköpfe: der Beschleunigungssensor auf der Toolplatine. Er spürt, ob der Kopf im Dock angestoßen oder angehoben wird, während der leere Schlitten von unten hineinfährt. Eine ruhige Fahrt bedeutet, dass die Stifte treffen.

Für die Höhe reicht der vorhandene Tap-Sensor. Er meldet, ab welchem Z das Werkzeug richtig sitzt.

Meine Empfehlung:

1. **Zuerst eine Positionsprüfung.** Sie erkennt, wenn der Kopf Schritte verloren hat. Genau das war der Fehler von heute, und kein Dock-Tuning hätte ihn behoben.
2. **Dann die Sitzprüfung** mit Beschleunigungs- und Tap-Sensor. Ein offenes Projekt macht das bereits auf einem StealthChanger-artigen Drucker. Das Prinzip lässt sich in euer Kalibriermodul übernehmen, der Code aber nicht unverändert.
3. **Kameras und StallGuard nicht** für die Feinmessung verwenden. Beide sind am Dock zu ungenau.

Geprüft habe ich Configs, Module, den Code des fremden Projekts und je ein bis zwei Kamerabilder. An den Druckern wurde nichts bewegt oder gemessen.

## Was der Fehler vom 23.12. zeigt

Die Dock-Koordinaten waren nicht die Ursache. Laut dem Thread „Axis-Twist-Kalibrierung prüfen“ fuhr `CLEAN_NOZZLE` am 250er bis X 255,5 und schlug dort an. Der Kopf verlor Schritte und stand danach rund 2 mm zu weit links.

Der Vorfall liefert trotzdem eine nützliche Zahl. Mit rund 2 mm Versatz (nachgestellt 2,38 mm) scheiterte die Aufnahme, mit 1,5 mm Korrektur klappte sie sofort. Die Aufnahme verzeiht in X also vermutlich 0,5 bis 0,9 mm.

Daraus folgt eine Regel für jede Automatik:

- **Alle Werkzeuge sind gleich verschoben:** Der Nullpunkt stimmt nicht. Neu homen, die Docks nicht anfassen.
- **Nur ein Werkzeug ist verschoben:** Dieses Dock oder seine Koordinate stimmt nicht.

Ein Tuning ohne diese Unterscheidung hätte heute falsche Werte für alle vier Docks gespeichert.

## Wie die Aufnahme arbeitet

Der Schlitten fährt 10 mm unter der Parkposition in das Dock und hebt dann senkrecht an. Drei [Stifte am Werkzeug gleiten dabei in Buchsen am Schlitten](https://github.com/DraftShift/StealthChanger/wiki/Assembling), Magnete halten die Verbindung. Am höchsten Punkt (Z = `params_park_z`) fragt `VERIFY_TOOL_DETECTED` den Tap-Sensor ab.

Die Fehler sehen je nach Achse verschieden aus:

| Achse | Was bei falschem Wert passiert | Woran man es messen kann |
| --- | --- | --- |
| X und Y | Die Stiftspitzen treffen den Buchsenrand, heben das Werkzeug an und lassen es dann einrasten | Stoß und Wackeln am Werkzeug |
| Z zu tief | Das Werkzeug sitzt nicht ganz, der Tap-Sensor schaltet knapp oder gar nicht | Schalthöhe des Tap-Sensors |
| Z zu hoch | Das Werkzeug wird gegen das Dock gedrückt oder zu früh herausgehoben | Abstand zwischen Schalthöhe und Parkhöhe |

Die [StealthChanger-Anleitung](https://stealthchanger.com/calibration/dock_positions/) stellt Z von Hand genauso ein: anheben, bis der Tap-Sensor schaltet, dann 1 mm zugeben.

### Was an euren Werten auffällt

- **X ist sauber.** Die Docks liegen im Raster von rund 67,9 mm. Die Abweichung davon beträgt am 250er höchstens 0,13 mm, am 350er bis 0,30 mm (T5).
- **Y streut am 250er stärker:** von -16,5 (T0) bis -18,0 (T1 und T3). Ob das echt ist oder vom Einstellen nach Augenmaß kommt, würde eine Messung zeigen.
- **Z ist je Drucker für alle Docks gleich:** 257,5 und 352,0. Es wurde also vermutlich nie einzeln eingestellt.
- **Der 250er hebt sehr schnell in das Werkzeug:** mit 50 mm/s, der 350er mit 15 mm/s. Der Kommentar in der Config nennt 20 mm/s. Eine ungenaue Position trifft am 250er deshalb härter.

## Vorhandene Hardware im Vergleich

| Sensor | Wo vorhanden | Eignung am Dock | Rolle |
| --- | --- | --- | --- |
| Beschleunigungssensor | In allen 10 Werkzeugen (ADXL345 oder LIS2DW) | Sehr gut: misst direkt am Werkzeug im Dock | X und Y |
| Tap-Sensor | In allen 10 Werkzeugen | Sehr gut: schaltet, wenn das Werkzeug sitzt | Z und Ja/Nein-Kontrolle |
| X/Y-Endschalter | 350er: beide Achsen, 250er: nur Y | Gut | Positionsprüfung |
| StallGuard in X | Nur 250er | Grob: dreimal Homen streute bis 0,2 mm | Findet nur große Fehler |
| Eddy an T0 | Beide Drucker | Nicht am Dock, aber über einem festen Metallpunkt | Mögliche genaue Positionsprüfung |
| Kameras | 250er: 2, 350er: 3 | Schlecht: Übersichtsbilder | Höchstens Sichtkontrolle |

### Beschleunigungssensor

Im Dock hängt das Werkzeug still, deshalb fällt jeder Stoß auf. Dazu liefert der Sensor die Neigung aus der Schwerkraft: [1 mg entspricht etwa 0,06°](https://www.st.com/resource/en/application_note/an5551-precise-and-accurate-tilt-sensing-in-industrial-applications-stmicroelectronics.pdf). Damit wäre auch erkennbar, ob ein Werkzeug schief aufsitzt. Das ist meine Ergänzung und nicht erprobt.

Die Sensoren sitzen auf den Werkzeugen, nicht auf dem Schlitten. Für diese Messung ist das genau richtig. Die Hotend-Lüfter müssen dabei aus sein.

### Tap-Sensor

Er liefert nur Ja oder Nein, aber an einer gut messbaren Höhe. Verfolgt man diese Schalthöhe über X und Y, sollte sie steigen, sobald die Stifte am Rand aufsetzen. Das wäre eine zweite, unabhängige Messung ohne Beschleunigungssensor.

### Eddy-Sonde

Eure XY-Messungen mit der LDC1612-Spule haben einen Scheitel auf 1 bis 4 µm wiederholt. Fährt T0 nach dem Homen mit seiner Eddy über einen festen Metallpunkt, zeigt eine Verschiebung des Scheitels einen falschen Nullpunkt. Dafür müsste noch ein geeigneter Punkt gefunden werden.

### Kameras

In den drei Bildern (250er beide Kameras, 350er die erste) ist kein Dock scharf zu sehen. Ein Bildpunkt entspricht nach grober Schätzung 0,3 bis 0,5 mm. Für 0,1 mm bräuchte es eine Kamera am Schlitten oder am Dock samt Markern. Die beiden übrigen Kameras des 350ers habe ich nicht gesehen.

### StallGuard

Klipper warnt, dass die Erkennung [unter 10 Umdrehungen pro Minute](https://www.klipper3d.org/TMC_Drivers.html) unzuverlässig ist. Das sind bei euch rund 6,6 mm/s. Am Dock sollte die Messfahrt langsamer sein. Ein anderer CoreXY-Nutzer maß beim Homen [Streuungen von 0,6 bis 0,9 mm](https://klipper.discourse.group/t/klipper-sensorless-homing-false-triggers-repeatability-and-why-one-working-threshold-isnt-tuned-corexy-tmc5160/26260).

## Was es schon gibt

| Lösung | Was sie macht | Automatisch? |
| --- | --- | --- |
| [ktc-dock-autotune](https://github.com/ChrisFo8390/ktc-dock-autotune) | Sitzprüfung mit Beschleunigungssensor, dazu eine Suche mit echten Wechseln | Ja, Prototyp |
| [Dock Tuner](https://sdylewski.github.io/StealthChanger/SoftwareAndConfig/DockTuner/) | Schrittweise durch den Wechselpfad, Position von Hand nachstellen | Nein |
| [ToolConfig](https://github.com/dking484/ToolConfig) | Feines Verfahren per Tasten, dann wiederholte Testwechsel | Nur die Testwechsel |
| Euer `DOCK_CALIBRATE_*` | Position von Hand suchen, danach ein langsamer Testwechsel | Nur der Testwechsel |

### ktc-dock-autotune im Detail

Der leere Schlitten hebt bis zur Prüfhöhe in das Werkzeug und fährt wieder herunter. Das Werkzeug verlässt das Dock nie. Das wiederholt er in 0,25-mm-Schritten bis 0,5 mm nach jeder Seite in X und Y, je dreimal.

Pro Position bewertet er, wie stark das Werkzeug gestoßen wurde. Die Mitte des ruhigen Bereichs ist die neue Position. Im Beispiel des Autors war dieser Bereich in Y 1,5 mm breit, und bei 1 mm Versatz zu einer Seite wurde das Werkzeug nicht mehr erkannt. Das passt zur Größenordnung bei euch.

Der Autor nennt es einen Prototyp, getestet auf einem Drucker mit fünf Werkzeugen. Die Lizenz ist GPLv3 wie bei euren Toolchanger-Modulen, eine Übernahme mit Quellenangabe ist also möglich.

### Warum es bei euch nicht unverändert laufen darf

- **Der Schlitten gilt immer als leer.** Das Projekt liest `detected_tool_number`. Dieser Wert ist in eurem Modul ohne `detection_pin` immer -1, weil ihr das Werkzeug über den Tap-Sensor erkennt. Mit einem Werkzeug am Kopf würde der Schlitten trotzdem ins Dock fahren.
- **Jede Position gälte als Fehlschlag,** aus demselben Grund.
- **`UNSELECT_TOOL` fehlt.** Mit `require_tool_present: True` wird der Befehl nicht angelegt, und `INITIALIZE_TOOLCHANGER` bricht bei leerem Schlitten ab.
- **Der Z-Strom bliebe bei 0,8 A.** Am 250er hebt ihn erst das Makro vor einem Werkzeugwechsel auf 1,2 A an.
- **Die Sensornamen passen nicht.** Erwartet wird ein einheitlicher Name je Werkzeug. Bei euch sind ADXL345 und LIS2DW gemischt. `offset.py` findet den richtigen Sensor schon selbst.
- **Die erste Fahrt wäre zu schnell.** Sie nutzt die normale Wechselgeschwindigkeit, am 250er also 50 mm/s.

## Vorgeschlagener Ablauf

Ein neuer Befehl, zum Beispiel `DOCK_AUTOTUNE TOOLS=0,1,2,3`, baut auf eurer Dock-Kalibrierung in `offset.py` auf. Voraussetzung ist eine grob passende Position, die weiterhin von Hand kommt.

1. **Vorbereiten.** Homen, Gantry leveln und Bauraum auf Drucktemperatur bringen. Alle Werkzeuge hängen in den Docks, die Lüfter sind aus.
2. **Nullpunkt prüfen.** X und Y erneut homen und die Motorpositionen vergleichen. Bei mehr als 0,3 mm Unterschied abbrechen.
3. **Schlitten prüfen.** Die Tap-Sensoren aller Werkzeuge direkt abfragen. Meldet sich eines am Kopf, abbrechen.
4. **Z messen.** Langsam anheben, bis der Tap-Sensor schaltet, dreimal. Neue Parkhöhe = Schalthöhe + 1 mm.
5. **X und Y abtasten.** Rund um die aktuelle Position anheben und absenken, erst X, dann Y. Je Position Stoß, Wackeln, Neigung und Schalthöhe aufzeichnen.
6. **Mitte bestimmen.** Den ruhigen Bereich suchen und seine Mitte vorschlagen. Liegt die alte Position höchstens 0,15 mm daneben, bleibt sie.
7. **Alle Werkzeuge vergleichen.** Sind alle in dieselbe Richtung verschoben, liegt es am Nullpunkt. Dann nichts übernehmen.
8. **Testen.** Einen langsamen Wechsel mit der neuen Position fahren, das kann `DOCK_CALIBRATE_CYCLE` heute schon. Danach mehrere mit normalem Tempo.
9. **Bestätigen lassen.** Die Webapp zeigt alt, neu und Messkurve. Geschrieben wird erst nach deinem Klick.

Je Werkzeug sind das etwa 27 bis 51 Hübe. Ich schätze 2 bis 5 Minuten pro Werkzeug, ohne Aufheizen.

### Genauigkeit

Bei 0,25 mm Schrittweite sind die Ränder auf etwa 0,25 mm bekannt. Für die Mitte erwarte ich 0,1 bis 0,2 mm. Das genügt, wenn die Aufnahme wie vermutet 0,5 bis 0,9 mm verzeiht.

Werkzeuge mit sehr breitem ruhigem Bereich bekommen keinen neuen Wert, weil kein Rand gefunden wird. Das ist kein Fehler, die alte Position ist dann sicher.

## Sicherheit und Grenzen

- **Ein Werkzeug kann aus dem Dock fallen,** wenn es schief angehoben wird. Deshalb höchstens 1 mm Suchbereich, nie über die Prüfhöhe hinaus und beim ersten Mal nur unter Aufsicht.
- **Ruhig heißt nicht reibungsfrei.** Gleitet ein Stift an der Buchsenwand, ohne das Werkzeug zu bewegen, sieht der Sensor nichts. Der Testwechsel am Ende bleibt Pflicht.
- **Wärme verschiebt die Höhe.** Ein Aluminiumprofil von 350 mm wächst bei 30 K um etwa 0,24 mm. Hinzu kommt der Restfehler der Eddy beim Z-Nullpunkt. Gemessen wird deshalb im warmen Zustand.
- **Mechanik lässt sich nicht wegrechnen.** Verschlissene Buchsen, ein lockeres Dock oder ein schiefes Dock fallen in der Messung auf, brauchen aber Handarbeit.
- **Nach einer gescheiterten Aufnahme gibt es heute keine Erholung.** In beiden Configs fehlt ein `error_gcode`. Sinnvoll wäre: aus dem Dock fahren, X und Y neu homen, einmal wiederholen, sonst pausieren.

## Umsetzung in Stufen

| Stufe | Inhalt | Nutzen | Risiko |
| --- | --- | --- | --- |
| 1 | Positionsprüfung und `error_gcode` mit einem zweiten Versuch | Fängt Fehler wie heute ab | Gering |
| 2 | Nur messen: Z-Schalthöhe und Stoßkurve an der aktuellen Position | Zeigt, ob die Sensoren am Dock brauchbare Signale liefern | Gering, das Werkzeug bleibt im Dock |
| 3 | X und Y abtasten, Vorschlag und Bestätigung in der Webapp | Das eigentliche Feintuning | Mittel, erster Lauf unter Aufsicht |
| 4 | Eddy über festem Metallpunkt als genaue Positionsprüfung | Vor allem für den 250er ohne X-Endschalter | Gering |

Stufe 2 entscheidet, ob sich Stufe 3 lohnt. Ich würde am 350er beginnen, weil er für X und Y Endschalter hat und langsamer in das Werkzeug hebt.

Unabhängig davon wäre ein mechanischer X-Endschalter am 250er die einfachste Verbesserung. Er macht das Homen genauer und die Positionsprüfung deutlich schärfer.

## Offene Punkte

- Liefern die Sensoren im Dock ein klares Signal? Das klärt erst Stufe 2.
- Welche Achse des Sensors zeigt nach oben? `axes_map` ist je nach Platine verschieden eingetragen, für die Neigung muss das stimmen.
- Lässt sich der Schlitten mit den heutigen Makros leer fahren und homen? `homing_override` ruft `INITIALIZE_TOOLCHANGER` auf, und das verlangt ein Werkzeug.
- Wie die Prusa XL und der Snapmaker U1 ihre Docks vermessen, konnte ich nicht belegen. Die gefundenen Seiten beschreiben es nicht.

## Quellen

- [ktc-dock-autotune: Beschreibung und Code](https://github.com/ChrisFo8390/ktc-dock-autotune)
- [StealthChanger: Dock Positions](https://stealthchanger.com/calibration/dock_positions/) und [Assembling](https://github.com/DraftShift/StealthChanger/wiki/Assembling)
- [Dock Tuner](https://sdylewski.github.io/StealthChanger/SoftwareAndConfig/DockTuner/) und [ToolConfig](https://github.com/dking484/ToolConfig)
- [Klipper: TMC Drivers](https://www.klipper3d.org/TMC_Drivers.html)
- [Klipper-Forum: Streuung beim Homen ohne Endschalter](https://klipper.discourse.group/t/klipper-sensorless-homing-false-triggers-repeatability-and-why-one-working-threshold-isnt-tuned-corexy-tmc5160/26260)
- [Klipper-Forum: Kontakt mit Beschleunigungssensor finden](https://klipper.discourse.group/t/find-z-contact-with-accelerometer/25173)
- [ST AN5551: Neigungsmessung](https://www.st.com/resource/en/application_note/an5551-precise-and-accurate-tilt-sensing-in-industrial-applications-stmicroelectronics.pdf)
- Eigene Unterlagen: Configs beider Drucker, `toolchanger.py`, `tool_probe_endstop.py`, `offset.py`, `docs/WIEDEREINSTIEG.md`
