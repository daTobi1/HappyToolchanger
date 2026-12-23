# Rechenteil von dock_tune.py: Versatz nach dem Homen, Auswertung der
# Beschleunigungsdaten eines Hubs ins Dock. Ohne Klipper importierbar, damit
# die Tests (tests/check_dock_tune.py) ohne Drucker laufen.
#
# Die Idee, das Einfahren des leeren Schlittens mit dem Beschleunigungs-
# sensor des gedockten Tools zu bewerten, stammt aus ktc-dock-autotune
# (https://github.com/ChrisFo8390/ktc-dock-autotune, GPLv3).
#
# Copyright (C) 2026  HappyToolchanger
# This file may be distributed under the terms of the GNU GPLv3 license.
import math

FREEFALL = 9806.65      # mm/s^2 je g


def position_error(before, after, calc_position):
    """Um wie viel lag die angenommene Position neben der wirklichen?

    before/after: {stepper: kommandierte Position bei Schrittzaehler 0},
    vor und nach dem Homen. Der Schrittzaehler laeuft beim Homen weiter,
    nur der Bezug aendert sich. Hat der Motor keine Schritte verloren, sind
    beide gleich. Rueckgabe (dx, dy) = angenommen minus wirklich."""
    diff = {name: before[name] - after[name] for name in before}
    pos = calc_position(diff)
    return pos[0], pos[1]


def describe_error(dx, dy):
    parts = []
    for value, plus, minus in ((dx, 'weiter links', 'weiter rechts'),
                               (dy, 'weiter vorne', 'weiter hinten')):
        if abs(value) >= 0.005:
            parts.append("%.2f mm %s" % (abs(value),
                                         plus if value > 0 else minus))
    return ' und '.join(parts) if parts else 'genau richtig'


def in_dock_zone(y, z, tools, clearance=100.):
    """Steht der Kopf so, dass ein gerader Zug nach hinten ein Dock
    treffen kann? tools: [(params_safe_y, params_park_z)]."""
    return any(y < safe_y - 0.5 and z > park_z - clearance
               for safe_y, park_z in tools)


def deepen(points, depth):
    """Einfahrweg auf mindestens depth mm unter der Parkhoehe absenken."""
    return [(x, y, min(z, -depth)) for x, y, z in points]


def deepen_path(path, depth):
    """Wie deepen(), fuer einen Pfad aus der Config. Nur die tiefste Ebene
    des Pfads wandert, alle anderen Punkte und Schluessel bleiben."""
    heights = [float(p['z']) for p in path if 'z' in p]
    low = min(heights) if heights else 0.
    if low >= 0. or -depth >= low:
        return path
    return [dict(p, z=-depth) if 'z' in p and float(p['z']) == low
            else p for p in path]


def set_path_depth(path, depth):
    """Wie deepen_path(), setzt die tiefste Ebene aber genau auf depth,
    auch wenn der Pfad damit flacher wird."""
    heights = [float(p['z']) for p in path if 'z' in p]
    low = min(heights) if heights else 0.
    if low >= 0.:
        return path
    return [dict(p, z=-depth) if 'z' in p and float(p['z']) == low
            else p for p in path]


def path_depth(path):
    heights = [float(p['z']) for p in path if 'z' in p]
    return max(0., -min(heights)) if heights else 0.


def update_section(text, section, values, note=None):
    """Optionen eines Abschnitts einer Klipper-Config ersetzen.

    values: {Option: Text}. Fehlende Optionen kommen hinter die letzte
    ersetzte oder ans Ende des Abschnitts. note: Kommentarzeile vor der
    ersten geaenderten Option, eine fruehere mit gleichem Anfang (bis zum
    ersten Doppelpunkt) wird ersetzt. ValueError, wenn es den Abschnitt
    nicht genau einmal gibt."""
    lines = text.split('\n')
    heads = [i for i, line in enumerate(lines)
             if line.strip() == '[%s]' % section]
    if len(heads) != 1:
        raise ValueError("[%s] found %d times" % (section, len(heads)))
    start = heads[0] + 1
    end = next((i for i in range(start, len(lines))
                if lines[i].startswith('[')), len(lines))
    body = lines[start:end]
    mark = note.split(':')[0] + ':' if note else None
    body = [line for line in body if not (mark and line.startswith(mark))]
    todo = dict(values)
    out, first, last = [], None, None
    for line in body:
        name = line.split(':')[0].split('=')[0].strip()
        if (name in todo and line[:1] not in ('#', ';', ' ', '\t')
                and (':' in line or '=' in line)):
            line = "%s: %s" % (name, todo.pop(name))
            first = len(out) if first is None else first
            last = len(out)
        out.append(line)
    if todo:
        if last is None:
            last = len(out) - 1
            while last >= 0 and not out[last].strip():
                last -= 1
        new = ["%s: %s" % item for item in todo.items()]
        out[last + 1:last + 1] = new
        first = last + 1 if first is None else first
    if note:
        out.insert(first, note)
    return '\n'.join(lines[:start] + out + lines[end:])


