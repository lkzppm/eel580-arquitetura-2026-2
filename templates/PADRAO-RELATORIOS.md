# Padrão de relatórios · ECI/UFRJ

Vale para toda entrega escrita das disciplinas de 2026/2 em diante: relatório,
lista resolvida, trabalho, projeto. Objetivo: dois relatórios de disciplinas
diferentes devem ser reconhecíveis como do mesmo autor e do mesmo curso.

Base normativa: **ABNT NBR 14724:2024** (trabalhos acadêmicos), com as
simplificações registradas na seção 4.

---

## 1. Nome do arquivo

```
CODIGO_PERIODO_Titulo-Do-Trabalho_Lucas-Pacheco.pdf
```

| Campo | Regra | Exemplo |
|---|---|---|
| `CODIGO` | código SIGA, em maiúsculas | `EEL871` |
| `PERIODO` | ano e período, hífen no lugar da barra | `2026-2` |
| `Titulo-Do-Trabalho` | título curto, sem acento, palavras em `Title-Case` unidas por hífen | `Atividade-Inicial` |
| `Lucas-Pacheco` | primeiro nome e nome de chamada, fixo | `Lucas-Pacheco` |

Trabalho em **grupo** (bloco `autores` no `config`) sai sem o campo do autor, porque o
arquivo é do grupo: `CODIGO_PERIODO_Titulo-Do-Trabalho.pdf`
(ex.: `EEL580_2026-2_CPU-RISC-V-Pipeline.pdf`). O script faz isso sozinho e põe os nomes
de todos os autores nos metadados do PDF.

Separador **entre campos**: `_`. Separador **dentro** de um campo: `-`.
Sem espaço, sem acento, sem cedilha: nome de arquivo tem que sobreviver a
upload em Moodle, Classroom e e-mail.

Exemplos válidos:

```
EEL871_2026-2_Atividade-Inicial_Lucas-Pacheco.pdf
EEL874_2026-2_Relatorio-Uso-de-IA_Lucas-Pacheco.pdf
COS242_2026-2_Lista-1_Lucas-Pacheco.pdf
EEL770_2026-2_Trabalho-Escalonador_Lucas-Pacheco.pdf
```

Arquivos que **acompanham** o relatório (código, DDL, app, anexos em md) mantêm
nome descritivo em minúsculas com hífen: `ddl-vacinacao.sql`,
`divide-conta-v4.html`, `exercicio-A-star.md`. Só o PDF entregue segue o padrão
acima.

---

## 2. Pasta da entrega

```
classes/<CODIGO_Nome_da_Disciplina>/listas/AAAA-MM-DD_Slug-da-entrega/
├── relatorio.html                                   ← fonte do PDF
├── figuras/                                         ← imagens usadas no relatório
├── CODIGO_PERIODO_Titulo_Lucas-Pacheco.pdf          ← o que se entrega
└── <arquivos que acompanham>
```

`AAAA-MM-DD` é a **data de entrega** (prazo), não a data em que se começou.
O `relatorio.html` fica versionado junto com o PDF: sem ele, um ajuste de
última hora vira remontagem do zero.

---

## 3. Formato do relatório

Ordem dos elementos, todos obrigatórios salvo indicação:

| # | Elemento | Regra |
|---|---|---|
| 1 | **Capa** | brasão, unidade, curso, autor + DRE, título, disciplina/turma/período/professor, local e ano |
| 2 | **Folha de rosto** | autor + DRE, título, nota de natureza (metade direita da mancha), professor, local e ano |
| 3 | **Sumário** | seções primárias e secundárias, com número de página |
| 4 | **Corpo** | seções numeradas a partir de 1 |
| 5 | **Referências** | obrigatória quando o texto cita fontes; ver seção 3.1 |
| 6 | **Anexos** | opcional; `ANEXO A`, `ANEXO B`, subseções `A.1`, `A.2` |
| 7 | **Nota final** | arquivos que acompanham, fontes de dados, ressalvas de origem |

Tipografia e página:

