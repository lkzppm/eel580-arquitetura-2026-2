#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build-relatorio.py : gera o PDF de um relatório no padrão ECI/UFRJ.

    python3 build-relatorio.py caminho/do/relatorio.html

Lê o bloco <script type="application/json" id="config"> do próprio arquivo,
monta capa + folha de rosto, aplica o CSS do padrão e escreve o PDF ao lado
do HTML, com o NOME PADRONIZADO derivado do config:

    CODIGO_PERIODO_Titulo-Do-Arquivo_Lucas-Pacheco.pdf    (individual)
    CODIGO_PERIODO_Titulo-Do-Arquivo.pdf                  (grupo: "autores" no config)

Dependências:  pip install weasyprint
O brasão é lido de Logo-UFRJ.png, na mesma pasta deste script.
Ver PADRAO-RELATORIOS.md.
"""
import base64, html as H, json, pathlib, re, sys, unicodedata

AQUI = pathlib.Path(__file__).resolve().parent


# ─────────────────────────────────────────────────────────────────────
#  CSS DO PADRÃO: ABNT NBR 14724:2024, adaptado
# ─────────────────────────────────────────────────────────────────────
def css(rodape: str) -> str:
    return CSS.replace("%%RODAPE%%", rodape.replace('"', "'"))


CSS = r"""
@page {
  size: A4;
  margin: 3cm 2cm 2cm 3cm;
  @bottom-left {
    content: "%%RODAPE%%";
    font-family: Arial, "Liberation Sans", Helvetica, sans-serif;
    font-size: 8pt; color: #444; white-space: nowrap;
    vertical-align: top; padding-top: 5mm;
  }
  @bottom-right {
    content: counter(page);
    font-family: Arial, "Liberation Sans", Helvetica, sans-serif;
    font-size: 8pt; color: #000;
    vertical-align: top; padding-top: 5mm;
  }
}
/* capa, folha de rosto e sumário: contam na paginação, não exibem número */
@page pretextual { @bottom-left { content: none } @bottom-right { content: none } }

