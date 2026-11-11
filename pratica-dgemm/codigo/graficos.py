"""
graficos.py : le os CSVs de ../dados/<plataforma>/ e gera os graficos do relatorio
em ../figuras, mais ../dados/numeros.json com os valores citados no texto.

Plataformas: xeon (nuvem, AVX-512), m5 (Apple M5, NEON), i5-original (dados do grupo,
03/10/2026) e, se existir, i5 (rodada nova com rodar_tudo.sh).
Estatistica: mediana das repeticoes; barras de erro = minimo e maximo.
"""
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = pathlib.Path(__file__).resolve().parent.parent
DADOS, FIG = BASE / "dados", BASE / "figuras"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 8.5,
                     "svg.fonttype": "path", "axes.linewidth": 0.6,
                     "axes.edgecolor": "#52514e", "xtick.color": "#52514e",
                     "ytick.color": "#52514e", "axes.labelcolor": "#0b0b0b"})
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
VAR = ["naive", "simd", "unrolled", "blocked", "omp"]
NOME = {"python": "Python", "naive": "C direto", "simd": "SIMD", "unrolled": "Unroll",
        "blocked": "Blocking", "omp": "OpenMP", "numpy": "BLAS"}
COR = {"python": "#b5b4ae", "naive": INK2, "simd": BLUE, "unrolled": ORANGE,
       "blocked": AQUA, "omp": YELLOW, "numpy": INK}
MARK = {"python": "x", "naive": "D", "simd": "o", "unrolled": "s", "blocked": "^", "omp": "v",
        "numpy": "*"}
PLAT = {"xeon": "Xeon (Cascade Lake, nuvem)", "m5": "Apple M5 (VM Linux)",
        "i5": "i5-10210U (WSL 2)"}
NUM = {}


def le(plat, nome):
    f = DADOS / plat / f"{nome}.csv"
    if not f.exists():
        return None
    d = pd.read_csv(f)
    if "pad" not in d:
        d["pad"] = 0
    d["pad"] = d["pad"].fillna(0).astype(int)
    return d


def resumo(d, chaves):
    g = d.groupby(chaves).gflops
    return pd.DataFrame({"med": g.median(), "min": g.min(), "max": g.max()}).reset_index()


def eixo(ax, logy=False):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    if logy:
        ax.set_yscale("log")
    ax.tick_params(labelsize=7.5, length=2.5)


def salva(fig, nome):
    fig.savefig(FIG / f"{nome}.svg", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def fmt(v):
    if v >= 1:
        return f"{v:.1f}".replace(".", ",")
    return (f"{v:.2f}" if v >= 0.1 else f"{v:.3f}").replace(".", ",")


# ---------------------------------------------------------------- dados
prog = {p: le(p, "progressao") for p in ("xeon", "m5")}
py = {p: le(p, "python") for p in ("xeon", "m5")}
npy = {p: le(p, "numpy") for p in ("xeon", "m5")}
NUM["prog"] = {}
for p, d in prog.items():
    r = resumo(d, ["variant", "n", "threads"])
    NUM["prog"][p] = {f"{v}_{n}": round(m, 2) for v, n, m in zip(r.variant, r.n, r.med)}
for p, d in py.items():
    r = resumo(d, ["n"])
    NUM.setdefault("python", {})[p] = {int(n): round(m, 4) for n, m in zip(r.n, r["med"])}
for p, d in npy.items():
    r = resumo(d, ["n", "threads"])
    NUM.setdefault("numpy", {})[p] = {f"{n}_t{t}": round(m, 1)
                                      for n, t, m in zip(r.n, r.threads, r["med"])}


# ------------------------------------------------- G1: escada do livro em n = 960
def g1():
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.9), sharey=True)
    NUM["g1"] = {}
    for ax, p in zip(axs, ("xeon", "m5")):
        r = resumo(prog[p], ["variant", "n"]).set_index(["variant", "n"])
        pr = resumo(py[p], ["n"]).set_index("n")
        npy_ = 960 if 960 in pr.index else 512
        pyv = pr.loc[npy_]
        NUM.setdefault("g1_python_n", {})[p] = int(npy_)
        vals = [("python", pyv["med"], pyv["min"], pyv["max"])]
        for v in VAR:
            x = r.loc[(v, 960)]
            vals.append((v, x["med"], x["min"], x["max"]))
        bl = resumo(npy[p], ["n", "threads"])
        blas = bl[bl.n == 1024].med.max()
        xs = range(len(vals))
        for i, (v, m, lo, hi) in zip(xs, vals):
            ax.bar(i, m, width=0.68, color=COR[v], edgecolor="white", lw=0.8, zorder=2)
            ax.errorbar(i, m, yerr=[[m - lo], [hi - m]], color=INK, lw=0.6, capsize=1.5, zorder=3)
            ax.text(i, hi * 1.25, fmt(m), ha="center", fontsize=6.8, color=INK)
        ax.axhline(blas, color=INK, lw=0.8, ls=(0, (4, 2)), zorder=1)
        ax.text(len(vals) - 0.6, blas * 1.12, f"BLAS {fmt(blas)}", ha="right", fontsize=6.8)
        ax.set_xticks(list(xs), [NOME[v] for v, *_ in vals], rotation=35, ha="right", fontsize=7)
        ax.set_title(PLAT[p], fontsize=8.5, loc="left")
        eixo(ax, logy=True)
        NUM["g1"][p] = {v: round(m, 3) for v, m, *_ in vals} | {"blas_1024": round(blas, 1)}
    axs[0].set_ylabel("GFLOPS (escala log)")
    axs[0].set_ylim(0.005, 400)
    salva(fig, "g1-progressao")


