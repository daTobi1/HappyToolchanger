# Entwurf: Backplate mit passgenauer Auflage und Magneten

Stand 30. Dezember 2026. Freigegeben und übernommen als `../optimierung-v3/Backplate_v3_Magnetauflage`. Dieser Ordner zeigt den Entwurf ohne den breiteren Kabelkanal, nicht drucken.

![Schnitt](Schnitt_heute_und_Entwurf.png)

![Magnet einschieben](Magnet_einschieben.png)

- Die beiden Stellschrauben unten entfallen, ihre Löcher sind zu. Die Auflagen liegen flächig auf den schrägen Flächen des CNC-Shuttles (rund 30 mm² je Seite).
- In jede Auflage kommt von oben ein Magnet 6x3 und dahinter ein Stopfen, Klemmweite 5,8 mm und Nasen wie beim Cowl.
- Vor dem Magneten bleiben 0,5 mm Kunststoff. Über dem Shuttle-Magneten ist die Auflage 0,15 mm vertieft, damit sie auf dem Aluminium trägt und nicht auf dem Magneten.
- Polung: Der neue Magnet muss den im Shuttle anziehen.

## Geprüft (nur CAD)

- Auflage zum Shuttle: Abstand 0,00 mm, keine Überschneidung.
- Einschubweg des Magneten hinter den Nasen frei. Wände neben der Tasche 1,8 und 2,1 mm.
- Shuttle senkrecht heraus: Auflage bleibt bis 22 mm Hub überall mindestens 0,6 mm frei (das heutige Teil 0,9 mm).
- Zugkraft, ideale volle Magnete N42: rund 6,6 N je Paar bei 0,65 mm Abstand. Der Shuttle-Magnet hat ein Loch, real ist es weniger. Die heutige Kraft an den Schrauben ist nicht gemessen.

## Offen

- Die Auflage hält den Kopf 0,2 mm über den oberen Buchsen (`LUFT` in `auflage.py`), so am Drucker gemessen (30.12.2026). Gemessen ist ein Wert, nicht jeder Kopf einzeln.
- Das Shuttle-Modell stammt aus der Community. Lage der schrägen Flächen und Magnete am echten Teil prüfen.
- Ohne Schrauben gleicht nichts mehr Drucktoleranzen aus. Vorschlag: Probestück oder Auflagen in 0,1-mm-Stufen drucken.
- Druckbarkeit der schrägen Haut ist nicht geprüft.
- Danach Z-Offsets, Tap und Dockhöhe kontrollieren, weil sich Sitz und Haltekraft ändern können.
- Grundlage ist die Backplate aus `Druckkopf_v2`. Der breitere Kabelkanal aus `optimierung-v3` ist noch nicht enthalten.

`auflage.py`: CadQuery, `python auflage.py <Backplate.step> <Ausgabename>`.