def propose_height(park_z, triggers, contacts, start_z, seated, margin,
                   clearance, max_spread=0.2, reference_gap=0.):
    """Parkhoehe und Einfahrtiefe aus den Messhueben.

    triggers/contacts: Schalthoehen des Tap-Sensors und erste Kontakte je
    Hub, relativ zur Parkhoehe. start_z: Beginn des Hubs, ebenso relativ.
    Parkhoehe = Schalthoehe plus margin. Die Tiefe zaehlt ab der neuen
    Parkhoehe und laesst clearance bis zum ersten Kontakt.

    reference_gap: Abstand Kontakt - Schalten eines baugleichen Tools. Er
    ersetzt den Kontakt, wenn der im Rauschen des Sensors untergeht: am 350er
    rauschen ADXL345 (T1, T2) viermal so stark wie der LIS2DW von T0."""
    if not all(seated) or None in triggers:
        raise ValueError("the tool did not seat on every lift")
    if spread(triggers) > max_spread:
        raise ValueError("switch height varies by %.2f mm, more than %.2f mm"
                         % (spread(triggers), max_spread))
    trigger, contact = median(triggers), median(contacts)
    problem = None
    if None in contacts:
        problem = "no contact seen on at least one lift"
    elif spread(contacts) > max_spread:
        problem = "contact varies by %.2f mm, more than %.2f mm" % (
            spread(contacts), max_spread)
    elif contact >= trigger:
        problem = "contact above the switch height"
    elif min(contacts) - start_z < 1.:
        # Die Pins koennten schon beim Losfahren angelegen haben
        problem = ("contact right at the start of the lift - repeat with a "
                   "larger DEPTH")
    if problem and not reference_gap:
        raise ValueError(problem)
    if problem:
        contact = trigger - reference_gap
    new_park = trigger + margin
    return {
        'park_z': round(park_z + new_park, 2),
        'park_change': round(new_park, 2),
        'contact_estimated': problem is not None,
        # aufrunden: im Zweifel tiefer einfahren
        'depth': math.ceil((new_park - contact + clearance) * 10. - 1e-6)
        / 10.,
        # Tiefe, falls die Parkhoehe bleibt, wie sie ist
        'depth_old_park': math.ceil((clearance - contact) * 10. - 1e-6) / 10.,
    }


def split_pickup_path(points):
    """points: Wegpunkte bis einschliesslich Sitz (dock_path_points()[0]).
    Rueckgabe: Wegpunkte bis unter das Tool. Der letzte Zug zum Sitz muss
    senkrecht nach oben gehen, sonst ist die Messung nicht moeglich."""
    if len(points) < 2:
        raise ValueError("no point below the seat")
    low = points[-2]
    if abs(low[0]) > 1e-6 or abs(low[1]) > 1e-6 or low[2] >= -0.5:
        raise ValueError("the move to the seat is not a vertical lift")
    return points[:-1]


def highpass(samples, window=0.05):
    """[(t, x, y, z)] in mm/s^2 -> Betrag des schnellen Anteils in g.
    Schwerkraft, Neigung und sanfte Bewegung stecken im gleitenden Mittel
    ueber window Sekunden und fallen heraus, Stoesse bleiben."""
    n = len(samples)
    if n < 3 or samples[-1][0] <= samples[0][0]:
        return [0.] * n
    rate = (n - 1) / (samples[-1][0] - samples[0][0])
    half = max(1, int(rate * window / 2. + 0.5))
    total = [0.] * n
    for axis in (1, 2, 3):
        prefix = [0.]
        for s in samples:
            prefix.append(prefix[-1] + s[axis])
        for i in range(n):
            lo, hi = max(0, i - half), min(n, i + half + 1)
            d = samples[i][axis] - (prefix[hi] - prefix[lo]) / (hi - lo)
            total[i] += d * d
    return [math.sqrt(v) / FREEFALL for v in total]


