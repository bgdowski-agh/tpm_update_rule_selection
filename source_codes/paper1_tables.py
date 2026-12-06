import sys, os, json, math
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sweep import key_of
from report import load, sig, RES
from rescore import (FIXED, OLD_FIXED, SCHEMES, worst_case, tally, med,
                     fixed_baseline_tally)

PASSIVE_SRC = ('final_main',)
GEOM_SRC = ('final_main',)
DELTA_SRC = ('final_delta',)
ALL_SRC = ('final_main', 'final_delta')

T = {}
MD = []
TEX = []


def put(tag, value, note=''):
    T[tag] = value
    if note:
        T[tag + '.note'] = note
    return value


def pool(names):
    seen, rows = set(), []
    for n in names:
        for r in load(n):
            k = key_of(r)
            if k in seen:
                continue
            seen.add(k)
            r['_src'] = n
            rows.append(r)
    return rows


def pct(x):
    return float('nan') if x != x else round(x, 2)


def counts(rows):
    MD.append("## Scale of the study\n")
    put('count.configs', len(rows))
    put('count.runs', sum(r['R'] for r in rows))
    pts = {(r['K'], r['N'], r['L'], r['M'], r['qber']) for r in rows}
    put('count.points', len(pts))
    put('count.sweeps', len([n for n in ALL_SRC if load(n)]))
    kn = sorted({(r['K'], r['N']) for r in rows})
    put('count.kn_pairs', len(kn))
    put('list.kn_pairs', ', '.join('(%d,%d)' % p for p in kn))
    put('list.L', ', '.join(map(str, sorted({r['L'] for r in rows}))))
    put('list.qber', ', '.join(map(str, sorted({r['qber'] for r in rows}))))
    put('list.R', ', '.join(map(str, sorted({r['R'] for r in rows}))))
    MD.append("- %d configurations over %d parameter points, %s reconciliations in total"
              % (T['count.configs'], T['count.points'], f"{T['count.runs']:,}"))
    MD.append("- (K,N) pairs: %s" % T['list.kn_pairs'])
    MD.append("- L: %s | QBER: %s | R: %s\n" % (T['list.L'], T['list.qber'], T['list.R']))


def tallies(rows):
    MD.append("## Rescored tallies (own-best-adversary vs best fixed rule)\n")
    for attacker in ('naive', 'geometric'):
        for R in sorted({r['R'] for r in rows}):
            sub = [r for r in rows if r['attacker'] == attacker and r['R'] == R]
            if not sub:
                continue
            old, _ = tally(sub, OLD_FIXED)
            new, _ = tally(sub, FIXED)
            if not any(new[s][1] for s in SCHEMES):
                continue
            MD.append("### attacker=%s, R=%d\n" % (attacker, R))
            MD.append("| scheme | wins vs {heb,rw} | wins vs {heb,rw,aheb} | median gain (pp) |")
            MD.append("|---|---|---|---|")
            for s in SCHEMES:
                if not new[s][1]:
                    continue
                base = 'tally.%s.%s.%d' % (s, attacker, R)
                put(base + '.old', "%d/%d" % (old[s][0], old[s][1]))
                put(base + '.new', "%d/%d" % (new[s][0], new[s][1]))
                put(base + '.gain', pct(med(new[s][2])))
                MD.append("| %s | %s | %s | %s |"
                          % (s, T[base + '.old'], T[base + '.new'], T[base + '.gain']))
            MD.append("")


def baseline_choice(rows):
    MD.append("## Which fixed rule a defender should actually choose\n")
    MD.append("| attacker | R | anti-Hebbian | random walk | Hebbian | points |")
    MD.append("|---|---|---|---|---|---|")
    for attacker in ('naive', 'geometric'):
        for R in sorted({r['R'] for r in rows}):
            sub = [r for r in rows if r['attacker'] == attacker and r['R'] == R]
            by = defaultdict(lambda: defaultdict(list))
            for r in sub:
                by[(r['K'], r['N'], r['L'], r['M'], r['qber'])][r['sel_v']].append(r)
            cnt = defaultdict(int)
            for d in by.values():
                avail = [(f, worst_case(d[f])) for f in FIXED if d.get(f)]
                if len(avail) >= 2:
                    cnt[min(avail, key=lambda t: t[1]['overlap'])[0]] += 1
            tot = sum(cnt.values())
            if not tot:
                continue
            for f in FIXED:
                put('baseline.%s.%s.%d' % (f, attacker, R), cnt[f])
            put('baseline.points.%s.%d' % (attacker, R), tot)
            MD.append("| %s | %d | %d | %d | %d | %d |"
                      % (attacker, R, cnt['aheb'], cnt['rw'], cnt['heb'], tot))
    MD.append("")


