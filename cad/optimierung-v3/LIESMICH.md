# Optimierung v3: Kabelführung und kürzere Schrauben

Stand vom 31. Dezember 2026. Alles ist am Rechner konstruiert und geprüft, gedruckt ist davon noch nichts.

![Explosionszeichnung](Explosion_v3.png)

![Änderungen v3](Bild_v3.png)

Grundlage sind das korrigierte Cowl v2 und die Mounts, wie sie heute am Drucker sind. Orange im Bild ist das Neue.

| Datei | Anzahl | Was ist neu |
|---|---|---|
| `Cowl_v3_T0` bis `T5` | je Kopf 1 | Rinne für das Kabel des Frontlüfters, Schraubenlöcher für den Orbiter-Mount tiefer, Luftkanäle ohne Leitbleche und Leitstege |
| `Hotend_Mount_v3_T0`, `Hotend_Mount_v3_T1-T5` | je Kopf 1 | Kabelkanal passend zur Rinne |
| `Orbiter_Mount_v3_T0`, `Orbiter_Mount_v3_T1-T5` | je Kopf 1 | Schraubenköpfe sitzen tiefer, damit 15 mm Gewinde reichen |
| `Backplate_v3` | je Kopf 1 | oberer Kabelkanal 5,0 statt 2,5 mm breit |
| `magnet-auflage/Backplate_v3_Magnetauflage_0_Punkte` bis `_4_Punkte` | je Kopf 1 in der passenden Stufe, statt `Backplate_v3` | wie `Backplate_v3`, dazu feste Auflage auf dem CNC-Shuttle mit Magneten statt Stellschrauben |
| `magnet-auflage/Magnet_Stopfen_Auflage_1_Backplate` | je Backplate 1 (zwei Stopfen) | sichern die Magnete der Auflage |
| `magnet-auflage/Auflage_Probestuecke` | 1 Mal je Drucker und Material, zuerst | fünf Stufen zum Testen am Shuttle |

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

## Luftkanäle ohne Leitbleche

Die vier Leitbleche im vorderen Ringkanal und die vier seitlichen Leitstege aus dem Cowl v2 sind weg. Der Kühlung brachten sie laut Rechnung nichts Messbares, beim Drucken begannen sie als freie Brücken oder schräge Überhänge. Die obere Schlitzkante ist innen jetzt mit 45 Grad abgeschrägt und trägt sich beim Druck selbst. Rechnung und Zahlen: `../leitblech-pruefung/LIESMICH.md`.

- Außenform, Schlitz und Austrittsöffnungen sind unverändert.
- Wo die Leitstege saßen, ist die Kanalwand rund 0,1 mm tiefer. Das ist ohne Bedeutung.
- Der gedruckte Cowl v2 T0 hat die Bleche noch und kann so bleiben.

## Drucken

Material und Profil wie beim Cowl v2 (`../druckpaket-v1/slicer-profile/LIESMICH.md`). Die STL liegen richtig.

- Cowl und Orbiter-Mount: Vorderseite auf dem Bett, ohne Stützen. Gegenüber vorher kommen keine freien Überhänge dazu.
- Cowl: Schicht für Schicht mit der Fassung davor verglichen. Es hängt rund ein Sechstel weniger Fläche frei. Neu ist nur ein 0,4 mm breiter Streifen (0,9 mm² je Cowl) an T1 bis T5.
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

## Backplate mit Magnet-Auflage

![Schnitt](../entwurf-backplate-auflage/Schnitt_heute_und_Entwurf.png)

Die beiden Stellschrauben unten entfallen. Die Backplate liegt mit zwei schrägen Flächen fest auf dem CNC-Shuttle, je Seite sitzt ein Magnet 6x3 dahinter. Die Auflage hält den Kopf 0,2 mm über den oberen Buchsen, das ist der am Drucker gemessene Spalt.

