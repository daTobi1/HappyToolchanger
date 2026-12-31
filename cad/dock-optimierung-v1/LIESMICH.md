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
- **Von innen, unter dem Dock:** frei. Hinter dem Profil und unter dem Dock sitzt im Drucker nichts, und die
  Gantry hat vorn nur in den beiden Ecken Teile (Umlenkrollen und Riemen), nicht zwischen den Docks.

## Befestigung: Haltewinkel an der Profilrückseite

Das Dock wird nicht mehr von oben geschraubt. Unter jedes Dock kommt ein gedruckter **Haltewinkel** (9 g):

- Auf der Werkbank wird er mit vier Zylinderkopfschrauben M3x10 von unten an das Dock geschraubt. Die Schrauben
  schneiden sich ihr Gewinde selbst in die vorgedruckten 2,8-mm-Löcher. Die Köpfe sind versenkt.
- Zwei rautenförmige **Passzapfen** am Winkel greifen in Taschen unten im Dock (`Dock_Passzapfen.png`). Damit sitzt
  der Winkel nur in einer Lage, gerade und ohne Spiel der Schraubenlöcher. Die linke Tasche passt genau, die
  rechte ist in der Breite 0,5 mm länger und gleicht Schwund aus.
- Im Drucker liegt die Leiste des Winkels an der Rückseite des Profils. Zwei Linsenkopfschrauben M4x10 gehen waagerecht
  in Nutensteine in der **hinteren** Profilnut. Den Schraubendreher setzt du gerade von innen an, unter dem
  Dock hindurch (siehe `Dock_Zugang.png`).
- Die Leiste an der Profilrückseite und die Auflage auf dem Profil richten das Dock aus: parallel zum Profil,
  rechtwinklig und alle Docks in einer Flucht. Der Keil in der oberen Nut hat jetzt etwas Luft und dient
  nur noch als Führung beim Aufsetzen.
- Bei Variante A wird der Rahmen auf der Werkbank mit zwei M4x25 und zwei M4-Muttern auf das Unterteil
  geschraubt. Die Muttern sitzen in Sechskanttaschen an der Unterseite.

## Die zwei Varianten

| | A: zweiteilig | C: einteilig |
|---|---|---|
| Teile je Dock | Unterteil + Rahmen + Haltewinkel | Dock + Haltewinkel |
| Gewicht (gerechnet) | 37,1 g + 21,7 g + 9,8 g, mit hinterer Platte 7,6 g mehr | 62,1 g + 9,7 g, mit hinterer Platte 7,2 g mehr |
| Ausrichtung am Profil | Haltewinkel an der Profilrückseite | Haltewinkel an der Profilrückseite |
| Rahmen rechtwinklig zum Unterteil | über zwei Schrauben, auf der Werkbank | fest eingedruckt |
| Platzbedarf im Drucker | wie heute | wie heute |
| Ordner | `variante-A` | `variante-C` |

**Einteilig (nur C):** Rahmen und Unterteil sind ein Stück. Der Rahmen kann nicht mehr schief oder verdreht
angeschraubt werden, es gibt eine Fuge weniger und ein Teil weniger. Nachteil: beim Wechsel muss immer das
ganze Dock neu gedruckt werden.

## Spalt vorn zwischen Dock und Druckkopf

Mit den getrennten Teilen (heute und Variante A) sind es im Modell 1,83 mm zwischen der Vorderseite des Cowls
und der vorderen Platte. Dabei ist die Lage der vorderen Platte auf dem Dock meine Annahme (bündig mit der
Dock-Vorderkante), nicht gemessen.

Beim **einteiligen Dock C ist der Spalt auf 1,0 mm gesetzt**. Die vordere Platte ist dafür um 0,83 mm nach
hinten dicker, ihre Vorderseite bleibt bündig auf dem Druckbett. Die vier Magnete der Platte sind mitgewandert
und sitzen damit 0,83 mm näher am Cowl, die Haut davor ist unverändert dünn. Die zwei senkrechten Bohrungen
der alten Befestigung von oben gibt es in C nicht mehr, sie werden nicht gebraucht.

## Hintere Platte fest am Dock

Die hintere Platte aus Fusion („350er Spacer“), die heute mit zwei M3-Schrauben und Langlöchern hinten ans
Dock geschraubt wird, gibt es jetzt fest angedruckt (`Dock_hintere_Platte.png`):

- `variante-C/Dock_einteilig_mit_hinterer_Platte.stl`: Dock, Rahmen und hintere Platte in einem Teil
- `variante-A/Dock_Unterteil_mit_hinterer_Platte.stl`: Unterteil und hintere Platte in einem Teil