def delta_curve():
    rows = pool(DELTA_SRC)
    METRICS = (('overlap', 'overlap'), ('legacy_sync', 'sync'))
    MD.append("## delta: cost or security? (SEL-STATE-W margin sweep)\n")
    MD.append("| qber | margin | configs | points | mean delta % | mean steps "
              "| mean overlap % | sig. vs m=0 | mean sync % | sig. vs m=0 |")
    MD.append("|---|---|---|---|---|---|---|---|---|---|")
    by = defaultdict(list)
    for r in rows:
        if r['sel_v'] == 'state_w' and r['attacker'] == 'naive':
            by[(r['qber'], r['margin'])].append(r)

    best = {}
    for (q, m), g in by.items():
        for metric, _ in METRICS:
            ci = metric + '_ci95'
            for r in g:
                v, c = r[metric], r.get(ci, float('nan'))
                if v != v:
                    continue
                pt = (r['K'], r['N'], r['L'], r['M'], r['R'])
                cur = best.get((metric, q, m, pt))
                if cur is None or v > cur[0]:
                    best[(metric, q, m, pt)] = (v, c)

    def points(metric, q, m):
        return {k[3]: v for k, v in best.items() if k[:3] == (metric, q, m)}

    for (q, m) in sorted(by):
        g = by[(q, m)]
        conv = [r for r in g if r['steps'] == r['steps']]
        d = sum(r['delta'] for r in g) / len(g)
        st = sum(r['steps'] for r in conv) / len(conv) if conv else float('nan')
        cells = {}
        for metric, tag in METRICS:
            cur = points(metric, q, m)
            mean = sum(v for v, _ in cur.values()) / len(cur) if cur else float('nan')
            put('delta.q%d.m%d.%s' % (q, m, tag), pct(mean))
            if m:
                base = points(metric, q, 0)
                shared = [k for k in cur if k in base]
                nsig = sum(1 for k in shared
                           if abs(cur[k][0] - base[k][0])
                           > math.hypot(cur[k][1], base[k][1]))
                frac = '%d/%d' % (nsig, len(shared))
            else:
                frac = '--'
            put('delta.q%d.m%d.sig_%s' % (q, m, tag), frac)
            cells[tag] = (pct(mean), frac)
            if tag == 'overlap':
                put('delta.q%d.m%d.points' % (q, m), len(cur))
        put('delta.q%d.m%d.delta' % (q, m), pct(d))
        put('delta.q%d.m%d.steps' % (q, m), round(st) if st == st else 'nan')
        put('delta.q%d.m%d.n' % (q, m), len(g))
        MD.append("| %d | %d | %d | %s | %s | %s | %s | %s | %s | %s |"
                  % (q, m, len(g), T['delta.q%d.m%d.points' % (q, m)], pct(d),
                     round(st) if st == st else 'n/a',
                     cells['overlap'][0], cells['overlap'][1],
                     cells['sync'][0], cells['sync'][1]))
    MD.append("")


