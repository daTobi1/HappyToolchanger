# Temperature compensation for eddy current frequency drift
# Inspired by Cartographer3D's coil temperature compensation model
# This file may be distributed under the terms of the GNU GPLv3 license.
from __future__ import annotations

import logging
import math
from dataclasses import dataclass
from typing import TYPE_CHECKING, List, Optional, Tuple

if TYPE_CHECKING:
    from ._compat import ConfigWrapper

logger = logging.getLogger(__name__)


@dataclass
class TempCompCoefficients:
    """Temperature compensation model coefficients.

    The model uses frequency-dependent quadratic interpolation:
      a_interp = a_a * (freq - ref_freq) + a_b
      b_interp = b_a * (freq - ref_freq) + b_b

    Then frequency is modeled as:
      freq = a_interp * temp^2 + b_interp * temp + c
    """
    a_a: float
    a_b: float
    b_a: float
    b_b: float
    ref_frequency: float  # baseline frequency at calibration
    ref_temperature: float  # temperature at calibration
    # Frequency change per degree of the bed, on top of the coil temperature.
    # None for models fitted without it.
    bed: Optional[float] = None
    ref_bed_temperature: float = 0.0
    # Time constants (s) of the LaggedTemperature the model was fitted against
    coil_lag: float = 0.0
    bed_lag: float = 0.0


# The frequency follows the thermistors late: the probe and its mount warm up
# more slowly than the thermistor, the plate a little later than the heater.
# Determined from heat-up and cool-down runs at 90C and 105C bed. The result is
# not sensitive to them, a factor of 1.5 either way changes little.
COIL_LAG = 900.0
BED_LAG = 120.0

# Readings are corrected to a cold printer, the state in which the
# frequency-to-height map is normally recorded.
REFERENCE_TEMP = 25.0


class LaggedTemperature:
    """First order low-pass of a temperature, fed at irregular times."""

    def __init__(self, time_constant: float):
        self.time_constant = time_constant
        self.value: Optional[float] = None
        self._last_time = 0.0

    def update(self, eventtime: float, temp: Optional[float]):
        if temp is None:
            return
        if self.value is None:
            self.value = temp
        else:
            dt = max(0.0, eventtime - self._last_time)
            self.value += (temp - self.value) * (1.0 - math.exp(-dt / self.time_constant))
        self._last_time = eventtime


def _param_linear(freq_offset: float, slope: float, intercept: float) -> float:
    return slope * freq_offset + intercept


class TemperatureCompensationModel:
    """Compensates frequency readings for temperature drift.

    Uses a quadratic model fitted across multiple heights and temperatures
    to adjust raw frequency to what it would be at the reference temperature.
    """

    def __init__(self, coefficients: TempCompCoefficients):
        self.coeff = coefficients

    def compensate(self, frequency: float, temp_source: float,
                   temp_target: float,
                   bed_temp: Optional[float] = None) -> float:
        """Adjust frequency from temp_source to temp_target.

        A model with a bed term also moves it from bed_temp to the bed
        temperature it was fitted for.
        """
        if self.coeff.bed is not None:
            return self._compensate_bed(frequency, temp_source - temp_target, bed_temp)
        if abs(temp_source - temp_target) < 0.1:
            return frequency

        c = self.coeff
        freq_offset = frequency - c.ref_frequency

        # Interpolate quadratic parameters for this frequency
        param_a = _param_linear(freq_offset, c.a_a, c.a_b)
        param_b = _param_linear(freq_offset, c.b_a, c.b_b)

        # Try quadratic solution first
        result = self._compensate_quadratic(
            frequency, freq_offset, param_a, param_b,
            temp_source, temp_target
        )
        if result is not None:
            return result

        # Fallback to linear compensation
        return self._compensate_linear(
            frequency, param_a, param_b, temp_source, temp_target
        )

    def _compensate_bed(self, frequency: float, temp_offset: float,
                        bed_temp: Optional[float]) -> float:
        # measured = f + (b_a * (f - ref) + b_b) * dT + bed * dBed, solved for f
        c = self.coeff
        bed_offset = 0.0 if bed_temp is None else bed_temp - c.ref_bed_temperature
        shift = frequency - c.ref_frequency - c.b_b * temp_offset - c.bed * bed_offset
        return c.ref_frequency + shift / (1.0 + c.b_a * temp_offset)

    def _compensate_quadratic(self, frequency: float, freq_offset: float,
                              param_a: float, param_b: float,
                              temp_source: float, temp_target: float
                              ) -> Optional[float]:
        c = self.coeff

        # Build quadratic equation for freq_offset solution
        quad_a = (4 * (temp_source * c.a_a) ** 2
                  + 4 * temp_source * c.a_a * c.b_a
                  + c.b_a ** 2 + 4 * c.a_a)
        quad_b = (8 * temp_source ** 2 * c.a_a * c.a_b
                  + 4 * temp_source * (c.a_a * c.b_b + c.a_b * c.b_a)
                  + 2 * c.b_a * c.b_b + 4 * c.a_b
                  - 4 * freq_offset * c.a_a)
        quad_c = (4 * (temp_source * c.a_b) ** 2
                  + 4 * temp_source * c.a_b * c.b_b
                  + c.b_b ** 2 - 4 * freq_offset * c.a_b)

        discriminant = quad_b ** 2 - 4 * quad_a * quad_c
        if discriminant < 0:
            return None

        if abs(quad_a) < 1e-15:
            return None

        ax = (math.sqrt(discriminant) - quad_b) / (2 * quad_a)

        # Get parameters at solution point
        a_at_ax = _param_linear(ax, c.a_a, c.a_b)
        b_at_ax = _param_linear(ax, c.b_a, c.b_b)

        if abs(a_at_ax) > 1e-12:
            temp_offset = b_at_ax / (2 * a_at_ax)
            return a_at_ax * (temp_target + temp_offset) ** 2 + ax + c.ref_frequency
        else:
            return b_at_ax * temp_target + ax + c.ref_frequency

    def _compensate_linear(self, frequency: float,
                           param_a: float, param_b: float,
                           temp_source: float, temp_target: float) -> float:
        # Extract constant c from: freq = a*temp_src^2 + b*temp_src + c
        param_c = frequency - param_a * temp_source ** 2 - param_b * temp_source
        # Apply at target temperature
        return param_a * temp_target ** 2 + param_b * temp_target + param_c


