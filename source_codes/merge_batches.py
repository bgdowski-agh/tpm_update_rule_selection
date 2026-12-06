import csv, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sweep import FIELDS, key_of

MEAN_CI = (('overlap', 'overlap_ci95'),
           ('boundary', 'boundary_ci95'),
           ('legacy_sync', 'legacy_sync_ci95'))
PROPORTION = ('success', 'censored')


def _f(r, k):
    v = r.get(k, '')
    try:
        return float(v)
    except (TypeError, ValueError):
        return float('nan')


def _pool(m1, s1, n1, m2, s2, n2):
    n = n1 + n2
    if n == 0:
        return float('nan'), float('nan')
    m = (n1 * m1 + n2 * m2) / n
    if n < 2:
        return m, float('nan')
    ss = (n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2 if n1 > 1 and n2 > 1 else 0.0
    ss += n1 * (m1 - m) ** 2 + n2 * (m2 - m) ** 2
    return m, math.sqrt(ss / (n - 1))


def merge_row(a, b):
    out = dict(a)
    Ra, Rb = int(_f(a, 'R')), int(_f(b, 'R'))
    out['R'] = Ra + Rb

    for mean, ci in MEAN_CI:
        ma, mb = _f(a, mean), _f(b, mean)
        sa = _f(a, ci) * math.sqrt(Ra) / 1.96
        sb = _f(b, ci) * math.sqrt(Rb) / 1.96
        m, s = _pool(ma, sa, Ra, mb, sb, Rb)
        out[mean] = round(m, 6)
        out[ci] = round(1.96 * s / math.sqrt(Ra + Rb), 6)

    for k in PROPORTION:
        out[k] = round((Ra * _f(a, k) + Rb * _f(b, k)) / (Ra + Rb), 6)

    la = Ra * (1 - _f(a, 'censored') / 100.0)
    lb = Rb * (1 - _f(b, 'censored') / 100.0)
    sa, sb = _f(a, 'steps'), _f(b, 'steps')
    da, db = _f(a, 'steps_sd'), _f(b, 'steps_sd')
    if la + lb > 0 and sa == sa and sb == sb:
        m, s = _pool(sa, da if da == da else 0.0, la, sb, db if db == db else 0.0, lb)
        out['steps'], out['steps_sd'] = round(m, 6), round(s, 6)
    elif sa != sa:
        out['steps'], out['steps_sd'] = b.get('steps', ''), b.get('steps_sd', '')

    out['delta'] = round((_f(a, 'delta') + _f(b, 'delta')) / 2, 6)
    out['wall'] = round(_f(a, 'wall') + _f(b, 'wall'), 2)
    return out


def load(path):
    with open(path) as f:
        return {key_of(r): r for r in csv.DictReader(f)}


def main(pa, pb, out):
    A, B = load(pa), load(pb)
    common = set(A) & set(B)
    print('%s: %d rows | %s: %d rows | common: %d' % (pa, len(A), pb, len(B), len(common)))
    if set(A) - common:
        print('  WARNING: %d rows only in %s - carried over unmerged' % (len(set(A) - common), pa))
    if set(B) - common:
        print('  WARNING: %d rows only in %s - carried over unmerged' % (len(set(B) - common), pb))
    rows = [merge_row(A[k], B[k]) for k in sorted(common)]
    rows += [A[k] for k in sorted(set(A) - common)] + [B[k] for k in sorted(set(B) - common)]
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    print('-> %s  (%d rows)' % (out, len(rows)))


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit('usage: merge_batches.py A.csv B.csv OUT.csv')
    main(*sys.argv[1:])
