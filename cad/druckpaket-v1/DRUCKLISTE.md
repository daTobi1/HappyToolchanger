# Druckpaket v1: optimierte Variante komplett

Stand 26. Dezember 2026. Alles ist am Rechner konstruiert und geprüft, noch nichts gedruckt.
**Erst einen Kopf und ein Dock drucken und ausprobieren, dann den Rest.**

> **Seit 30. Dezember 2026 gibt es Druckkopfteile v3** in `../optimierung-v3`: Kabelführung für den Frontlüfter, breiterer Kabelkanal in der Backplate, Orbiter-Mount für Schrauben mit 15 mm Gewinde. Für neue Köpfe Cowl, Hotend-Mount, Orbiter-Mount und Backplate von dort drucken, statt `druckkopf/Cowl_v2_T0` bis `T5`. Magnet-Stopfen und Dock bleiben wie hier. Ohne Stellschrauben am Shuttle: `magnet-auflage/Backplate_v3_Magnetauflage_…` statt `Backplate_v3`, dazu je Kopf 2 weitere Magnete 6x3 und zwei Stopfen. Davor `magnet-auflage/Auflage_Probestuecke` drucken und die passende von fünf Stufen auswählen. Für den 350er und 250er ist Stufe 2 vorgesehen (`Backplate_v3_Magnetauflage_2_Punkte`).

Das Paket enthält die empfohlenen Stände:

- **Druckkopf:** Cowl aus `optimierung-v2` (geschlossene Front, Frontlüfter von hinten, Ringkanal um die Düse, Magnete nachträglich). Es passt zu den heutigen Mounts. Hotend-Mount, Orbiter-Mount, Spacer, Backplate und SHT36-Halter bleiben, wie sie sind.
- **Dock:** Variante C aus `dock-optimierung-v1` (Rahmen und Unterteil ein Teil, Haltewinkel von hinten am Profil, Magnete nachträglich, Spalt vorn 1,0 mm).
- **Z-Spanner:** aus `z-riemenspanner-v1` (Spannen von oben, Rolle geführt), ersetzt die Halter der vier oberen Z-Umlenkrollen.

Die Dateien hier sind Kopien. Beschreibung, STEP-Dateien und Rechnungen stehen in den Ursprungsordnern.

## Was drucken

| Datei | je Werkzeug | 350er (6 Werkzeuge) | 250er (4 Werkzeuge) |
|---|---|---|---|
| `druckkopf/Cowl_v2_T0` bis `T5` | 1, passend zur Nummer | T0 bis T5 | T0 bis T3 |
| `druckkopf/Magnet_Sicherungen_1_Cowl` | 1 Platte (8 Stopfen) | 6 | 4 |
| `dock/Dock_einteilig_mit_hinterer_Platte` oder `dock/Dock_einteilig` | 1 | 6 | 4 |
| `dock/Haltewinkel` | 1 | 6 | 4 |
| `dock/Magnet_Stopfen_1_Dock` | 1 Platte (8 Stopfen) | 6 | 4 |
| `z-spanner/Z-Spanner_Gehaeuse` | | 4 je Drucker, zuerst 1 zur Probe | 4 je Drucker |
| `z-spanner/Z-Spanner_Schlitten` (`_mehr_Spiel` nur, falls er klemmt) | | 4 je Drucker, zuerst 1 zur Probe | 4 je Drucker |
| `druckkopf/Magnet_Teststueck` | | 1 Mal insgesamt, zuerst | |

- T0 hat das um 180 Grad gedrehte Hotend, deshalb ein eigenes Cowl. Der 250er nimmt dieselben Cowls T0 bis T3.
- **Welches Dock:** `Dock_einteilig_mit_hinterer_Platte` überall dort, wo heute die hintere Platte an das Dock geschraubt ist. Sie ist dann fest angedruckt und entfällt als Einzelteil. `Dock_einteilig` dort, wo heute keine Platte sitzt.

## Einstellungen

