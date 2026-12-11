"""Comprueba que los nombres de servicio y los nombres de recurso construidos son únicos.
Uso: python comprobar_unicidad.py servicios.yml   (sale con 1 si hay duplicados)
"""
import sys
from collections import Counter

import yaml

ORGANIZACION = "miorg"
RECURSOS = ["web", "api", "db", "cache"]


def nombres_construidos(servicio):
    for entorno in servicio["entornos"]:
        for recurso in RECURSOS:
            yield f"{ORGANIZACION}-{servicio['nombre']}-{entorno}-{servicio['region']}-{recurso}"


def main(ruta):
    with open(ruta, encoding="utf-8") as f:
        datos = yaml.safe_load(f)
    servicios = datos["servicios"]
    errores = []

    repetidos = [n for n, c in Counter(s["nombre"] for s in servicios).items() if c > 1]
    errores += [f"Servicio repetido: {n}" for n in repetidos]

    todos = [n for s in servicios for n in nombres_construidos(s)]
    errores += [f"Recurso repetido: {n}" for n, c in Counter(todos).items() if c > 1]
    errores += [f"Nombre demasiado largo (>63): {n}" for n in todos if len(n) > 63]

    for e in errores:
        print(f"::error file={ruta}::{e}")
    print(f"{len(servicios)} servicios, {len(todos)} recursos, {len(errores)} errores")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "servicios.yml"))