# ------------------------------------------- G2: desempenho contra n, com potencias de 2
def g2():
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.0), sharey=True)
    for ax, p in zip(axs, ("xeon", "m5")):
        r = resumo(prog[p], ["variant", "n"])
        for n2 in (512, 1024, 1536, 2048):
            ax.axvline(n2, color=ORANGE, lw=4, alpha=0.12, zorder=0)
        for v in VAR:
            s = r[r.variant == v].sort_values("n")
            ax.plot(s.n, s.med, color=COR[v], lw=1.4, marker=MARK[v], ms=3.2, zorder=3,
                    label=NOME[v], mec="white", mew=0.4)
        ax.set_xscale("log", base=2)
        ax.set_xticks([32, 64, 128, 256, 512, 1024, 2048], ["32", "64", "128", "256", "512",
                                                             "1024", "2048"])
        ax.set_xlabel("dimensão n")
        ax.set_title(PLAT[p], fontsize=8.5, loc="left")
        eixo(ax, logy=True)
    axs[0].set_ylabel("GFLOPS (mediana, escala log)")
    axs[1].legend(fontsize=7, frameon=False, loc="lower left", ncol=3)
    for ax in axs:
        ax.text(1024, ax.get_ylim()[1] * 0.7, "colunas\nmúltiplas\nde 4 KiB", color=ORANGE, fontsize=6.4,
                ha="center", va="top")
    salva(fig, "g2-dimensao")


# ----------------------------------------- G3: ganho do SIMD contra a largura do vetor
def g3():
    linhas = []
    x = prog["xeon"]
    nv = resumo(x[x.variant == "naive"], ["n"]).set_index("n").med
    vt = resumo(le("xeon", "vetor"), ["isa", "variant", "n"])
    for isa, lanes, rot in (("avx2", 4, "Xeon AVX2"), ("avx512", 8, "Xeon AVX-512")):
        s = vt[(vt.isa == isa) & (vt.variant == "simd")].set_index("n").med
        linhas.append((rot, lanes, s[128] / nv[128], s[256] / nv[256]))
    m = resumo(prog["m5"], ["variant", "n"]).set_index(["variant", "n"]).med
    linhas.append(("M5 NEON", 2, m[("simd", 128)] / m[("naive", 128)],
                   m[("simd", 256)] / m[("naive", 256)]))
    i5v, i5p = le("i5", "vetor"), le("i5", "progressao")
    if i5v is not None:
        s5 = resumo(i5v[i5v.variant == "simd"], ["n"]).set_index("n").med
        n5 = resumo(i5p[i5p.variant == "naive"], ["n"]).set_index("n").med
        linhas.insert(0, ("i5 AVX2", 4, s5[128] / n5[128], s5[256] / n5[256]))
    fig, ax = plt.subplots(figsize=(6.0, 2.6))
    w = 0.36
    for i, (rot, lanes, a, b) in enumerate(linhas):
        ax.bar(i - w / 2, a, w, color=BLUE, edgecolor="white", lw=0.8, zorder=2,
               label="n = 128" if i == 0 else None)
        ax.bar(i + w / 2, b, w, color=ORANGE, edgecolor="white", lw=0.8, zorder=2,
               label="n = 256" if i == 0 else None)
        ax.plot([i - 0.45, i + 0.45], [lanes, lanes], color=INK, lw=1.1, ls=(0, (3, 1.5)),
                zorder=4)
        ax.text(i, lanes + 0.18, f"{lanes} vias", fontsize=6.5, ha="center", va="bottom")
        ax.text(i - w / 2, a - 0.15, fmt(a), ha="center", va="top", fontsize=6.5, color="white")
        ax.text(i + w / 2, b - 0.15, fmt(b), ha="center", va="top", fontsize=6.5, color="white")
    ax.set_xticks(range(len(linhas)), [r[0] for r in linhas], fontsize=7.5)
    ax.set_ylabel("ganho SIMD ÷ C direto")
    eixo(ax)
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    ax.set_xlim(-0.6, len(linhas) - 0.2)
    NUM["g3"] = {r[0]: [round(r[2], 2), round(r[3], 2)] for r in linhas}
    salva(fig, "g3-largura")