Es entfallen zwei Schrauben und zwei Einschmelzmuttern je Dock, und die Platte kann nicht mehr schief sitzen.

### Druckkopf rechtwinklig halten: zwei Stellschrauben

Gemessen am Modell: Das Cowl liegt im Dock auf ganzer Länge flach auf (42 mm), dahinter steht der Fuß der
Backplate 9 mm frei über der hinteren Platte. Kippt der Kopf nach hinten, dreht er um die Hinterkante des
Docks. Weil der Hebel so kurz ist, machen schon 0,1 mm Luft unter dem Fuß etwa 0,6° Schräglage. So genau
druckt kein Drucker, deshalb reicht eine fest gedruckte Höhe allein nicht.

Lösung (`Dock_Stellschrauben.png`): Die gedruckte Auflage liegt 0,4 mm unter dem Fuß. Zwei
**Zylinderkopfschrauben M3x12** kommen von unten durch die Platte (bei x = ±18,5 mm) und stützen den Fuß links
und rechts. Sie schneiden ihr Gewinde selbst (Loch 2,8 mm, 9 mm tragende Länge) und halten dadurch ihre
Stellung. Stellbereich: von unter der Auflage bis gut 2 mm darüber.

Einstellen: Druckkopf ins Dock setzen, beide Schrauben von unten eindrehen, bis sie den Fuß gerade berühren
und der Kopf rechtwinklig steht. Mit links und rechts lässt sich auch seitliches Kippen ausgleichen. Die
Lippe hinten an der Platte bleibt und hält den Fuß gegen Zurückrutschen.

## Wie aus einem Guss (31.12.2026)

Beim einteiligen Dock (Variante C) waren die Umrisse der früheren Einzelteile noch zu sehen. Sie sind entfernt, oben vorher, unten neu:

![Dock aus einem Guss](Dock_aus_einem_Guss.png)

- **Front:** keine Rillen mehr zwischen Rahmen, Unterteil und Quersteg. Die Bettfase (0,4 mm) läuft nur noch um den Umriss und die zwei Fenster.
- **Spacer:** Rille hinten gefüllt, vordere Rundungen des Unterteils bis oben weitergeführt (vorher 0,3 mm Absatz), Umrisse der alten Langlöcher weg.
- **Rahmen:** zwei schmale Schlitze (0,06 mm, oben 0,5 mm) neben den Schenkeln geschlossen, vier Stellen, die 0,1 bis 0,2 mm überstanden, auf Rahmenhöhe gebracht.
- **Bleibt:** der Absatz von 0,6 mm unter dem Fuß der Backplate. Er ist Platz für die Stellschrauben.
- Geprüft: Körper gültig, ein Stück, keine Überschneidung mit Cowl T0 und T1, Backplate, Hotend-Mount und Haltewinkel. Sonst ist im Schichtvergleich nichts verändert. Alle Brückenbahnen liegen beidseitig auf. Skript: `quellen/guss.py`, nach `rast.py` ausführen.
- **STEP-Dateien korrigiert:** Die ersten STEP-Dateien des neuen Stands (Commit c8bc2c2f) wurden beim Einlesen nicht als geschlossener Körper erkannt, Ursache war die Bettfase der Front. `quellen/front.py` baut die Fase als Polygonstufen neu auf (Abweichung höchstens 0,02 mm, nur an der Fase). Danach lesen CadQuery und SolidCraft jede Datei als einen gültigen Körper mit gleichem Volumen. Die STL-Dateien für den Druck waren in Ordnung und sind unverändert. Nach `guss.py` immer `front.py` ausführen und die STEP-Datei zur Kontrolle wieder einlesen.

## Magnettaschen ganz geschlossen (31.12.2026, nachmittags)

Beim Druck des Stands c8bc2c2f waren die Decken der zwei inneren Taschen im Rahmen noch nicht ganz zu. Die Schräge am mittleren Fenster lief nach oben auseinander und schnitt ab 12,6 mm Druckhöhe in die Taschenwand und in die Decke. In der ersten Deckenschicht ließ der Slicer dort einen Streifen von 2 mm weg:

![Decke geschlossen](Magnettaschen_Decke_geschlossen.png)

