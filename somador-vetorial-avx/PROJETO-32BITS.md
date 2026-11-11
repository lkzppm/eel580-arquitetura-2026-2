# Projeto do somador/subtrator vetorial de 32 bits

Cada linha deste documento é uma ligação ou uma porta. Não sobra nada para inventar.

## Interface do topo (o enunciado exige EXATAMENTE estes 5 pinos)

| Pino | Direção | Bits |
|---|---|---|
| `A_i` | in | 32 |
| `B_i` | in | 32 |
| `mode_i` | in | 1 |
| `vecSize_i` | in | 2 |
| `S_o` | out | 32 |

Nada de `C_in` ou `C_out` no topo.

## Arquivos

| Arquivo | Papel | Estado |
|---|---|---|
| `1bitsum.dig` | célula de 1 bit | pronto |
| `4bitsum-lookahead.dig` | bloco de 4 bits com `G`/`P` | pronto |
| `cla4.dig` | rede de lookahead de 4 vias (extraída do bloco) | a fazer |
| `32bitsum-vector.dig` | o topo | a fazer |

---

## Passo 1 — `cla4.dig`

Extraia a rede que já existe dentro do `4bitsum-lookahead` para um arquivo próprio.

**Entradas:** `g0 g1 g2 g3 p0 p1 p2 p3 cin` · **Saídas:** `c1 c2 c3 G P`

```
c1 = g0 + p0·cin
c2 = g1 + p1g0 + p1p0cin
c3 = g2 + p2g1 + p2p1g0 + p2p1p0cin
G  = g3 + p3g2 + p3p2g1 + p3p2p1g0
P  = p3·p2·p1·p0
```

Depois disso, o `4bitsum-lookahead` pode instanciar o `cla4` no lugar das portas soltas —
opcional, mas deixa os dois níveis visivelmente iguais.

Teste do `cla4` (exaustivo em cin, amostrado no resto):

```
g0 g1 g2 g3 p0 p1 p2 p3 cin  c1 c2 c3 G P

loop(n,256)
  loop(c,2)
    let g0=(n>>0)&1; let g1=(n>>1)&1; let g2=(n>>2)&1; let g3=(n>>3)&1;
    let p0=(n>>4)&1; let p1=(n>>5)&1; let p2=(n>>6)&1; let p3=(n>>7)&1;
    (g0)(g1)(g2)(g3)(p0)(p1)(p2)(p3)(c)
      (g0|(p0&c))
      (g1|(p1&g0)|(p1&p0&c))
      (g2|(p2&g1)|(p2&p1&g0)|(p2&p1&p0&c))
      (g3|(p3&g2)|(p3&p2&g1)|(p3&p2&p1&g0))
      (p3&p2&p1&p0)
  end loop
end loop
```

---

## Passo 2 — o `perm` (2 portas)

O `vecSize_i` tem 2 bits. Use um Splitter `2 → 1*2` para obter `v0` e `v1`.

```
pA = v0 OR v1        → fronteiras 1, 3, 5, 7   (1 porta)
pB = v1              → fronteiras 2, 6         (fio, sem porta)
pC = v0 AND v1       → fronteira 4             (1 porta)
```

Mais 2 inversores compartilhados: `~pA` e `~pC`. O `~pB` é o terceiro.
Total: 2 portas + 3 inversores.

Tabela de qual `perm` vale em cada fronteira:

| fronteira | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| perm | pA | pB | pA | pC | pA | pB | pA |

---

## Passo 3 — a máscara (7 fronteiras × 4 portas = 28)

Para cada fronteira `k` de 1 a 7, com `perm_k` da tabela acima:

```
A_k = (perm_k AND G_(k-1)) OR ((NOT perm_k) AND mode_i)
B_k = perm_k AND P_(k-1)
```

Por fronteira: 3 AND + 1 OR. Os `NOT` são os 3 compartilhados do passo 2.

O que isso faz: com `perm_k = 0`, sai `A_k = mode_i` e `B_k = 0`. O bloco de baixo
passa a *parecer* um bloco que gera exatamente `mode_i` e não repassa nada — logo o
carry que entra no bloco `k` é `mode_i`, independente de tudo antes. Fronteira fechada,
e com o `+1` do complemento de dois já injetado quando `mode_i = 1`.

---

## Passo 4 — os carries (2 instâncias + 2 portas)

```
C_0 = mode_i

cla4 #1:  g0..g3 = A_1 A_2 A_3 A_4
          p0..p3 = B_1 B_2 B_3 B_4
          cin    = C_0
          →  c1 = C_1 · c2 = C_2 · c3 = C_3 · G = G_grp · P = P_grp

C_4 = G_grp + P_grp·C_0            ← 1 AND + 1 OR

cla4 #2:  g0..g3 = A_5 A_6 A_7 0   (constante 0)
          p0..p3 = B_5 B_6 B_7 0   (constante 0)
          cin    = C_4
          →  c1 = C_5 · c2 = C_6 · c3 = C_7   (G e P sem uso)
```

Confira a álgebra do `C_4`:
`C_4 = A_4 + B_4C_3 = A_4 + B_4A_3 + B_4B_3A_2 + B_4B_3B_2A_1 + B_4B_3B_2B_1C_0`,
que é exatamente `G_grp + P_grp·C_0`.

---

## Passo 5 — o `mode` espalhado por 32 bits

Para a subtração, `Bu = B_i XOR mode_i` em todos os 32 bits. O `mode_i` tem 1 bit, então
precisa ser replicado:

1. Splitter `1*4 → 4`, com as **quatro** entradas ligadas ao túnel `mode` → barramento de 4 bits
2. Splitter `4*8 → 32`, com as **oito** entradas ligadas a esse barramento → 32 bits
3. Uma porta `XOr` com atributo `Bits = 32`: `B_i XOR (mode espalhado)` → `Bu`

Doze ligações e uma porta, em vez de 32 stubs.

---

## Passo 6 — o topo

```
A_i (32) ──► Splitter 32→4*8 ──► a dos 8 blocos
B_i (32) ──► XOR mode ──► Bu ──► Splitter 32→4*8 ──► b dos 8 blocos

bloco k:  C_in ← túnel C_k
          G    → túnel G_k
          P    → túnel P_k
          s    → Splitter 4*8→32 ──► S_o

vecSize_i (2) ──► Splitter 2→1*2 ──► v0, v1 ──► perm ──► máscara ──► cla4 ×2 ──► C_0..C_7
```

Os `C_out` dos blocos ficam **todos sem uso**, inclusive o do bloco 7.

---

## Orçamento de portas

| Peça | Portas |
|---|---|
| `perm` + inversores | 5 |
| máscara (7 fronteiras) | 28 |
| stitch do `C_4` | 2 |
| XOR do `mode` (32 bits) | 1 |
| 2× `cla4` | reuso |
| 8× `4bitsum` | reuso |
| **novo neste nível** | **36** |

---

## Teste final

O `somador_vetorial.dig` já tem os 44 casos prontos e conferidos. Quando o topo estiver
montado, copie o componente Test case de lá para o seu arquivo — ou renomeie os pinos
para bater e rode direto.

Ordem de depuração se falhar: os casos com `vecSize=0b11` testam o somador comum (sem
nenhuma fronteira fechada). Se esses passarem e os outros não, o problema está na máscara
ou no `perm`, não nos somadores.
