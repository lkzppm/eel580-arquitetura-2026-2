#!/bin/bash
# Roda os casos de teste embutidos nos .dig desta pasta (CPU_RISCV.dig e ALU_Test.dig).
# Precisa de Java e do Icarus Verilog configurado no Digital (ou no PATH).
# Uso:  ./testar-tudo.sh
#       DIGITAL=/caminho/para/Digital.jar ./testar-tudo.sh
DIGITAL="${DIGITAL:-$(cd "$(dirname "$0")/../../../material/ferramentas/Digital" 2>/dev/null && pwd)/Digital.jar}"
cd "$(dirname "$0")" || exit 1
falhou=0
for f in CPU_RISCV.dig ALU_Test.dig; do
  echo "== $f"
  saida=$(java -cp "$DIGITAL" CLI test -circ "$f" 2>&1 | grep -v JAVA_TOOL_OPTIONS)
  echo "$saida" | sed 's/^/   /'
  echo "$saida" | grep -q "failed\|rror" && falhou=1
done
echo
if [ $falhou -eq 0 ]; then echo "Tudo passou."; else echo "Ha falhas acima."; fi
exit $falhou