def geometric():
    passive = {}
    for r in pool(PASSIVE_SRC):
        if r['attacker'] == 'naive':
            passive[(r['K'], r['N'], r['L'], r['M'], r['qber'], r['sel_v'], r['sel_e'], r['R'])] = r
    MD.append("## Geometric attacker vs passive, matched pairs (e4 + x4 + x5)\n")
    MD.append("| qber | matched pairs | mean gain (pp) | max overlap % | max full-key recovery % |")
    MD.append("|---|---|---|---|---|")
    by = defaultdict(list)
    for r in pool(GEOM_SRC):
        if r['attacker'] != 'geometric':
            continue
        p = passive.get((r['K'], r['N'], r['L'], r['M'], r['qber'],
                         r['sel_v'], r['sel_e'], r['R']))
        if p:
            by[r['qber']].append((r, p))
    for q in sorted(by):
        prs = by[q]
        gains = [g['overlap'] - p['overlap'] for g, p in prs]
        put('geom.q%d.pairs' % q, len(prs))
        put('geom.q%d.gain' % q, pct(sum(gains) / len(gains)))
        put('geom.q%d.maxoverlap' % q, pct(max(g['overlap'] for g, _ in prs)))
        put('geom.q%d.maxsuccess' % q, pct(max(g['success'] for g, _ in prs)))
        MD.append("| %d | %d | %s | %s | %s |" % (q, len(prs), T['geom.q%d.gain' % q],
                  T['geom.q%d.maxoverlap' % q], T['geom.q%d.maxsuccess' % q]))
    MD.append("")

    MD.append("### Geometric gain by victim scheme (best adversary)\n")
    MD.append("| victim scheme | parameter points | mean gain, overlap (pp) "
              "| gap to row above (pp) | mean gain, sync (pp) | gap to row above (pp) |")
    MD.append("|---|---|---|---|---|---|")
    METRICS = ('overlap', 'legacy_sync')
    best = {}
    for r in pool(GEOM_SRC):
        pt = (r['K'], r['N'], r['L'], r['M'], r['qber'],
              r['sel_v'], r['attacker'], r['R'])
        for m in METRICS:
            v = r[m]
            if v != v:
                continue
            cur = best.get((pt, m))
            if cur is None or v > cur:
                best[(pt, m)] = v
    gains = defaultdict(dict)
    for (pt, m), v in best.items():
        if pt[6] != 'geometric':
            continue
        p = best.get((pt[:6] + ('naive',) + pt[7:], m))
        if p is not None:
            gains[m].setdefault(pt[5], {})[pt[:5] + pt[7:]] = v - p

    def _mean(m, sv):
        g = gains[m].get(sv, {})
        return sum(g.values()) / len(g) if g else float('nan')

    def _gap(m, above, sv):
        a, b = gains[m].get(above, {}), gains[m].get(sv, {})
        d = [a[k] - b[k] for k in a if k in b]
        n = len(d)
        if n < 2:
            return float('nan'), float('nan')
        mu = sum(d) / n
        sd = math.sqrt(sum((x - mu) ** 2 for x in d) / (n - 1))
        return mu, 1.96 * sd / math.sqrt(n)

    ranks = {sv: i + 1 for i, sv in
             enumerate(sorted(gains['overlap'], key=lambda s: -_mean('overlap', s)))}
    for m in METRICS:
        tag = 'gain' if m == 'overlap' else 'syncgain'
        gaptag = 'gap' if m == 'overlap' else 'syncgap'
        order = sorted(gains[m], key=lambda s: -_mean(m, s))
        for i, sv in enumerate(order):
            put('geomsch.%s.%s' % (sv, tag), pct(_mean(m, sv)))
            put('geomsch.%s.rank' % sv, ranks.get(sv, 0))
            if i == 0:
                put('geomsch.%s.%s' % (sv, gaptag), '--')
            else:
                mu, h = _gap(m, order[i - 1], sv)
                put('geomsch.%s.%s' % (sv, gaptag), '%s $\\pm$ %s' % (pct(mu), pct(h)))
    for sv in sorted(gains['overlap'], key=lambda s: -_mean('overlap', s)):
        put('geomsch.%s.points' % sv, len(gains['overlap'][sv]))
        MD.append("| %s | %d | %s | %s | %s | %s |" % (
            sv, len(gains['overlap'][sv]),
            T['geomsch.%s.gain' % sv], T['geomsch.%s.gap' % sv],
            T['geomsch.%s.syncgain' % sv], T['geomsch.%s.syncgap' % sv]))
    MD.append("")


