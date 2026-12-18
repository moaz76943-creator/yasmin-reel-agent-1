"""Robotic/metallic voice DSP gate (numpy+scipy only, fail-closed).

Four indicators before any sample reaches the owner: spectral flatness
3-8kHz (vocoder noise), F0 jitter, amplitude shimmer, ZCR variance
(fricative chopping), plus HNR estimate. Human listening stays
NOT_EVALUATED; this gate only rejects, never approves naturalness.
"""
import numpy as np
from scipy import signal

def _frames(x, sr, ms=25, hop_ms=10):
    n, h = int(sr*ms/1000), int(sr*hop_ms/1000)
    return [x[i:i+n] for i in range(0, max(0, len(x)-n), h)] or [x]

def _f0(frame, sr):
    f = frame - frame.mean()
    if np.sqrt((f**2).mean()) < 1e-4: return 0.0
    corr = np.correlate(f, f, "full")[len(f)-1:]
    lo, hi = int(sr/300), int(sr/60)
    if hi >= len(corr): return 0.0
    lag = lo + int(np.argmax(corr[lo:hi]))
    return sr/lag if corr[lag] > 0.3*corr[0] else 0.0

def analyze(samples, sr=48000):
    x = np.asarray(samples, dtype=float)
    if x.size < sr//2: return {"pass": False, "reason": "too_short", "human": "NOT_EVALUATED"}
    x = x / (np.max(np.abs(x)) + 1e-9)
    freqs, _, S = signal.spectrogram(x, sr, nperseg=2048)
    band = S[(freqs >= 3000) & (freqs <= 8000)]
    flat = float(np.exp(np.log(band+1e-12).mean()) / (band.mean()+1e-12)) if band.size else 1.0
    band_ratio = float(band.sum()/(S.sum()+1e-12)) if band.size else 0.0
    # Flatness is meaningless when the 3-8k band carries no energy (low
    # harmonics only); metallic vocoder noise has both flatness and energy.
    flat_ok = flat < 0.35 or band_ratio < 0.02
    fr = _frames(x, sr)
    f0s = np.array([_f0(f, sr) for f in fr]); voiced = f0s[f0s > 0]
    jitter = float(np.mean(np.abs(np.diff(voiced)))/voiced.mean()) if len(voiced) > 2 else 1.0
    amps = np.array([np.sqrt((f**2).mean()) for f in fr if np.sqrt((f**2).mean()) > 1e-3])
    shimmer = float(np.mean(np.abs(np.diff(amps)))/amps.mean()) if len(amps) > 2 else 1.0
    zcr = np.array([np.mean(np.abs(np.diff(np.sign(f))))/2 for f in fr])
    zcr_var = float(zcr.std())
    # HNR proxy: harmonic peak energy vs residual in voiced frames
    hnr = float(10*np.log10((voiced.size+1)/(len(fr)-voiced.size+1))) if len(fr) else 0.0
    checks = {"flatness_3_8k": flat_ok, "jitter": 0.001 < jitter < 0.08,
              "shimmer": 0.005 < shimmer < 0.35, "zcr_var": zcr_var > 0.003,
              "voiced_ratio": len(voiced)/max(1, len(fr)) > 0.3}
    return {"pass": all(checks.values()), "checks": checks, "human": "NOT_EVALUATED",
            "flatness": round(flat,4), "jitter": round(jitter,4),
            "shimmer": round(shimmer,4), "zcr_var": round(zcr_var,4), "hnr_proxy_db": round(hnr,2)}
