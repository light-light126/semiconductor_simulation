"""Verify the extended sweeps and bracket the axial barrier crossing."""

import csv
import math
import re
from pathlib import Path
from runpy import run_path


DIRECTORY = Path(__file__).resolve().parent
WIDE_BIASES = [i / 40 for i in range(41)] + [1 + i / 20 for i in range(1, 61)]
FINE_BIASES = [3 + i / 40 for i in range(41)]
WIDE_PROFILES = ['005', '100', '200', '300', '400']
FINE_PROFILES = ['350', '360', '365', '370', '3725mV', '375', '3775mV', '380', '400']


def verify_runtime(deck):
    if (DIRECTORY / f'{deck}.err').stat().st_size:
        raise ValueError(f'{deck}: nonempty error output')
    output = (DIRECTORY / f'{deck}.out').read_text(encoding='latin-1')
    if re.search(r'^\s*warning:|error|not converg|cannot reduce residual', output, re.I | re.M):
        raise ValueError(f'{deck}: unexpected runtime warning or failure')


def summarize_profiles(axis_profile, tag, length, sweep, codes):
    currents = {round(v, 3): i for v, i in sweep}
    samples = []
    for code in codes:
        bias = int(code[:-2]) / 1000 if code.endswith('mV') else int(code) / 100
        filename = f'{tag}_off_vds{code}.str'
        axis = axis_profile(filename, length + 22, bias)
        source_fermi = axis[0][2]
        depth, peak_energy, _ = max(axis, key=lambda node: node[1])
        current = currents[round(bias, 3)]
        barrier = 1000 * (peak_energy - source_fermi)
        print(f'{tag}, VDS={bias:.3f} V: Id={current:.8e} A, '
              f'axial barrier={barrier:+.5f} meV at {depth:.3f} nm')
        samples.append((length, bias, current, barrier, depth))
    return samples


def main():
    checks = run_path(str(DIRECTORY / '06_verify_results.py'))
    sweep = checks['verify_sweep']
    geometry = checks['gate_geometry']
    axis = checks['axis_profile']
    results = []
    for length in (10, 20, 40):
        tag = f'05_extended_lg{length}'
        deck = f'{tag}_punchthrough'
        verify_runtime(deck)
        radius_inner, radius_outer, gate_start, gate_end = geometry(f'{deck}.out')
        measured = gate_end - gate_start
        expected_geometry = (10, 18, 20, length)
        if any(abs(a - b) > 0.11 for a, b in zip((radius_inner, radius_outer, gate_start, measured), expected_geometry)):
            raise ValueError(f'{deck}: gate geometry mismatch')
        points = sweep(f'{tag}_idvd_vgs000.log', 'drain', 0, WIDE_BIASES)
        results.extend(summarize_profiles(axis, tag, length, points, WIDE_PROFILES))

    verify_runtime('05_refined_lg10_barrier_crossing')
    fine = sweep('05_refined_lg10_idvd_vgs000.log', 'drain', 0, FINE_BIASES)
    wide = sweep('05_extended_lg10_idvd_vgs000.log', 'drain', 0, WIDE_BIASES)
    wide_currents = {round(v, 3): i for v, i in wide}
    for v, current in fine:
        if round(v, 3) in wide_currents and not math.isclose(current, wide_currents[round(v, 3)], rel_tol=0.005):
            raise ValueError('Wide and fine current sweeps do not agree at a shared bias')

    samples = summarize_profiles(axis, '05_refined_lg10', 10, fine, FINE_PROFILES)
    results.extend(samples)
    first, last = next((a, b) for a, b in zip(samples, samples[1:]) if a[3] > 0 >= b[3])
    crossing = first[1] + (last[1] - first[1]) * first[3] / (first[3] - last[3])
    print(f'Barrier zero bracket: {first[1]:.3f} to {last[1]:.3f} V; '
          f'linear interpolation: {crossing:.4f} V')
    print('Verified three 101-point sweeps, one 41-point fine sweep, terminal biases and current balances.')

    with (DIRECTORY / '05_punchthrough_barriers.csv').open('w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['Lg_nm', 'VDS_V', 'Id_A', 'Axial_barrier_meV', 'Peak_depth_nm'])
        writer.writerows(results)


if __name__ == '__main__':
    main()
