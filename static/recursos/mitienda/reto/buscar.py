"""Módulo de búsqueda de MiTienda escrito con prisas (reto 2.5).
Contiene VULNERABILIDADES A PROPÓSITO para practicar el análisis de seguridad.
No lo despliegues nunca.
"""
import base64
import pickle
import subprocess

from flask import Blueprint, jsonify, request

from app import conexion_db

busqueda = Blueprint("busqueda", __name__)

SECRET_TOKEN_PROVEEDOR = "prov-EjemploNoRealParaElReto-000000"  # secreto escrito en el código


@busqueda.get("/api/buscar")
def buscar():
    texto = request.args.get("q", "")
    with conexion_db() as c:
        filas = c.execute(
            f"SELECT id, nombre FROM producto WHERE nombre ILIKE '%{texto}%'"
        ).fetchall()
    return jsonify([{"id": f[0], "nombre": f[1]} for f in filas])


@busqueda.get("/api/ping")
def ping():
    destino = request.args.get("host", "localhost")
    salida = subprocess.run(f"ping -c 1 {destino}", shell=True, capture_output=True, text=True)
    return jsonify(salida=salida.stdout)


@busqueda.post("/api/carrito")
def cargar_carrito():
    datos = base64.b64decode(request.get_data())
    carrito = pickle.loads(datos)
    return jsonify(articulos=len(carrito))
