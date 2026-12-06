import sys, os
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sweep import key_of
from report import load, sig, RES

FIXED = ('heb', 'rw', 'aheb')
SCHEMES = ('pub', 'key', 'state_sigma', 'legacy_rows', 'legacy_matrix')
OLD_FIXED = ('heb', 'rw')

SOURCES = ('final_main',)


def pool():
    seen, rows = set(), []
    for name in SOURCES:
        for r in load(name):
            k = key_of(r)
            if k in seen:
                continue
            seen.add(k)
            r['_src'] = name
            rows.append(r)
    return rows


def worst_case(rows_for_victim):
    return max(rows_for_victim, key=lambda r: r['overlap'])


def tally(rows, fixed_set):
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[(r['K'], r['N'], r['L'], r['M'], r['qber'], r['R'], r['attacker'])][r['sel_v']].append(r)

    out = defaultdict(lambda: [0, 0, []])
    detail = []
    for point, d in sorted(by.items()):
        avail = [(f, worst_case(d[f])) for f in fixed_set if d.get(f)]
        if len(avail) < 2:
            continue
        bname, brow = min(avail, key=lambda t: t[1]['overlap'])
        for s in SCHEMES:
            if not d.get(s):
                continue
            srow = worst_case(d[s])
            diff, ci, better = sig(srow, brow)
            out[s][1] += 1
            if better:
                out[s][0] += 1
                out[s][2].append(diff)
            detail.append((point, s, bname, srow['overlap'], brow['overlap'], better))
    return out, detail


def med(xs):
    if not xs:
        return float('nan')
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def fmt(t, s):
    w, n, g = t[s]
    return "%3d/%-3d  %+5.2f pp" % (w, n, med(g)) if n else "     -           "


def main():
    rows = pool()
    print("# Paper 1 rescored with anti-Hebbian in the baseline\n")
    print("Pooled %d deduplicated configurations from %s.\n"
          % (len(rows), ', '.join(SOURCES)))

    has_aheb = sum(1 for r in rows if 'aheb' in (r['sel_v'], r['sel_e']))
    print("Rows involving anti-Hebbian: %d\n" % has_aheb)

    for attacker in ('naive', 'geometric'):
        for R in sorted({r['R'] for r in rows}):
            sub = [r for r in rows if r['attacker'] == attacker and r['R'] == R]
            if not sub:
                continue
            old, _ = tally(sub, OLD_FIXED)
            new, _ = tally(sub, FIXED)
            if not (old or new):
                continue
            print("## attacker=%s, R=%d  (%d rows)\n" % (attacker, R, len(sub)))
            print("| scheme | vs {heb,rw} | vs {heb,rw,aheb} |")
            print("|---|---|---|")
            for s in SCHEMES:
                if not (old[s][1] or new[s][1]):
                    continue
                print("| %s | %s | %s |" % (s, fmt(old, s), fmt(new, s)))
            print()

            cnt = defaultdict(int)
            by = defaultdict(lambda: defaultdict(list))
            for r in sub:
                by[(r['K'], r['N'], r['L'], r['M'], r['qber'])][r['sel_v']].append(r)
            for d in by.values():
                avail = [(f, worst_case(d[f])) for f in FIXED if d.get(f)]
                if len(avail) >= 2:
                    cnt[min(avail, key=lambda t: t[1]['overlap'])[0]] += 1
            if cnt:
                print("best fixed rule per parameter point: "
                      + ", ".join("%s %d" % (k, cnt[k]) for k in sorted(cnt, key=lambda x: -cnt[x]))
                      + "\n")


if __name__ == '__main__':
    main()


def fixed_baseline_tally(rows, fixed_rule):
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[(r['K'], r['N'], r['L'], r['M'], r['qber'], r['R'], r['attacker'])][r['sel_v']].append(r)
    out = defaultdict(lambda: [0, 0, []])
    for point, d in sorted(by.items()):
        if not d.get(fixed_rule):
            continue
        brow = worst_case(d[fixed_rule])
        for s in SCHEMES:
            if not d.get(s):
                continue
            srow = worst_case(d[s])
            diff, ci, better = sig(srow, brow)
            out[s][1] += 1
            if better:
                out[s][0] += 1
                out[s][2].append(diff)
    return out


def reading_b():
    rows = pool()
    print("\n\n# Reading B: schemes vs a single fixed rule chosen once\n")
    print("The per-point 'best fixed rule' baseline assumes a defender who knows "
          "the parameter point AND the adversary model. These tallies instead "
          "apply one rule everywhere, which is what a deployment can actually do.\n")
    for attacker in ('naive', 'geometric'):
        for R in sorted({r['R'] for r in rows}):
            sub = [r for r in rows if r['attacker'] == attacker and r['R'] == R]
            if not sub:
                continue
            tallies = {f: fixed_baseline_tally(sub, f) for f in FIXED}
            if not any(tallies[f][s][1] for f in FIXED for s in SCHEMES):
                continue
            print("## attacker=%s, R=%d\n" % (attacker, R))
            print("| scheme | vs Hebbian everywhere | vs random walk everywhere | "
                  "vs anti-Hebbian everywhere | vs per-point best |")
            print("|---|---|---|---|---|")
            perpoint, _ = tally(sub, FIXED)
            for s in SCHEMES:
                if not perpoint[s][1] and not any(tallies[f][s][1] for f in FIXED):
                    continue
                cells = []
                for f in ('heb', 'rw', 'aheb'):
                    w, n, g = tallies[f][s]
                    cells.append("%d/%d" % (w, n) if n else "-")
                w, n, _ = perpoint[s]
                cells.append("%d/%d" % (w, n) if n else "-")
                print("| %s | %s |" % (s, ' | '.join(cells)))
            print()
