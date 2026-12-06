import sys, os, csv, time, itertools, hashlib
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tpm

_HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(_HERE, 'results')
if not os.path.isdir(RESULTS):
    _SIBLING = os.path.join(os.path.dirname(_HERE), 'results_sheet')
    if os.path.isdir(_SIBLING):
        RESULTS = _SIBLING

R_MAX = int(os.environ.get('R_MAX', 1000))

FIELDS = ['K', 'N', 'L', 'L0', 'M', 'qber', 'sel_v', 'sel_e', 'attacker', 'margin',
          'R', 'seed', 'init', 'sign_mode', 'legacy_inputs', 'init_overlap',
          'steps', 'steps_sd', 'overlap', 'overlap_ci95', 'success',
          'boundary', 'boundary_ci95', 'legacy_sync', 'legacy_sync_ci95',
          'delta', 'censored', 'wall']

COMBOS = [('heb', 'heb'), ('rw', 'rw'), ('aheb', 'aheb'),
          ('legacy_rows', 'legacy_rows'), ('legacy_matrix', 'legacy_matrix'),
          ('pub', 'pub'),
          ('key', 'heb'), ('key', 'rw'), ('key', 'aheb'), ('key', 'rand'),
          ('state_sigma', 'heb'), ('state_sigma', 'rw'),
          ('state_sigma', 'aheb'), ('state_sigma', 'state_sigma')]

LEGACY_CHECK = [(v, e) for v in ('legacy_rows', 'legacy_matrix')
                for e in ('heb', 'rw', 'aheb')]


_K_INT = ('K', 'N', 'L', 'M', 'qber', 'margin', 'R')
_K_STR = (('sel_v', ''), ('sel_e', ''), ('attacker', 'naive'), ('init', 'agh'))


def _i(v, default='0'):
    try:
        return str(int(float(v)))
    except (TypeError, ValueError):
        return default


def key_of(c):
    parts = [_i(c.get(f)) for f in _K_INT]
    l0 = c.get('L0')
    parts.append(_i(l0, '') if l0 not in (None, '', 'None') else '')
    parts += [str(c.get(f) if c.get(f) not in (None, '') else d) for f, d in _K_STR]
    parts.append('T' if str(c.get('legacy_inputs')).lower() in ('true', '1') else 'F')
    return '|'.join(parts)


def seed_of(c):
    return int(hashlib.md5(key_of(c).encode()).hexdigest()[:8], 16)


def one(c):
    c = dict(c)
    c.setdefault('seed', seed_of(c))
    t0 = time.time()
    r = tpm.simulate(**c)
    r['wall'] = round(time.time() - t0, 2)
    return r


def run_sweep(name, configs, procs=None):
    configs = [dict(c, R=min(int(c.get('R', R_MAX)), R_MAX)) for c in configs]
    path = os.path.join(RESULTS, name + '.csv')
    done = set()
    if os.path.exists(path):
        with open(path) as f:
            for row in csv.DictReader(f):
                done.add(key_of(row))
    todo = [c for c in configs if key_of(c) not in done]
    print(f"[{name}] {len(configs)} configs, {len(configs)-len(todo)} cached, "
          f"{len(todo)} to run")
    if not todo:
        return path
    new = not os.path.exists(path)
    t0 = time.time()
    with open(path, 'a', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction='ignore')
        if new:
            w.writeheader()
        with Pool(procs or os.cpu_count()) as p:
            for i, r in enumerate(p.imap_unordered(one, todo), 1):
                w.writerow(r)
                f.flush()
                if i % 10 == 0 or i == len(todo):
                    el = time.time() - t0
                    print(f"  {i}/{len(todo)}  {el:.0f}s elapsed, "
                          f"~{el/i*(len(todo)-i):.0f}s left", flush=True)
    print(f"[{name}] -> {path}  ({time.time()-t0:.0f}s)")
    return path


def grid(**kw):
    keys = list(kw)
    return [dict(zip(keys, v)) for v in itertools.product(*(kw[k] for k in keys))]