def floors_and_censoring(rows):
    MD.append("## Metric floors, censoring and viability\n")
    MD.append("| L | chance overlap % | published distance metric, non-learning attacker % |")
    MD.append("|---|---|---|")
    for L in sorted({r['L'] for r in rows}):
        chance = 100.0 / (2 * L + 1)
        ref = [r['legacy_sync'] for r in rows
               if r['L'] == L and r['attacker'] == 'naive' and r['sel_v'] in ('heb', 'rw')
               and r['legacy_sync'] == r['legacy_sync']]
        put('floor.chance.L%d' % L, pct(chance))
        put('floor.legacy.L%d' % L, pct(sum(ref) / len(ref)) if ref else 'n/a')
        MD.append("| %d | %s | %s |" % (L, pct(chance), T['floor.legacy.L%d' % L]))
    cens = [r for r in rows if r['censored'] > 0]
    full = [r for r in rows if r['censored'] >= 100]
    put('censor.configs', len(cens))
    put('censor.full', len(full))
    put('censor.pct', pct(100.0 * len(cens) / len(rows)) if rows else 'n/a')
    MD.append("\n- configurations with at least one censored run: %d (%s%% of %d)"
              % (len(cens), T['censor.pct'], len(rows)))
    MD.append("- configurations where every run hit the cap: %d\n" % len(full))


def fixed_baseline(rows):
    MD.append("## Schemes vs a single fixed rule chosen once (Reading B test)\n")
    for attacker in ('naive', 'geometric'):
        for R in sorted({r['R'] for r in rows}):
            sub = [r for r in rows if r['attacker'] == attacker and r['R'] == R]
            if not sub:
                continue
            t = {f: fixed_baseline_tally(sub, f) for f in FIXED}
            pp, _ = tally(sub, FIXED)
            if not any(t[f][s][1] for f in FIXED for s in SCHEMES):
                continue
            MD.append("### attacker=%s, R=%d\n" % (attacker, R))
            MD.append("| scheme | vs Hebbian | vs random walk | vs anti-Hebbian | vs per-point best |")
            MD.append("|---|---|---|---|---|")
            for s in SCHEMES:
                if not pp[s][1]:
                    continue
                cells = []
                for f in ('heb', 'rw', 'aheb'):
                    w, n, _ = t[f][s]
                    v = "%d/%d" % (w, n) if n else "-"
                    put('fixedbase.%s.%s.%s.%d' % (s, f, attacker, R), v)
                    cells.append(v)
                w, n, _ = pp[s]
                cells.append("%d/%d" % (w, n))
                MD.append("| %s | %s |" % (s, ' | '.join(cells)))
            MD.append("")


def recovery_and_floor(rows):
    MD.append("## Full key recovery, and sub-chance attackers\n")
    nv = [r for r in rows if r['attacker'] == 'naive']
    succ = [r for r in nv if r['success'] > 0]
    put('passive.total', len(nv))
    put('passive.succ.configs', len(succ))
    put('passive.succ.max', pct(max((r['success'] for r in succ), default=0)))
    bykey = [r for r in succ if r['sel_v'] == 'key']
    put('passive.succ.key', len(bykey))
    MD.append("- passive configurations with non-zero full-key recovery: %d of %d "
              "(max %s%%); of these, %d have SEL-KEY victims"
              % (len(succ), len(nv), T['passive.succ.max'], len(bykey)))
    below = [r for r in nv if r['overlap'] < 100.0 / (2 * r['L'] + 1) - 3]
    put('floor.below.configs', len(below))
    opp = [r for r in below if {r['sel_v'], r['sel_e']} == {'heb', 'aheb'}
           or r['sel_e'] == 'aheb']
    put('floor.below.opposite', len(opp))
    MD.append("- configurations where the attacker ends more than 3 pp BELOW the chance "
              "floor: %d; of those, %d have the attacker committed to a rule opposed to "
              "the victim's\n" % (len(below), len(opp)))


