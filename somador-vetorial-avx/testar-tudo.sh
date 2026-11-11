#!/bin/bash
# Roda o Test case embutido de todos os .dig desta pasta.
# Uso:  ./testar-tudo.sh
#       DIGITAL=/caminho/para/Digital.jar ./testar-tudo.sh   (fora da pasta UFRJ do Lucas)
DIGITAL="${DIGITAL:-$(cd "$(dirname "$0")/../../material/ferramentas/Digital" 2>/dev/null && pwd)/Digital.jar}"
cd "$(dirname "$0")" || exit 1

falhou=0
printf "%-26s %s\n" "ARQUIVO" "RESULTADO"
printf "%-26s %s\n" "--------------------------" "---------"
for f in *.dig; do
  r=$(java -Xmx3g -cp "$DIGITAL" CLI test -circ "$f" 2>&1 | head -1)
  case "$r" in
    *passed*)            printf "%-26s \033[32mOK\033[0m\n" "$f" ;;
    *"no test cases"*)   printf "%-26s (sem teste embutido)\n" "$f" ;;
    *)                   printf "%-26s \033[31m%s\033[0m\n" "$f" "$r"; falhou=1 ;;
  esac
done
echo
if [ $falhou -eq 0 ]; then echo "Tudo passou."; else echo "Há falhas acima."; fi
exit $falhou
