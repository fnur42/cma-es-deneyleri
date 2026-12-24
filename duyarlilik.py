"""Sonradan yapılan duyarlılık analizi: yakınsamış durumlar ve küçük farklar.

Depo kökünden:  python duyarlilik.py --output duyarlilik_ciktilari
Gereksinimler:  deney_seti/requirements.txt
"""
import argparse, csv, importlib, json, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path.cwd()
SET = ROOT / "deney_seti"
sys.path[:0] = [str(SET), str(ROOT / "haftalik" / "2026-12-23-esit-butce")]
import deney
np = deney.np

SCALE_LIMITS = (2e-12, 1e-10, 1e-9, 1e-8, 1e-6, 1e-4)
TOLERANCES = (1e-12, 1e-10, 1e-8)


def relabel(branches, scale, tol):
    """Mutlak farkı tol'dan küçük olan dal karşılaştırmalarını sıfır say."""
    means = branches.mean(axis=1)
    raw = means[:, [1]] - means[:, [0, 2]]
    raw = np.where(np.abs(raw) < tol, 0.0, raw)
    return np.clip(raw / scale[:, None], -5, 5)


def summarize(name, cases, runs, network, out, tol=None, limit=None):
    rows = []
    for case, run in zip(cases, runs):
        run = dict(run)
        if tol is not None:
            run["Y"] = relabel(run["branches"], run["scale"], tol)
        if limit is not None:
            keep = run["scale"] >= limit
            run["X"], run["Y"] = run["X"][keep], run["Y"][keep]
        rows += [[case.fid, case.instance, case.seed, *r] for r in deney.evaluate(run, network)]
    folder = out / name
    folder.mkdir()
    deney.report(rows, folder)
    read = lambda f: list(csv.DictReader((folder / f).open(encoding="utf-8")))
    s, d = read("ozet.csv"), read("farklar.csv")[0]
    print(f"{name:14s} n={s[0]['mudahale']:>5s} rastgele={float(s[0]['zarar_orani']):.4f} "
          f"yarar={float(s[1]['zarar_orani']):.4f} belirsizlik={float(s[2]['zarar_orani']):.4f} "
          f"fark={float(d['zarar_orani_farki']):+.4f} "
          f"[{float(d['alt_975']):+.4f}, {float(d['ust_975']):+.4f}]")


def retrain(out):
    """10 Kasım eğitim ve doğrulama aşamasını düzeltilmiş etiketlerle tekrarla."""
    source = SET / "sonuclar" / "gelistirme_verisi"
    for tol in TOLERANCES:
        with tempfile.TemporaryDirectory() as tmp:
            for split in ("train", "early_stop", "gate_calibration"):
                data = dict(np.load(source / split / "veri.npz"))
                data["Y"] = relabel(data["branches"], data["scales"], tol)
                (Path(tmp) / split).mkdir()
                np.savez(Path(tmp) / split / "veri.npz", **data)
            model = out / f"model_tol_{tol:g}"
            subprocess.run([sys.executable, str(SET / "03_egit_ve_ayarla.py"),
                            "--data", tmp, "--output", str(model)], check=True, capture_output=True)
            result = json.loads((model / "model_ve_dogrulama_ozeti.json").read_text(encoding="utf-8"))
            passed = [r["topluluk"] for r in result["dogrulama_kararlari"] if r["dogrulama_gecti"]]
            print(f"fark esigi {tol:g}: dogrulamayi gecen topluluklar {passed}")


def main(out):
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    g = deney.generator
    cases = [g.Case(f, i, s, s >= 34) for f in deney.FUNCTIONS
             for i in deney.INSTANCES for s in deney.SEEDS]
    with ProcessPoolExecutor(max_workers=4) as pool:
        runs = list(pool.map(g.case_data, cases))
    network = dict(np.load(SET / "sonuclar" / "model" / "agirliklar.npz"))
    scales = np.concatenate([r["scale"] for r in runs])
    print("olcegi 1e-9 altinda olan durum orani:", round(float((scales < 1e-9).mean()), 4))
    summarize("tum_durumlar", cases, runs, network, out)
    for tol in TOLERANCES:
        summarize(f"fark_{tol:g}", cases, runs, network, out, tol=tol)
    for limit in SCALE_LIMITS:
        print("kalan durum:", int((scales >= limit).sum()))
        summarize(f"olcek_{limit:g}", cases, runs, network, out, limit=limit)
    retrain(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    main(parser.parse_args().output)
