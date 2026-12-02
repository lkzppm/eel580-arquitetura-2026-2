"""Gera figuras/mutantes.svg a partir de mutantes-resultado.md (saída de mutantes.py):
fração dos testes que falham com cada defeito injetado, nas duas baterias.
Uso: python3 mutantes.py > mutantes-resultado.md && python3 grafico_mutantes.py"""
import pathlib, re
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = ["Liberation Sans", "DejaVu Sans"]
plt.rcParams["svg.fonttype"] = "path"
aqui = pathlib.Path(__file__).resolve().parent
linhas = [l for l in (aqui / "mutantes-resultado.md").read_text().splitlines() if l.startswith("| ") and "/" in l]
nomes, dig, ale = [], [], []
for l in linhas:
    c = [x.strip() for x in l.strip("|").split("|")]
    nomes.append(c[0]); dig.append(tuple(map(int, c[1].split("/")))); ale.append(tuple(map(int, c[3].split("/"))))
AZUL, LARANJA, TXT = "#257de0", "#f47230", "#222222"
fig, ax = plt.subplots(figsize=(7.4, 3.6))
n = len(nomes); h = 0.36
for i in range(n):
    y = n - 1 - i
    for dy, (f, t), cor in ((h / 2 + 0.02, dig[i], AZUL), (-h / 2 - 0.02, ale[i], LARANJA)):
        v = 100 * f / t
        ax.barh(y + dy, v, height=h, color=cor, edgecolor="white", linewidth=1)
        ax.text(v + 1.2, y + dy, f"{f}/{t}", va="center", fontsize=7, color=TXT)
ax.set_yticks(range(n)); ax.set_yticklabels(list(reversed(nomes)), fontsize=7.2)
ax.set_xlim(0, 60); ax.set_xlabel("testes que falham com o defeito (%)", fontsize=7.5)
ax.tick_params(axis="x", labelsize=7); ax.tick_params(axis="y", length=0)
ax.grid(axis="x", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#999999")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=AZUL, label="casos vec_ do Digital (32)"), Patch(color=LARANJA, label="programas aleatórios (200)")],
          fontsize=7, frameon=False, loc="lower right")
plt.tight_layout()
plt.savefig(aqui.parent / "figuras" / "mutantes.svg"); plt.savefig("/tmp/mutantes.png", dpi=140)
print("gerado figuras/mutantes.svg")
