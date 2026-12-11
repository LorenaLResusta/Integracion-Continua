"""Pruebas unitarias de la API de MiTienda: no necesitan base de datos ni Redis."""
import pytest

import app as modulo


@pytest.fixture
def cliente():
    modulo.app.config.update(TESTING=True)
    return modulo.app.test_client()


def test_info_devuelve_version(cliente, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "9.9.9")
    respuesta = cliente.get("/api/info")
    assert respuesta.status_code == 200
    assert respuesta.get_json()["version"] == "9.9.9"


def test_secreto_lee_fichero(tmp_path, monkeypatch):
    fichero = tmp_path / "clave"
    fichero.write_text("s3creta\n", encoding="utf-8")
    monkeypatch.setenv("DB_PASSWORD_FILE", str(fichero))
    assert modulo.secreto("DB_PASSWORD") == "s3creta"


def test_secreto_usa_variable_si_no_hay_fichero(monkeypatch):
    monkeypatch.delenv("DB_PASSWORD_FILE", raising=False)
    monkeypatch.setenv("DB_PASSWORD", "desde-variable")
    assert modulo.secreto("DB_PASSWORD") == "desde-variable"


def test_salud_503_si_falla_la_base_de_datos(cliente, monkeypatch):
    def sin_conexion():
        raise OSError("sin base de datos")

    monkeypatch.setattr(modulo, "conexion_db", sin_conexion)
    monkeypatch.setattr(modulo.cache, "ping", lambda: True)
    respuesta = cliente.get("/api/salud")
    assert respuesta.status_code == 503
    assert respuesta.get_json()["db"].startswith("error")
