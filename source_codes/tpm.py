import math
import numpy as np


def bitsize(L):
    return int(math.log2(L)) + 2


def _place_values(bs):
    p = (1 << np.arange(bs - 1, -1, -1)).astype(np.int64)
    p[0] = -p[0]
    return p


def init_qber(rng, R, K, N, L, qber_pct, legacy_last_bit=True):
    bs = bitsize(L)
    A = rng.integers(-L, L + 1, (R, K, N)).astype(np.int64)
    B = A.reshape(R, K * N).copy()
    keysize = K * N * bs
    nerr = int(keysize * 0.01 * qber_pct)
    if nerr == 0:
        return A, B.reshape(R, K, N)

    hi = keysize - 1 if legacy_last_bit else keysize
    place = _place_values(bs)
    used = np.zeros((R, keysize), bool)
    remaining = np.full(R, nerr, np.int64)

    guard = 0
    while (remaining > 0).any():
        guard += 1
        if guard > 200000:
            raise RuntimeError("QBER initialiser failed to converge")
        act = np.nonzero(remaining > 0)[0]
        cand = rng.integers(0, hi, act.size)
        fresh = ~used[act, cand]
        act, cand = act[fresh], cand[fresh]
        if act.size == 0:
            continue
        widx, bidx = cand // bs, cand % bs
        cur = B[act, widx]
        bit = (cur >> (bs - 1 - bidx)) & 1
        new = cur + place[bidx] * (1 - 2 * bit)
        ok = (new >= -L) & (new <= L)
        a, w, c, nv = act[ok], widx[ok], cand[ok], new[ok]
        B[a, w] = nv
        used[a, c] = True
        np.subtract.at(remaining, a, 1)

    return A, B.reshape(R, K, N)


def init_qber_fold(rng, R, K, N, L, qber_pct):
    bs = int(math.ceil(math.log2(2 * L + 1)))
    A = rng.integers(-L, L + 1, (R, K, N)).astype(np.int64)
    ints = (A + L).astype(np.int64)
    b = ((ints[..., None] >> np.arange(bs - 1, -1, -1)) & 1).reshape(R, -1)
    nflip = int(round(qber_pct * 0.01 * b.shape[1]))
    if nflip:
        for r in range(R):
            b[r, rng.choice(b.shape[1], nflip, replace=False)] ^= 1
    vals = (b.reshape(R, K, N, bs) * (1 << np.arange(bs - 1, -1, -1))).sum(-1)
    B = np.where(vals <= 2 * L, vals, vals % (2 * L + 1)) - L
    return A, B.astype(np.int64)


def init_qber_fold_scaled(rng, R, K, N, L0, scale, qber_pct):
    A0, B0 = init_qber_fold(rng, R, K, N, L0, qber_pct)
    return A0 * scale, B0 * scale


def init_random(rng, R, K, N, L):
    return (rng.integers(-L, L + 1, (R, K, N)).astype(np.int64),
            rng.integers(-L, L + 1, (R, K, N)).astype(np.int64))


def draw_inputs(rng, R, K, N, M, L, legacy=False):
    if legacy:
        return rng.integers(-L, L + 1, (R, K, N)).astype(np.int64)
    mag = rng.integers(1, M + 1, (R, K, N))
    return (mag * rng.choice(np.array([-1, 1]), (R, K, N))).astype(np.int64)


HEB, RW, AHEB = 0, 1, 2

SELECTORS = ('heb', 'rw', 'aheb', 'legacy_rows', 'legacy_matrix',
             'pub', 'key', 'rand', 'state_sigma', 'state_w')