| Item | Valor |
|---|---|
| Papel e margens | A4 · 3 cm superior e esquerda, 2 cm inferior e direita |
| Fonte | Arial 12 pt, entrelinha 1,5, texto justificado |
| Seção primária | `1. TÍTULO EM CAIXA ALTA`, negrito, 12 pt, **sempre em página nova** |
| Seção secundária | `1.1 Título em caixa mista`, negrito, 12 pt |
| Tabelas | 10 pt, legenda **acima**, numeradas (`Tabela 1.`) |
| Figuras | legenda **abaixo**, numeradas (`Figura 1.`) |
| Código e prompts | monoespaçada 9 pt, em bloco cinza |
| Paginação | capa, folha de rosto e sumário contam mas não exibem número; a partir da primeira página de texto aparece o rodapé |
| Rodapé | `CODIGO · Título curto · Nome completo · DRE` à esquerda, número da página à direita |
| Metadados do PDF | título e autor preenchidos (o script faz) |

Convenções de escrita:

- Prompts submetidos a um modelo vão **transcritos literalmente**, em bloco de
  prompt, nunca reescritos ou resumidos.
- Toda figura e toda tabela tem legenda que diz **por que ela está ali**, não
  só o que ela é.
- Substituição de requisito do enunciado (usar outra ferramenta, pular etapa)
  é **declarada na primeira seção**, com a limitação que isso impõe.
- Números que o relatório afirma precisam ter sido verificados; quando a
  verificação não foi feita, isso é dito.

### 3.1 Referências

- Formato **ABNT NBR 6023**: seção sem número, título `REFERÊNCIAS` centralizado, em
  página nova, depois do corpo e antes dos anexos; entradas em ordem alfabética,
  alinhadas à esquerda, espaço simples, separadas por uma linha em branco.
- Citação no texto em **autor-data** (NBR 10520): `(PATTERSON; HENNESSY, 2021)`,
  `(DONGARRA et al., 1990)` ou "Patterson e Hennessy (2021)".
- Entram só as fontes citadas no texto: livro-texto, artigos, enunciado, manuais,
  datasheets, ferramentas (com versão) e páginas consultadas.
- Documento on-line leva `Disponível em:` e `Acesso em:` com a data real da consulta.
  Data de publicação desconhecida vai entre colchetes (`[2026]`, `[2024?]`); local
  desconhecido, `[S. l.]`. Referência só entra depois de conferida na fonte.
- No HTML: `<h1 id="referencias" class="sem-numero centro">Referências</h1>` seguido de
  `<div class="referencias">` com um `<p>` por entrada (ver o modelo).

---

## 4. Onde o padrão se afasta da NBR 14724

Simplificações deliberadas, para trabalho de disciplina:

- Sem folha de aprovação, dedicatória, epígrafe, resumo, abstract, listas de
  ilustrações e de tabelas e índice. Referências entram (seção 3.1; incluídas em
  05/11/2026).
- Parágrafos sem recuo de primeira linha, separados por espaço vertical.
- Seções primárias em caixa alta e numeradas com ponto (`1.`), como no modelo
  usual da Poli.

---

## 5. Como gerar o PDF

```bash
cd classes/EEL874_Inteligencia_Artificial/listas/2026-08-23_Trabalho-uso-de-IA
python3 ../../../../templates/build-relatorio.py relatorio.html
```

O script lê o bloco `config` do próprio `relatorio.html`, monta capa e folha de
rosto, aplica o CSS do padrão, embute as imagens e escreve o PDF **já com o
nome padronizado** na mesma pasta.

Dependência única: `pip install weasyprint`.
O brasão sai de `templates/Logo-UFRJ.png`.

Para começar um relatório novo:

```bash
cp templates/relatorio-ufrj.html <pasta-da-entrega>/relatorio.html
```

`templates/capa-ufrj.html` continua servindo para quando se precisa **só** de
capa e folha de rosto (um trabalho escrito em Word, por exemplo): abre no
navegador e imprime em PDF.

---

## 6. Antes de entregar

- [ ] Nome do arquivo no padrão da seção 1
- [ ] Capa e folha de rosto com turma, período e professor corretos
- [ ] Sumário com as páginas certas (regerar o PDF depois da última edição)
- [ ] Figuras e tabelas numeradas e citadas no texto
- [ ] Toda fonte citada no texto está nas referências, e toda referência é citada
- [ ] Substituições e limitações declaradas na primeira seção
- [ ] Arquivos que acompanham listados na nota final e presentes na pasta
- [ ] PDF abre e as fontes estão embutidas
- [ ] `relatorio.html` salvo na pasta, ao lado do PDF
- [ ] `CONTEXT.md` da disciplina atualizado com a entrega
