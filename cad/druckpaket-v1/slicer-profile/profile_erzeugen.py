"""Erzeugt die OrcaSlicer-Profile fuer die Teile aus druckpaket-v1.

Aufruf:  python profile_erzeugen.py
Werte hier aendern, neu ausfuehren, in Orca neu importieren.
"""
import json
import zipfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
DRUCKER = [
    "250_Stealthchanger_250_claude",
    "350_Stealthchanger_350_claude",
    "250_Stealthchanger_250",
    "350_Stealthchanger_350_aktuell",
]
# Das Elternprofil fuehrt 5 Extruder x 3 Duesenvarianten. Gleich lange Listen,
# damit jedes Werkzeug dieselben Werte bekommt.
VARIANTEN = 15
JE_VARIANTE = {
    "default_acceleration", "initial_layer_acceleration", "inner_wall_acceleration",
    "outer_wall_acceleration", "top_surface_acceleration", "travel_acceleration",
    "initial_layer_speed", "initial_layer_infill_speed", "outer_wall_speed",
    "inner_wall_speed", "internal_solid_infill_speed", "top_surface_speed",
    "gap_infill_speed", "sparse_infill_speed", "travel_speed", "bridge_speed",
    "internal_bridge_speed", "overhang_1_4_speed", "overhang_2_4_speed",
    "overhang_3_4_speed", "overhang_4_4_speed",
}

BASIS = {
    "layer_height": "0.2",
    "initial_layer_print_height": "0.2",
    "line_width": "0.4",
    "outer_wall_line_width": "0.4",
    "inner_wall_line_width": "0.42",
    "top_surface_line_width": "0.4",
    "internal_solid_infill_line_width": "0.4",
    "sparse_infill_line_width": "0.45",
    "initial_layer_line_width": "0.5",
    "wall_loops": "4",
    "wall_generator": "arachne",
    "wall_sequence": "inner wall/outer wall",
    "precise_outer_wall": "1",
    "top_shell_layers": "5",
    "bottom_shell_layers": "5",
    "top_shell_thickness": "1",
    "bottom_shell_thickness": "1",
    "sparse_infill_density": "40%",
    "sparse_infill_pattern": "gyroid",
    "infill_wall_overlap": "20%",
    "elefant_foot_compensation": "0.2",
    "seam_position": "aligned",
    "seam_slope_type": "none",
    "bridge_flow": "0.8",
    "enable_support": "0",
    "skirt_loops": "2",
    "skirt_height": "1",
    "brim_type": "outer_only",
    "brim_object_gap": "0.1",
    "default_acceleration": "4000",
    "initial_layer_acceleration": "500",
    "inner_wall_acceleration": "3000",
    "outer_wall_acceleration": "2000",
    "top_surface_acceleration": "2000",
    "travel_acceleration": "5000",
    "travel_speed": "300",
    "initial_layer_speed": "35",
    "initial_layer_infill_speed": "60",
    "top_surface_speed": "80",
    "gap_infill_speed": "60",
    "bridge_speed": "25",
    "internal_bridge_speed": "30",
    "overhang_1_4_speed": "80%",
    "overhang_2_4_speed": "30",
    "overhang_3_4_speed": "15",
    "overhang_4_4_speed": "10",
}

PROZESSE = {
    # Duenne Stege, Kanaele ohne Stuetzen, Magnettaschen mit Rastnasen
    "HT 1 Cowl + Magnet-Teststueck": {
        # Am 28.12.2026 am 350er gedruckt: haelt ohne Rand, langsamere Waende gegen Faeden
        "brim_type": "no_brim",
        "reduce_crossing_wall": "1",
        "outer_wall_speed": "40",
        "inner_wall_speed": "60",
        "internal_solid_infill_speed": "100",
        "sparse_infill_speed": "120",
    },
    # Grosse Auflage, Verzug ist hier das Hauptproblem
    "HT 2 Dock + Haltewinkel": {
        "brim_width": "5",
        "counterbore_hole_bridging": "partiallybridge",
        "outer_wall_speed": "80",
        "inner_wall_speed": "120",
        "internal_solid_infill_speed": "130",
        "sparse_infill_speed": "150",
    },
    # Winzige Teile mit Quetschrippen, voll gedruckt
    "HT 3 Magnet-Stopfen": {
        # Ohne Rand, sonst klemmen Reste an den Quetschrippen (28.12.2026 so gedruckt)
        "brim_type": "no_brim",
        "sparse_infill_density": "100%",
        "sparse_infill_pattern": "rectilinear",
        "initial_layer_speed": "25",
        "initial_layer_infill_speed": "30",
        "outer_wall_speed": "30",
        "inner_wall_speed": "40",
        "internal_solid_infill_speed": "50",
        "sparse_infill_speed": "50",
        "top_surface_speed": "40",
        "gap_infill_speed": "30",
        "outer_wall_acceleration": "1000",
        "inner_wall_acceleration": "1500",
        "default_acceleration": "2000",
    },
    # Dauerlast vom Riemen bei Kammertemperatur, 0,12 mm Fuehrungsspiel
    "HT 4 Z-Spanner": {
        "brim_width": "3",
        # Senkungen der M5 haengen in Drucklage: Decke erst ueberbruecken, dann Loch
        "counterbore_hole_bridging": "partiallybridge",
        "wall_loops": "6",
        "top_shell_layers": "6",
        "bottom_shell_layers": "6",
        "top_shell_thickness": "1.2",
        "bottom_shell_thickness": "1.2",
        "outer_wall_speed": "50",
        "inner_wall_speed": "90",
        "internal_solid_infill_speed": "100",
        "sparse_infill_speed": "100",
    },
}

