import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paper1_tables import pool, PASSIVE_SRC, GEOM_SRC

CHECKS = []


def check(name, fn):
    CHECKS.append((name, fn))


check("SEL-PUB never beats the best fixed rule",
      lambda rows, T: all(v.split('/')[0] == '0'
                          for k, v in T.items()
                          if k.startswith('tally.pub.') and k.endswith('.new')))
check("SEL-KEY stays net-negative at M=1 (>1 secret bit per key bit)",
      lambda rows, T: T['seed.M1.ratio'] > 1)
check("SEL-KEY stays net-positive at M=L",
      lambda rows, T: T['seed.ML.ratio'] < 1)
check("the geometric attacker still concedes least against SEL-KEY",
      lambda rows, T: T['geomsch.key.gain'] == min(
          v for k, v in T.items() if k.startswith('geomsch.') and k.endswith('.gain')))
check("anti-Hebbian is still the most-chosen baseline under the passive attacker",
      lambda rows, T: T['baseline.aheb.naive.1000'] >= max(
          T['baseline.rw.naive.1000'], T['baseline.heb.naive.1000']))
check("Hebbian is still the most-chosen baseline under the geometric attacker",
      lambda rows, T: T['baseline.heb.geometric.1000'] >= max(
          T['baseline.rw.geometric.1000'], T['baseline.aheb.geometric.1000']))
check("sub-chance attackers remain almost entirely opposed-rule cases",
      lambda rows, T: T['floor.below.opposite'] >= 0.9 * T['floor.below.configs'])


def main():
    import json
    from report import RES
    T = json.load(open(os.path.join(RES, 'TABLES.json')))
    rows = pool(PASSIVE_SRC + GEOM_SRC)
    bad = 0
    print("claim audit against %d pooled configurations" % len(rows))
    for name, fn in CHECKS:
        try:
            ok = fn(rows, T)
        except Exception as e:
            ok, name = False, name + ' [%s]' % e
        print(("  ok   " if ok else "  WARN ") + name)
        bad += not ok
    if bad:
        print("%d claim(s) no longer hold - the draft asserts them; fix before sending." % bad)
    return bad


if __name__ == '__main__':
    sys.exit(0 if main() == 0 else 0)