# ------------------------------------------------------------- G4: UNROLL (PAD = 8)
def g4():
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.8), sharey=True)
    series = [("xeon", "avx512", BLUE, "o", "Xeon AVX-512 (32 reg.)"),
              ("xeon", "avx2", AQUA, "s", "Xeon AVX2 (16 reg.)"),
              ("m5", "neon", ORANGE, "^", "M5 NEON (32 reg.)"),
              ("i5", "avx2", YELLOW, "D", "i5 AVX2 (16 reg.)")]
    NUM["g4"] = {}
    for ax, v in zip(axs, ("unrolled", "blocked")):
        for p, isa, c, mk, rot in series:
            d = le(p, "unroll_pad")
            if d is None:
                continue
            r = resumo(d[(d.isa == isa) & (d.variant == v) & (d.n == 1024)], ["unroll"])
            ax.plot(r.unroll, r.med, color=c, marker=mk, ms=3.5, lw=1.4, label=rot,
                    mec="white", mew=0.4)
            ax.fill_between(r.unroll, r["min"], r["max"], color=c, alpha=0.12, lw=0)
            NUM["g4"][f"{p}_{isa}_{v}"] = {int(u): round(m, 1) for u, m in zip(r.unroll, r.med)}
        ax.set_xscale("log", base=2)
        ax.set_xticks([1, 2, 4, 8, 16], ["1", "2", "4", "8", "16"])
        ax.set_xlabel("UNROLL (acumuladores vetoriais)")
        ax.set_title(f"{NOME[v]} · n = 1024, ld = n + 8", fontsize=8.5, loc="left")
        eixo(ax)
    axs[0].set_ylabel("GFLOPS (1 thread)")
    axs[0].legend(fontsize=6.8, frameon=False, loc="upper left")
    salva(fig, "g4-unroll")


# --------------------------------------------------------------- G5: padding
def g5():
    fig, axs = plt.subplots(2, 2, figsize=(6.6, 4.6), sharey=True)
    ns = [480, 512, 544, 1024, 2048]
    NUM["g5"] = {}
    for col, p in enumerate(("xeon", "m5")):
        d = le(p, "padding")
        if d is None:
            continue
        for row, v in enumerate(("unrolled", "blocked")):
            ax = axs[row][col]
            r = resumo(d[d.variant == v], ["n", "pad"]).set_index(["n", "pad"])
            w = 0.38
            for i, n in enumerate(ns):
                for k, (pad, c) in enumerate(((0, INK2), (8, AQUA))):
                    if (n, pad) not in r.index:
                        continue
                    m = r.loc[(n, pad)]
                    xx = i + (k - 0.5) * w
                    ax.bar(xx, m.med, w, color=c, edgecolor="white", lw=0.8, zorder=2,
                           label=("ld = n (livro)" if pad == 0 else "ld = n + 8") if i == 0 else None)
                    ax.errorbar(xx, m.med, yerr=[[m.med - m["min"]], [m["max"] - m.med]],
                                color=INK, lw=0.6, capsize=1.2, zorder=3)
                    ax.text(xx, m["max"] + 0.5, fmt(m.med), ha="center", fontsize=5.6)
            NUM["g5"][f"{p}_{v}"] = {f"{n}_{pad}": round(r.loc[(n, pad)].med, 1) for n, pad in r.index}
            ax.set_xticks(range(len(ns)), [str(n) for n in ns])
            ax.set_title(f"{PLAT[p]} · {NOME[v]}", fontsize=8, loc="left")
            eixo(ax)
            if row == 1:
                ax.set_xlabel("dimensão n")
        axs[0][0].set_ylabel("GFLOPS (1 thread)")
        axs[1][0].set_ylabel("GFLOPS (1 thread)")
    axs[0][0].legend(fontsize=7, frameon=False, loc="upper right")
    fig.tight_layout(h_pad=0.8)
    salva(fig, "g5-padding")


