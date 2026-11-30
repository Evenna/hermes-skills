import numpy as np, soundfile as sf, sys

def f0_track(x, sr=24000, win=0.03, hop=0.01, fmin=70, fmax=400):
    n = int(win*sr); h = int(hop*sr)
    out = []
    for st in range(0, len(x)-n, h):
        f = x[st:st+n].astype(np.float64)
        f = f - f.mean()
        rms = np.sqrt((f**2).mean())
        if rms < 0.008:
            out.append(0.0); continue
        corr = np.correlate(f, f, 'full')[n-1:]
        corr = corr / (corr[0]+1e-8)
        lmin, lmax = int(sr/fmax), int(sr/fmin)
        seg = corr[lmin:lmax+1]
        pk = int(np.argmax(seg))
        if seg[pk] < 0.35:
            out.append(0.0); continue
        f0 = sr/(lmin+pk)
        out.append(f0)
    return np.array(out)

def stats(x, sr):
    t = f0_track(x, sr)
    v = t[t>0]
    voiced = len(v)/len(t)
    return voiced, (np.median(v) if len(v) else 0), (np.mean(v) if len(v) else 0), t

if __name__ == "__main__":
    path = sys.argv[1]
    x, sr = sf.read(path)
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != 24000:
        # resample simple decimation (only for 48k->24k)
        x = x[::int(sr/24000)]; sr = 24000
    voiced, med, mean, t = stats(x, sr)
    print(f"{path}")
    print(f"  dur={len(x)/sr:.1f}s voiced={voiced*100:.0f}% median_F0={med:.0f}Hz mean_F0={mean:.0f}Hz")
    # per-second summary
    fps = int(1/0.01)
    secs = []
    for i in range(0, len(t), fps):
        seg = t[i:i+fps]; v = seg[seg>0]
        if len(v) > 3:
            secs.append((i//fps, np.median(v)))
    # print compact: group into runs
    if len(secs) > 40:
        # print 5s buckets
        buckets = {}
        for s, f in secs:
            buckets.setdefault(s//5, []).append(f)
        for b in sorted(buckets):
            vals = buckets[b]
            print(f"  [{b*5:4d}-{b*5+5:3d}s] medF0={np.median(vals):.0f}Hz n={len(vals)}")
    else:
        print("  per-sec:", " ".join(f"{s}:{f:.0f}" for s,f in secs))
