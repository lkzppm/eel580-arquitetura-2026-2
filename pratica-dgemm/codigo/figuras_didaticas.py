"""
figuras_didaticas.py : diagramas explicativos do relatorio (nao dependem de medidas).
Gera SVG em ../figuras.
"""
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as P
import matplotlib.pyplot as plt

OUT = pathlib.Path(__file__).resolve().parent.parent / "figuras"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({
    "font.family": "Liberation Sans", "font.size": 9, "svg.fonttype": "path",
    "axes.linewidth": 0.6,
})
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, INK2, GRID, LIGHT = "#0b0b0b", "#52514e", "#d9d8d4", "#f2f1ee"
TC = [BLUE, ORANGE, AQUA, YELLOW]


def salva(fig, nome):
    fig.savefig(OUT / f"{nome}.svg", bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def caixa(ax, x, y, w, h, fc="white", ec=INK2, lw=0.7, txt=None, fs=8, tc=INK, **kw):
    ax.add_patch(P.Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, **kw))
    if txt is not None:
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs, color=tc)


def seta(ax, x0, y0, x1, y1, c=INK2, lw=0.8, txt=None, **kw):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=c, lw=lw,
                                                       shrinkA=0, shrinkB=0, **kw))
    if txt:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, txt, fontsize=7.5, color=c, ha="center", va="bottom")


# 1. armazenamento column-major ------------------------------------------------
def fig_layout():
    fig, ax = plt.subplots(figsize=(6.4, 2.5))
    n = 4
    for j in range(n):
        for i in range(n):
            idx = i + j * n
            caixa(ax, j, n - 1 - i, 1, 1, fc=matplotlib.colors.to_rgba(TC[j], 0.22), ec=INK2,
                  txt=f"{idx}", fs=8)
    for i in range(n):
        ax.text(-0.25, n - 0.5 - i, f"i={i}", ha="right", va="center", fontsize=7.5, color=INK2)
    for j in range(n):
        ax.text(j + 0.5, n + 0.15, f"j={j}", ha="center", va="bottom", fontsize=7.5, color=INK2)
    ax.text(2, -0.55, "matriz n×n (n = 4)", ha="center", fontsize=8, color=INK)
    x0 = 5.6
    for idx in range(16):
        j = idx // n
        caixa(ax, x0 + idx * 0.55, 1.5, 0.55, 0.8, fc=matplotlib.colors.to_rgba(TC[j], 0.22),
              ec=INK2, txt=str(idx), fs=7)
    ax.text(x0 + 8 * 0.55, 2.55, "memória (endereços crescentes, 8 bytes cada)", ha="center",
            fontsize=8)
    for k in range(3):
        xa = x0 + (1 + k * n) * 0.55 + 0.27
        xb = x0 + (1 + (k + 1) * n) * 0.55 + 0.27
        ax.annotate("", (xb, 1.45), (xa, 1.45),
                    arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=0.9,
                                    connectionstyle="arc3,rad=0.45"))
    ax.text(x0 + 4.4, 0.25, "A[i + k·n] com k = 0, 1, 2, ... salta n elementos a cada passo",
            ha="center", fontsize=7.8, color=ORANGE)
    ax.text(x0 + 4.4, -0.35, "C[i + j·n] com i = 0, 1, 2, ... é contíguo (uma coluna)",
            ha="center", fontsize=7.8, color=BLUE)
    ax.set_xlim(-1, 15)
    ax.set_ylim(-0.9, 4.6)
    ax.axis("off")
    salva(fig, "d1-column-major")


# 3. o nucleo SIMD do livro: coluna de A vezes B[k][j] em broadcast ----------------
def fig_broadcast():
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    L = 8
    def reg(x, y, rotulos, cor, titulo):
        for r in range(L):
            caixa(ax, x, y + (L - 1 - r) * 0.28, 1.1, 0.28,
                  fc=matplotlib.colors.to_rgba(cor, 0.2), txt=rotulos[r], fs=6.3)
        ax.text(x + 0.55, y + L * 0.28 + 0.12, titulo, ha="center", fontsize=7.5)
    reg(0, 0, [f"A[i+{r}][k]" for r in range(L)], ORANGE, "_mm512_load_pd\n(A+i+k·n)")
    ax.text(1.55, 1.1, "×", fontsize=16, ha="center", va="center")
    reg(2.0, 0, ["B[k][j]"] * L, AQUA, "_mm512_set1_pd\n(B[k+j·n])")
    ax.text(3.55, 1.1, "+", fontsize=16, ha="center", va="center")
    reg(4.0, 0, [f"c0[{r}]" for r in range(L)], BLUE, "acumulador c0\n(C+i+j·n)")
    seta(ax, 5.25, 1.1, 6.0, 1.1)
    reg(6.1, 0, [f"c0[{r}]" for r in range(L)], BLUE, "c0 atualizado")
    ax.text(7.6, 1.6, "repetido para\nk = 0 ... n-1;\nno fim, um único\n"
            "_mm512_store_pd\ngrava 8 elementos\nde C", fontsize=7, va="center", color=INK2)
    ax.set_xlim(-0.2, 9.4)
    ax.set_ylim(-0.15, 3.1)
    ax.axis("off")
    salva(fig, "d3-broadcast")


