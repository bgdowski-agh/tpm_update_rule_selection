import sys, os, csv, math
from collections import defaultdict

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, 'results')
if not os.path.isdir(RES):
    _SIBLING = os.path.join(os.path.dirname(_HERE), 'results_sheet')
    if os.path.isdir(_SIBLING):
        RES = _SIBLING
NUM = ('steps', 'steps_sd', 'overlap', 'overlap_ci95', 'success', 'boundary',
       'legacy_sync', 'delta', 'censored', 'init_overlap',
       'boundary_ci95', 'legacy_sync_ci95')
INT = ('K', 'N', 'L', 'M', 'qber', 'margin', 'R')


def load(name):
    p = os.path.join(RES, name + '.csv')
    if not os.path.exists(p):
        return []
    out = []
    for r in csv.DictReader(open(p)):
        try:
            for k in INT:
                r[k] = int(float(r[k])) if r[k] else 0
            for k in NUM:
                if k not in r:
                    continue
                r[k] = float(r[k]) if r[k] not in ('', 'nan') else float('nan')
        except (ValueError, KeyError):
            continue
        out.append(r)
    return out


def sig(a, b):
    d = b['overlap'] - a['overlap']
    ci = math.hypot(a['overlap_ci95'], b['overlap_ci95'])
    return d, ci, d > ci


def conv(r):
    return r['censored'] <= 50 and r['steps'] == r['steps']


def e2():
    rows = [r for r in load('e2') if r['attacker'] == 'naive']
    if not rows:
        print("e2: no data"); return
    by = defaultdict(dict)
    for r in rows:
        by[(r['K'], r['N'], r['L'], r['M'], r['qber'])][r['sel_v'] + '|' + r['sel_e']] = r
    print(f"E2 -- {len(rows)} configs over {len(by)} parameter points\n")

    tally = defaultdict(lambda: [0, 0])
    costs = []
    for key, d in sorted(by.items()):
        hb, rw = d.get('heb|heb'), d.get('rw|rw')
        if not (hb and rw):
            continue
        worse = max(hb['overlap'], rw['overlap'])

        pp = d.get('pub|pub')
        if pp:
            t = tally['SEL-PUB vs informed >= worse fixed baseline']
            t[1] += 1; t[0] += pp['overlap'] >= worse - pp['overlap_ci95']
        kr = d.get('key|rand')
        if kr:
            t = tally['SEL-KEY vs randomising >= rw baseline']
            t[1] += 1; t[0] += kr['overlap'] >= rw['overlap'] - kr['overlap_ci95']
        ss = d.get('state_sigma|state_sigma')
        if ss and conv(ss):
            dv, ci, ok = sig(ss, rw)
            t = tally['SEL-STATE-sigma significantly < rw baseline']
            t[1] += 1; t[0] += ok
            if ok:
                costs.append((key, dv, ci, ss['steps'] / rw['steps'], ss['delta']))
        for nm in ('legacy_rows', 'legacy_matrix'):
            lg = d.get(nm + '|rw')
            if lg:
                z = abs(lg['overlap'] - rw['overlap']) / max(
                    math.hypot(lg['overlap_ci95'], rw['overlap_ci95']) / 1.96, 1e-9)
                t = tally[f'{nm} indistinguishable from rw (z<3)']
                t[1] += 1; t[0] += z < 3

    print("Grid-wide tallies:")
    for k in sorted(tally):
        a, b = tally[k]
        print(f"  {k:<52} {a:4d}/{b:<4d} ({100*a/max(b,1):5.1f}%)")

    if costs:
        print(f"\nSEL-STATE-sigma wins, by step cost ({len(costs)} points):")
        costs.sort(key=lambda x: x[3])
        print(f"  {'point':<24}{'gain pp':>9}{'ci':>7}{'steps x':>9}{'delta':>8}")
        for key, dv, ci, c, dl in costs[:12]:
            print(f"  {str(key):<24}{-dv:+9.2f}{ci:7.2f}{c:9.1f}{dl:7.1f}%")
        free = [c for c in costs if c[3] <= 1.5]
        print(f"  -> {len(free)}/{len(costs)} wins cost <=1.5x steps")