**Zuerst die Probestücke drucken**, denn ohne Schrauben lässt sich später nichts nachstellen:

![Probestücke](magnet-auflage/Auflage_Probestuecke.png)

Es gibt fünf Stufen, damit die Backplate auch auf anderen Druckern und mit anderem Material passt. Die Punkte stehen auf dem Probestück und auf der Backplate an derselben Stelle.

| Punkte | Auflage | Spalt an den oberen Buchsen (CAD) | Spalt an der unteren Buchse (CAD) | wofür |
|---|---|---|---|---|
| 0 | 0,2 mm dünner | -0,2 mm | -0,07 mm | Drucker druckt deutlich zu dick |
| 1 | 0,1 mm dünner | 0,0 mm | 0,13 mm | Drucker druckt etwas zu dick |
| 2 | Nennmaß | 0,2 mm | 0,33 mm | Maß vom 30.12.2026, hiermit anfangen |
| 3 | 0,1 mm dicker | 0,4 mm | 0,53 mm | Drucker druckt etwas zu dünn |
| 4 | 0,2 mm dicker | 0,6 mm | 0,73 mm | Drucker druckt deutlich zu dünn |

Die Spalte gelten für ein maßhaltig gedrucktes Teil. Ein negativer Wert heißt, dass der Kopf dann auf den Buchsen statt auf der Auflage sitzt. Stufe 0 passt also nur, wenn der Drucker wirklich zu dick druckt.

1. An einem gut eingestellten Kopf den Spalt an der unteren Buchse messen.
2. Unteren Zapfen in das Probestück schrauben, in jede Tasche von oben einen Magneten schieben, bis er einrastet. Er muss den Magneten im Shuttle anziehen.
3. Probestück ans Shuttle setzen. Beide Auflagen müssen ohne Lichtspalt und ohne Kippeln anliegen, und der Spalt unten soll dem Wert aus Schritt 1 entsprechen.
4. Die Backplate mit derselben Punktzahl drucken, auf demselben Drucker, mit demselben Material und Profil wie das Probestück.

Klemmt der Magnet zu fest oder zu locker, ist das unabhängig von der Stufe. Dann zuerst `../optimierung-v1/Magnet_Teststueck` drucken und die Klemmweite als `NECK` (Standard 5,8 mm) beim Erzeugen angeben. Andere Stufen gehen über `LUFT`, siehe `VAR` in `quellen/auflage_teile.py`.

**Mittlerer Magnet oben:** Im Original ist die Tasche 6,0 mm weit, nach unten zum Shuttle offen und hat ein Schraubloch für einen Magneten mit Senkloch. In allen fünf Stufen ist sie jetzt 6,15 mm weit für einen normalen Magneten 6x3 ohne Loch. Er wird **von hinten** eingeschoben und rastet hinter zwei Nasen ein (5,8 mm). Nach unten hält ihn eine 0,4 mm dünne Haut, denn dorthin zieht der Shuttle-Magnet. Schraube, Kleber und Stopfen braucht es nicht. Der Abstand zum Shuttle-Magneten ist im CAD rund 0,7 statt 0,4 mm, die Haltekraft dort also etwas kleiner. Polung: Er muss den Shuttle-Magneten anziehen.

![Mittlere Tasche](magnet-auflage/Mittlere_Tasche.png)

- Drucken: gleiche Lage und gleiches Profil wie die Backplate. **In den Magnettaschen keine Stützen.** Die 0,5 mm dünne Haut vor dem Magneten baut sich mit 0,15 mm Versatz je Schicht auf und überbrückt dabei 5,8 mm.
- Nach dem Umbau Z-Offsets, Tap und Andocken neu prüfen. Sitz und Haltekraft können sich ändern.
- Geprüft im CAD: alle fünf Körper gültig, Netze geschlossen, Auflageflächen am STL gemessen genau 0,1 mm auseinander. Überschneidung mit dem Shuttle und Magnetweg sind am Entwurf mit Nennmaß geprüft, die Überhänge an den Stufen 0 und 4 und am Nennmaß. Das Shuttle-Modell stammt aus der Community, der echte Sitz zeigt sich erst am Probestück.
- STEP gibt es vom Nennmaß (2 Punkte), die übrigen Stufen als STL.

