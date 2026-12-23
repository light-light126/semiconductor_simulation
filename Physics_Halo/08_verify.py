from pathlib import Path
import math
import csv

root = Path(__file__).resolve().parent
states = {'eq': (0, 0), 'linear': (1, 0.05), 'on': (1, 1), 'off': (0, 1)}
fields = {100: 'Potential_V', 103: 'Field_V_cm', 120: 'Ex_V_cm', 121: 'Ey_V_cm',
          114: 'Ec_eV', 113: 'Ev_eV', 111: 'Efn_eV', 112: 'Efp_eV',
          106: 'Electron_cm3', 107: 'Hole_cm3', 211: 'Jn_A_cm2', 210: 'Jp_A_cm2',
          108: 'Jtotal_A_cm2', 616: 'U_SRH_cm3_s',
          101: 'Electron_mobility_cm2_Vs', 102: 'Hole_mobility_cm2_Vs'}
groups = [[100], [103, 120, 121], [114, 113, 111, 112], [106, 107],
          [211, 210, 108], [101, 102], [616]]


def check_bias(row, gate, drain):
    assert len(row) == 9 and all(map(math.isfinite, row))
    for k, target in [(0, 0), (3, gate), (6, drain)]:
        assert abs(row[k] - target) < 1e-7 and abs(row[k+1] - target) < 1e-7
    assert abs(sum(row[2::3])) < max(5e-16, abs(row[8])*1e-4)


def read_structure(path, state, codes):
    coordinates = {}
    values = {}
    bias = None
    for line in path.read_text().splitlines():
        if line.startswith('c '):
            _, index, x, y, _ = line.split()
            coordinates[int(index)-1] = (float(x)*1000, float(y)*1000)
        elif line.startswith('s '):
            header = list(map(int, line.split()[2:]))
            columns = [3 + header.index(code) for code in codes]
        elif line.startswith('d '):
            bias = list(map(float, line.split()[1:]))
        elif line.startswith('n '):
            parts = line.split()
            if parts[2:4] != ['3', '1']:
                continue
            assert len(parts) == len(header)+3
            x, y = coordinates[int(parts[1])]
            if (abs(x)<1e-7 and 0 <= y <= 62.00001) or (abs(y-40)<1e-7 and x<=8.00001):
                data = [float(parts[k]) for k in columns]
                assert all(map(math.isfinite, data))
                values[x,y] = data
    check_bias(bias, *states[state])
    assert len(coordinates)==2283 and len(values)>55
    return values, bias[8]


def main():
    decks = sorted(root.glob('0[1-7]_*.in'))
    assert len(decks)==7
    reference = None
    for deck, codes in zip(decks, groups):
        name = deck.stem
        assert not deck.with_suffix('.err').stat().st_size
        output = deck.with_suffix('.out').read_text('latin1')
        assert 'cylindrical' in output and 'Error #' not in output
        log = root / f'{name}_bias.log'
        rows = [list(map(float, s.split()[1:])) for s in log.read_text().splitlines() if s.startswith('d ')]
        expected = [(i/20, .05) for i in range(21)] + [(1, .075)] + [(1, i/20) for i in range(2,21)]
        assert len(rows)==len(expected)
        for row, point in zip(rows, expected):
            check_bias(row, *point)
        if reference is None:
            reference = rows
        assert rows == reference
        print(name, len(rows), 'bias points', output.count('Warning:'), 'warnings')
        with (root / f'{name}_profiles.csv').open('w', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(['State','Radius_nm','Depth_nm']+[fields[c] for c in codes])
            for state in states:
                profile, current = read_structure(root / f'{name}_{state}.str', state, codes)
                if state in ('linear','on'):
                    assert math.isclose(current, rows[20 if state=='linear' else -1][8], rel_tol=1e-6)
                for (x,y), data in sorted(profile.items()):
                    writer.writerow([state,x,y,*data])
                print(state, f'{current:.5g}', ' '.join(f'{v:.5g}' for v in profile[0,40]))
    print('Verified 28 structures and 7 terminal logs.')


if __name__ == '__main__':
    main()