Fertige OrcaSlicer-Profile je Teil: `slicer-profile/LIESMICH.md`. Grundwerte daraus:

- ABS oder ASA, Schicht 0,2 mm, 4 Wände, 40 % Füllung, 5 Deck- und Bodenschichten.
- Ohne Stützen. Alle STL liegen schon richtig: Cowl und Dock mit der Vorderseite auf dem Bett, Haltewinkel mit der Anlagefläche zum Profil auf dem Bett.
- Für Brücken und Überhänge etwas Bauteillüfter. Geschlossener, warmer Bauraum gegen Verzug.
- Zuerst das Teststück drucken und prüfen, wie fest ein Magnet 6x3 mm und ein Stopfen klemmen. Bei Bedarf Fluss oder Lochausgleich anpassen.

## Was man dazu braucht (je Werkzeug)

| Teil | Anzahl | wofür |
|---|---|---|
| Magnet 6x3 mm | 19: 8 für das Cowl, 8 für das Dock, 3 für die Backplate mit Magnet-Auflage (2 in der Auflage, 1 oben in der Mitte). 350er 114, 250er 76, zusammen 190 | wie heute, können aus den alten Teilen übernommen werden |
| M3x10 Zylinderkopf | 4 | Haltewinkel an das Dock, schneidet sich in die 2,8-mm-Löcher |
| M4x10 Linsenkopf mit M4-Nutenstein | 2 | Haltewinkel an die hintere Nut des 2020-Profils |
| M3x12 Zylinderkopf | 2 | Stellschrauben unter dem Fuß der Backplate, nur beim Dock mit hinterer Platte |

Je Ecke für den Z-Spanner: Sechskantschraube M4x20 (DIN 933), Scheibe M4, Stoppmutter M4 (DIN 985), Zylinderstift 5x28, 2x M5x16. Einbau: `../z-riemenspanner-v1/LIESMICH.md`.

Die Schrauben am Druckkopf bleiben die heutigen.

## Reihenfolge

1. Teststück, dann ein Cowl (am besten T1) und ein Dock mit Winkel und Stopfen drucken.
2. Magnete mit richtiger Polung einsetzen. Vor dem Eindrücken der Stopfen mit dem Gegenstück prüfen, dass jeder Magnet anzieht.
3. Kopf umbauen: Lüfter von hinten ins Cowl schieben, Hotend mit Mount von hinten einschieben, verschrauben wie heute.
4. Dock: Haltewinkel auf der Werkbank anschrauben, im Drucker an der hinteren Profilnut befestigen, Stellschrauben einstellen.
5. Andocken von Hand und langsam per Makro testen. Danach Düsen-Offsets, Z und die Dock-Position neu einmessen, PID bei laufendem Bauteillüfter neu einmessen.
6. Wenn alles passt, die übrigen Werkzeuge drucken.

## Geprüft

- Alle sechs Cowls gegen Dock und Haltewinkel im angedockten Zustand: keine Überschneidung.
- Dock und Haltewinkel gegen Backplate, Hotend (beide Lagen), Eddy, Lüfter, Mounts, Zapfen und Magnete: keine Überschneidung.
- Am ganzen Drucker (350er mit 6 Docks, 250er mit 4): kein festes Teil im Bereich des Haltewinkels und des Schraubendreherwegs.

## Vorher am Drucker ansehen

- Die hintere Nut des Dock-Profils muss frei sein, und unter dem Dock hinter dem Profil müssen 17 mm frei sein.
- Der Spalt vorn (1,0 mm) und die Höhe der hinteren Platte beruhen auf der Lage der Teile im Modell. Am ersten Dock nachmessen.
- Das Lüfterkabel ist im Modell nicht enthalten.

## Stand der Dock-Dateien