def seed_economics(rows):
    MD.append("## SEL-KEY seed economics (one pool bit per iteration)\n")
    MD.append("| M | configs | mean steps | key bits (K*N*log2(2L+1)) | bits spent per key bit |")
    MD.append("|---|---|---|---|---|")
    by = defaultdict(list)
    for r in rows:
        if r['sel_v'] == 'key' and r['steps'] == r['steps'] and r['attacker'] == 'naive':
            by['M1' if r['M'] == 1 else 'ML'].append(r)
    for k in sorted(by):
        g = by[k]
        st = sum(r['steps'] for r in g) / len(g)
        kb = sum(r['K'] * r['N'] * math.log2(2 * r['L'] + 1) for r in g) / len(g)
        put('seed.%s.steps' % k, round(st))
        put('seed.%s.keybits' % k, round(kb))
        put('seed.%s.ratio' % k, pct(st / kb))
        MD.append("| %s | %d | %d | %d | %s |" % ('M=1' if k == 'M1' else 'M=L', len(g), round(st), round(kb),
                  T['seed.%s.ratio' % k]))
    MD.append("")


def main():
    rows = pool(PASSIVE_SRC + GEOM_SRC)
    MD.append("# Paper 1 — generated tables\n")
    MD.append("Sources: %s. All rows deduplicated on the resume key.\n" % ', '.join(ALL_SRC))
    counts(pool(ALL_SRC))
    tallies(rows)
    baseline_choice(rows)
    delta_curve()
    geometric()
    floors_and_censoring(rows)
    seed_economics(rows)
    recovery_and_floor(rows)
    fixed_baseline(rows)
    point_tables(rows)
    summary_tex(rows)
    open(os.path.join(RES, 'TABLES.tex'), 'w').write('\n'.join(TEX) + '\n')
    json.dump(T, open(os.path.join(RES, 'TABLES.json'), 'w'), indent=1, sort_keys=True)
    open(os.path.join(RES, 'TABLES.md'), 'w').write('\n'.join(MD) + '\n')
    print("wrote TABLES.json (%d tags), TABLES.md (%d lines), TABLES.tex (%d lines)"
          % (len(T), len(MD), len(TEX)))
    import paper1_figures
    paper1_figures.main()
    import audit_claims
    audit_claims.main()


FEATURED = [
    (5, 4, 2, 3, 'Scenario 1'),
    (9, 4, 4, 7, 'Scenario 1'),
    (5, 13, 2, 3, 'Scenario 2'),
    (5, 34, 4, 7, 'Scenario 2'),
]

ROW_LABEL = {
    ('heb', 'heb'): 'all parties: hebbian',
    ('rw', 'rw'): 'all parties: random walk',
    ('aheb', 'aheb'): 'all parties: anti-hebbian',
}


def _label(sv, se):
    if (sv, se) in ROW_LABEL:
        return ROW_LABEL[(sv, se)]
    pretty = {'pub': 'SEL-PUB', 'key': 'SEL-KEY', 'state_sigma': 'SEL-STATE-$\\sigma$',
              'state_w': 'SEL-STATE-W', 'legacy_rows': 'dynamic\\_rows',
              'legacy_matrix': 'dynamic\\_matrix', 'heb': 'hebbian',
              'rw': 'random walk', 'aheb': 'anti-hebbian', 'rand': 'random rule'}
    return 'victims: %s, attacker: %s' % (pretty.get(sv, sv), pretty.get(se, se))


def _pm(mean, half):
    if mean != mean:
        return 'n/a'
    return '%.2f $\\pm$ %.2f' % (mean, half) if half == half else '%.2f' % mean


def _steps_ci(r):
    return 1.96 * r['steps_sd'] / math.sqrt(r['R']) if r['R'] else float('nan')


