# Originaldrucker als CAD (Stand wie verbaut)

Zusammenbau von 350er (6 Werkzeuge) und 250er (4 Werkzeuge), wie auf den Fotos. Das neue Shuttle und das neue Dock aus `cad/neu` sind hier **nicht** enthalten.

Die großen Dateien liegen nur auf dem PC (`cad/original`, von Git ausgenommen):

- `Voron350_Original.step` / `.sc`
- `Voron250_Original.step` / `.sc`

## Herkunft der Teile

| Baugruppe | Quelle |
|---|---|
| Rahmen, Gantry, Bett | Voron 2.4r2 STEP, für den 350er auf Maß gestreckt |
| Skirts vorne, hinten, Ecken | "VORON 2.4 Stealth Skirts (neu)" aus Fusion |
| Skirts an den Seiten | angepasste Teile aus demselben Dokument: "350 (6)", "250 (6)", "Middle_Fan_Support", Wabeneinsatz; linke Seite gespiegelt |
| Lüfter und Lüftergitter an den Seiten | Voron 2.4r2 STEP |
| Display | BTT HDMI5 mit `btt_hdmi5_v12_mount` (Fusion) und `btt-hdmi5-v1_2-mount-frame_with_sides` (Downloads) |
| Fysetc CNC Shuttle | DraftShift/StealthChanger, UserMods azido-azide-azide |
| Tap-Fahne | nach dem 3D-Modell der DraftShift-Anleitung nachgebaut |
| Backplate, DragonBurner T0 bis T5, SHT36-Käfig, Dock | Fusion und Festplatte |
| Orbiter 2.0 | STEP |
| Umlenkungen vorne | MiniBFI (STL aus Downloads), ohne Türabstandshalter |
| Rückseite | Backpack Fysetc Hexa Fusion V1 mit 6er- bzw. 4er-Durchführung |
| Z-Antriebe | Fusion-Dokument "350 v2.4_z_drive_motor_tensioner_mod" (Mod von Dr-Info), vorne rechts aus dem linken Antrieb gespiegelt |
| Octopus-Kühler | Triple Fan Cooler: `Bracket`, `Top Plate`, `bracket_heatsert` (STL), Lüfter vereinfacht |
| Kamera | Angry CAM USB V2 von chri.kai.in, Front Mount mit 120-Grad-Abdeckung, mittig auf dem hinteren Gantry-Profil |
| Eckabdeckungen oben | Corner Cable Hide von samwiseg0 |
| Nevermore | Micro V6 (nevermore3d/Nevermore_Micro), Außenform und Maße aus den STL nachgebaut, innen vereinfacht, ohne Jalousie |
| Schleppkette hinten | dünne 10x11-Kette aus dem Voron-STEP, beide Halter eigene Konstruktion nach Foto (`Schleppkettenhalter_oben.stl`, `Schleppkettenhalter_unten.stl`) |
| Haube, Filamentsensor | Fusion und Festplatte |
| Spulenhalter | `Spulenhalter_body` aus Fusion, vorne links gespiegelt, Rolle 90 mm, Kugellager 608, `endcap-remixed-with-sc-logo` |

## Angenommen, nicht gemessen

- Höhe der Spulenhalter
- Filamentsensoren: Raster 102 mm nach Foto geschätzt, beim 250er zwei je Seite. Die Aussparung im Halter ist 4,5 mm tief, Schaumband und Scheibe sind im Modell zusammen 6 mm dick, deshalb überschneiden sie sich dort um 1,5 mm
- Lüfter am Octopus-Kühler: 4010 auf der vorderen Lochreihe
- Nevermore: beim 350er an der linken Bettschiene (Foto), beim 250er genau zwischen den Schienen; Front bündig hinter dem vorderen Profil
- Schleppkette: Länge und Lage der Halter nach Foto, Halter vor dem Drucken am Drucker nachmessen
- Kühler, Kamera, Z-Spanner, Cable Hide, Nevermore und Schleppkette sind in beiden Druckern verbaut (bestätigt)
- Verlauf der Umbilicals (nur vereinfachte Schläuche)
- Einbaurichtung der Hexa-Platine im Backpack
- 250er: gleiche Haube und gleiches Backpack wie beim 350er
- Display: in beiden Druckern das BTT HDMI5. Beim 250er überschneidet sich der Halter auf jeder Seite 1 mm mit dem vorderen Skirt
- 350er Skirts vorne und hinten: vorhandene 300er Teile mit 25 mm glatter Verlängerung
- Achslänge in den MiniBFI

Docks stehen im 68er-Raster nebeneinander, Feinabweichungen aus der Druckerkonfiguration sind nicht abgebildet.