def e3():
    rows = load('e3')
    if not rows:
        print("e3: no data"); return
    print(f"E3 -- delta trade-off, {len(rows)} configs\n")
    print(f"{'K,N,L,M':<18}{'scheme':<16}{'delta':>8}{'steps':>9}{'overlap':>10}{'cens':>7}")
    print("-" * 68)
    by = defaultdict(list)
    for r in rows:
        by[(r['K'], r['N'], r['L'], r['M'])].append(r)
    pairs = []
    for key in sorted(by):
        for r in sorted(by[key], key=lambda r: (r['sel_v'], r['margin'])):
            nm = r['sel_v'] + (f"(m={r['margin']})" if r['sel_v'] == 'state_w' else '')
            st = 'n/c' if not conv(r) else f"{r['steps']:.0f}"
            print(f"{str(key):<18}{nm:<16}{r['delta']:7.1f}%{st:>9}"
                  f"{r['overlap']:9.2f}%{r['censored']:6.1f}%")
            if conv(r):
                pairs.append((r['delta'], r['overlap'], r['steps']))
        print()
    if len(pairs) > 4:
        pairs.sort()
        inc_ov = sum(pairs[i + 1][1] < pairs[i][1] for i in range(len(pairs) - 1))
        inc_st = sum(pairs[i + 1][2] > pairs[i][2] for i in range(len(pairs) - 1))
        n = len(pairs) - 1
        print(f"overlap decreasing in delta: {inc_ov}/{n} adjacent pairs")
        print(f"steps increasing in delta:   {inc_st}/{n} adjacent pairs")


def e4():
    rows = load('e4')
    naive = {(r['K'], r['N'], r['L'], r['M'], r['sel_v']): r
             for r in load('e2') if r['attacker'] == 'naive' and r['qber'] == 5
             and r['sel_v'] == r['sel_e']}
    if not rows:
        print("e4: no data"); return
    print(f"E4 -- geometric attacker, {len(rows)} configs")
    print("(geometric attack performance in the asymmetric-initialisation "
          "regime is unpublished)\n")
    print(f"{'K,N,L,M':<18}{'scheme':<14}{'geom ovl':>10}{'naive ovl':>11}"
          f"{'delta_ovl':>11}{'geom succ':>11}")
    print("-" * 76)
    gain = []
    for r in sorted(rows, key=lambda r: (r['K'], r['N'], r['L'], r['M'], r['sel_v'])):
        k = (r['K'], r['N'], r['L'], r['M'], r['sel_v'])
        nv = naive.get(k)
        dv = r['overlap'] - nv['overlap'] if nv else float('nan')
        if nv:
            gain.append(dv)
        print(f"{str(k[:4]):<18}{r['sel_v']:<14}{r['overlap']:9.2f}%"
              f"{(nv['overlap'] if nv else float('nan')):10.2f}%{dv:+11.2f}"
              f"{r['success']:10.2f}%")
    if gain:
        print(f"\nmean advantage of geometric over naive: "
              f"{sum(gain)/len(gain):+.2f} pp over {len(gain)} matched pairs")


def e6():
    rows = load('e6')
    if not rows:
        print("e6: no data"); return
    by = {(r['M'], r['sel_v']): r for r in rows}
    print("E6 -- rule axis at the joint-scaling anchor\n")
    print(f"{'M':>3}{'rule':>14}{'steps':>8}{'overlap':>10}{'boundary':>11}{'success':>9}")
    print("-" * 55)
    for M in sorted({m for m, _ in by}):
        for rule in ('heb', 'rw', 'aheb'):
            r = by.get((M, rule))
            if r:
                print(f"{M:>3}{rule:>14}{r['steps']:8.0f}{r['overlap']:9.2f}%"
                      f"{r['boundary']:10.2f}%{r['success']:8.2f}%")
        print()


