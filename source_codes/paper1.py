import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sweep import run_sweep, COMBOS

_CAPS = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     'results', 'caps.json')


def _caps():
    try:
        return json.load(open(_CAPS))
    except OSError:
        return {}


def cap_for(K, N, L, M, q, default=30000):
    return _caps().get('|'.join(map(str, (K, N, L, M, q))), {}).get('cap', default)


def viable(K, N, L, M, q):
    e = _caps().get('|'.join(map(str, (K, N, L, M, q))))
    return True if e is None else e.get('converges', True)

POINTS = [(5, 4), (7, 4), (9, 4), (11, 4), (5, 5), (5, 13), (5, 34), (5, 89)]
LS = (2, 4, 6)
QS = (3, 5, 7)
MARGIN_STAR = 4


def e2(R=3000, Ms=(1, None), cap=30000, margin=MARGIN_STAR, cap_max=60000,
       qs=QS):
    out = []
    for (K, N) in POINTS:
        for L in LS:
            for q in qs:
                for M in [L if m is None else m for m in Ms]:
                    if not viable(K, N, L, M, q):
                        continue
                    c = min(cap_for(K, N, L, M, q, cap), cap_max)
                    for sv, se in COMBOS:
                        out.append(dict(K=K, N=N, L=L, M=M, qber=q, sel_v=sv,
                                        sel_e=se, R=R, init='agh', cap=c,
                                        margin=margin if sv == 'state_w' else 0))
    return out


def e3(R=2500, cap=50000, cap_max=60000, margins=(0, 2, 4, 8)):
    out = []
    for (K, N) in POINTS:
        for L in LS:
            for M in range(1, min(4, L) + 1):
                if not viable(K, N, L, M, 5):
                    continue
                c = min(cap_for(K, N, L, M, 5, cap), cap_max)
                for sv, m in ([('state_sigma', 0)]
                              + [('state_w', x) for x in margins]):
                    out.append(dict(K=K, N=N, L=L, M=M, qber=5, sel_v=sv,
                                    sel_e=sv, R=R, init='agh', cap=c, margin=m))
    return out


def e4(R=3000, cap=30000, cap_max=60000):
    out = []
    for (K, N) in POINTS:
        for L in LS:
            for M in (1, L):
                if not viable(K, N, L, M, 5):
                    continue
                c = min(cap_for(K, N, L, M, 5, cap), cap_max)
                for sv in ('heb', 'rw', 'pub', 'key', 'state_sigma'):
                    se = 'rand' if sv == 'key' else sv
                    out.append(dict(K=K, N=N, L=L, M=M, qber=5, sel_v=sv,
                                    sel_e=se, attacker='geometric', R=R,
                                    init='agh', cap=c,
                                    margin=MARGIN_STAR if sv == 'state_w' else 0))
    return out


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'e2'
    full = '--full' in sys.argv
    fn = {'e2': e2,
          'e2a': lambda: e2(Ms=(None,)),
          'e2b': lambda: e2(Ms=(1,), R=1000,
                            qs=(3, 5, 7) if full else (3, 5)),
          'e3': (lambda: e3(margins=(0, 1, 2, 3, 4, 6, 8))) if full else e3,
          'e4': e4}[which]
    run_sweep('e2' if which.startswith('e2') else which, fn())