def fit_bed_temperature_model(
    data_per_height: dict,
    ref_frequency: float,
    ref_temperature: float,
    ref_bed_temperature: float,
    coil_lag: float = COIL_LAG,
    bed_lag: float = BED_LAG,
) -> Optional[TempCompCoefficients]:
    """Fit a model that is linear in the coil and in the bed temperature.

    The coil's thermistor alone does not describe the drift: at the same
    reading the frequency differs by several hundred Hz between heating up
    and cooling down. That difference is about the same at all heights.

    data_per_height maps the height to (frequency, coil, bed) samples with the
    temperatures lagged by coil_lag and bed_lag, taken while heating and while
    cooling, or the two temperatures cannot be told apart. Returns None if
    they cannot.
    """
    import numpy as np

    n = len(data_per_height)
    if n < 2 or any(len(s) < 15 for s in data_per_height.values()):
        logger.error("Not enough samples for the temperature model")
        return None

    # Per height a base frequency and a coil factor, one bed factor for all
    rows, freqs = [], []
    for i, (_, samples) in enumerate(sorted(data_per_height.items())):
        s = np.array(samples, dtype=float)
        x = np.zeros((len(s), 2 * n + 1))
        x[:, i] = 1.0
        x[:, n + i] = s[:, 1] - ref_temperature
        x[:, 2 * n] = s[:, 2] - ref_bed_temperature
        rows.append(x)
        freqs.append(s[:, 0] - ref_frequency)
    solution, _, rank, _ = np.linalg.lstsq(np.vstack(rows), np.concatenate(freqs), rcond=None)
    if rank < 2 * n + 1:
        logger.error("Coil and bed temperature changed together, cannot separate them")
        return None

    slope, intercept = np.polyfit(solution[:n], solution[n:2 * n], 1)
    return TempCompCoefficients(
        a_a=0.0, a_b=0.0, b_a=float(slope), b_b=float(intercept),
        ref_frequency=ref_frequency, ref_temperature=ref_temperature,
        bed=float(solution[2 * n]), ref_bed_temperature=ref_bed_temperature,
        coil_lag=coil_lag, bed_lag=bed_lag,
    )


