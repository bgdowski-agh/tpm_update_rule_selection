import sys, os, math, json
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sweep import key_of
from report import load, RES

FIXED = ('heb', 'rw', 'aheb')
OLD_FIXED = ('heb', 'rw')
SCHEMES = ('pub', 'key', 'state_sigma', 'legacy_rows', 'legacy_matrix')
SOURCES = ('final_main',)
METRICS = ('overlap', 'legacy_sync')


def pool():
    seen, rows = set(), []
    for name in SOURCES:
        for r in load(name):
            k = key_of(r)
            if k not in seen:
                seen.add(k)
                rows.append(r)
    return rows


def ok(r, m):
    return r[m] == r[m] and r[m + '_ci95'] == r[m + '_ci95']


def sig(a, b, m):
    d = b[m] - a[m]
    ci = math.hypot(a[m + '_ci95'], b[m + '_ci95'])
    return d, ci, d > ci


def group(rows):
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[(r['K'], r['N'], r['L'], r['M'], r['qber'])][r['sel_v']].append(r)
    return by


def tally(rows, fixed_set, m, tested=True):
    out = defaultdict(lambda: [0, 0])
    for d in group(rows).values():
        avail = [(f, max(d[f], key=lambda r: r[m]))
                 for f in fixed_set if d.get(f) and all(ok(r, m) for r in d[f])]
        if len(avail) < 2:
            continue
        brow = min(avail, key=lambda t: t[1][m])[1]
        for s in SCHEMES:
            if not d.get(s) or not all(ok(r, m) for r in d[s]):
                continue
            srow = max(d[s], key=lambda r: r[m])
            out[s][1] += 1
            better = sig(srow, brow, m)[2] if tested else srow[m] < brow[m]
            if better:
                out[s][0] += 1
    return out


def baseline(rows, m):
    cnt = defaultdict(int)
    for d in group(rows).values():
        avail = [(f, max(d[f], key=lambda r: r[m]))
                 for f in FIXED if d.get(f) and all(ok(r, m) for r in d[f])]
        if len(avail) >= 2:
            cnt[min(avail, key=lambda t: t[1][m])[0]] += 1
    return cnt


def agreement(rows):
    tot = defaultdict(lambda: [0, 0])
    for att in ('naive', 'geometric'):
        sub = [r for r in rows if r['attacker'] == att]
        v = {}
        for m in METRICS:
            for d_key, d in group(sub).items():
                avail = [(f, max(d[f], key=lambda r: r[m]))
                         for f in FIXED if d.get(f) and all(ok(r, m) for r in d[f])]
                if len(avail) < 2:
                    continue
                brow = min(avail, key=lambda t: t[1][m])[1]
                for s in SCHEMES:
                    if not d.get(s) or not all(ok(r, m) for r in d[s]):
                        continue
                    srow = max(d[s], key=lambda r: r[m])
                    v[(att, d_key, s, m)] = sig(srow, brow, m)[2]
        for (a, p, s, m) in list(v):
            if m != 'overlap':
                continue
            if (a, p, s, 'legacy_sync') in v:
                tot['all'][1] += 1
                tot[s][1] += 1
                same = v[(a, p, s, 'overlap')] == v[(a, p, s, 'legacy_sync')]
                tot['all'][0] += same
                tot[s][0] += same
    return tot


def mechanism(rows):
    by = defaultdict(list)
    for r in rows:
        if r['attacker'] == 'naive' and r['sel_v'] in FIXED and r['sel_v'] == r['sel_e']:
            by[r['sel_v']].append(r)
    out = {}
    for f in FIXED:
        g = by[f]
        conv = [r for r in g if r['steps'] == r['steps']]
        out[f] = dict(n=len(g),
                      steps=round(sum(r['steps'] for r in conv) / len(conv)) if conv else None,
                      sync=round(sum(r['legacy_sync'] for r in g) / len(g), 2),
                      bnd=round(sum(r['boundary'] for r in g) / len(g), 1))
    return out


def main():
    rows = pool()
    T, out = {}, []
    out.append("# Section 4.11 recomputed (metric = overlap vs legacy_sync)\n")
    out.append("Pooled %d configurations from %s.\n" % (len(rows), ', '.join(SOURCES)))

    out.append("## tab:basecompare -- which fixed rule wins the baseline slot\n")
    out.append("| slice | metric | aHeb | RW | Heb |")
    out.append("|---|---|---|---|---|")
    for att, lab in (('naive', 'passive'), ('geometric', 'geometric')):
        sub = [r for r in rows if r['attacker'] == att]
        for m, ml in (('overlap', 'overlap'), ('legacy_sync', 'sync.')):
            c = baseline(sub, m)
            for f in FIXED:
                T['base.%s.%s.%s' % (lab, m, f)] = c[f]
            out.append("| %s, R = 1000 | %s | %d | %d | %d |"
                       % (lab, ml, c['aheb'], c['rw'], c['heb']))
    out.append("")

    out.append("## tab:tallycompare -- points of 139 won, by metric and menu\n")
    out.append("| scheme | overlap, 2 | overlap, 3 | sync., 2 | sync., 3 |")
    out.append("|---|---|---|---|---|")
    for att, lab in (('naive', 'Passive'), ('geometric', 'Geometric')):
        sub = [r for r in rows if r['attacker'] == att]
        res = {(m, len(fs)): tally(sub, fs, m)
               for m in METRICS for fs in (OLD_FIXED, FIXED)}
        out.append("| **%s attacker, R = 1000** | | | | |" % lab)
        for s in SCHEMES:
            cells = [res[(m, n)][s] for m in METRICS for n in (2, 3)]
            for (m, n), c in zip([(m, n) for m in METRICS for n in (2, 3)], cells):
                T['tc.%s.%s.%s.%d' % (lab.lower(), s, m, n)] = c[0]
            out.append("| %s | %d | %d | %d | %d |" % (s, cells[0][0], cells[1][0],
                                                       cells[2][0], cells[3][0]))
    out.append("")

    out.append("## mechanism: per-rule means, passive attacker, mirror adversary\n")
    out.append("| rule | configs | mean steps | mean legacy_sync % | mean boundary % |")
    out.append("|---|---|---|---|---|")
    mech = mechanism(rows)
    for f in FIXED:
        d = mech[f]
        for k in ('steps', 'sync', 'bnd'):
            T['mech.%s.%s' % (f, k)] = d[k]
        out.append("| %s | %d | %s | %s | %s |" % (f, d['n'], d['steps'], d['sync'], d['bnd']))
    out.append("")

    out.append("## metric agreement\n")
    ag = agreement(rows)
    T['agree.all.same'], T['agree.all.total'] = ag['all']
    out.append("- the two metrics return the same verdict in **%d of %d** comparisons\n"
               % tuple(ag['all']))
    out.append("| scheme | agree | of | % |")
    out.append("|---|---|---|---|")
    for s in SCHEMES:
        a, n = ag[s]
        T['agree.%s.same' % s], T['agree.%s.total' % s] = a, n
        out.append("| %s | %d | %d | %.1f |" % (s, a, n, 100.0 * a / n if n else float('nan')))
    out.append("")

    open(os.path.join(RES, 'METRIC.md'), 'w').write('\n'.join(out) + '\n')
    json.dump(T, open(os.path.join(RES, 'METRIC.json'), 'w'), indent=1, sort_keys=True)
    print('\n'.join(out))
    print('wrote METRIC.md, METRIC.json (%d tags)' % len(T))


if __name__ == '__main__':
    main()
