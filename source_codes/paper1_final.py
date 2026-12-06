import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sweep import run_sweep, seed_of, COMBOS, LEGACY_CHECK
from paper1 import POINTS, LS, QS, cap_for, viable, MARGIN_STAR

R_MAIN = 1000

SEED_OFFSET = 0x9E3779B9
CAP_MAX = 20000
DELTA_MARGINS = (0, 2, 4, 8)

DELTA_ATTACKERS = ('heb', 'rw', 'aheb', None)

GEOM_MARGINS = (0, 8)


def _seeded(cfg, batch):
    if batch > 1:
        cfg['seed'] = (seed_of(cfg) ^ (SEED_OFFSET * batch)) & 0xFFFFFFFF
    return cfg


def main_grid(R=R_MAIN, cap=30000, cap_max=CAP_MAX, batch=1):
    out = []
    for (K, N) in POINTS:
        for L in LS:
            for q in QS:
                for M in (1, L):
                    if not viable(K, N, L, M, q):
                        continue
                    c = min(cap_for(K, N, L, M, q, cap), cap_max)
                    for attacker in ('naive', 'geometric'):
                        for sv, se in list(COMBOS) + list(LEGACY_CHECK):
                            out.append(_seeded(dict(
                                K=K, N=N, L=L, M=M, qber=q, sel_v=sv,
                                sel_e=se, attacker=attacker, R=R,
                                init='agh', cap=c, margin=0), batch))
    return out


def delta_grid(R=R_MAIN, cap=50000, cap_max=CAP_MAX, batch=1):
    out = []
    for (K, N) in POINTS:
        for L in LS:
            for M in range(1, min(4, L) + 1):
                for q in QS:
                    if not viable(K, N, L, M, q):
                        continue
                    c = min(cap_for(K, N, L, M, q, cap), cap_max)
                    plan = [('naive', 'state_sigma', 0)]
                    plan += [('naive', 'state_w', m) for m in DELTA_MARGINS]
                    plan += [('geometric', 'state_w', m) for m in GEOM_MARGINS]
                    for attacker, sv, m in plan:
                        for se in DELTA_ATTACKERS:
                            out.append(_seeded(dict(
                                K=K, N=N, L=L, M=M, qber=q, sel_v=sv,
                                sel_e=se or sv, attacker=attacker, R=R,
                                init='agh', cap=c, margin=m), batch))
    return out


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'main'
    batch = int(os.environ.get('BATCH', 1))
    configs = {'main': main_grid, 'delta': delta_grid}[which](batch=batch)
    name = 'final_' + which + ('' if batch == 1 else '_b%d' % batch)
    if '--count' in sys.argv:
        pts = {(c['K'], c['N'], c['L'], c['M'], c['qber']) for c in configs}
        print('%s batch %d -> %s: %d configs over %d parameter points, R=%d'
              % (which, batch, name, len(configs), len(pts), configs[0]['R']))
    else:
        run_sweep(name, configs)
