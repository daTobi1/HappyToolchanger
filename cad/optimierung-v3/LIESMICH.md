# Optimierung v3: Kabelführung und kürzere Schrauben

Stand vom 30. Dezember 2026. Alles ist am Rechner konstruiert und geprüft, gedruckt ist davon noch nichts.

![Explosionszeichnung](Explosion_v3.png)

![Änderungen v3](Bild_v3.png)

Grundlage sind das korrigierte Cowl v2 und die Mounts, wie sie heute am Drucker sind. Orange im Bild ist das Neue.

| Datei | Anzahl | Was ist neu |
|---|---|---|
| `Cowl_v3_T0` bis `T5` | je Kopf 1 | Rinne für das Kabel des Frontlüfters, Schraubenlöcher für den Orbiter-Mount tiefer |
| `Hotend_Mount_v3_T0`, `Hotend_Mount_v3_T1-T5` | je Kopf 1 | Kabelkanal passend zur Rinne |
| `Orbiter_Mount_v3_T0`, `Orbiter_Mount_v3_T1-T5` | je Kopf 1 | Schraubenköpfe sitzen tiefer, damit 15 mm Gewinde reichen |
| `Backplate_v3` | je Kopf 1 | oberer Kabelkanal 5,0 statt 2,5 mm breit |

Unverändert: 5-mm-Spacer, Hotend, Lüfter, Magnete und Magnet-Stopfen (`../optimierung-v2/Magnet_Sicherungen_1_Cowl.stl`).

## Was zusammengehört

- **Cowl v3 braucht den Hotend-Mount v3.** Der heutige Mount stößt an die Rinne. Der Mount v3 passt dagegen auch in ein Cowl v2, dann ohne Rinne.
- Orbiter-Mount v3 passt auf Cowl v2 und v3. Auf dem Cowl v2 nur Schrauben mit 15 mm Gewinde nehmen, 20 mm stoßen dort unten an.
- Backplate v3 ist einzeln tauschbar.
- Nicht mit den Mounts und Cowls aus `optimierung-v1` mischen.

## Kabel des Frontlüfters

![Kabelweg](Kabel_v3.png)

1. Den Lüfter so drehen, dass das Kabel oben herauskommt, von vorne gesehen links.
2. Lüfter einschieben, Kabel von oben in die Rinne legen. Zwei Paar kleine Nasen halten es.
3. Hotend mit Mount von hinten einschieben. Das Kabel läuft durch den Kanal im Mount nach hinten und dort seitlich durch den oberen Kanal der Backplate.

Platz ist für zwei Einzeladern bis etwa 1,5 mm oder ein rundes Kabel bis 2,4 mm. Vom Mount zur Backplate sind es 3,3 mm. Der Stecker passt nicht durch, das Kabel wird von der offenen Seite eingelegt.

## Schrauben des Orbiter-Mounts

Die Auflage der Schraubenköpfe liegt 5,9 mm (T1 bis T5) beziehungsweise 4,9 mm (T0) weiter vorne. Mit 15 mm Gewinde greift die Schraube 3,8 mm tief ins Cowl. Die Löcher im Cowl v3 sind nach dem Gewindeteil frei gebohrt, deshalb gehen dort auch Schrauben bis 20 mm.

## Drucken

Material und Profil wie beim Cowl v2 (`../druckpaket-v1/slicer-profile/LIESMICH.md`). Die STL liegen richtig.

- Cowl und Orbiter-Mount: Vorderseite auf dem Bett, ohne Stützen. Gegenüber vorher kommen keine freien Überhänge dazu.
- Hotend-Mount: Oberseite auf dem Bett, mit Stützen. Der Kabelkanal braucht sie auch, sie sind von der offenen Seite erreichbar.
- Backplate: Vorderseite auf dem Bett. Der Kanal ist nach unten offen und wird 5 mm überbrückt. Die Überhänge der Backplate sind nicht je Schicht geprüft, vor dem Druck in der Vorschau ansehen.

## Geprüft

- Kollisionen für T0 und T1 (Raster 0,2 mm) zwischen Cowl, Mounts, Backplate, Lüfter, Hotend, Spacer, Schrauben und Eddy: nichts Neues. Zwischen Backplate und Schraube bleiben die 14,8 mm³ von vorher.
- Einschubweg von Lüfter und Hotend mit Mount: frei.
- Boden des Kabelkanals über den Senkungen der Hotend-Schrauben: 1,25 mm.
- Wand zwischen Backplate-Kanal und Einsatzloch: 3,35 mm.
- Alle STL sind geschlossen. Bei den Cowls wurden dafür kleine Netzlöcher aus dem Export gefüllt.
- Das STEP der Backplate hat eine ungenaue Kante, die schon im Original steckt. Das STL ist davon nicht betroffen.
- Das Lüfterkabel selbst ist nicht modelliert. Festigkeit und Kühlung sind nicht neu gerechnet.

## Ganzer Drucker (SolidCraft)

Nur auf dem PC, wegen der Größe nicht im Repo: `cad\optimiert\Voron350_Optimiert_v3.sc` und `Voron250_Optimiert_v3.sc`, dazu je eine STEP-Datei. Grundlage sind die Modelle mit Z-Spanner, die unverändert bleiben.

- Getauscht an jedem Werkzeug: Cowl, Hotend-Mount, Orbiter-Mount, Backplate. Die neuen Teile sind orange und heißen `… optimiert (v3)`.
- Die alte Backplate im Druckermodell war eine andere Fassung, bei der der Eddy-Sensor 1,5 mm tiefer saß. Der Sensor ist jetzt um 1,5 mm angehoben, wie bei der Backplate am Drucker.

## Skripte

`quellen/bau.py` erzeugt die Änderungen, `pruef.py` und `kab.py` prüfen, `fin.py` und `fertig.py` schreiben STEP und STL, `einbau.py` baut die Teile in die Druckermodelle ein.
