"""Verify the numbered ATLAS sweeps and reproduce their extracted values."""

import csv
import math
import re
from pathlib import Path
from statistics import mean


DIRECTORY = Path(__file__).resolve().parent
THRESHOLD_CURRENT = 1e-7
SS_LIMITS = (1e-12, 1e-9)
SATURATION_LIMITS = (0.80, 1.00)


def verify_sweep(filename, swept, fixed, biases=None):
    if biases is None:
        biases = [step * 0.025 for step in range(41)]
    rows = []
    for line in (DIRECTORY / filename).read_text().splitlines():
        if line.startswith('f '):
            if line.split()[2:] != ['"source"', '"gate"', '"drain"']:
                raise ValueError(f'{filename}: unexpected terminal ordering')
        if line.startswith('d '):
            values = tuple(map(float, line.split()[1:]))
            if len(values) != 9 or not all(map(math.isfinite, values)):
                raise ValueError(f'{filename}: invalid current record')
            rows.append(values)

    if len(rows) != len(biases):
        raise ValueError(f'{filename}: expected {len(biases)} bias points, got {len(rows)}')
    fixed_index = 6 if swept == 'gate' else 3
    sweep_index = 3 if swept == 'gate' else 6
    for step, (bias, row) in enumerate(zip(biases, rows)):
        if not all((math.isclose(row[sweep_index], bias, abs_tol=1e-7),
                    math.isclose(row[fixed_index], fixed, abs_tol=1e-7),
                    math.isclose(row[0], 0, abs_tol=1e-7))):
            raise ValueError(f'{filename}: unexpected terminal bias at step {step}')
        if any(abs(row[i] - row[i + 1]) > 1e-7 for i in (0, 3, 6)):
            raise ValueError(f'{filename}: applied and solved biases differ')
        currents = (row[2], row[5], row[8])
        if abs(sum(currents)) > max(5e-16, 0.03 * max(map(abs, currents))):
            raise ValueError(f'{filename}: terminal current imbalance at step {step}')
    return [(row[sweep_index], abs(row[8])) for row in rows]


def linear_fit(points):
    x, y = zip(*points)
    x_mean, y_mean = mean(x), mean(y)
    x_var = sum((a - x_mean) ** 2 for a in x)
    y_var = sum((b - y_mean) ** 2 for b in y)
    covariance = sum((a - x_mean) * (b - y_mean) for a, b in points)
    slope = covariance / x_var
    intercept = y_mean - slope * x_mean
    return slope, intercept, covariance ** 2 / (x_var * y_var)


def swing(sweep):
    points = [(v, math.log10(current)) for v, current in sweep
              if SS_LIMITS[0] <= current <= SS_LIMITS[1]]
    if len(points) < 3:
        raise ValueError('Too few points in the SS fit window')
    slope, _, r_squared = linear_fit(points)
    if slope <= 0 or r_squared < 0.99:
        raise ValueError('The chosen SS window is not log-linear')
    return 1000 / slope, len(points), r_squared


def threshold(sweep):
    crossings = [(a, b) for a, b in zip(sweep, sweep[1:])
                 if a[1] <= THRESHOLD_CURRENT < b[1] and a[1] > 0]
    if len(crossings) != 1:
        raise ValueError('Expected one rising crossing of the threshold current')
    (v0, i0), (v1, i1) = crossings[0]
    return v0 + (v1 - v0) * math.log10(THRESHOLD_CURRENT / i0) / math.log10(i1 / i0)


def gate_geometry(filename):
    output = (DIRECTORY / filename).read_text(encoding='latin-1')
    if not re.search(r'Type:\s+cylindrical', output):
        raise ValueError(f'{filename}: did not confirm cylindrical mesh')
    line = re.search(r'^\s*2\s+gate\s+([0-9Ee.+\- ]+)\s*$', output, re.M)
    if not line:
        raise ValueError(f'{filename}: gate electrode geometry not found')
    return tuple(float(value) * 1000 for value in line[1].split())