- Das Fenster geht ab 11 mm Druckhöhe jetzt senkrecht nach oben, Wand und Decke sind geschlossen (350er und 250er). Die Front ist unverändert.
- Das Werkzeug braucht dort keinen Platz: Die Füllung endet bündig mit der Rahmenfläche, der vorderste Punkt von Cowl, Backplate, Hotend- und Orbiter-Mount liegt 1 mm dahinter.
- Geprüft mit `quellen/deckung.py`: vergleicht den Querschnitt je Schicht mit den Druckbahnen und findet fehlende Bahnen. Der gedruckte Stand zeigt genau die zwei Löcher, der neue keins, auch nicht mit „Brücken für Senkbohrungen: teilweise“. `bruecken_pruef.py` sieht nur Bahnenden, keine fehlenden Bahnen.
- Reihenfolge der Skripte: `rast.py`, `guss.py`, `front.py`, `fenster.py`.

## Magnete nachträglich einsetzen

Alle acht Magnete (6x3 mm) je Dock werden nach dem Druck eingeschoben, kein Druckstopp mehr.
Zum Druckkopf hin bleibt die dünne geschlossene Haut wie heute.

**Seit 30.12.2026 rasten die Magnete bei Variante C ein**, wie im Cowl und in der Backplate: Am Eingang jeder Tasche
sitzen zwei kleine Nasen mit 5,8 mm Abstand, dahinter liegt der Magnet frei. Der Stopfen kommt als zweite Sicherung dahinter.
Alle Taschen sind jetzt 6,15 mm breit (die zwei unten im Rahmen waren 6,10 mm). Variante A ist unverändert, dort halten nur die Stopfen.

![Rastnasen](Dock_Rastnasen.png)

**Korrektur vom 31.12.2026 nach dem ersten Druck (350er, ABS):** Die Decke über den vier Taschen im Rahmen war ausgefranst, an den zwei Taschen am Übergang zum Unterteil aufgerissen. Grund: Die Nasen reichten bis an die Decke, deshalb legte der Slicer die Brücke dort schräg und ein Teil der Bahnen endete in der Luft. Außerdem war die Decke nur zwei Schichten dick (0,4 mm).

- Die Nasen im Rahmen sitzen jetzt nur noch im hinteren Teil der Tasche (2,2 mm hoch, in Drucklage unten) und enden 1,1 mm unter der Decke.
- Die Decke ist 0,6 mm dick, das sind drei Schichten. Tasche, Magnet und Stopfen sitzen dafür 0,2 mm tiefer. Das kostet gerechnet grob 12 % Haltekraft an diesen vier Magneten.
- Geprüft im Slicer mit den Einstellungen des Drucks: alle Brückenbahnen gehen gerade von Wand zu Wand (`Dock_Taschendecke.png`). Gedruckt ist der neue Stand noch nicht.
- **Zuerst `variante-C/Magnettaschen_Probestueck_Dock.stl` drucken** (rund 19 Minuten, 5 g, Profil HT 2 Dock): linke Rahmenhälfte mit beiden Taschenarten. Das Loch in der Mitte muss bleiben, sonst legt Orca die Decke anders als im ganzen Dock.

![Decke der Magnettaschen](Dock_Taschendecke.png)

Links Rahmen (Magnet rot, Stopfen grün), rechts Unterteil. Der runde Stopfen ist vorn dünner, damit er an den Nasen vorbeigeht.
**Zum neuen Dock C die neuen Stopfen drucken.** Die neuen runden Stopfen passen auch in Docks ohne Nasen.

- **Vier Magnete im Unterteil:** von unten in die Bohrung legen, runden Stopfen hinterher drücken.
  Der Stopfen hat drei Quetschrippen und ein 2,5-mm-Loch in der Mitte, damit man ihn mit einer Schraube
  wieder herausziehen kann. Das Profil deckt die Stopfen ab.
- **Zwei Magnete oben im Rahmen:** von oben in den Schlitz schieben, Stopfen „oben“ hinterher.
- **Zwei Magnete unten im Rahmen:** bei A von unten in den Rahmen schieben, Stopfen „unten“ hinterher,
  danach Rahmen auf das Unterteil setzen. Bei C von unten durch das Unterteil schieben, langer Stopfen hinterher.
- **Polung:** wie beim heutigen Dock. Vor dem Eindrücken der Stopfen mit einem Druckkopf prüfen, dass jeder
  Magnet anzieht. Die Stopfen halten über die Klemmung, kein Kleber nötig.
  Einmal eingerastet geht ein Magnet nur schwer wieder heraus, deshalb die Polung **vor** dem Eindrücken prüfen.

Je Dock gibt es eine Druckplatte `Magnet_Stopfen_1_Dock.stl` mit allen acht Stopfen.

## Montage