def mean_vector(samples, t_from, t_to):
    part = [s for s in samples if t_from <= s[0] <= t_to]
    if len(part) < 10:
        return None
    return [sum(s[a] for s in part) / len(part) for a in (1, 2, 3)]


def angle_deg(a, b):
    """Winkel zwischen zwei Schwerkraftvektoren in Grad."""
    if a is None or b is None:
        return None
    na = math.sqrt(sum(v * v for v in a))
    nb = math.sqrt(sum(v * v for v in b))
    if na <= 0. or nb <= 0.:
        return None
    # atan2 statt acos: acos ist bei kleinen Winkeln numerisch unbrauchbar
    cross = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
             a[0] * b[1] - a[1] * b[0])
    dot = sum(p * q for p, q in zip(a, b))
    return math.degrees(math.atan2(math.sqrt(sum(c * c for c in cross)), dot))


def _rms(values):
    return math.sqrt(sum(v * v for v in values) / len(values)) if values \
        else 0.


def analyse_entry(samples, times, from_y, min_limit=0.2):
    """Waagerechtes Einfahren unter das Tool, das im Dock haengt.

    times: quiet (Beginn der Ruhe), move (Losfahren), end (angekommen).
    from_y: Startabstand zum Dock in mm. Schleifen die Pins am Schlitten,
    spuert es der Sensor im Tool. Rueckgabe ohne contact_y: nichts ueber
    der Schwelle."""
    samples = [s for s in samples if times['quiet'] <= s[0] <= times['end']]
    res = highpass(samples)
    quiet = [r for s, r in zip(samples, res) if s[0] < times['move']]
    move = [(s[0], r) for s, r in zip(samples, res) if s[0] >= times['move']]
    if min(len(quiet), len(move)) < 10:
        raise ValueError("not enough accelerometer samples (%d/%d)"
                         % (len(quiet), len(move)))
    noise = _rms(quiet)
    limit = max(min_limit, 6. * noise)
    speed = from_y / (times['end'] - times['move'])
    first = next((t for t, r in move if r > limit), None)
    # Stoss ganz am Ende: faehrt der Schlitten in Y zu weit hinein, bleibt
    # der oft unter limit. Am 350er (ADXL345, T1-T5) lag der Effektivwert
    # ueber 10 ms ohne Stoss bei 0,04 g, mit Stoss bei 0,10 bis 0,19 g.
    t_last = times['end'] - 0.3 / speed
    before = _rms([r for t, r in move if t < t_last]) or noise
    last = _peak_rms([(t, r) for t, r in move if t >= t_last], 0.01)
    return {
        'end_rms_g': round(last, 4),
        'end_knock': last > max(0.07, 2. * before),
        'noise_g': round(noise, 4),
        'rms_g': round(_rms([r for _t, r in move]), 4),
        'peak_g': round(max(r for _t, r in move), 3),
        'contact_y': None if first is None else round(
            from_y - (first - times['move']) * speed, 2),
    }


def _peak_rms(values, window):
    """[(t, r)] -> hoechster Effektivwert ueber window Sekunden."""
    best = 0.
    start = 0
    total = 0.
    for i, (t, r) in enumerate(values):
        total += r * r
        while t - values[start][0] > window:
            total -= values[start][1] ** 2
            start += 1
        if t - values[0][0] >= window * 0.8:
            best = max(best, max(0., total) / (i - start + 1))
    return math.sqrt(best)