def select(kind, X, W, sigma, coin, rng, margin=0):
    R, K, N = X.shape
    full = lambda c: np.full((R, K), c, np.int8)
    col = lambda v: np.where(np.repeat(np.asarray(v)[:, None], K, 1),
                             np.int8(HEB), np.int8(RW))
    pick = lambda cond: np.where(cond, np.int8(HEB), np.int8(RW))

    if kind == 'heb':
        return full(HEB)
    if kind == 'rw':
        return full(RW)
    if kind == 'aheb':
        return full(AHEB)
    if kind == 'legacy_rows':
        return pick((X == 1).sum(2) > N // 2)
    if kind == 'legacy_matrix':
        return col((X == 1).sum((1, 2)) > (K * N) // 2)
    if kind == 'pub':
        return pick((X > 0).sum(2) > N / 2)
    if kind == 'key':
        return col(coin)
    if kind == 'rand':
        return pick(rng.random((R, K)) < 0.5)
    if kind == 'state_sigma':
        return col((sigma > 0).sum(1) > K / 2)
    if kind == 'state_w':
        return col((W > 0).sum((1, 2)) > (K * N) / 2 + margin)
    raise ValueError("unknown selector: %r" % kind)


def _apply(W, X, sigma, tau, rule, gate, L):
    g = (gate[:, None] & (sigma == tau[:, None]))[..., None]
    t = tau[:, None, None]
    r = rule[..., None]
    coef = np.where(r == HEB, t, np.where(r == RW, 1, -t))
    np.clip(W + g * coef * X, -L, L, out=W)


def _signs(h, mode):
    if mode == 'legacy':
        return np.sign(h)
    return np.where(h > 0, 1, -1)


def simulate(K, N, L, qber, M=None, sel_v='heb', sel_e='heb', attacker='naive',
             R=1000, margin=0, seed=0, cap=200000, legacy_inputs=False,
             random_start=False, sign_mode=None, init='agh', L0=None,
             return_final=False):
    if sign_mode is None:
        sign_mode = 'legacy' if legacy_inputs else 'neg'
    if M is None:
        M = L
    rng = np.random.default_rng(seed)

    if random_start or qber == 0:
        A, B = init_random(rng, R, K, N, L)
    elif init == 'agh':
        A, B = init_qber(rng, R, K, N, L, qber)
    elif init == 'klu':
        A, B = init_qber_fold(rng, R, K, N, L, qber)
    elif init == 'klu_scaled':
        if L0 is None or L % L0:
            raise ValueError("klu_scaled needs L0 dividing L")
        A, B = init_qber_fold_scaled(rng, R, K, N, L0, L // L0, qber)
    else:
        raise ValueError("unknown init: %r" % init)
    init_overlap = 100 * float((A == B).mean())
    if init == 'klu_scaled':
        sc = L // L0
        E = (rng.integers(-L0, L0 + 1, (R, K, N)) * sc).astype(np.int64)
    else:
        E = rng.integers(-L, L + 1, (R, K, N)).astype(np.int64)

    finA = np.zeros((R, K, N), np.int64)
    finE = np.zeros((R, K, N), np.int64)
    steps = np.zeros(R, np.int64)
    censored = np.zeros(R, bool)
    idx = np.arange(R)

    dis = tot = 0
    t = 0
    while idx.size and t < cap:
        t += 1
        r = idx.size
        X = draw_inputs(rng, r, K, N, M, L, legacy_inputs)
        coin = rng.random(r) < 0.5

        hA, hB, hE = (X * A).sum(2), (X * B).sum(2), (X * E).sum(2)
        sA, sB, sE = (_signs(h, sign_mode) for h in (hA, hB, hE))
        tA, tB, tE = sA.prod(1), sB.prod(1), sE.prod(1)

        selA = select(sel_v, X, A, sA, coin, rng, margin)
        selB = select(sel_v, X, B, sB, coin, rng, margin)
        selE = select(sel_e, X, E, sE, coin, rng, margin)
        dis += int((selA != selB).sum())
        tot += r * K

        agree = tA == tB
        _apply(A, X, sA, tA, selA, agree, L)
        _apply(B, X, sB, tB, selB, agree, L)

        if attacker == 'naive':
            _apply(E, X, sE, tE, selE, agree & (tE == tA), L)
        elif attacker == 'geometric':
            need = agree & (tE != tA)
            sEc = sE.copy()
            if need.any():
                rows = np.nonzero(need)[0]
                imin = np.argmin(np.abs(hE[rows]), axis=1)
                sEc[rows, imin] *= -1
            _apply(E, X, sEc, np.where(need, tA, tE), selE, agree, L)
        else:
            raise ValueError("unknown attacker: %r" % attacker)

        done = (A == B).all((1, 2))
        if done.any():
            d = np.nonzero(done)[0]
            finA[idx[d]], finE[idx[d]], steps[idx[d]] = A[d], E[d], t
            keep = ~done
            A, B, E, idx = A[keep], B[keep], E[keep], idx[keep]

    if idx.size:
        finA[idx], finE[idx], steps[idx], censored[idx] = A, E, cap, True

    ov = (finA == finE).mean((1, 2))
    legacy_sync = 1.0 - np.abs(finA - finE).mean((1, 2)) / (2 * L + 1)
    extra = dict(finA=finA.copy()) if return_final else {}
    bnd = (np.abs(finA) == L).mean((1, 2))
    live = ~censored
    return dict(
        K=K, N=N, L=L, M=M, qber=qber, sel_v=sel_v, sel_e=sel_e,
        attacker=attacker, margin=margin, R=R, seed=seed,
        sign_mode=sign_mode, legacy_inputs=legacy_inputs, init=init, L0=L0,
        init_overlap=init_overlap,
        steps=float(steps[live].mean()) if live.any() else float('nan'),
        steps_sd=float(steps[live].std()) if live.any() else float('nan'),
        **extra,
        overlap=100 * float(ov.mean()),
        overlap_ci95=100 * 1.96 * float(ov.std()) / math.sqrt(R),
        success=100 * float((ov == 1).mean()),
        boundary=100 * float(bnd.mean()),
        boundary_ci95=100 * 1.96 * float(bnd.std()) / math.sqrt(R),
        legacy_sync=100 * float(legacy_sync.mean()),
        legacy_sync_ci95=100 * 1.96 * float(legacy_sync.std()) / math.sqrt(R),
        delta=100 * dis / max(tot, 1),
        censored=100 * float(censored.mean()),
    )