**31.12.2026: Dock C, Magnettaschen im Rahmen geändert.** Beim ersten Druck war die Decke der Taschen aufgerissen. Nasen jetzt nur hinten, Decke drei statt zwei Schichten. Außerdem sind die sichtbaren Umrisse der früheren Einzelteile an Front und Spacer weg. Am Nachmittag kam noch eine Korrektur dazu: Wand und Decke der zwei inneren Taschen sind jetzt ganz geschlossen (G-Code `Dock_v31Dez…` ist damit überholt). Nur diesen Stand drucken, ältere G-Codes mit „Rastnasen“ im Namen nicht mehr verwenden. Vorher `dock/Magnettaschen_Probestueck_Dock` drucken (19 min, 5 g, HT 2 Dock) und Magnet samt Stopfen einsetzen.

**30.12.2026: Dock C mit Rastnasen für die Magnete.** Dock und Stopfen zusammen aus diesem Stand drucken. Schon gedruckte Docks ohne Nasen bleiben verwendbar, dort halten die Stopfen die Magnete. Vorher erzeugter G-Code enthält die Nasen noch nicht.

Seit dem 26.12. abends: Langlöcher, alte Schraubenbohrungen und offene Kanäle im Dock geschlossen, kein Überhang über 45 Grad mehr, Passzapfen steiler. Dock und Haltewinkel nur zusammen aus diesem Stand drucken. Einzelheiten in `../dock-optimierung-v1/LIESMICH.md`.

## Ganzer Drucker mit den optimierten Teilen (SolidCraft)

Nur auf dem PC, wegen der Größe nicht im Repo: `cad\optimiert\Voron350_Optimiert.sc` und `Voron250_Optimiert.sc`, dazu je eine STEP-Datei.

- Grundlage ist der Zusammenbau „wie heute“ aus `cad\original`. Getauscht sind nur die Cowls an allen Werkzeugen und die Docks. Neu dazu kommen Haltewinkel und Dock-Magnete.
- Die getauschten Teile sind orange und tragen „optimiert“ im Namen: Baugruppen `Dock T0 optimiert` usw., Teile `Cowl T0 optimiert (v2, geschlossene Front)`, `Dock einteilig optimiert`, `Haltewinkel optimiert`.
- 350er: Dock mit fest angedruckter hinterer Platte. 250er: Dock ohne hintere Platte (Annahme, weil die Platte in Fusion „350er Spacer“ heißt).
- Nicht enthalten: Magnet-Stopfen, die Schrauben des Haltewinkels und der Halter der Düsenauflage.
- Geprüft im ganzen Drucker: Dock und Haltewinkel überschneiden sich mit keinem anderen Teil. Die Cowls zeigen nur die gleichen kleinen Berührungen mit Lüfter (Rastnasen, 3,1 mm³), Orbiter-Gehäuse und Mount wie das heutige Cowl.
- SolidCraft zeigt am Dock mit hinterer Platte zwei Flächen nicht an (Darstellung, der Körper ist gültig).
- Skript: `quellen/asm3.py`.

### Mit Z-Spanner

Ebenfalls nur auf dem PC: `cad\optimiert\Voron350_Optimiert_Z-Spanner.sc` und `Voron250_Optimiert_Z-Spanner.sc`, dazu je eine STEP-Datei. Die Dateien ohne diesen Zusatz sind unverändert. Gespeichert mit SolidCraft 0.75.

- In jeder oberen Ecke sind alter Halter, Rollenblock und M3-Mutter ersetzt durch die Baugruppe `Z-Spanner optimiert vorn links` usw.
- Geprüft bei heutiger Rollenposition: frei von Eckabdeckungen, Profilen, Riemen und Gantry. Gemeldet werden nur zwei Modellreste: eine M5x16 gegen einen Nutenstein, der noch an der alten Stelle steht (am Drucker auf 35,2 mm Abstand schieben), und ein zweites, schmaleres Rollenmodell, das in der 9-mm-Rolle steckt.
- 250er hinten rechts: Abstand zum Cable Cover bei Z max am Drucker ansehen, weiter unten kann der Schlitten anstoßen.
