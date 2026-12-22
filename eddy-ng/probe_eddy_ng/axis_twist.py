# EDDY-ng axis twist compensation
#
# The coil sits next to the nozzle. If the gantry twists along an axis, the
# height difference between coil and nozzle changes with position, and every
# scanned height is off by that amount.
#
# What has to be measured is therefore the DIFFERENCE between the two at the
# same spot on the bed. Tapping with the nozzle alone measures the shape of
# the bed, and "correcting" with that removes the bed shape from the mesh.
#
# The values live in the [probe_eddy_ng] section and are applied only to
# readings taken with the coil. Klipper's [axis_twist_compensation] is left
# alone on purpose: it also acts on nozzle-contact probes (Voron Tap), which
# have no offset to the nozzle and must not be corrected.
#
# This file may be distributed under the terms of the GNU GPLv3 license.
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np


@dataclass
class AxisTwist:
    """Correction along one axis, at evenly spaced bed coordinates."""

    start: float
    end: float
    values: List[float]

    def at(self, coord: float) -> float:
        # np.interp holds the end values outside the measured range
        positions = np.linspace(self.start, self.end, len(self.values))
        return float(np.interp(coord, positions, self.values))


@dataclass
class AxisTwistModel:
    axes: Dict[str, AxisTwist] = field(default_factory=dict)

    def correction(self, bed_x: float, bed_y: float) -> float:
        """Amount to add to a bed height measured with the coil."""
        total = 0.0
        if "X" in self.axes:
            total += self.axes["X"].at(bed_x)
        if "Y" in self.axes:
            total += self.axes["Y"].at(bed_y)
        return total

    @staticmethod
    def load(config) -> "AxisTwistModel":
        model = AxisTwistModel()
        for axis in ("X", "Y"):
            key = f"axis_twist_{axis.lower()}"
            values = config.getfloatlist(key, None)
            limits = config.getfloatlist(f"{key}_range", None, count=2)
            if values is None and limits is None:
                continue
            if values is None or limits is None or len(values) < 2 or limits[1] <= limits[0]:
                raise config.error(
                    f"{key} needs at least two values and {key}_range needs 'start, end'"
                )
            model.axes[axis] = AxisTwist(limits[0], limits[1], list(values))
        return model

    def save(self, configfile, section: str):
        for axis, twist in self.axes.items():
            key = f"axis_twist_{axis.lower()}"
            configfile.set(section, key, ", ".join(f"{v:.6f}" for v in twist.values))
            configfile.set(section, f"{key}_range", f"{twist.start:.3f}, {twist.end:.3f}")


def compute_axis_twist(
    points: List[float],
    coil_z: List[float],
    nozzle_z: List[float],
    times: List[float],
    reference: Optional[Tuple[float, float, float]],
    center: float,
) -> Tuple[AxisTwist, float]:
    """Turn paired measurements into a correction.

    reference is a repeat of the first point at the end of the sweep as
    (coil_z, nozzle_z, time). The change against the first measurement is
    sensor drift and is removed linearly over time.

    The correction is zero at center, where the tap ties the coil reading to
    the nozzle. Returns (correction, drift).
    """
    diff = np.asarray(coil_z, dtype=float) - np.asarray(nozzle_z, dtype=float)
    drift = 0.0
    if reference is not None:
        ref_coil, ref_nozzle, ref_time = reference
        drift = (ref_coil - ref_nozzle) - float(diff[0])
        t = np.asarray(times, dtype=float)
        diff = diff - drift * (t - t[0]) / (ref_time - t[0])
    values = float(np.interp(center, points, diff)) - diff
    return AxisTwist(points[0], points[-1], [float(v) for v in values]), float(drift)


def reachable_range(
    mesh_min: float, mesh_max: float, rail_min: float, rail_max: float, offset: float
) -> Tuple[float, float]:
    """Part of the mesh range that both nozzle and coil can reach."""
    return (
        max(mesh_min, rail_min, rail_min + offset),
        min(mesh_max, rail_max, rail_max + offset),
    )
