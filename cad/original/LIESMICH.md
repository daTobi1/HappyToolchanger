# Originaldrucker als CAD (Stand wie verbaut)

Zusammenbau von 350er (6 Werkzeuge) und 250er (4 Werkzeuge), wie auf den Fotos. Das neue Shuttle und das neue Dock aus `cad/neu` sind hier **nicht** enthalten.

Die großen Dateien liegen nur auf dem PC (`cad/original`, von Git ausgenommen):

- `Voron350_Original.step` / `.sc`
- `Voron250_Original.step` / `.sc`
- `Voron350_Leicht.sc`: 658 statt 1114 Teile, ohne Schrauben, Muttern, Lager-Kleinteile, Orbiter-Innenleben und Platinenbestückung. Panelklammern, MiniBFI, Displayrahmen und Heizblock sind vereinfacht (Abweichung unter 0,08 mm). Waben und alle übrigen Druckteile sind unverändert

![Druckköpfe](Druckkoepfe.png)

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
| Backplate | "Backplate Steahltchanger with eddy V2" aus "SC Dragonburner Spacer richtig" (Fusion) |
| Eddy-Sensor | Körper "Eddysensor" aus Fusion, an den Schraublöchern der Backplate V2 ausgerichtet |
| Cowls T0 bis T5 | "350 Magnetic Cowl 8x Magnet Polyhole Eingebettet" aus "Magnetic Dock 6x Polyholes 6m", in beiden Druckern dieselben |
| Hotend-Mount T0 | "Bambumount vorne (3)" mit "Orbiter 2.0 Mount (1)" aus "Bambu_Mount" / "SC Dragonburner Spacer richtig" |
| Hotend-Mount T1 bis T5 | "Bambumount hinten V2" mit "Orbiter 2.0 Mount V2" aus "SC Dragonburner Spacer richtig" |
| Spacer 5 mm hinter den Mounts | "Spacer" (4 mm) und "Körper123" (1 mm) aus "SC Dragonburner Spacer richtig", zusammen gleich `3d_modelle\Spacer.obj`. Cowl bis Backplate 29,0 mm, Mount 24 mm. Die neuere `Spacer.obj` in den Downloads hat nur 4 mm |
| Hotend | Kühlkörper "Bamblab_Hotend_Kühlkörper" aus "Bambu_Mount", Heizblock mit Düse "Kühlkörper (1)" aus "SC Dragonburner Spacer richtig". Der "Hotend v1" aus "DragonBurner" passt nicht zu den Mounts (Löcher 3,0 mm im Abstand 7,3 statt 3,15 mm im Abstand 6,85) |
| SHT36-Käfig, Dock, Lüfter | Fusion und Festplatte |
| Orbiter 2.0 | STEP |
| Umlenkungen vorne | MiniBFI (STL aus Downloads), ohne Türabstandshalter |
| Rückseite | Backpack Fysetc Hexa Fusion V1 |
| Durchführung hinten | "Umrilica Voron Kabel und PTFE Führung" aus Fusion: 350er `60mm_6tools_split_TPU`, 250er `60mm_4tools_split_TPU`, jeweils mit Deckplatte, Waben und Logo |
| Kabelführungen | in der Durchführung das Teil aus "All TPU Parts" (Fusion), am Werkzeugende `Large_Wire_Terminator_5.5mm` und dazwischen vier `Large_Wire_Clip_5.5mm` aus "Umbilical_Restraints" |
| Panelklammern | `corner_lock_body`, `lock_body` und `key_asymmetric` aus den Downloads, an den Seiten 4,5 mm, hinten 5,5 mm |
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
- Zuordnung der Bambumounts (vorne bei T0, hinten bei T1 bis T5) aus Namen und Passform abgeleitet; die Drehrichtung der Hotends (Schrift bei T0 vorne, sonst hinten) ist bestätigt
- Hotend-Mounts liegen vorn am Cowl an. Zwischen Heizblock und Eddy-Sensor bleiben rechnerisch 2,9 mm (T0) und 2,4 mm (T1 bis T5)
- Lüfter 3010 hinten um 0,45 mm gekürzt: Das CAD-Modell ist 10,45 mm tief, zwischen Cowl und Mount sind 10,0 mm Platz
- Zwei Klötzchen "Addon (1) (2)" aus dem DragonBurner-Dokument sind entfallen, sie steckten zur Hälfte in der Backplate V2
- Mittlere Wabeneinsätze am Rand umlaufend um 0,02 mm beschnitten, weil dort zwei Löcher den Rand genau berührten
- Filamentsensoren: Raster 102 mm nach Foto geschätzt, beim 250er zwei je Seite
- Panelklammern: Seiten 3 mm Scheibe plus 1,5 mm Schaumband (4,5er Klammern), Rückwand 4 mm plus 1,5 mm Schaumband (5,5er Klammern), beides bestätigt; Positionen nach Foto. Die Deckplatte der Durchführung steckt dadurch rechnerisch 0,2 mm in der Rückwand
- `Large_Wire_Relief_5.5mm` aus "Umbilical_Restraints" passt nicht in die Rohre dieser Durchführung (16,8 mm breit, Rohr 14,8 mm), das Teil aus "All TPU Parts" passt genau
- Lüfter am Octopus-Kühler: 4010 auf der vorderen Lochreihe
- Nevermore: beim 350er an der linken Bettschiene (Foto), beim 250er genau zwischen den Schienen; Front bündig hinter dem vorderen Profil
- Schleppkette: Länge und Lage der Halter nach Foto, Halter vor dem Drucken am Drucker nachmessen
- Kühler, Kamera, Z-Spanner, Cable Hide, Nevermore und Schleppkette sind in beiden Druckern verbaut (bestätigt)
- Verlauf von Kabel (5,5 mm) und PTFE (4 mm), Abstand der vier Clips; der Federdraht ist nicht dargestellt
- Einbaurichtung der Hexa-Platine im Backpack
- 250er: gleiche Haube und gleiches Backpack wie beim 350er
- Display: in beiden Druckern das BTT HDMI5. Beim 250er überschneidet sich der Halter auf jeder Seite 1 mm mit dem vorderen Skirt
- 350er Skirts vorne und hinten: vorhandene 300er Teile mit 25 mm glatter Verlängerung
- Achslänge in den MiniBFI

Docks stehen im 68er-Raster nebeneinander, Feinabweichungen aus der Druckerkonfiguration sind nicht abgebildet.