# ------------------------------------------------------------- G6: BLOCKSIZE
def g6():
    fig, ax = plt.subplots(figsize=(4.6, 2.6))
    NUM["g6"] = {}
    for p, c, mk in (("xeon", BLUE, "o"), ("m5", ORANGE, "^")):
        d = le(p, "bloco_pad")
        if d is None:
            continue
        for n, ls in ((1024, "-"), (2048, (0, (4, 2)))):
            r = resumo(d[d.n == n], ["blocksize"])
            ax.plot(r.blocksize, r.med, color=c, ls=ls, marker=mk, ms=3.5, lw=1.4,
                    label=f"{p.upper() if p == 'm5' else 'Xeon'} n = {n}", mec="white", mew=0.4)
            NUM["g6"][f"{p}_{n}"] = {int(b): round(m, 1) for b, m in zip(r.blocksize, r.med)}
    ax.set_xscale("log", base=2)
    ax.set_xticks([32, 64, 128, 256], ["32", "64", "128", "256"])
    ax.set_ylim(0, None)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.08)
    ax.set_xlabel("BLOCKSIZE")
    ax.set_ylabel("GFLOPS (1 thread, ld = n + 8)")
    eixo(ax)
    ax.legend(fontsize=6.8, frameon=False, ncol=2, loc="lower left")
    salva(fig, "g6-bloco")


# ------------------------------------------------------------- G7: threads
def g7():
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.9), sharey=True)
    NUM["g7"] = {}
    for ax, p, nc in zip(axs, ("xeon", "m5"), (2, 4)):
        series = [("threads", 128, 0, BLUE, "o", "-"), ("threads", 2048, 0, INK2, "s", "-"),
                  ("threads_pad", 2048, 8, AQUA, "^", "-")]
        for arq, n, pad, c, mk, ls in series:
            d = le(p, arq)
            if d is None:
                continue
            s = resumo(d[d.n == n], ["threads"]).sort_values("threads")
            base = s[s.threads == 1].med.iloc[0]
            rot = f"n = {n}" + (", ld = n + 8" if pad else ", ld = n")
            ax.plot(s.threads, s.med, color=c, marker=mk, ms=3.2, lw=1.4, ls=ls, label=rot,
                    mec="white", mew=0.4)
            ax.fill_between(s.threads, s["min"], s["max"], color=c, alpha=0.12, lw=0)
            NUM["g7"][f"{p}_{n}_p{pad}"] = {int(t): round(m, 1) for t, m in zip(s.threads, s.med)}
        ax.axvline(nc, color=GRID, lw=0.8, zorder=0)
        ax.text(nc + 0.1, 0.98, f"{nc} núcleos", fontsize=6.4, color=INK2, ha="left", va="top",
                transform=ax.get_xaxis_transform())
        ax.set_xticks([1, 2, 3, 4, 6, 8])
        ax.set_xlabel("threads OpenMP")
        ax.set_title(PLAT[p], fontsize=8.5, loc="left")
        eixo(ax)
    axs[0].set_ylabel("GFLOPS (mediana)")
    h, l = axs[1].get_legend_handles_labels()
    fig.legend(h, l, fontsize=7, frameon=False, ncol=3, loc="lower center",
               bbox_to_anchor=(0.5, -0.08))
    salva(fig, "g7-threads")