# 4. ILP: um acumulador contra quatro -------------------------------------------
def fig_ilp():
    fig, axs = plt.subplots(2, 1, figsize=(6.4, 2.4), sharex=True)
    lat, T = 4, 20
    for ax, U, tit in ((axs[0], 1, "UNROLL = 1: cada FMA espera o resultado da anterior"),
                       (axs[1], 4, "UNROLL = 4: quatro cadeias independentes se intercalam")):
        for t in range(0, T):
            r = t % U if U > 1 else 0
            if U == 1 and t % lat:
                continue
            ax.add_patch(P.Rectangle((t, r * 1.0 if U > 1 else 0), lat - 0.08, 0.8,
                                     fc=matplotlib.colors.to_rgba(TC[r % 4], 0.35),
                                     ec=TC[r % 4], lw=0.6))
            ax.text(t + 0.15, (r if U > 1 else 0) + 0.4, f"c{r}", fontsize=5.8, va="center")
        ax.set_ylim(-0.2, (U if U > 1 else 1) + 0.1)
        ax.set_yticks([])
        ax.set_title(tit, fontsize=7.8, loc="left", pad=2)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
    axs[1].set_xlim(0, T)
    axs[1].set_xlabel("ciclos (latência da FMA = 4 ciclos)", fontsize=7.5)
    axs[1].tick_params(labelsize=7)
    fig.tight_layout(h_pad=0.4)
    salva(fig, "d4-ilp")


# 5. cache blocking -------------------------------------------------------------
def fig_blocos():
    fig, axs = plt.subplots(1, 3, figsize=(6.6, 2.5))
    nb = 6
    marcados = {"C": [(2, 1)], "A": [(2, k) for k in range(nb)], "B": [(k, 1) for k in range(nb)]}
    cores = {"C": BLUE, "A": ORANGE, "B": AQUA}
    for ax, nome in zip(axs, ["C", "A", "B"]):
        for bi in range(nb):
            for bj in range(nb):
                fc = "white"
                if (bi, bj) in marcados[nome]:
                    fc = matplotlib.colors.to_rgba(cores[nome], 0.22)
                caixa(ax, bj, nb - 1 - bi, 1, 1, fc=fc, ec=GRID, lw=0.5)
        if nome == "A":
            caixa(ax, 0, nb - 1 - 2, 1, 1, fc=matplotlib.colors.to_rgba(ORANGE, 0.7), ec=INK2)
        if nome == "B":
            caixa(ax, 1, nb - 1, 1, 1, fc=matplotlib.colors.to_rgba(AQUA, 0.7), ec=INK2)
        if nome == "C":
            caixa(ax, 1, nb - 1 - 2, 1, 1, fc=matplotlib.colors.to_rgba(BLUE, 0.7), ec=INK2)
        ax.set_title(nome, fontsize=10, pad=2)
        ax.set_xlim(-0.1, nb + 0.1)
        ax.set_ylim(-0.6, nb + 0.1)
        ax.set_aspect("equal")
        ax.axis("off")
    axs[0].text(nb / 2, -0.5, "bloco (si, sj) acumula", ha="center", fontsize=7)
    axs[1].text(nb / 2, -0.5, "faixa de linhas si; sk avança →", ha="center", fontsize=7)
    axs[2].text(nb / 2, -0.5, "faixa de colunas sj; sk desce ↓", ha="center", fontsize=7)
    salva(fig, "d5-blocos")


# 6. OpenMP: faixas de colunas de C por thread ------------------------------------
def fig_omp():
    fig, ax = plt.subplots(figsize=(5.2, 2.2))
    nb, T = 8, 4
    for bj in range(nb):
        t = bj * T // nb
        for bi in range(nb):
            caixa(ax, bj, nb - 1 - bi, 1, 1, fc=matplotlib.colors.to_rgba(TC[t], 0.35),
                  ec="white", lw=1.2)
    for t in range(T):
        ax.text(t * 2 + 1, nb + 0.25, f"T{t}", ha="center", fontsize=7.5, color=INK)
    ax.text(nb + 0.4, nb / 2, "4 threads (T0 a T3).\n#pragma omp parallel for\nno laço de sj:\ncada thread recebe\n"
            "colunas de blocos de C\ndiferentes, então nenhuma\nescreve onde outra escreve.\n"
            "A e B são só lidas e\ncompartilhadas por todas.", fontsize=7.2, va="center",
            color=INK2)
    ax.set_xlim(-0.2, nb + 6)
    ax.set_ylim(-0.2, nb + 0.8)
    ax.set_aspect("equal")
    ax.axis("off")
    salva(fig, "d6-omp")


# 7. conflito de conjunto na L1 ---------------------------------------------------
def fig_conflito():
    sets, line = 64, 64  # L1d de 32 KiB, 8 vias, linhas de 64 B: 64 conjuntos
    ns = [480, 512, 544]
    fig, axs = plt.subplots(1, 3, figsize=(6.6, 2.2), sharey=True)
    for c, (ax, n) in enumerate(zip(axs, ns)):
        ks = list(range(64))
        s = [((k * n * 8) // line) % sets for k in ks]
        cor = ORANGE if n == 512 else BLUE
        ax.scatter(ks, s, s=8, color=cor, zorder=3, edgecolors="white", linewidths=0.3)
        d = len(set(s))
        ax.set_title(f"n = {n}: coluna = {n * 8} B", fontsize=7.8, loc="left", pad=2)
        ax.text(32, 70, f"{d} conjunto{'s' if d > 1 else ''} · cabem {d * 8} linhas",
                ha="center", fontsize=7.2, color=INK)
        ax.set_xlabel("k (laço interno)", fontsize=7.2)
        ax.set_xlim(-2, 65)
        ax.set_ylim(-3, 78)
        ax.tick_params(labelsize=6.8)
        ax.grid(color=GRID, lw=0.4)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axs[0].set_ylabel("conjunto da L1 (0 a 63)", fontsize=7.2)
    salva(fig, "d7-conflito")


if __name__ == "__main__":
    fig_layout(); fig_broadcast(); fig_ilp(); fig_blocos(); fig_omp(); fig_conflito()
    print("ok", sorted(p.name for p in OUT.glob("d*.svg")))
