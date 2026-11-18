"""Kayıtlı ağlarla eşit sayıda kabul karşılaştırması; yalnızca örnek 7."""
import argparse
import csv
import numpy as np

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("veri")
    p.add_argument("agirliklar")
    p.add_argument("cikti")
    args = p.parse_args()
    with np.load(args.veri, allow_pickle=False) as d, np.load(args.agirliklar, allow_pickle=False) as w:
        if set(d["case_ids"][:, 1]) != {7}:
            p.error("Yalnızca doğrulama örneği 7 kullanılabilir.")
        x = (d["X"] - w["scaler_mean"]) / w["scaler_scale"]
        y, g = d["Y"], d["groups"]
        pred = []
        for i in range(9):
            h = x
            for j in range(3):
                h = h @ w[f"W{j}"][i] + w[f"b{j}"][i]
                if j < 2:
                    h = np.maximum(h, 0)
            pred.append(h)
    rows = []
    for k in range(3):
        a = np.stack(pred[3*k:3*k+3])
        m, s = a.mean(0), a.std(0, ddof=1)
        ii = np.arange(len(y))
        c = m.argmax(1)
        z, u, v = m[ii,c], s[ii,c], y[ii,c]
        e = (z > 0) & (m[:,0] != m[:,1])
        harm, raw = v < -.001, v[e].sum()
        for beta in (.5, 1, 2):
            keep = e & (z-beta*u > 0)
            rank = np.zeros(len(y), dtype=bool)
            random = 0.
            for run in np.unique(g):
                pool = np.flatnonzero(e & (g == run))
                n = int((keep & (g == run)).sum())
                rank[pool[np.argsort(-z[pool], kind="stable")[:n]]] = True
                assert (rank & (g == run)).sum() == n
                if len(pool):
                    random += n * harm[pool].mean()
            rows.append(dict(topluluk=k+1, beta=beta, kabul=int(keep.sum()),
                belirsizlik_zarar=int((keep & harm).sum()), yalniz_yarar_zarar=int((rank & harm).sum()),
                rastgele_beklenen_zarar=random, belirsizlik_yarar_yuzde=100*v[keep].sum()/raw,
                yalniz_yarar_yuzde=100*v[rank].sum()/raw))
    with open(args.cikti, "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.DictWriter(f, fieldnames=rows[0].keys())
        wr.writeheader()
        wr.writerows(rows)

if __name__ == "__main__":
    main()