# ------------------------------------------------------------- G8: FMA
def g8():
    linhas = []
    for p, isa, rot in (("xeon", "avx512", "Xeon AVX-512"), ("xeon", "avx2", "Xeon AVX2"),
                        ("m5", "neon", "M5 NEON")):
        pk = pd.read_csv(DADOS / p / f"peak_{isa}.csv")
        f1 = pk[(pk.medida == "peak_fma") & (pk.threads == 1)].valor.median()
        m1 = pk[(pk.medida == "peak_muladd") & (pk.threads == 1)].valor.median()
        d = le(p, "fma")
        r = resumo(d[(d.isa == isa) & (d.n == 1024)], ["variant", "madd"]).set_index(
            ["variant", "madd"]).med
        linhas.append((rot, f1 / m1, r[("blocked", "fma")] / r[("blocked", "muladd")],
                       r[("unrolled", "fma")] / r[("unrolled", "muladd")], f1, m1))
    fig, ax = plt.subplots(figsize=(5.6, 2.5))
    w = 0.26
    rots = ["pico (microbenchmark)", "Blocking n = 1024", "Unroll n = 1024"]
    for i, l in enumerate(linhas):
        for k, (v, c) in enumerate(zip(l[1:4], (INK2, AQUA, ORANGE))):
            xx = i + (k - 1) * w
            ax.bar(xx, v, w, color=c, edgecolor="white", lw=0.8, zorder=2,
                   label=rots[k] if i == 0 else None)
            ax.text(xx, v + 0.04, fmt(v), ha="center", fontsize=6.3)
    ax.axhline(1, color=INK, lw=0.7)
    ax.set_xticks(range(len(linhas)), [l[0] for l in linhas])
    ax.set_ylabel("FMA ÷ mul + add")
    ax.set_ylim(0, 2.4)
    eixo(ax)
    ax.legend(fontsize=6.8, frameon=False, loc="upper right")
    NUM["g8"] = {l[0]: {"pico": round(l[1], 2), "blocked": round(l[2], 2),
                        "unrolled": round(l[3], 2), "pico_fma": round(l[4], 1),
                        "pico_muladd": round(l[5], 1)} for l in linhas}
    salva(fig, "g8-fma")


# ------------------------------------------- G9: dados originais do grupo no i5
def g9():
    d = le("i5-original", "benchmark_resultados_final")
    if d is None:
        return
    ordem = ["baseline_python", "c_baseline", "c_avx", "c_unrolled", "c_blocked", "c_openmp"]
    mapa = dict(zip(ordem, ["python", "naive", "simd", "unrolled", "blocked", "omp"]))
    r = d.groupby(["version", "n"]).gflops.agg(["median", "min", "max"]).reset_index()
    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    w = 0.13
    NUM["i5"] = {}
    for k, v in enumerate(ordem):
        s = r[r.version == v].sort_values("n")
        xs = [i + (k - 2.5) * w for i in range(3)]
        ax.bar(xs, s["median"], w, color=COR[mapa[v]], edgecolor="white", lw=0.6, zorder=2,
               label=NOME[mapa[v]])
        ax.errorbar(xs, s["median"], yerr=[s["median"] - s["min"], s["max"] - s["median"]],
                    fmt="none", color=INK, lw=0.5, capsize=1, zorder=3)
        NUM["i5"][v] = {int(n): [round(a, 3), round(b, 3), round(c, 3)]
                        for n, a, b, c in zip(s.n, s["median"], s["min"], s["max"])}
    ax.set_xticks(range(3), ["n = 128", "n = 256", "n = 512"])
    ax.set_ylabel("GFLOPS (escala log)")
    eixo(ax, logy=True)
    ax.legend(fontsize=6.8, frameon=False, ncol=6, loc="upper center",
              bbox_to_anchor=(0.5, 1.13))
    salva(fig, "g9-i5-original")