def split_release_path(points):
    """points: Wegpunkte nach dem Sitz (dock_path_points()[1]). Rueckgabe
    (hoch, heraus): so weit hebt der Wechsel das Tool an, und so weit zieht
    er es auf dieser Hoehe nach hinten aus dem Dock. Am 250er geht es ohne
    Anheben gleich nach hinten: dann ist hoch 0."""
    if not points:
        raise ValueError("no way out of the dock")
    first = points[0]
    if abs(first[0]) < 1e-6 and first[1] > 0. and abs(first[2]) < 1e-6:
        return 0., first[1]
    if len(points) < 2:
        raise ValueError("no way out of the dock")
    up, out = points[0], points[1]
    if (abs(up[0]) > 1e-6 or abs(up[1]) > 1e-6 or up[2] <= 0.
            or abs(out[0]) > 1e-6 or out[1] <= 0. or out[2] != up[2]):
        raise ValueError("the tool does not leave the dock straight up and "
                         "then straight back")
    return up[2], out[1]


def height_steps(start, target, step):
    """Hoehen unter start in Schritten bis genau target."""
    count = max(1, int(math.ceil((start - target) / step - 1e-6)))
    return [target if i == count else start - i * step
            for i in range(1, count + 1)]


def next_offset(heights, step, reach):
    """Naechster Versatz der Suche, None = fertig.

    heights: {Versatz: contact_z oder None fuer unbrauchbar}, beginnt bei 0.
    Klettert zur hoechsten Stelle und misst um sie je zwei Schritte. So
    bleibt die Suche nah an der Mitte: weit draussen beruehren andere
    Stellen zuerst, und die Werte streuen dort (T0 am 350er)."""
    if not heights:
        return 0.
    usable = [x for x, h in heights.items() if h is not None]
    if not usable:
        return None
    best = max(usable, key=lambda x: heights[x])
    for n in (1, 2):
        for side in (1, -1):
            offset = round(best + side * n * step, 3)
            near = heights.get(round(best + side * step, 3), 0.)
            if (offset not in heights and near is not None
                    and abs(offset) <= reach + 1e-6):
                return offset
    return None


def find_centre(points, reach=0.4, min_contrast=3.):
    """Mitte einer Achse aus der Beruehrungshoehe.

    points: {Versatz: [contact_z]}. Mittig gleiten die Pins am weitesten in
    die Oesen, bevor sie etwas beruehren. Am 350er (T0, 23.12.2026) aenderte
    ein Versatz diese Hoehe deutlich, die Stossenergie dagegen kaum.
    Parabel nur im Umkreis reach um die hoechste Stelle, denn weit draussen
    kann eine Seite steiler sein als die andere. ValueError, wenn die Werte
    keine Mitte belegen: lieber kein Vorschlag als ein geratener."""
    if len(points) < 4:
        raise ValueError("only %d usable positions" % len(points))
    heights = {x: median(v) for x, v in points.items()}
    best = max(heights, key=heights.get)
    if best in (min(points), max(points)):
        # Die Parabel zoege den Scheitel sonst faelschlich nach innen
        raise ValueError("latest contact at the edge of the scan (%+.2f mm), "
                         "the middle may be further out" % best)
    heights = {x: h for x, h in heights.items()
               if abs(x - best) <= reach + 1e-6}
    if len(heights) < 4:
        raise ValueError("too few positions around %+.2f mm" % best)
    # Median: ein einzelner Ausreisser soll nicht den Lauf entwerten
    noise = median([spread(points[x]) for x in heights])
    change = max(heights.values()) - min(heights.values())
    if change < min_contrast * noise:
        raise ValueError("the offset changes the contact height by %.3f mm, "
                         "repeats alone differ by %.3f mm" % (change, noise))
    xs = list(heights)
    ys = [-h for h in heights.values()]
    a, b, c = _parabola(xs, ys)
    mean = sum(ys) / len(ys)
    total = sum((y - mean) ** 2 for y in ys)
    rest = sum((y - (a * x * x + b * x + c)) ** 2 for x, y in zip(xs, ys))
    quality = 1. - rest / total if total > 0. else 0.
    if a <= 0.:
        raise ValueError("no middle, the contact does not come earlier on "
                         "both sides")
    if quality < 0.7:
        raise ValueError("the values do not follow a clear curve (R2 %.2f)"
                         % quality)
    centre = -b / (2. * a)
    if not min(points) < centre < max(points):
        raise ValueError("the middle is outside the scanned range "
                         "(towards %+.1f mm)" % (
                             min(points) if centre <= min(points)
                             else max(points)))
    return centre, quality


