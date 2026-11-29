import json, math, os
from statistics import median


def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outp = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    for fn in os.listdir(inp):
        if not fn.endswith(".in"):
            continue
        stem = fn[:-3]
        with open(os.path.join(inp, fn), encoding="utf-8") as f:
            d = json.load(f)
        label, onset = classify(d["timestamps"], d["values"])
        os.makedirs(outp, exist_ok=True)
        with open(os.path.join(outp, stem + ".out"), "w", encoding="utf-8") as f:
            f.write(json.dumps({"label": label, "onset_time": onset}) + "\n")


def floor_cut(vs):
    """Threshold separating low inactive-floor readings, or None."""
    s = sorted(vs)
    med = median(s)
    best, br = None, 1.4
    for a, b in zip(s, s[1:]):
        if b >= med or a <= 0:
            continue
        r = b / a
        if r > br:
            br, best = r, (a * b) ** 0.5
    return best


def smooth(vs, k=7):
    n = len(vs)
    h = k // 2
    return [median(vs[max(0, i - h):min(n, i + h + 1)]) for i in range(n)]


def classify(t, v):
    cut = floor_cut(v)
    act = [(ti, vi) for ti, vi in zip(t, v) if cut is None or vi > cut]
    if len(act) < 15:
        return "insufficient_data", None
    at = [a for a, _ in act]
    av = [b for _, b in act]
    if at[-1] - at[0] < 14:
        return "insufficient_data", None
    sm = smooth(av)
    lv = [vi if 0.4 * s < vi < 2.5 * s else s for vi, s in zip(av, sm)]
    n = len(at)
    lg = [math.log(max(x, 1e-9)) for x in lv]
    lsm = smooth(lg)
    b0 = median(lg[:max(6, n // 4)])
    bend = median(lg[-max(6, n // 6):])
    ref = max(lsm)
    if bend < b0 + math.log(1.15) and ref < b0 + math.log(1.4):
        return tail_check(at, lv, b0)
    # onset: first sustained crossing of baseline + max(8%, 10% of total rise)
    thr = b0 + max(0.08, 0.10 * (ref - b0))
    onset_i = None
    for i in range(n):
        if lsm[i] > thr and median(lsm[i:min(n, i + 5)]) > thr \
                and median(lsm[i:]) > thr:
            onset_i = i
            break
    if onset_i is None:
        return tail_check(at, lv, b0)
    if onset_i < 6 or n - onset_i < 7 or at[onset_i - 1] - at[0] < 10 \
            or at[-1] - at[onset_i] < 14:
        return tail_check(at, lv, b0)
    onset = (at[onset_i - 1] + at[onset_i]) / 2 if onset_i > 0 else at[0]
    endm = median(lg[-max(6, n // 7):])
    if endm < b0 + 0.5 * (ref - b0) and ref > b0 + math.log(1.4):
        return "spike_recovery", onset
    if bend < b0 + math.log(1.15):
        return "no_change", None
    third = max(5, n // 3)
    last3 = median(lsm[-third:])
    mid3 = median(lsm[n // 3:2 * n // 3])
    if last3 < mid3 + math.log(1.35):
        return "step_stable", onset
    return "sustained_rise", onset


def spike_or_none(at, lsm, b0, i):
    thr = b0 + math.log(1.12)
    j = i
    while j > 0 and lsm[j - 1] > thr:
        j -= 1
    if j == 0:
        return "no_change", None
    return "spike_recovery", (at[j - 1] + at[j]) / 2


def tail_check(at, lv, b0):
    """Rule C: clear upward departure only at the very end, 2-5 readings."""
    n = len(at)
    base = math.exp(b0)
    k = 0
    while k < n and lv[n - 1 - k] > base * 1.3:
        k += 1
    if 2 <= k <= 5 and n - k > 0:
        midp = (at[n - k - 1] + at[n - k]) / 2
        if at[-1] - midp < 7:
            return "insufficient_data", None
    return "no_change", None


if __name__ == "__main__":
    main()