# --------------------------------- G10: i5 contra M5 (rodada nova do i5)
def g10():
    d5, di = le("m5", "progressao"), le("i5", "progressao")
    if di is None:
        NUM["i5_novo"] = None
        return
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.9), gridspec_kw={"width_ratios": [1.1, 1]})
    ax = axs[0]
    w = 0.38
    NUM["i5_novo"] = {}
    for k, (p, d, c) in enumerate((("i5", di, BLUE), ("m5", d5, ORANGE))):
        r = resumo(d[d.n == 960], ["variant"]).set_index("variant")
        xs = [i + (k - 0.5) * w for i in range(len(VAR))]
        ax.bar(xs, [r.med[v] for v in VAR], w, color=c, edgecolor="white", lw=0.8, zorder=2,
               label=PLAT[p])
        ax.errorbar(xs, [r.med[v] for v in VAR],
                    yerr=[[r.med[v] - r["min"][v] for v in VAR], [r["max"][v] - r.med[v] for v in VAR]],
                    fmt="none", color=INK, lw=0.6, capsize=1.2, zorder=3)
        for x, v in zip(xs, VAR):
            ax.text(x, r["max"][v] * 1.18, fmt(r.med[v]), ha="center", fontsize=5.8)
        NUM["i5_novo"][p] = {v: round(r.med[v], 2) for v in VAR}
    ax.set_xticks(range(len(VAR)), [NOME[v] for v in VAR], rotation=30, ha="right", fontsize=7)
    ax.set_ylabel("GFLOPS, n = 960 (escala log)")
    ax.set_title("As cinco versões em C", fontsize=8.5, loc="left")
    eixo(ax, logy=True)
    ax.set_ylim(0.5, 200)
    ax.legend(fontsize=6.8, frameon=False, loc="upper left")
    ax = axs[1]
    d = le("i5", "padding")
    ns = [480, 512, 544, 1024]
    r = resumo(d[d.variant == "blocked"], ["n", "pad"]).set_index(["n", "pad"])
    for i, n in enumerate(ns):
        for k, (pad, c) in enumerate(((0, INK2), (8, AQUA))):
            m = r.loc[(n, pad)]
            xx = i + (k - 0.5) * w
            ax.bar(xx, m.med, w, color=c, edgecolor="white", lw=0.8, zorder=2,
                   label=("ld = n" if pad == 0 else "ld = n + 8") if i == 0 else None)
            ax.errorbar(xx, m.med, yerr=[[m.med - m["min"]], [m["max"] - m.med]],
                        color=INK, lw=0.6, capsize=1.2, zorder=3)
            ax.text(xx, m["max"] + 0.5, fmt(m.med), ha="center", fontsize=5.8)
    NUM["i5_novo"]["padding_blocked"] = {f"{n}_{pad}": round(r.loc[(n, pad)].med, 1) for n, pad in r.index}
    ax.set_xticks(range(len(ns)), [str(n) for n in ns])
    ax.set_xlabel("dimensão n")
    ax.set_ylabel("GFLOPS (1 thread)")
    ax.set_title("i5 · Blocking com e sem padding", fontsize=8.5, loc="left")
    eixo(ax)
    ax.legend(fontsize=6.8, frameon=False, loc="upper right")
    fig.tight_layout(w_pad=1.2)
    salva(fig, "g10-i5-m5")


if __name__ == "__main__":
    for g in (g1, g2, g3, g4, g5, g6, g7, g8, g9, g10):
        g()
    # numeros extras citados no texto
    for p in ("xeon", "m5", "i5"):
        if le(p, "unroll") is None:
            continue
        d = le(p, "unroll")
        NUM.setdefault("unroll_pad0", {})[p] = resumo(d, ["isa", "unroll", "n"]).assign(
            k=lambda t: t.isa + "_" + t.unroll.astype(str) + "_" + t.n.astype(str)
        ).set_index("k").med.round(1).to_dict()
        d = le(p, "bloco")
        NUM.setdefault("bloco_pad0", {})[p] = resumo(d, ["unroll", "blocksize", "n"]).assign(
            k=lambda t: t.unroll.astype(str) + "_" + t.blocksize.astype(str) + "_" + t.n.astype(str)
        ).set_index("k").med.round(1).to_dict()
        d = le(p, "padding")
        if d is not None:
            NUM.setdefault("padding", {})[p] = resumo(d, ["variant", "n", "pad"]).assign(
                k=lambda t: t.variant + "_" + t.n.astype(str) + "_" + t.pad.astype(str)
            ).set_index("k").med.round(1).to_dict()
        pk = {}
        for f in (DADOS / p).glob("peak_*.csv"):
            t = pd.read_csv(f)
            pk[f.stem] = t.groupby(["medida", "threads"]).valor.median().round(2).rename(
                lambda x: x if isinstance(x, str) else str(x)).to_dict()
        NUM.setdefault("peak", {})[p] = {k: {f"{a}_t{b}": v for (a, b), v in d2.items()}
                                         for k, d2 in pk.items()}
    (DADOS / "numeros.json").write_text(json.dumps(NUM, indent=1, ensure_ascii=False,
                                                   default=float))
    print("ok", sorted(p.name for p in FIG.glob("g*.svg")))
