"""Pruebas de integración: necesitan PostgreSQL y Redis reales (contenedores de servicio en la CI).
Se ejecutan con:  pytest -m integracion
"""
import os

import pytest

import app as modulo

pytestmark = pytest.mark.integracion


@pytest.fixture
def cliente():
    if not os.environ.get("DB_HOST"):
        pytest.skip("Sin DB_HOST: no hay base de datos de pruebas")
    modulo.app.config.update(TESTING=True)
    return modulo.app.test_client()


def test_salud_completa(cliente):
    datos = cliente.get("/api/salud").get_json()
    assert datos == {"api": "ok", "db": "ok", "cache": "ok"}


def test_catalogo_tiene_productos(cliente):
    productos = cliente.get("/api/productos").get_json()
    assert len(productos) > 0
    assert {"id", "nombre", "precio", "stock"} <= productos[0].keys()


def test_comprar_resta_stock(cliente):
    antes = {p["id"]: p["stock"] for p in cliente.get("/api/productos").get_json()}
    id_con_stock = next(i for i, s in antes.items() if s > 0)
    respuesta = cliente.post(f"/api/comprar/{id_con_stock}")
    assert respuesta.status_code == 200
    assert respuesta.get_json()["stock"] == antes[id_con_stock] - 1


def test_visitas_incrementa(cliente):
    primera = cliente.get("/api/visitas").get_json()["visitas"]
    segunda = cliente.get("/api/visitas").get_json()["visitas"]
    assert segunda == primera + 1