# Temperaturen, Fluss und Durchsatz wie im vorhandenen Profil "SUNLU ABS - Weiß"
FILAMENT_BASIS = {
    "nozzle_temperature": "265",
    "nozzle_temperature_initial_layer": "265",
    "hot_plate_temp": "110",
    "hot_plate_temp_initial_layer": "110",
    "textured_plate_temp": "105",
    "textured_plate_temp_initial_layer": "105",
    # Alle uebrigen Plattentypen ebenfalls setzen: im Elternprofil stehen sie auf 0,
    # und Orca wuerde das Bett dann kalt lassen.
    "cool_plate_temp": "110",
    "cool_plate_temp_initial_layer": "110",
    "textured_cool_plate_temp": "105",
    "textured_cool_plate_temp_initial_layer": "105",
    "supertack_plate_temp": "110",
    "supertack_plate_temp_initial_layer": "110",
    "eng_plate_temp": "110",
    "eng_plate_temp_initial_layer": "110",
    "filament_max_volumetric_speed": "20",
    "filament_flow_ratio": "0.95",
    "close_fan_the_first_x_layers": "3",
    "enable_overhang_bridge_fan": "1",
}
LUEFTER = {
    "fan_min_speed": "15",
    "fan_max_speed": "40",
    "overhang_fan_speed": "60",
    "overhang_fan_threshold": "50%",
    "slow_down_layer_time": "12",
    "slow_down_min_speed": "15",
}
OHNE_LUEFTER = {
    "fan_min_speed": "0",
    "fan_max_speed": "0",
    "overhang_fan_speed": "30",
    "overhang_fan_threshold": "95%",
    "slow_down_layer_time": "15",
    "slow_down_min_speed": "20",
}
# Werte vom gelungenen Cowl T0 (28.12.2026, 350er)
ERPROBT = {
    "nozzle_temperature": "255",
    "nozzle_temperature_initial_layer": "255",
    **{k: "105" for k in FILAMENT_BASIS if "plate_temp" in k},
    # Gegen Faeden in den Fenstern des Ringkanals
    "filament_retraction_length": "1",
    "filament_retract_before_wipe": "70%",
    "filament_z_hop": "0.2",
}
FILAMENTE = {
    # Fuer HT 1 und HT 3
    "SUNLU ABS HT-Cowl": {**LUEFTER, **ERPROBT},
    # Fuer HT 2
    "SUNLU ABS HT-Dock": {**OHNE_LUEFTER, **ERPROBT},
    # Heissere Werte wie im vorhandenen Profil "SUNLU ABS - Weiß"
    "SUNLU ABS HT-Teile Luefter": LUEFTER,
    # Fuer HT 4: Luefter aus, nur an Bruecken 30 %
    "SUNLU ABS HT-Teile ohne Luefter": OHNE_LUEFTER,
}


def prozess(name, extra):
    werte = {**BASIS, **extra}
    for k in JE_VARIANTE & werte.keys():
        werte[k] = [werte[k]] * VARIANTEN
    return {
        "type": "process", "from": "User", "version": "2.3.1.10",
        "name": name, "print_settings_id": name,
        "inherits": "0.20mm Standard @MyToolChanger",
        "compatible_printers": DRUCKER, **werte,
    }


def filament(name, extra):
    werte = {k: [v] for k, v in {**FILAMENT_BASIS, **extra}.items()}
    return {
        "type": "filament", "from": "User", "version": "2.3.1.10",
        "name": name, "filament_settings_id": [name],
        "inherits": "Bambu ABS @System",
        "filament_vendor": ["SUNLU"],
        "filament_extruder_variant": ["Direct Drive Standard"],
        "compatible_printers": DRUCKER, **werte,
    }


def main():
    dateien = []
    for ordner, bauen, liste in (("prozess", prozess, PROZESSE), ("filament", filament, FILAMENTE)):
        (HIER / ordner).mkdir(exist_ok=True)
        for name, extra in liste.items():
            ziel = HIER / ordner / f"{name}.json"
            ziel.write_text(json.dumps(bauen(name, extra), indent=4, ensure_ascii=False) + "\n",
                            encoding="utf-8", newline="\n")
            dateien.append(ziel)
    with zipfile.ZipFile(HIER / "Orca_Profile_HT-Teile.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for d in dateien:
            z.writestr(zipfile.ZipInfo(d.name, (2026, 12, 30, 0, 0, 0)), d.read_bytes())


if __name__ == "__main__":
    main()
