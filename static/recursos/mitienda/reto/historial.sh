#!/bin/sh
# Crea un repositorio de ejemplo con 40 commits; uno de ellos introduce un error.
# Uso: sh historial.sh ./precios-demo
set -eu
dir=${1:-precios-demo}
[ -e "$dir" ] && { echo "Ya existe $dir" >&2; exit 1; }
mkdir -p "$dir" && cd "$dir"
git init -q -b main
git config user.name "Equipo MiTienda"
git config user.email "equipo@mitienda.invalid"

cat > precios.py <<'PY'
IVA = 0.21

def total(precio, unidades, descuento=0.0):
    """Precio final con IVA, redondeado a céntimos."""
    bruto = precio * unidades * (1 - descuento)
    return round(bruto * (1 + IVA), 2)
PY
cat > prueba.py <<'PY'
from precios import total

assert total(10, 1) == 12.1
assert total(10, 3, 0.10) == 32.67
assert total(0.99, 100) == 119.79
assert total(4.6, 1) == 5.57
print("ok")
PY
git add . && git commit -qm "feat: cálculo del total con IVA"

n=2
while [ $n -le 40 ]; do
  case $n in
    27)  # el cambio que rompe: aplica el descuento después del IVA y trunca
      sed -i 's/    bruto = precio \* unidades \* (1 - descuento)/    bruto = precio * unidades/' precios.py
      sed -i 's/    return round(bruto \* (1 + IVA), 2)/    return int(bruto * (1 + IVA) * (1 - descuento) * 100) \/ 100/' precios.py
      git commit -qam "refactor: simplifica el cálculo del total" ;;
    *)
      echo "- cambio $n" >> NOTAS.md
      git add NOTAS.md && git commit -qm "docs: nota $n" ;;
  esac
  n=$((n + 1))
done
echo "Repositorio $dir creado con $(git rev-list --count HEAD) commits."