def point_tables(rows):
    TEX.append('% Generated by quantumkey/paper1_tables.py - do not edit by hand.')
    TEX.append('% Requires: \\usepackage{booktabs,tabularx,float}')
    TEX.append('% The MDPI class defines the centred X column as C; outside it, add:')
    TEX.append('%   \\newcolumntype{C}{>{\\centering\\arraybackslash}X}')
    TEX.append('% Per-point tables, format of Appl. Sci. 2025, 15, 7958 Tables 1-4')
    MD.append("## Per-point tables (format of Appl. Sci. 2025, 15, 7958)\n")
    n = 0
    for (K, N, L, q, scen) in FEATURED:
        for M in sorted({r['M'] for r in rows if (r['K'], r['N'], r['L'], r['qber']) == (K, N, L, q)}):
            sel = [r for r in rows
                   if (r['K'], r['N'], r['L'], r['qber'], r['M']) == (K, N, L, q, M)
                   and r['attacker'] == 'naive']
            if not sel:
                continue
            counts_by_R = defaultdict(int)
            for r in sel:
                counts_by_R[r['R']] += 1
            R = max(counts_by_R, key=lambda k: (counts_by_R[k], k))
            sel = [r for r in sel if r['R'] == R]
            n += 1
            cap = ('%s--$K = %d$, $N = %d$, $L = %d$, $M = %d$, QBER $= %d$, $R = %d$.'
                   % (scen, K, N, L, M, q, R))
            MD.append("\n**Table %d.** %s\n" % (n, cap.replace('$', '').replace('\\', '')))
            MD.append("| Update Rules | Victims' Updates | Attacker's Overlap (%) | Boundary (%) |")
            MD.append("|---|---|---|---|")
            TEX.append('\\begin{table}[H]')
            TEX.append('\\caption{%s}\\label{tab:point%d}' % (cap, n))
            TEX.append('\\begin{tabularx}{\\textwidth}{lCCC}')
            TEX.append('\\toprule')
            TEX.append("\\textbf{Update Rules} & \\textbf{Victims' Updates} & "
                       "\\textbf{Attacker's Overlap (\\%)} & \\textbf{Boundary (\\%)} \\\\")
            TEX.append('\\midrule')
            order = {'heb': 0, 'rw': 1, 'aheb': 2, 'legacy_rows': 3,
                     'legacy_matrix': 4, 'pub': 5, 'key': 6,
                     'state_sigma': 7, 'state_w': 8}
            for r in sorted(sel, key=lambda r: (order.get(r['sel_v'], 9),
                                                order.get(r['sel_e'], 9))):
                lab = _label(r['sel_v'], r['sel_e'])
                st = _pm(r['steps'], _steps_ci(r))
                ov = _pm(r['overlap'], r['overlap_ci95'])
                bd = (_pm(r['boundary'], r.get('boundary_ci95', float('nan')))
                      if r['boundary'] == r['boundary'] else 'n/a')
                TEX.append('%s & %s & %s & %s \\\\' % (lab, st, ov, bd))
                MD.append('| %s | %s | %s | %s |'
                          % (lab.replace('\\', ''), st.replace('$\\pm$', '±'),
                             ov.replace('$\\pm$', '±'), bd))
            TEX.append('\\bottomrule')
            TEX.append('\\end{tabularx}')
            TEX.append('\\end{table}\n')
    put('count.point_tables', n)
    MD.append("")


