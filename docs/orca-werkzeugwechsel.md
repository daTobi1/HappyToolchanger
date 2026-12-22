# OrcaSlicer: Werkzeugwechsel ohne Fäden im Druck

## Das Problem

KTC merkt sich beim Befehl `T<n>` die Position und fährt das neue Tool genau
dorthin zurück. Stand dort noch der alte Druckpunkt, hing das frische Tool mit
nachtropfender Düse über dem Objekt, bevor Orca es zum Reinigungsturm schickte.
Im 350er-Profil stand dazu `G0 Z5`. Das ist eine absolute Höhe: ab 5 mm
Druckhöhe fährt der Kopf damit nach unten, in das Teil hinein.

## Die Lösung

Erst zum Reinigungsturm fahren, dann wechseln. Die gemerkte Position liegt damit
8 mm über dem Turm. Was beim Ablegen und Aufnehmen tropft, landet auf dem Turm,
und Orca spült anschließend an derselben Stelle weiter.

Druckereinstellungen, Maschinen-G-Code, „Filament wechseln“ (beide Drucker):

```
G1 Z{max(layer_z,max_layer_z)+8} F1800
{if has_wipe_tower}G1 X{wipe_tower_x[0]} Y{wipe_tower_y[0]} F12000{endif}
```

- `has_wipe_tower` ist nur wahr, wenn der Turm wirklich gedruckt wird. Ohne Turm
  bleibt der Kopf 8 mm über dem Druck stehen.
- `max_layer_z` ist bei „Objekt für Objekt“ nötig: dort beginnt `layer_z` beim
  zweiten Objekt wieder bei 0,2 mm, während das erste schon fertig daneben steht.

Im Start-G-Code steht zusätzlich `STANDBY={if ooze_prevention}1{else}0{endif}`
hinter `PRIME=1`. Nur mit Orcas Nachtropf-Verhinderung heizt Orca ein Tool vor
seinem Einsatz wieder auf, und nur dann senkt `PRINT_START` geprimte Tools um
40 °C ab.

## Geprüft

Mit OrcaSlicer 2.5.4 gesliced (zwei Würfel, zwei Tools), G-Code ausgewertet:
350er mit Turm, 350er ohne Turm, 350er Objekt für Objekt, 250er mit Turm. In
allen vier Fällen steht der Kopf beim Wechsel 8 mm über dem höchsten Punkt, mit
Turm über dessen Ecke, und die erste Extrusion danach liegt auf der richtigen
Schichthöhe. Ein echter Mehrfarbdruck steht noch aus.