## Ganzer Drucker (SolidCraft)

Nur auf dem PC, wegen der Größe nicht im Repo: `cad\optimiert\Voron350_Optimiert_v3.sc` und `Voron250_Optimiert_v3.sc`, dazu je eine STEP-Datei. Grundlage sind die Modelle mit Z-Spanner, die unverändert bleiben.

Stand vom 31. Dezember 2026, an jedem Werkzeug eingebaut:

- Cowl v3 ohne Leitbleche (Commit d5d46e3f), Hotend-Mount v3 und Orbiter-Mount v3.
- Backplate v3 mit Magnet-Auflage, Stufe 2 (Commit 89c562e9), mit zwei Magneten 6x3 unten, einem in der Mitte und zwei Stopfen. Die beiden alten Stellschrauben und der alte Mittelmagnet sind entfernt.
- Dock Variante C aus einem Guss, Rastnasen im Rahmen nur noch hinten (Stand 31. Dezember 2026, Commit c8bc2c2f mit korrigierter STEP-Datei), am 350er mit hinterer Platte. Die vier Magnete im Rahmen sitzen 0,2 mm tiefer, passend zu den neuen Taschen.
- Z-Spanner wie bisher.
- Die alte Backplate im Druckermodell war eine andere Fassung, bei der der Eddy-Sensor 1,5 mm tiefer saß. Der Sensor ist jetzt um 1,5 mm angehoben, wie bei der Backplate am Drucker.

Die neuen Teile sind orange. Die Köpfe heißen `Druckkopf T… optimiert (v3)`, die Docks `Dock T… einteilig (mit Rastnasen)`.

**Kollisionen**, in beiden Modellen gegen den ganzen Drucker geprüft: alle Cowls (T0 bis T3 am 250er, T0 bis T5 am 350er), dazu alle Docks sowie Mounts, Backplate und Magnete an T0 und T1. Mounts und Backplates der übrigen Werkzeuge sind dieselben Teile.

- Gefunden wurden Berührungen an Anlageflächen, Schrauben und Gewindeeinsätze in ihren Löchern und eine Orbiter-Schraube in der Backplate (9 mm³). Schrauben und Orbiter-Schraube überschneiden sich mit der alten Backplate genauso.
- Backplate und Shuttle überschneiden sich an der Auflage um rund 0,1 mm. Das ist Absicht: Im Modell sitzt der Kopf 0,2 mm tiefer, als die Auflage ihn am Drucker hält.
- SolidCraft konnte einige Paare nicht berechnen. Spacer und Hotend gegen den Hotend-Mount (T1) sind deshalb mit CadQuery nachgerechnet, ohne Unterschied zum alten Mount. Die neuen Docks konnte es gegen alle Nachbarteile rechnen, auch gegen das Aluprofil, ohne Überschneidung. Nur Dock T4 gegen T5 am 350er blieb wegen der Rechenzeit offen, die anderen Nachbardocks haben denselben Abstand und berühren sich nicht.

## Skripte

`quellen/bau.py` erzeugt die Änderungen, `pruef.py` und `kab.py` prüfen, `leit_weg.py` (mit `kanalprofil.py`) entfernt Leitbleche und Leitstege aus den Cowls v3 von Commit d2d0b3af, `vergleich.py` und `sicht.py` vergleichen alt und neu, `fin.py` und `fertig.py` schreiben STEP und STL, `kopf_backplate.py` und `kopf.py` setzen je Werkzeug einen Kopf zusammen, `einbau.py` baut Köpfe und Docks in die Druckermodelle ein.
