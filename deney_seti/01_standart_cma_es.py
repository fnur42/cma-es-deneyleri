"""İlk deney: standart CMA-ES'in çalışmasını gözle ve kayıtları incele."""
from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path

from cma_temel import (
    BUDGET, DIM, FUNCTION_NAMES, POP, TARGET, error_and_hit, standard_run,
)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def save_plot(histories, path):
    functions = sorted({r["islev"] for r in histories})
    single = len(functions) == 1
    fig, grid = plt.subplots(
        1 if single else 2, 1 if single else 2,
        figsize=(7, 4.5) if single else (10, 7),
        squeeze=False, layout="constrained",
    )
    for fid, ax in zip(functions, grid.flat):
        subset = [r for r in histories if r["islev"] == fid]
        for seed in sorted({r["tohum"] for r in subset}):
            rows = [r for r in subset if r["tohum"] == seed]
            ax.plot([r["degerlendirme"] for r in rows],
                    [max(r["optimuma_kalan_hata"], 1e-12) for r in rows],
                    label=f"Tohum {seed}", linewidth=1.4)
        ax.axhline(TARGET, linestyle="--", color="0.4", linewidth=1.1, label="Hedef: 1e−8")
        ax.set(yscale="log", xlabel="Amaç fonksiyonu değerlendirmesi",
               ylabel="Optimuma kalan en iyi hata", title=f"f{fid} · {FUNCTION_NAMES[fid]}")
        ax.grid(alpha=0.2)
        ax.legend(loc="best", fontsize=8)
    fig.suptitle("Standart CMA-ES · 5 boyutlu BBOB başlangıç kontrolü")
    fig.savefig(path, dpi=180)
    plt.close(fig)


def main(output: Path, single: bool):
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    # Bu bir başlangıç kontrolüdür. Test örnekleri 8, 9, 10 kullanılmaz.
    functions = [1] if single else [1, 2, 8, 15]
    seeds = [11] if single else [11, 12, 13]
    summaries, histories = [], []
    for fid in functions:
        for seed in seeds:
            state, raw, optimum = standard_run(fid, 1, seed, output / "coco" / f"f{fid}_s{seed}")
            errors, first_hit = error_and_hit(raw, optimum)
            rows = [
                {"islev": fid, "ornek": 1, "tohum": seed, "nesil": j + 1,
                 "degerlendirme": (j + 1) * POP, "en_iyi_deger": best,
                 "optimuma_kalan_hata": float(errors[(j + 1) * POP - 1]),
                 "sigma": state.sigma[j + 1]}
                for j, best in enumerate(state.best)
            ]
            histories.extend(rows)
            end_error = float(errors[-1])
            summaries.append({
                "islev": fid, "ad": FUNCTION_NAMES[fid], "ornek": 1, "tohum": seed,
                "boyut": DIM, "populasyon": POP, "degerlendirme": len(raw),
                "fopt": optimum, "ilk_nesil_hatasi": rows[0]["optimuma_kalan_hata"],
                "son_hata": end_error, "hedefe_eristi": first_hit is not None,
                "ilk_hedef_degerlendirmesi": first_hit, "son_sigma": state.sigma[-1],
            })
            print(f"f{fid}, tohum {seed}: {len(raw)} değerlendirme, son hata {end_error:.6g}", flush=True)
    save_plot(histories, output / "standart_cma_es_yakinsama.png")
    write_csv(output / "kosu_ozeti.csv", summaries)
    write_csv(output / "nesil_kayitlari.csv", histories)
    result = {
        "asama": "standart CSA başlangıç kontrolü",
        "kosu_sayisi": len(summaries),
        "toplam_degerlendirme": sum(r["degerlendirme"] for r in summaries),
        "hedef_esigi": TARGET,
        "sure_saniye": time.perf_counter() - start,
        "ana_arastirma_butcesine_dahil": False,
        "kosular": summaries,
    }
    assert result["toplam_degerlendirme"] == BUDGET * len(functions) * len(seeds)
    (output / "sonuc.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Bitti: {len(summaries)} koşu, {result['toplam_degerlendirme']} değerlendirme.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tek", action="store_true", help="Önce yalnızca f1 ve tohum 11'i çalıştır.")
    parser.add_argument("--output", type=Path, default=Path("sonuclar/baslangic"))
    args = parser.parse_args()
    main(args.output, args.tek)

