---
title: "UD02 · Prácticas"
weight: 2
bookToc: true
---

# UD02 · Prácticas

{{< ra "RA1:c,d" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [2.1 Pruebas unitarias y cobertura](#práctica-21--pruebas-unitarias-y-cobertura) | Guiada | ●○○ | 2 | RA1: c |
| [2.2 Sintaxis y semántica automáticas](#práctica-22--sintaxis-y-semántica-automáticas) | Guiada | ●●○ | 1,5 | RA1: c |
| [2.3 Versiones de las librerías bajo control](#práctica-23--versiones-de-las-librerías-bajo-control) | Guiada | ●●○ | 1,5 | RA1: c |
| [2.4 Análisis de seguridad con Semgrep y CodeQL](#práctica-24--análisis-de-seguridad-con-semgrep-y-codeql) | Guiada | ●●○ | 2 | RA1: d |
| [2.5 Reto: el módulo de búsqueda](#práctica-25--reto-el-módulo-de-búsqueda) | Reto | ●●● | 1 | RA1: d |
| [Tarea del proyecto · Validaciones obligatorias](#tarea-del-proyecto--validaciones-obligatorias) | Proyecto | ●●○ | 0,5 | RA1: c, d |
| **Total** | | | **8,5 h** | |

## Preparación

```bash
cd ~/ci/ud01/mitienda && git switch main && git pull
cd api && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
echo ".venv/" >> ../.gitignore
```

---

## Práctica 2.1 · Pruebas unitarias y cobertura

{{< practica num="2.1" tipo="Guiada" duracion="2 h" nivel="1" ra="RA1: c" entorno="pytest · pytest-cov · GitHub Actions" entrega="no" >}}

#### Objetivo

Escribir pruebas unitarias aisladas, medir la cobertura y hacer que la CI las ejecute en cada cambio.

#### Desarrollo

{{% steps %}}

1. **Las pruebas de partida.** Añade a `api/` estos ficheros:

    {{< descarga "recursos/mitienda/api/requirements-dev.txt" >}}
    {{< descarga "recursos/mitienda/api/pytest.ini" >}}
    {{< descarga "recursos/mitienda/api/tests/test_unitarias.py" >}}

    ```bash
    pip install -r requirements-dev.txt
    pytest -v
    ```

2. **Lee cada prueba.** ¿Qué aísla `monkeypatch` en `test_salud_503_si_falla_la_base_de_datos`? ¿Por qué esta prueba no necesita PostgreSQL?

3. **Cobertura.**

    ```bash
    pytest --cov=app --cov-report=term-missing
    ```

    La columna `Missing` lista las líneas que ninguna prueba ejecuta. Escribe **tres pruebas nuevas** que cubran `/api/productos`, `/api/comprar/<id>` sin stock (409) y `/api/visitas` cuando Redis falla (503), sustituyendo con `monkeypatch` la conexión y la caché. Pista para simular la base de datos:

    ```python
    class ConexionFalsa:
        def __init__(self, filas):
            self.filas = filas
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def execute(self, *args):
            return self
        def fetchall(self):
            return self.filas
        def fetchone(self):
            return self.filas[0] if self.filas else None
    ```

4. **Umbral.** Exige un mínimo: `pytest --cov=app --cov-fail-under=80`.

5. **En la CI.** Crea `.github/workflows/ci.yml` con un trabajo `unitarias` que instale las dependencias y ejecute `pytest --cov=app --cov-fail-under=80` (toma como modelo el [pipeline de referencia](/guia/proyecto-mitienda/)). Hazlo comprobación obligatoria en el ruleset de `main`.

6. **Rompe algo.** En una rama, cambia el código de estado de `/api/salud` a `500` cuando falla la base de datos. La prueba debe fallar y el PR quedar bloqueado.

{{% /steps %}}

#### Comprobación

- [ ] Hay al menos siete pruebas unitarias y todas pasan en menos de dos segundos.
- [ ] La cobertura supera el 80 %.
- [ ] El PR con el código de estado cambiado no se puede fusionar.

#### Errores habituales

- **`ModuleNotFoundError: No module named 'app'`.** Ejecuta pytest desde `api/` o revisa `pythonpath = .` en `pytest.ini`.
- **La prueba intenta conectar con PostgreSQL y tarda.** No has sustituido `conexion_db` en esa prueba.

#### Ampliación

Usa `@pytest.mark.parametrize` para probar `/api/comprar/<id>` con cinco identificadores distintos en una sola función.

---

## Práctica 2.2 · Sintaxis y semántica automáticas

{{< practica num="2.2" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA1: c" entorno="Ruff · mypy · hadolint · yamllint · actionlint · pre-commit" entrega="no" >}}

#### Objetivo

Validar automáticamente la sintaxis y la semántica de todo el código del repositorio: Python, Dockerfile, YAML y los propios flujos de la CI.

#### Desarrollo

{{% steps %}}

1. **Ruff con reglas elegidas.** En la raíz, `ruff.toml`:

    ```toml
    line-length = 100
    target-version = "py312"
    [lint]
    select = ["E", "F", "W", "I", "B", "UP", "S", "BLE", "SIM"]
    [lint.per-file-ignores]
    "api/tests/*" = ["S101"]     # assert es correcto en las pruebas
    ```

    ```bash
    pipx install ruff
    ruff check .
    ruff format --check .
    ```

    Corrige los avisos. Para cada regla que veas por primera vez, ejecuta `ruff rule <código>` y lee por qué existe.

2. **Tipos.** Añade anotaciones a `secreto()` y `conexion_db()` en `app.py` y compruébalas:

    ```bash
    pip install mypy types-redis
    mypy --ignore-missing-imports app.py
    ```

    Introduce un error de tipo a propósito (`secreto(42)`) y comprueba que mypy lo detecta sin ejecutar nada.

3. **Los flujos también son código.** actionlint detecta errores en los flujos de GitHub Actions:

    ```bash
    bash <(curl -sSf https://raw.githubusercontent.com/rhysd/actionlint/main/scripts/download-actionlint.bash)
    ./actionlint .github/workflows/*.yml
    ```

    Escribe a propósito `${{ github.event.pull_request.titel }}` en un `run:` y mira el aviso.

4. **Todo junto en pre-commit.** Crea `.pre-commit-config.yaml` con: `pre-commit-hooks` (espacios, fin de fichero, YAML, ficheros grandes, conflictos de fusión), `ruff-check` y `ruff-format`, `mypy`, `hadolint-docker`, `yamllint` y `actionlint`. Fija versiones con `pre-commit autoupdate`.

    > [!TIP]
    > El *hook* `check-merge-conflict` habría detectado los marcadores `<<<<<<<` de la práctica 1.1 antes del *commit*.

5. **En la CI.** Añade el trabajo `estatico` (que ejecuta `pre-commit run --all-files`) antes de `unitarias` con `needs:`, para que las pruebas no se ejecuten si el código ni siquiera está bien escrito. Hazlo obligatorio.

{{% /steps %}}

#### Comprobación

- [ ] `pre-commit run --all-files` termina en verde.
- [ ] Sabes explicar qué detecta cada herramienta con un ejemplo propio.
- [ ] En la CI, `unitarias` depende de `estatico`.

#### Errores habituales

- **Ruff y el formateador se pelean.** No actives reglas de estilo (`E501`, comillas) que el formateador ya resuelve.
- **mypy se queja de librerías sin tipos.** `--ignore-missing-imports` o instala los paquetes `types-*`.

---

## Práctica 2.3 · Versiones de las librerías bajo control

{{< practica num="2.3" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA1: c" entorno="uv · pip-audit · Dependabot" entrega="no" >}}

#### Objetivo

Fijar y validar automáticamente las versiones de todas las librerías, directas e indirectas, y detectar las que tienen vulnerabilidades conocidas.

#### Desarrollo

{{% steps %}}

1. **¿Qué se instala de verdad?**

    ```bash
    pip freeze | wc -l          # bastantes más que las 4 de requirements.txt
    pip freeze | grep -i -E "werkzeug|jinja2|click"
    ```

2. **Declaración y bloqueo.** Renombra el fichero actual a `requirements.in` (lo que pides) y genera el bloqueo con *hashes* (lo que se instala):

    ```bash
    git mv requirements.txt requirements.in
    uv pip compile requirements.in --generate-hashes -o requirements.txt
    head -20 requirements.txt
    ```

3. **Instalación verificada.** El `Dockerfile` y la CI instalan con `--require-hashes`:

    ```dockerfile
    RUN pip install --no-cache-dir --require-hashes --prefix=/install -r requirements.txt
    ```

4. **¿Está al día el bloqueo?** Añade a la CI un paso que regenere el bloqueo y falle si cambia:

    ```yaml
          - name: El bloqueo coincide con la declaración
            working-directory: api
            run: |
              pipx run uv pip compile requirements.in --generate-hashes -o /tmp/bloqueo.txt --quiet
              diff <(grep -v '^#' requirements.txt) <(grep -v '^#' /tmp/bloqueo.txt)
    ```

    Prueba: añade `requests` a `requirements.in` sin regenerar el bloqueo. La CI debe fallar.

5. **Vulnerabilidades conocidas.**

    ```bash
    pipx run pip-audit -r requirements.txt
    ```

    Añádelo a la CI. Para comprobar que funciona, en una rama pon `flask==2.2.0` en `requirements.in`, regenera el bloqueo y abre el PR: `pip-audit` debe mostrar los CVE y fallar.

6. **Dependabot** mantiene el bloqueo: en `.github/dependabot.yml`, ecosistema `pip` en `/api`, semanal. Revisa el primer PR que abra: ¿qué cambia en el bloqueo? ¿pasan las pruebas?

{{% /steps %}}

#### Comprobación

- [ ] `requirements.txt` tiene versiones exactas y *hashes* de todas las dependencias, también las indirectas.
- [ ] La CI falla si el bloqueo no coincide con la declaración.
- [ ] La CI falla con una versión vulnerable de Flask y muestra el CVE.

#### Errores habituales

- **`THESE PACKAGES DO NOT MATCH THE HASHES`.** Alguien editó el bloqueo a mano o se descargó un paquete distinto. Regenera con `uv pip compile`.

---

## Práctica 2.4 · Análisis de seguridad con Semgrep y CodeQL

{{< practica num="2.4" tipo="Guiada" duracion="2 h" nivel="2" ra="RA1: d" entorno="Semgrep · CodeQL · Ruff (reglas S)" entrega="no" >}}

#### Objetivo

Comprobar la seguridad del código con herramientas específicas, entender sus hallazgos y gestionarlos.

#### Desarrollo

{{% steps %}}

1. **Semgrep en local.**

    ```bash
    pipx install semgrep
    semgrep scan --config p/python --config p/flask --config p/secrets .
    ```

    Para cada hallazgo: regla, fichero y línea, y si es real o falso positivo.

2. **Una regla propia.** MiTienda prohíbe construir SQL con *f-strings*. Crea `.semgrep/sql-fstring.yml`:

    ```yaml
    rules:
      - id: mitienda-sql-fstring
        languages: [python]
        severity: ERROR
        message: "SQL construido con f-string: usa una consulta parametrizada (%s y una tupla)."
        pattern-either:
          - pattern: $C.execute(f"...", ...)
          - pattern: $C.execute(f"...")
    ```

    ```bash
    semgrep scan --config .semgrep/ .
    ```

3. **Semgrep en la CI.** Añade un trabajo `seguridad` en `ci.yml`:

    ```yaml
      seguridad:
        name: análisis de seguridad
        runs-on: ubuntu-latest
        container:
          image: semgrep/semgrep
        steps:
          - uses: actions/checkout@v5
          - run: semgrep scan --config p/python --config p/flask --config .semgrep/ --error --severity ERROR
    ```

4. **CodeQL.** **Settings → Code security → Code scanning → CodeQL analysis → Set up → Advanced**. Revisa el flujo que propone, deja el lenguaje `python`, añade `queries: security-extended` y súbelo. Los resultados aparecen en **Security → Code scanning** y como anotaciones en los PR.

5. **Análisis periódico.** Comprueba que el flujo de CodeQL tiene un disparador `schedule`. Añade también `schedule` semanal a un flujo propio que ejecute Semgrep sobre `main`.

6. **Gestionar un hallazgo.** Si alguno es un falso positivo, descártalo en GitHub (**Dismiss alert → False positive**) con un comentario, o en el código:

    ```python
    resultado = funcion_segura(x)  # nosemgrep: regla-concreta -- motivo verificado por <nombre>, fecha
    ```

{{% /steps %}}

#### Comprobación

- [ ] La regla propia detecta un `execute(f"...")` y no detecta las consultas parametrizadas.
- [ ] `seguridad` y CodeQL se ejecutan en cada PR y una vez por semana.
- [ ] Todo descarte está justificado.

#### Errores habituales

- **CodeQL tarda mucho.** El primer análisis crea la base de datos; los siguientes son más rápidos. Ajusta `paths-ignore` para no analizar dependencias.

---

## Práctica 2.5 · Reto: el módulo de búsqueda

{{< practica num="2.5" tipo="Reto" duracion="1 h" nivel="3" ra="RA1: d" entorno="Semgrep · CodeQL · pytest" entrega="PR con las correcciones + informe en la descripción" >}}

#### Enunciado

Un compañero ha escrito con prisas el módulo de búsqueda. **Contiene vulnerabilidades a propósito.**

{{< descarga "recursos/mitienda/reto/buscar.py" >}}

1. Súbelo en una rama y abre un PR. Anota qué detecta **cada** herramienta (Ruff `S`, Semgrep, CodeQL) y qué **no** detecta ninguna.
2. Corrige todas las vulnerabilidades sin perder la funcionalidad. Para el *ping*, valida el destino con una lista de nombres permitidos y llama a `subprocess.run` con una lista de argumentos.
3. Escribe una prueba que demuestre que la búsqueda con `q=' OR 1=1 --` ya no devuelve todo el catálogo.
4. Si el secreto hubiera sido real, ¿qué habría que hacer además de borrarlo? Contéstalo en la descripción del PR.

---

## Tarea del proyecto · Validaciones obligatorias

{{< practica etiqueta="Proyecto" num="UD02" tipo="Proyecto" duracion="0,5 h" nivel="2" ra="RA1: c, d" entorno="GitHub" entrega="Enlace al repositorio" >}}

En `mitienda`, cada PR debe pasar obligatoriamente: `estatico` (pre-commit con Ruff, mypy, hadolint, yamllint y actionlint), `unitarias` (cobertura ≥ 80 %), comprobación del bloqueo y `pip-audit`, y `seguridad` (Semgrep con la regla propia). CodeQL y Semgrep se ejecutan además cada semana. Documenta en el `README` cómo ejecutar cada validación en local.