def fit_temperature_model(
    data_per_height: dict,
    ref_frequency: float,
    ref_temperature: float,
) -> Optional[TempCompCoefficients]:
    """Fit temperature compensation model from calibration data.

    Args:
        data_per_height: Dict mapping height (mm) to list of
            (frequency, temperature) tuples.
        ref_frequency: Baseline frequency from initial calibration.
        ref_temperature: Temperature at initial calibration.

    Returns:
        TempCompCoefficients if fitting succeeds, None otherwise.
    """
    try:
        import numpy as np
        from scipy.optimize import curve_fit
    except ImportError:
        logger.error("Temperature calibration requires scipy. "
                     "Install with: pip install scipy")
        return None

    if len(data_per_height) < 2:
        logger.error("Need at least 2 heights for temperature calibration, "
                     "got %d", len(data_per_height))
        return None

    coefficients_a = []
    coefficients_b = []
    frequencies_at_vertex = []

    for height, samples in sorted(data_per_height.items()):
        if len(samples) < 15:
            logger.warning("Skipping height %.1f mm: only %d samples "
                           "(need >= 15)", height, len(samples))
            continue

        freqs = np.array([s[0] for s in samples])
        temps = np.array([s[1] for s in samples])

        # Downsample if too many points (>1000 → 800)
        if len(samples) > 1000:
            freqs, temps = _downsample_by_temp_bins(freqs, temps, 800)

        # Fit: freq = a*temp^2 + b*temp + c
        try:
            def quad_func(t, a, b, c):
                return a * t ** 2 + b * t + c

            popt, _ = curve_fit(
                quad_func, temps, freqs,
                bounds=([0, -np.inf, -np.inf], [np.inf, np.inf, np.inf]),
                maxfev=100000,
            )
            a, b, c = popt
        except Exception as e:
            logger.warning("Quadratic fit failed for height %.1f: %s",
                           height, e)
            continue

        # Check vertex position
        if abs(a) < 1e-15:
            vertex_temp = 60.0  # default
        else:
            vertex_temp = -b / (2 * a)

        # Constrain vertex to reasonable range
        if vertex_temp > 120:
            # Re-fit with vertex at 120
            try:
                def line120(t, a_c, c_c):
                    return a_c * t ** 2 - 240 * a_c * t + c_c
                popt2, _ = curve_fit(line120, temps, freqs, maxfev=100000)
                a, b = popt2[0], -240 * popt2[0]
                freq_at_vertex = quad_func(120, a, b, popt2[1])
            except Exception:
                freq_at_vertex = float(np.mean(freqs))
        elif vertex_temp < 0:
            # Re-fit with vertex at 0
            try:
                def line0(t, a_c, c_c):
                    return a_c * t ** 2 + c_c
                popt2, _ = curve_fit(line0, temps, freqs, maxfev=100000)
                a, b = popt2[0], 0.0
                freq_at_vertex = quad_func(0, a, b, popt2[1])
            except Exception:
                freq_at_vertex = float(np.mean(freqs))
        else:
            freq_at_vertex = quad_func(vertex_temp, a, b, c)

        coefficients_a.append(a)
        coefficients_b.append(b)
        frequencies_at_vertex.append(freq_at_vertex)

    if len(coefficients_a) < 2:
        logger.error("Not enough valid heights for temperature model")
        return None

    # Fit linear relationships: coeff = slope * (freq - ref_freq) + intercept
    freq_array = np.array(frequencies_at_vertex) - ref_frequency

    def linear(x, slope, intercept):
        return slope * x + intercept

    try:
        params_a, _ = curve_fit(linear, freq_array, coefficients_a)
        params_b, _ = curve_fit(linear, freq_array, coefficients_b)
    except Exception as e:
        logger.error("Linear fit failed: %s", e)
        return None

    return TempCompCoefficients(
        a_a=float(params_a[0]),
        a_b=float(params_a[1]),
        b_a=float(params_b[0]),
        b_b=float(params_b[1]),
        ref_frequency=ref_frequency,
        ref_temperature=ref_temperature,
    )


def _downsample_by_temp_bins(freqs, temps, target_count):
    """Downsample by evenly distributing across temperature bins."""
    import numpy as np
    temp_min, temp_max = temps.min(), temps.max()
    n_bins = target_count
    bin_edges = np.linspace(temp_min, temp_max, n_bins + 1)

    indices = []
    for i in range(n_bins):
        mask = (temps >= bin_edges[i]) & (temps < bin_edges[i + 1])
        bin_indices = np.where(mask)[0]
        if len(bin_indices) > 0:
            indices.append(bin_indices[len(bin_indices) // 2])

    indices = np.array(indices)
    return freqs[indices], temps[indices]


def load_temp_comp_from_config(config) -> Optional[TempCompCoefficients]:
    """Load temperature compensation from printer config."""
    cal_str = config.get("temperature_compensation", None)
    if cal_str is None:
        return None
    try:
        vals = [float(v.strip()) for v in cal_str.split(",")]
        if len(vals) not in (6, 10):
            logger.error("temperature_compensation needs 6 or 10 values, got %d",
                         len(vals))
            return None
        return TempCompCoefficients(*vals)  # in the order they are saved
    except Exception as e:
        logger.error("Failed to parse temperature_compensation: %s", e)
        return None


def save_temp_comp_to_config(configfile, section: str,
                             coeff: TempCompCoefficients):
    """Save temperature compensation to printer config."""
    vals = [
        f"{coeff.a_a:.10e}", f"{coeff.a_b:.10e}",
        f"{coeff.b_a:.10e}", f"{coeff.b_b:.10e}",
        f"{coeff.ref_frequency:.6f}", f"{coeff.ref_temperature:.3f}",
    ]
    if coeff.bed is not None:
        vals += [f"{coeff.bed:.10e}", f"{coeff.ref_bed_temperature:.3f}",
                 f"{coeff.coil_lag:.1f}", f"{coeff.bed_lag:.1f}"]
    configfile.set(section, "temperature_compensation", ",".join(vals))