html { font-size: 12pt; }
body {
  font-family: Arial, "Liberation Sans", Helvetica, sans-serif;
  font-size: 12pt; line-height: 1.5; color: #000;
  text-align: justify; hyphens: auto;
  counter-reset: sec fig tab anexo; margin: 0;
}
p { margin: 0 0 6pt; orphans: 2; widows: 2; }
code, .mono { font-family: "DejaVu Sans Mono", "Liberation Mono", monospace; font-size: 9.5pt; }
a { color: #000; text-decoration: none; }

/* ── títulos ─────────────────────────────────────────────────────── */
h1, h2, h3 { text-align: left; page-break-after: avoid; font-weight: 700; }
h1 { font-size: 12pt; text-transform: uppercase; margin: 0 0 12pt;
     counter-increment: sec; counter-reset: sub; page-break-before: always; }
h1::before { content: counter(sec) ". "; }
h2 { font-size: 12pt; margin: 14pt 0 6pt; counter-increment: sub; }
h2::before { content: counter(sec) "." counter(sub) " "; }
h3 { font-size: 12pt; font-weight: 400; font-style: italic; margin: 12pt 0 4pt; }
h1.sem-numero::before, h2.sem-numero::before { content: none; }
h1.sem-numero, h2.sem-numero { counter-increment: none; }
h1.sem-quebra, .sumario h1 { page-break-before: avoid; }

/* ── capa e folha de rosto ───────────────────────────────────────── */
.folha { page: pretextual; height: 246mm; display: flex; flex-direction: column;
         align-items: center; text-align: center; page-break-after: always; }
.marca { margin-bottom: 8mm; }
.marca img { max-height: 42mm; max-width: 115mm; }
.inst { text-transform: uppercase; font-weight: 700; letter-spacing: .02em; }
.inst div { margin-bottom: .5mm; }
.autor { text-transform: uppercase; font-weight: 700; }
.autor .dre { font-weight: 400; font-size: 11pt; text-transform: none; display: block; margin-top: 1mm; }
.autores { font-size: 11pt; }
.autores > div { margin-bottom: 2.5mm; }
.autores .dre { font-size: 10pt; margin-top: 0; }
.titulo { text-transform: uppercase; font-weight: 700; line-height: 1.5; max-width: 135mm; hyphens: manual; }
.titulo .sub { font-weight: 400; text-transform: none; display: block; margin-top: 2mm; }
.disc .l1 { font-weight: 700; } .disc .l2 { font-size: 11pt; }
.local { font-weight: 700; text-transform: uppercase; }
.marca-projeto { margin-top: 10mm; }
.marca-projeto img { max-width: 62mm; max-height: 24mm; }
.natureza { width: 80mm; margin-left: auto; text-align: justify; line-height: 1; font-size: 11pt; }
.natureza p { margin: 0; }
.orient { width: 80mm; margin-left: auto; text-align: left; line-height: 1; font-size: 11pt; margin-top: 6mm; }
.gap { flex: 1 1 auto; } .gap-2 { flex: 2 1 auto; }

/* ── sumário ─────────────────────────────────────────────────────── */
.sumario { page: pretextual; page-break-after: always; }
.sumario h1 { text-align: center; margin-bottom: 18pt; }
.sumario ul { list-style: none; margin: 0; padding: 0; }
.sumario li { margin: 0 0 4pt; }
.sumario li.n2 { padding-left: 8mm; font-size: 11pt; }
/* leader() no lugar de flex: no WeasyPrint 70, target-counter dentro de flex sai 0 */
.sumario a { display: block; }
.sumario .pontos { display: none; }
.sumario a::after { content: leader(dotted) target-counter(attr(href), page); }

/* ── tabelas ─────────────────────────────────────────────────────── */
table { width: 100%; border-collapse: collapse; font-size: 10pt; line-height: 1.25;
        margin: 6pt 0 12pt; page-break-inside: avoid; }
table caption { counter-increment: tab; caption-side: top; text-align: left;
                font-size: 9.5pt; line-height: 1.25; margin-bottom: 3pt;
                break-after: avoid; page-break-after: avoid; }
table caption::before { content: "Tabela " counter(tab) ". "; font-weight: 700; }
th, td { border: .5pt solid #999; padding: 3pt 5pt; text-align: left; vertical-align: top; }
thead th { background: #ececec; font-weight: 700; }
td.c, th.c { text-align: center; }
tbody tr.total td { font-weight: 700; background: #f6f6f6; }

/* ── figuras ─────────────────────────────────────────────────────── */
figure { margin: 10pt 0 12pt; text-align: center; page-break-inside: avoid; counter-increment: fig; }
figure img { max-width: 100%; }
figcaption { font-size: 9.5pt; line-height: 1.3; text-align: justify; margin-top: 4pt; }
figcaption::before { content: "Figura " counter(fig) ". "; font-weight: 700; }
.lado-a-lado { display: flex; gap: 6mm; align-items: flex-start; justify-content: center; }
.lado-a-lado > div { flex: 1 1 0; display: flex; flex-direction: column; align-items: center; }
.lado-a-lado img { max-width: 100%; height: 105mm; width: auto; border: .5pt solid #bbb; }
.rotulo { font-size: 9pt; margin-top: 2pt; text-align: center; }

/* ── código e prompts ────────────────────────────────────────────── */
pre { font-family: "DejaVu Sans Mono", "Liberation Mono", monospace;
      font-size: 9pt; line-height: 1.3; white-space: pre-wrap; text-align: left;
      background: #f6f6f6; border-left: 2pt solid #999; padding: 5pt 7pt;
      margin: 6pt 0 12pt; page-break-inside: avoid; hyphens: manual; }
pre.prompt { background: #f2f4f7; border-left-color: #4a5568; }
pre.longo { page-break-inside: auto; }   /* bloco maior que uma página: pode quebrar */
.rotulo-bloco { font-size: 9pt; font-weight: 700; text-transform: uppercase;
                letter-spacing: .06em; margin: 10pt 0 3pt; page-break-after: avoid; }

/* ── caixa de destaque ───────────────────────────────────────────── */
.destaque { border: .5pt solid #999; border-left: 3pt solid #333; background: #f6f6f6;
            padding: 7pt 9pt; margin: 10pt 0 12pt; font-size: 11pt; line-height: 1.35;
            page-break-inside: avoid; }
.destaque .rotulo-bloco { margin-top: 0; }
.destaque p:last-child { margin-bottom: 0; }

/* ── listas ──────────────────────────────────────────────────────── */
ol, ul.corpo { margin: 0 0 10pt; padding-left: 7mm; }
ol li, ul.corpo li { margin-bottom: 4pt; }

/* ── anexos ──────────────────────────────────────────────────────── */
.anexos h1 { counter-increment: anexo; counter-reset: sub; }
.anexos h1::before { content: "ANEXO " counter(anexo, upper-alpha) ". "; }
.anexos h2::before { content: counter(anexo, upper-alpha) "." counter(sub) " "; }

/* ── referências (ABNT NBR 6023) ─────────────────────────────────── */
/* título sem número e centralizado; entradas alinhadas à esquerda, espaço simples,
   separadas por uma linha em branco; URLs podem quebrar em qualquer ponto */
h1.centro { text-align: center; }
.referencias p { text-align: left; line-height: 1.0; margin: 0 0 12pt;
                 hyphens: manual; overflow-wrap: anywhere; }

/* ── nota final ──────────────────────────────────────────────────── */
.nota-final { font-size: 9.5pt; line-height: 1.35; margin-top: 14pt;
              border-top: .5pt solid #999; padding-top: 6pt; }

/* ── visualização no navegador (não afeta o PDF) ─────────────────── */
@media screen {
  body { background: #8a9196; padding: 14mm 0; }
  .folha, .sumario, .corpo { background: #fff; width: 210mm; padding: 3cm 2cm 2cm 3cm;
    margin: 0 auto 10mm; box-shadow: 0 3px 18px rgba(0,0,0,.28); }
  .folha { height: 297mm; }
}
"""


# ─────────────────────────────────────────────────────────────────────
def esc(s):
    return H.escape(s or "")


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")
    return "-".join(w[:1].upper() + w[1:] for w in s.split("-"))


def nome_padrao(cfg):
    titulo = cfg.get("arquivoTitulo") or slug(cfg.get("tituloCurto") or cfg["titulo"])
    base = f'{cfg["codigo"]}_{cfg["periodo"].replace("/", "-")}_{titulo}'
    # trabalho em grupo ("autores" no config): o arquivo é do grupo, sem nome de autor
    if cfg.get("autores"):
        return f"{base}.pdf"
    partes = slug(cfg["aluno"]).split("-")
    aluno = cfg.get("arquivoAutor") or "-".join(partes[:1] + partes[-1:])
    return f"{base}_{aluno}.pdf"


def monta(cfg, corpo, logo):
    tit = esc(cfg["titulo"]).upper()
    # grupo: config opcional "autores": [{"nome":..., "dre":...}, ...]
    autores = cfg.get("autores")
    if autores:
        autor_block = '<div class="autor autores">' + "".join(
            f'<div>{esc(a["nome"])}<span class="dre">DRE {a["dre"]}</span></div>' for a in autores
        ) + "</div>"
    else:
        autor_block = f'<div class="autor">{esc(cfg["aluno"])}<span class="dre">DRE {cfg["dre"]}</span></div>'
    sub = f'<span class="sub">{esc(cfg["subtitulo"])}</span>' if cfg.get("subtitulo") else ""
    # trabalho em grupo: rodapé sem nome/DRE individual
    if cfg.get("autores"):
        rodape = f'{cfg["codigo"]} · {cfg.get("tituloCurto") or cfg["titulo"]}'
    else:
        rodape = f'{cfg["codigo"]} · {cfg.get("tituloCurto") or cfg["titulo"]} · {cfg["aluno"]} · DRE {cfg["dre"]}'
    natureza = (f'{cfg.get("tipoTrabalho", "Trabalho")} apresentado à disciplina '
                f'{cfg["disciplina"]} ({cfg["codigo"]}), do curso de {cfg["curso"]} da '
                f'{cfg["unidade"]} da {cfg["universidade"]}, como requisito parcial de avaliação.')
    # opcional: "marcaCapa": "figuras/logo.png" (marca do projeto, só na capa, sem legenda)
    marca_projeto = (f'<div class="marca-projeto"><img src="{cfg["_marcaCapaURI"]}" alt=""></div>'
                     if cfg.get("_marcaCapaURI") else "")
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>{esc(cfg["titulo"])} ({cfg["codigo"]} {esc(cfg["disciplina"])})</title>
<meta name="author" content="{esc("; ".join(a["nome"] for a in cfg["autores"]) if cfg.get("autores") else cfg["aluno"])}">
<meta name="description" content="{cfg['codigo']} · {esc(cfg['disciplina'])} · turma {cfg['turma']} · {cfg['periodo']}">
<style>{css(rodape)}</style>
</head>
<body>

<div class="folha">
  <div class="marca"><img src="{logo}" alt="UFRJ"></div>
  <div class="inst"><div>{esc(cfg["unidade"])}</div><div class="sub">{esc(cfg["curso"])}</div></div>
  <div class="gap"></div>
  {autor_block}
  <div class="gap-2"></div>
  <div class="titulo">{tit}{sub}</div>
  {marca_projeto}
  <div class="gap-2"></div>
  <div class="disc">
    <div class="l1">{cfg["codigo"]} · {esc(cfg["disciplina"])}</div>
    <div class="l2">Turma {cfg["turma"]} · {cfg["periodo"]}</div>
    <div class="l2">Prof. {esc(cfg["professor"])}</div>
  </div>
  <div class="gap"></div>
  <div class="local">{esc(cfg["local"])}<br>{cfg["ano"]}</div>
</div>

<div class="folha">
  {autor_block}
  <div class="gap-2"></div>
  <div class="titulo">{tit}{sub}</div>
  <div class="gap"></div>
  <div class="natureza"><p>{esc(natureza)}</p></div>
  <div class="orient">Professor: {esc(cfg["professor"])}</div>
  <div class="gap"></div>
  <div class="local">{esc(cfg["local"])}<br>{cfg["ano"]}</div>
</div>

{corpo}

</body>
</html>
"""


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    fonte = pathlib.Path(sys.argv[1]).resolve()
    txt = fonte.read_text(encoding="utf-8")

    m = re.search(r'<script[^>]*id=["\']config["\'][^>]*>(.*?)</script>', txt, re.S)
    if not m:
        sys.exit("erro: bloco <script type=\"application/json\" id=\"config\"> não encontrado.")
    cfg = json.loads(m.group(1))
    corpo = txt[m.end():]

    logo_png = AQUI / "Logo-UFRJ.png"
    logo = "data:image/png;base64," + base64.b64encode(logo_png.read_bytes()).decode()

    # imagens: {"IMG_ALGO": "arquivo.png"}, caminhos relativos ao HTML
    for chave, caminho in (cfg.get("imagens") or {}).items():
        cam = (fonte.parent / caminho)
        ext = cam.suffix.lstrip(".").lower().replace("jpg", "jpeg")
        b64 = base64.b64encode(cam.read_bytes()).decode()
        corpo = corpo.replace(chave, f"data:image/{ext};base64,{b64}")

    if cfg.get("marcaCapa"):
        cam = fonte.parent / cfg["marcaCapa"]
        ext = cam.suffix.lstrip(".").lower().replace("jpg", "jpeg")
        cfg["_marcaCapaURI"] = f"data:image/{ext};base64," + base64.b64encode(cam.read_bytes()).decode()

    doc = monta(cfg, corpo, logo)
    saida = fonte.parent / nome_padrao(cfg)

    from weasyprint import HTML
    HTML(string=doc, base_url=str(fonte.parent)).write_pdf(saida)
    print("gerado:", saida)


if __name__ == "__main__":
    main()