1. Magnete und Stopfen einsetzen.
2. Auf der Werkbank: bei A den Rahmen mit 2x M4x25 und Muttern auf das Unterteil schrauben. Dann den
   Haltewinkel mit 4x M3x10 Zylinderkopf von unten anschrauben.
3. Zwei M4-Nutensteine in die hintere Profilnut legen.
4. Gantry nach unten fahren. Dock von oben aufsetzen, die Leiste des Winkels gleitet hinter das Profil.
5. Seitlich an das Nachbardock schieben, nach unten drücken und die zwei Linsenkopfschrauben M4x10 gerade von innen anziehen.

## Druck

- Lage: **Vorderseite auf dem Druckbett**, so liegen die STL-Dateien schon. Ohne Stützen.
- Die längsten Brücken sind dieselben wie beim heutigen Dock (Schraubenbohrung im Rahmen 7,9 mm,
  Unterteil 5 mm). Die neuen Magnetschlitze überbrücken höchstens 3,3 mm.
- Stopfen stehend drucken, der lange Stopfen von C liegt.
- Haltewinkel mit der Anlagefläche zum Profil auf dem Bett, so liegt die STL schon. Ohne Stützen.

## Drucken in ABS, Verzug

- Alle Teile haben rundum eine **0,4-mm-Fase an der Bettkante** (`Dock_Bettkante.png`). Sie fängt den
  Elefantenfuß ab, damit die Passflächen und die Nase zum Nachbardock stimmen.
- Einstellungen: 0,2 mm Schichthöhe, 4 Wände, 5 Boden- und Deckschichten, 40 % Füllung, Bett 105 bis 110 °C,
  Kammer 20 bis 30 Minuten vorheizen, Bauteillüfter aus (bei den Brücken höchstens 30 %).
- Ohne Rand (Brim) drucken, so gewünscht. Nach dem Druck in der geschlossenen Kammer abkühlen lassen.
- Am ehesten verzieht sich das einteilige Dock C: größte Auflage (etwa 71 x 81 mm) und scharfe Außenecken. Neigt der Drucker bei ABS zum Verziehen, ist Variante A sicherer.
- Beim einteiligen Dock C sind die Innenecken zwischen Rahmenschenkeln und Unterteil mit R4,4 ausgerundet
  (`Dock_Ausrundung.png`). Das macht den Dick-dünn-Übergang weicher und nimmt die Kerbe aus der Ecke.
- Die äußeren Ecken der Auflage sind nicht abgerundet, das würde die Außenform des Docks ändern.
- Die Auflagefläche zum Profil steht beim Druck senkrecht. Sie bleibt gerade, solange sich keine Ecke hebt.
  Nach dem Druck mit einem Lineal oder auf dem Profil prüfen.

## Was geprüft wurde

- Alle Teile sind ein geschlossener Körper, die STL-Netze sind fehlerfrei.
- Keine Berührung mit Cowl v2, Backplate, Hotend und Eddy im angedockten Zustand.
- Rastnasen (30.12.2026): eingerastete Magnete ohne Überschneidung, auf dem Weg nur an den Nasen Kontakt. Im Schichtvergleich mit dem Stand davor ist außerhalb der Taschen nichts verändert und es kommt kein nennenswerter Überhang dazu. Wie fest es einrastet, zeigt erst der Druck.
- Alle Magnete liegen frei in ihren Taschen. Die Stopfen überschneiden das Teil nur mit den Quetschrippen.
- Das Dock mit Haltewinkel lässt sich gerade von oben auf das Profil setzen, ohne Überschneidung.
- Der Haltewinkel berührt weder Cowl, Backplate, Hotend noch Eddy. Die M3-Löcher liegen voll im Material.
- Druckbarkeit Schicht für Schicht in der genannten Lage.
- Am ganzen Drucker (350er und 250er, alle Docks): Im Raum des Haltewinkels und im Weg des Schraubendrehers
  liegt kein festes Teil. Von der Gantry laufen dort nur die Riemen in den Ecken vorbei, außerhalb der Docks.

## Annahmen, die du vor dem Druck kurz prüfen solltest

- Die hintere Profilnut muss frei sein und Nutensteine M4 aufnehmen (normales 2020-Profil Nut 6).
- Unter dem Dock braucht der Winkel 17 mm Höhe direkt hinter dem Profil. In meinem Modell ist das frei.
  Schau bitte am echten Drucker, ob dort Kabel oder LED-Leisten liegen.
- Die Lage des Rahmens zum Unterteil habe ich aus deinen Fusion-Teilen übernommen und selbst zusammengesetzt.
- Die M3-Schrauben sitzen direkt im Kunststoff. Nicht überdrehen, handfest reicht.