def axis_profile(filename, foot_nm, drain_bias):
    records = [line.split() for line in (DIRECTORY / filename).read_text().splitlines()
               if line and not line.startswith('#')]
    # This saved ATLAS SSF lists coordinates from 1, and solution nodes from 0.
    coordinates = {int(row[1]) - 1: tuple(map(float, row[2:4]))
                   for row in records if row[0] == 'c'}
    silicon_regions = {int(row[1]) for row in records if row[0] == 'r' and row[2] == '3'}
    bias, = [tuple(map(float, row[1:])) for row in records if row[0] == 'd']
    if bias[0] != 0 or bias[3] != 0 or not math.isclose(bias[6], drain_bias, abs_tol=1e-7):
        raise ValueError(f'{filename}: unexpected saved terminal biases')
    fields, = [row[2:] for row in records if row[0] == 's']
    # Read these fields relative to the end of the standard ATLAS node payload.
    conduction = fields.index('114') - len(fields)
    valence = fields.index('113') - len(fields)
    electron_fermi = fields.index('111') - len(fields)
    profile = []
    for row in records:
        if row[0] != 'n' or int(row[3]) not in silicon_regions:
            continue
        radius, axial = coordinates[int(row[1])]
        depth_nm = axial * 1000
        if abs(radius) <= 1e-10 and -1e-8 <= depth_nm <= foot_nm + 1e-8:
            ec, ev = float(row[conduction]), float(row[valence])
            if not 0.5 < ec - ev < 1.5:
                raise ValueError(f'{filename}: inconsistent silicon band gap')
            profile.append((depth_nm, ec, float(row[electron_fermi])))
    profile.sort()
    if not profile or abs(profile[0][0]) > 1e-6 or abs(profile[0][2]) > 1e-6:
        raise ValueError(f'{filename}: source reference is not at grounded silicon surface')
    return profile


def verify_punchthrough(prefix, log_filename, foot_nm):
    sweep = verify_sweep(log_filename, 'drain', 0)
    for label, step in [('005', 2), ('050', 20), ('100', 40)]:
        filename = f'{prefix}_off_vds{label}.str'
        profile = axis_profile(filename, foot_nm, sweep[step][0])
        source_fermi = profile[0][2]
        peak_depth, peak_ec, _ = max(profile, key=lambda point: point[1])
        print(f'{filename}: Ioff={sweep[step][1]:.7e} A, '
              f'axis barrier={peak_ec - source_fermi:.6f} eV at {peak_depth:.3f} nm')
        with (DIRECTORY / f'{prefix}_axis_vds{label}.csv').open('w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Depth_nm', 'Ec_minus_Efn_source_eV', 'Efn_eV'])
            writer.writerows((depth, ec - source_fermi, efn) for depth, ec, efn in profile)
    return sweep


def main():
    low = verify_sweep('01_idvg_vds005.log', 'gate', 0.05)
    high = verify_sweep('02_idvg_vds100.log', 'gate', 1.00)
    low_vt, high_vt = threshold(low), threshold(high)
    for drain, sweep in [(0.05, low), (1.00, high)]:
        ss, count, r_squared = swing(sweep)
        print(f'VDS={drain:.2f} V: SS={ss:.5f} mV/dec ({count} points, R2={r_squared:.8f}); '
              f'Vth={threshold(sweep):.8f} V')
    print(f'DIBL={1000 * (low_vt - high_vt) / 0.95:.6f} mV/V')

    thresholds = {}
    for nominal in (20, 30, 40, 60):
        if nominal == 40:
            sweep, output = low, '01_ss.out'
        else:
            tag = f'03_lg{nominal:02}'
            sweep = verify_sweep(f'{tag}_idvg_vds005.log', 'gate', 0.05)
            output = f'{tag}.out'
        r_min, r_max, z_min, z_max = gate_geometry(output)
        measured = z_max - z_min
        if any(abs(a - b) > 0.11 for a, b in zip((r_min, r_max, z_min, measured), (10, 18, 20, nominal))):
            raise ValueError(f'{output}: gate dimensions differ from intended geometry')
        thresholds[nominal] = threshold(sweep)
        print(f'Lg={measured:g} nm: axial limits={z_min:g}..{z_max:g} nm, '
              f'radial limits={r_min:g}..{r_max:g} nm, Vth={thresholds[nominal]:.8f} V')
    print('Roll-off vs Lg=60 nm:', ', '.join(
        f'{length} nm: {1000 * (thresholds[60] - value):.4f} mV'
        for length, value in thresholds.items()))

    output = verify_sweep('04_idvd_vgs100.log', 'drain', 1.00)
    if not math.isclose(high[-1][1], output[-1][1], rel_tol=0.01):
        raise ValueError('The on-state point of the two high-bias sweeps differs')
    saturation = [point for point in output if SATURATION_LIMITS[0] <= point[0] <= SATURATION_LIMITS[1]]
    slope, intercept, r_squared = linear_fit(saturation)
    print(f'Saturation fit: gds={slope:.7e} S, I0={intercept:.7e} A, '
          f'lambda_eff={slope / intercept:.7f} 1/V, R2={r_squared:.7f}')
    print(f'On-state cross-check: {output[-1][1]:.8e} A')

    off = verify_punchthrough('05', '05_idvd_vgs000.log', 62)
    verify_punchthrough('05_lg20', '05_lg20_idvd_vgs000.log', 42)
    if not math.isclose(off[-1][1], high[0][1], rel_tol=0.05, abs_tol=5e-16):
        raise ValueError('The common high-drain off-state point differs')
    print('All 41-point sweeps, terminal current balances and common bias points verified.')


if __name__ == '__main__':
    main()
