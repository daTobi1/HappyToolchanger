# CAD: StealthChanger-Baugruppen, neues Shuttle, neues Dock

Stand: erster CAD-Entwurf. Nichts davon ist gedruckt oder am Drucker getestet.

## Shuttle mit V-Sitz (`Shuttle_V-Sitz.step`, `.stl`, `Shuttle_Tap-Fahne.stl`)
Ersetzt Stift und Hülse als Führung. Die Tools bleiben unverändert.
- Die zwei oberen Stifte werden von Federdruckstücken nach vorne gegen Zylinderstifte gedrückt (links V, rechts flach).
- Der untere Stift sitzt hinten in einem zweiten V, gehalten von den vorhandenen Magneten.
- Höhe über einen flachen Anschlag unter der Brücke der Backplate.
- Die Bohrungen Ø4,4 führen nicht mehr, sie fangen das Tool nur noch im Fehlerfall.

Zukaufteile: Zylinderstifte Ø2x12, 2 Federdruckstücke M4 (ca. 5 N), 3 Magnete Ø6x3, Schrauben M3x8 für MGN12H.
Beide Preload-Schrauben der Backplate müssen ca. 0,3 mm Luft zum Magneten haben, sonst ist der Sitz überbestimmt.

Rechnerisch spielfrei bis ca. 10.700 mm/s² (Annahmen: Tool 0,45 kg, Magnet 4,2 N, Reibwert 0,15). Das ist eine Schätzung, keine Messung.

**Vor dem Druck messen:** Abstand Vorderseite MGN12H-Wagen zu Rückseite Backplate. Angenommen ist YC = 15 mm.

## Schwimmendes Dock (`Dock_schwimmend.step`, `Dock_Oberteil.stl`, `Dock_Grundplatte.stl`)
Oberteil ist das vorhandene Magnet-Dock, Magnettaschen unverändert, seitlich auf 66,5 mm gekürzt, unten drei V-Nuten.
- Das Oberteil liegt auf 3 Kugeln Ø6 und wird von 2 Federn heruntergezogen. Es kann in X und Y mindestens 0,7 mm ausweichen (geprüfter Bereich) und kehrt in dieselbe Lage zurück.
- Jede Kugel sitzt auf einer Madenschraube M4. Damit werden Höhe und Neigung von unten eingestellt.
- Die Grundplatte hat Langlöcher für M5 auf dem 2020-Profil, erreichbar durch die vorhandenen Löcher im Oberteil.

Zukaufteile je Dock: 3 Stahlkugeln Ø6, 3 Madenschrauben M4x10, 2 Schrauben M3x25 mit Druckfedern, 2 Einpressmuttern M3, 2 Linsenkopfschrauben M5 mit Nutensteinen.
Das Dock baut 9,5 mm höher als das alte. Profil entsprechend tiefer setzen oder Park-Z neu einlernen.

## Druckerbaugruppen (`Voron250_StealthChanger`, `Voron350_StealthChanger`)
Basis ist das Voron-2.4-Modell in Größe 250. Das 350er-Modell ist daraus um 100 mm verlängert.
Enthalten: Tools mit Eddy-Backplate, Dragon Burner mit Lüftern, X1C-Hotend (T0 um 180° gedreht), vorhandene Docks auf Querprofil, neues Shuttle, Stealth Skirts.
Dockpositionen stammen aus den Parkpositionen der Druckerconfigs.

Nicht enthalten oder ungenau:
- Normteile, Kabel, Schläuche, Türen und Deckel fehlen.
- Beim 350er stammen Teile der Skirts aus der 300er-Ausführung und sind versetzt. Vorne in der Mitte fehlt das Mittelteil bei beiden Druckern.
- Die Befestigung des Querprofils am Rahmen ist nicht modelliert.