## Empfehlung

**Variante C**, wenn du die Docks ohnehin neu druckst: am wenigsten Teile, der Rahmen steht garantiert
rechtwinklig. **Variante A**, wenn Rahmen und Unterteil getrennt
bleiben sollen, zum Beispiel in zwei Farben.

## Dateien

- `variante-X/*.stl`: Druckdateien in Drucklage, `*.step`: Einzelteile, `Dock_Variante_X_komplett.step`: Zusammenbau mit Magneten und Stopfen
- `Dock_A.png`, `Dock_C.png`, `Dock_Zugang.png`, `Dock_Bettkante.png`, `Dock_Passzapfen.png`, `Dock_Ausrundung.png`, `Dock_hintere_Platte.png`, `Dock_Stellschrauben.png`: Bilder
- `quellen/`: Skripte, mit denen die Teile erzeugt und geprüft wurden

## Nachtrag 26.12. abends: überflüssige Löcher geschlossen, Überhänge höchstens 45 Grad

Am einteiligen Dock (Variante C), Drucklage Vorderseite auf dem Bett:

- **Hintere Platte:** Die zwei Langlöcher und die Einschmelzlöcher dahinter im Dock sind geschlossen (auch bei Variante A mit Platte). Die Platte ist fest angedruckt, dort wird nichts mehr geschraubt. Die Magnetbohrung daneben ist dadurch rundum geschlossen.
- **Front:** Die alten senkrechten Schraubenbohrungen (4,2 mm) durch Rahmen und Unterteil sind geschlossen, ebenso die Mutter-Taschen unten, die nur Variante A braucht.
- **Rahmenschenkel:** Die offenen Kanäle in den Schenkeln (früher Platz für Schraube und Schraubendreher) sind gefüllt. Ihre Decke hing in Drucklage 7,7 mm weit frei, das war ohne Stütze nicht druckbar. In einer früheren Fassung dieser Beschreibung stand das fälschlich als kurze Brücke.
- **Die zwei 2,6-mm-Löcher** bei x ±7,6 bleiben offen. Sie gehören zum Halter für die Düsenauflage. (Sie waren am Abend kurz geschlossen, das war ein Fehler.) Der Haltewinkel hat darunter je einen 3 mm tiefen Freistich, falls die Schraubenspitzen unten durchstehen. Der Halter wird von oben geschraubt (am 26.12. bestätigt).
- **Passtaschen und Zapfen** (Dock und Haltewinkel) sind in Druckrichtung gestreckt: Dach und Unterseite 52 Grad steil statt genau 45. Dock und Winkel deshalb nur zusammen aus diesem Stand drucken.
- **Hintere Platte, zwei frei hängende Kanten:** unter dem mittleren Steg und unter der hinteren Lippe sitzt je ein 45-Grad-Keil. Der Keil unter der Lippe hat 0,2 mm Luft zum Fuß der Backplate.

Was bleibt: runde Löcher quer zur Druckrichtung (Magnetbohrungen 6,2 mm, Schraubenlöcher), Brücken über die Magnetschlitze (6,2 mm) und eine Brücke von 9,4 mm im Unterteil, beidseitig aufliegend. Sonst hängt nirgends mehr als 1,7 mm frei.

Geprüft nach der Änderung: Körper gültig, ein Stück. Keine Überschneidung mit allen sechs Cowls, Backplate, Hotend, Eddy, Lüfter, Mounts, Profil und Haltewinkel. Magnete und ihre Einschubwege frei. Gewicht voll gerechnet: einteilig 69 g, mit hinterer Platte 78 g.

**Nachtrag Zapfen am Haltewinkel:** Die Unterkante der beiden Passzapfen stand in Drucklage waagerecht 2,6 mm frei aus der Wand. Sie steigt jetzt von der Wand weg mit 45 Grad an. Je 0,2-mm-Schicht wächst der Zapfen höchstens 0,28 mm über die Schicht darunter hinaus (an der Kante, wo zwei Schrägen zusammenlaufen). Die Taschen im Dock sind unverändert.

Rastnasen: `quellen/rast.py` baut sie in die fertigen STEP-Dateien von Variante C ein (nach `dock1.py`, `spf.py` und `fase.py` ausführen, nur einmal). `rast_naht.py` ergänzt dabei schmale Flächen, die beim Einlesen des STEP fehlen, `rast_aus.py` schreibt STEP, STL und Stopfen, `rast_pruef.py` und `rast_schicht.py` prüfen.