def find_plateau(points, min_contrast=3., min_width=0.4, grid=0.05):
    """Mitte einer Achse aus dem seitlichen Schub beim Hineingleiten.

    points: {Versatz: [Schub]}, eine Sensorachse, mit Vorzeichen. Stehen
    die Pins mittig vor den Oesen, schiebt nichts. Daneben druecken die
    Fasen das Tool zur Seite, links und rechts in entgegengesetzte Richtung.
    Gemessen an T0 des 350ers (23.12.2026, 86 Huebe): eine Ebene von etwa
    -0,5 bis +0,1 mm, davor und dahinter aendert sich der Schub im selben
    Sinn. Die Ebene liegt nicht bei null, das haengt vom Einbau des Sensors
    ab. Angepasst wird c + sl*min(0, x-L) + sr*max(0, x-R).
    Rueckgabe (Mitte, L, R, R2). ValueError, wenn nicht beide Flanken
    klar zu sehen sind oder eine Gerade fast genauso gut passt: in Y stieg
    der Schub an T0 gleichmaessig an, ohne Ebene."""
    if len(points) < 6:
        raise ValueError("only %d usable positions" % len(points))
    xs = sorted(points)
    ys = [median(points[x]) for x in xs]
    noise = median([spread(points[x]) for x in xs])
    mean = sum(ys) / len(ys)
    total = sum((y - mean) ** 2 for y in ys)
    if max(ys) - min(ys) < min_contrast * noise or total <= 0.:
        raise ValueError("the offset changes the side push by %.4f g, "
                         "repeats alone differ by %.4f g"
                         % (max(ys) - min(ys), noise))
    best = None
    count = int(round((xs[-1] - xs[0]) / grid))
    edges = [xs[0] + i * grid for i in range(1, count)]
    for left in edges:
        for right in edges:
            if right - left < min_width / 2. - 1e-9:
                continue
            # Jede Flanke braucht einen Messpunkt, der sie festlegt
            if not (xs[0] < left - 1e-9 and xs[-1] > right + 1e-9):
                continue
            base = [(1., min(0., x - left), max(0., x - right)) for x in xs]
            try:
                c, sl, sr = _least_squares(base, ys)
            except ValueError:
                continue
            rest = sum((y - c - sl * b[1] - sr * b[2]) ** 2
                       for b, y in zip(base, ys))
            if best is None or rest < best[0]:
                best = (rest, left, right, sl, sr)
    if best is None:
        raise ValueError("not enough different positions")
    rest, left, right, sl, sr = best
    if right - left < min_width - 1e-9:
        # Passt eine schmalere Ebene besser, ist es nur ein Knick in einer
        # Schraege (Y von T0: 0,2 bis 0,3 mm breit)
        raise ValueError("no flat middle of at least %.1f mm, only a bend"
                         % min_width)
    quality = 1. - rest / total
    rise_l, rise_r = abs(sl) * (left - xs[0]), abs(sr) * (xs[-1] - right)
    if sl * sr <= 0. or min(rise_l, rise_r) < min_contrast * noise:
        raise ValueError("the side push does not change clearly on both "
                         "sides, the scan may be too narrow")
    if quality < 0.85:
        raise ValueError("the side push does not follow a clear curve "
                         "(R2 %.2f)" % quality)
    mx = sum(xs) / len(xs)
    slope = (sum((x - mx) * (y - mean) for x, y in zip(xs, ys))
             / sum((x - mx) ** 2 for x in xs))
    line = sum((y - mean - slope * (x - mx)) ** 2 for x, y in zip(xs, ys))
    if rest > 0.3 * line:
        raise ValueError("the side push changes evenly, without a flat "
                         "middle")
    return (left + right) / 2., left, right, quality


def _parabola(xs, ys):
    """Kleinste Quadrate fuer a*x^2 + b*x + c."""
    return _least_squares([(x * x, x, 1.) for x in xs], ys)


def _least_squares(base, ys):
    """base: je Messwert drei Basiswerte. Rueckgabe der drei Faktoren."""
    m = [[sum(b[i] * b[j] for b in base) for j in range(3)]
         + [sum(b[i] * y for b, y in zip(base, ys))] for i in range(3)]
    for i in range(3):
        pivot = max(range(i, 3), key=lambda r: abs(m[r][i]))
        m[i], m[pivot] = m[pivot], m[i]
        if abs(m[i][i]) < 1e-12:
            raise ValueError("not enough different positions")
        for r in range(3):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [v - f * w for v, w in zip(m[r], m[i])]
    return tuple(m[i][3] / m[i][i] for i in range(3))