def summary_tex(rows):
    TEX.append('% ---- summary tables ----')
    TEX.append('\\begin{table}[H]')
    TEX.append('\\caption{Best fixed rule per parameter point, by adversary model.}'
               '\\label{tab:baseline}')
    TEX.append('\\begin{tabularx}{\\textwidth}{llCCCC}')
    TEX.append('\\toprule')
    TEX.append('\\textbf{Attacker} & \\textbf{R} & \\textbf{Anti-Hebbian} & '
               '\\textbf{Random Walk} & \\textbf{Hebbian} & \\textbf{Points} \\\\')
    TEX.append('\\midrule')
    for attacker in ('naive', 'geometric'):
        for R in (1000, 10000):
            k = 'baseline.points.%s.%d' % (attacker, R)
            if k not in T:
                continue
            TEX.append('%s & %d & %d & %d & %d & %d \\\\'
                       % ('passive' if attacker == 'naive' else attacker, R,
                          T['baseline.aheb.%s.%d' % (attacker, R)],
                          T['baseline.rw.%s.%d' % (attacker, R)],
                          T['baseline.heb.%s.%d' % (attacker, R)], T[k]))
    TEX.append('\\bottomrule')
    TEX.append('\\end{tabularx}')
    TEX.append('\\end{table}\n')

    TEX.append('\\begin{table}[H]')
    TEX.append('\\caption{The $\\delta$ trade-off for SEL-STATE-W: rule-disagreement rate, '
               'convergence cost and attacker overlap, by dead-zone margin $m$ and QBER.}'
               '\\label{tab:delta}')
    TEX.append('\\begin{tabularx}{\\textwidth}{llCCC}')
    TEX.append('\\toprule')
    TEX.append('\\textbf{QBER} & \\textbf{$m$} & \\textbf{$\\delta$ (\\%)} & '
               '\\textbf{Iterations} & \\textbf{Attacker Overlap (\\%)} \\\\')
    TEX.append('\\midrule')
    for q in (3, 5, 7):
        for m in (0, 1, 2, 3, 4, 6, 8):
            k = 'delta.q%d.m%d.delta' % (q, m)
            if k not in T:
                continue
            TEX.append('%d & %d & %s & %s & %s \\\\'
                       % (q, m, T[k], T['delta.q%d.m%d.steps' % (q, m)],
                          T['delta.q%d.m%d.overlap' % (q, m)]))
        TEX.append('\\midrule' if q != 7 else '')
    TEX.append('\\bottomrule')
    TEX.append('\\end{tabularx}')
    TEX.append('\\end{table}\n')

    TEX.append('\\begin{table}[H]')
    TEX.append('\\caption{Additional weight overlap conceded when the passive attacker is '
               'replaced by a geometric one, by victim schedule, over matched configurations.}'
               '\\label{tab:geomsch}')
    TEX.append('\\begin{tabularx}{\\textwidth}{lCCC}')
    TEX.append('\\toprule')
    TEX.append('\\textbf{Victim Schedule} & \\textbf{Parameter Points} & '
               '\\textbf{Mean Gain, Overlap (pp)} & '
               '\\textbf{Mean Gain, Sync (pp)} \\\\')
    TEX.append('\\midrule')
    for k, lab in (('legacy_rows', 'SEL-LEGACY (rows)'), ('rw', 'random walk'),
                   ('aheb', 'anti-hebbian'), ('pub', 'SEL-PUB'),
                   ('legacy_matrix', 'SEL-LEGACY (matrix)'), ('heb', 'hebbian'),
                   ('state_sigma', 'SEL-STATE-$\\sigma$'), ('key', 'SEL-KEY')):
        if ('geomsch.%s.gain' % k) in T:
            TEX.append('%s & %d & %s & %s \\\\'
                       % (lab, T['geomsch.%s.points' % k], T['geomsch.%s.gain' % k],
                          T['geomsch.%s.syncgain' % k]))
    TEX.append('\\bottomrule')
    TEX.append('\\end{tabularx}')
    TEX.append('\\end{table}\n')

    for attacker in ('naive', 'geometric'):
        for R in (1000, 10000):
            if not any(('tally.%s.%s.%d.new' % (s, attacker, R)) in T for s in SCHEMES):
                continue
            TEX.append('\\begin{table}[H]')
            TEX.append('\\caption{Parameter points at which each scheme beats the best '
                       'fixed rule, %s attacker, $R = %d$. Each scheme is scored against '
                       'its own best adversary.}\\label{tab:tally%s%d}'
                       % ('passive' if attacker == 'naive' else attacker, R, attacker, R))
            TEX.append('\\begin{tabularx}{\\textwidth}{lCCC}')
            TEX.append('\\toprule')
            TEX.append('\\textbf{Scheme} & \\textbf{vs \\{Heb, RW\\}} & '
                       '\\textbf{vs \\{Heb, RW, aHeb\\}} & \\textbf{Median Gain (pp)} \\\\')
            TEX.append('\\midrule')
            for s in SCHEMES:
                key = 'tally.%s.%s.%d' % (s, attacker, R)
                if key + '.new' not in T:
                    continue
                g = T[key + '.gain']
                TEX.append('%s & %s & %s & %s \\\\'
                           % (_label(s, s).replace('all parties: ', ''),
                              T[key + '.old'], T[key + '.new'],
                              '--' if g != g else g))
            TEX.append('\\bottomrule')
            TEX.append('\\end{tabularx}')
            TEX.append('\\end{table}\n')


if __name__ == '__main__':
    main()