def e7():
    rows = load('e7')
    if not rows:
        print("e7: no data"); return
    print(f"E7 -- joint L-M scaling crossed with the rule, {len(rows)} configs\n")
    by = {(r['L'], r['M'], r['sel_v']): r for r in rows}
    Ls = sorted({L for L, _, _ in by})
    print("Best (lowest overlap) configuration per rule, and where it occurs:")
    for rule in ('heb', 'rw', 'aheb'):
        rs = [r for r in rows if r['sel_v'] == rule and conv(r)]
        if not rs:
            continue
        b = min(rs, key=lambda r: r['overlap'])
        base = by.get((5, next((m for m in (1,) if True)), rule))
        print(f"  {rule:<6} best overlap {b['overlap']:6.2f}% at L={b['L']:6d} "
              f"M={b['M']:6d}  steps={b['steps']:6.0f}  boundary={b['boundary']:6.2f}%")
    print("\nComposition: does the rule still help once L-M scaling is applied?")
    print(f"{'L':>8}{'M':>8}{'heb ovl':>10}{'rw ovl':>9}{'aheb ovl':>10}"
          f"{'heb bnd':>10}{'aheb bnd':>10}")
    print("-" * 67)
    for L in Ls:
        for M in sorted({m for l, m, _ in by if l == L}):
            g = lambda rule, f: (by[(L, M, rule)][f] if (L, M, rule) in by
                                 else float('nan'))
            print(f"{L:>8}{M:>8}{g('heb','overlap'):9.2f}%{g('rw','overlap'):8.2f}%"
                  f"{g('aheb','overlap'):9.2f}%{g('heb','boundary'):9.2f}%"
                  f"{g('aheb','boundary'):9.2f}%")


def e8():
    rows = load('e8')
    if not rows:
        print("e8: no data"); return
    print(f"E8 -- separating M from L, {len(rows)} configs\n")
    leg = [r for r in rows if r['legacy_inputs'] in ('True', 'true', '1')]
    new = [r for r in rows if r not in leg]
    print("Cost of the legacy input convention (X ~ U{-L..0..+L}) against the")
    print("matched zero-free M=L configuration, same rule:\n")
    print(f"{'K,N,L,QBER':<20}{'rule':<7}{'steps z/nz':>14}{'ovl zeros':>11}"
          f"{'ovl M=L':>10}{'bnd zeros':>11}{'bnd M=L':>10}")
    print("-" * 84)
    idx = {(r['K'], r['N'], r['L'], r['qber'], r['M'], r['sel_v']): r for r in new}
    for r in sorted(leg, key=lambda r: (r['N'], r['L'], r['qber'], r['sel_v'])):
        m = idx.get((r['K'], r['N'], r['L'], r['qber'], r['L'], r['sel_v']))
        if not m:
            continue
        print(f"{str((r['K'],r['N'],r['L'],r['qber'])):<20}{r['sel_v']:<7}"
              f"{r['steps']:6.0f}/{m['steps']:<7.0f}{r['overlap']:10.2f}%"
              f"{m['overlap']:9.2f}%{r['boundary']:10.2f}%{m['boundary']:9.2f}%")

    print("\nBoundary weights vs M, by rule (mean over the reconciliation grid):")
    agg = defaultdict(list)
    for r in new:
        agg[(r['L'], r['M'], r['sel_v'])].append(r)
    print(f"{'L':>3}{'M':>4}{'heb bnd':>10}{'rw bnd':>9}{'aheb bnd':>10}"
          f"{'heb ovl':>10}{'aheb ovl':>10}")
    print("-" * 56)
    for L in sorted({l for l, _, _ in agg}):
        for M in sorted({m for l, m, _ in agg if l == L}):
            f = lambda rule, fld: (sum(x[fld] for x in agg[(L, M, rule)]) /
                                   len(agg[(L, M, rule)])
                                   if agg.get((L, M, rule)) else float('nan'))
            print(f"{L:>3}{M:>4}{f('heb','boundary'):9.2f}%{f('rw','boundary'):8.2f}%"
                  f"{f('aheb','boundary'):9.2f}%{f('heb','overlap'):9.2f}%"
                  f"{f('aheb','overlap'):9.2f}%")


if __name__ == '__main__':
    fns = dict(e2=e2, e3=e3, e4=e4, e6=e6, e7=e7, e8=e8)
    for w in (sys.argv[1:] or list(fns)):
        print("=" * 80); fns[w]()