def release_contact(peak, tilt, ref_peak, max_tilt=0.5, min_peak=0.25):
    """Stoesst das Tool beim Herausziehen an? Verglichen wird mit demselben
    Weg auf der bisherigen Parkhoehe, die sich im Betrieb bewaehrt hat."""
    return peak > max(min_peak, 2. * ref_peak) or tilt > max_tilt


def analyse_lift(samples, times, low_z, top_z, min_limit=0.08):
    """Ein Hub: Ruhe, langsam hoch, Halten, wieder runter.

    times: quiet (Beginn der Ruhe), up (Beginn des Hubs), top (oben
    angekommen), down (Beginn der Rueckfahrt), end (wieder unten).
    Hoehen relativ zur Parkposition. Das Rauschen kommt nur aus der Ruhe:
    im ersten Lauf am 350er (23.12.2026) stiess der Schlitten schon 0,5 mm
    nach Beginn des Hubs an, einen sicher freien Weg gibt es nicht.

    min_limit: freie Fahrt blieb am 350er unter 0,042 g. Mit 0,2 g kam die
    erste leichte Beruehrung je Hub bis zu 0,5 mm zu spaet, mit 0,08 g lagen
    fuenf Huebe innerhalb von 0,07 mm."""
    samples = [s for s in samples if times['quiet'] <= s[0] <= times['end']]
    res = highpass(samples)
    speed = (top_z - low_z) / (times['top'] - times['up'])

    def part(t_from, t_to):
        return [(s[0], r) for s, r in zip(samples, res)
                if t_from <= s[0] <= t_to]
    quiet = part(times['quiet'], times['up'])
    lift = part(times['up'], times['down'])
    if min(len(quiet), len(lift)) < 10:
        raise ValueError("not enough accelerometer samples (%d/%d)"
                         % (len(quiet), len(lift)))
    noise = _rms([r for _t, r in quiet])
    limit = max(min_limit, 6. * noise)

    def height(t):
        return min(top_z, low_z + (t - times['up']) * speed)
    t_peak, peak = max(lift, key=lambda p: p[1])
    first = next((t for t, r in lift if r > limit), None)
    dt = (lift[-1][0] - lift[0][0]) / (len(lift) - 1)
    energy = sum(r * r for _t, r in lift) * dt
    energy = max(0., energy - noise * noise * (lift[-1][0] - lift[0][0]))
    release = part(times['down'], times['end'])
    settle = min(0.1, (times['down'] - times['top']) / 2.)
    return {
        'noise_g': round(noise, 4),
        'limit_g': round(limit, 4),
        'peak_g': round(peak, 3),
        'peak_z': round(height(t_peak), 3),
        'contact_z': round(height(first), 3) if first is not None else None,
        'energy': round(energy, 5),
        'release_g': round(max([r for _t, r in release] or [0.]), 3),
        # Seitlicher Schub mit Vorzeichen: Mittel der oberen 70 % des Hubs
        # minus Ruhe, je Sensorachse in g. Fester Abschnitt statt "ab
        # Kontakt": den findet ein rauschender Sensor nicht verlaesslich.
        'push': _difference(
            mean_vector(samples, times['quiet'], times['up']),
            mean_vector(samples, times['up'] + 0.3 * (
                times['top'] - times['up']), times['top'])),
        'tilt_deg': _round(angle_deg(
            mean_vector(samples, times['quiet'], times['up']),
            mean_vector(samples, times['top'] + settle, times['down'])), 3),
    }


def _difference(a, b):
    if a is None or b is None:
        return None
    return [round((q - p) / FREEFALL, 5) for p, q in zip(a, b)]


def _round(value, digits):
    return None if value is None else round(value, digits)


def median(values):
    values = sorted(v for v in values if v is not None)
    if not values:
        return None
    mid = len(values) // 2
    if len(values) % 2:
        return values[mid]
    return (values[mid - 1] + values[mid]) / 2.


def spread(values):
    values = [v for v in values if v is not None]
    return max(values) - min(values) if values else None
