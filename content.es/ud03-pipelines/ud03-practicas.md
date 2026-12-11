---
title: "UD03 · Prácticas"
weight: 2
bookToc: true
---

# UD03 · Prácticas

{{< ra "RA2:a,f,g,h" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [3.1 Anatomía de un flujo](#práctica-31--anatomía-de-un-flujo) | Guiada | ●○○ | 2 | RA2: g |
| [3.2 Pruebas de integración con servicios reales](#práctica-32--pruebas-de-integración-con-servicios-reales) | Guiada | ●●○ | 2 | RA2: h |
| [3.3 Un pipeline rápido](#práctica-33--un-pipeline-rápido) | Guiada | ●●○ | 2 | RA2: g |
| [3.4 Plantillas reutilizables e idempotentes](#práctica-34--plantillas-reutilizables-e-idempotentes) | Guiada | ●●● | 2 | RA2: f |
| [3.5 Crear servicios por línea de órdenes y API](#práctica-35--crear-servicios-por-línea-de-órdenes-y-api) | Guiada | ●●○ | 2 | RA2: a |
| [3.6 Reto: cinco pipelines rotos](#práctica-36--reto-cinco-pipelines-rotos) | Reto | ●●● | 1 | RA2: g |
| [Tarea del proyecto · El pipeline de MiTienda](#tarea-del-proyecto--el-pipeline-de-mitienda) | Proyecto | ●●○ | 0,5 | RA2: f, g, h |
| **Total** | | | **11,5 h** | |

---

## Práctica 3.1 · Anatomía de un flujo

{{< practica num="3.1" tipo="Guiada" duracion="2 h" nivel="1" ra="RA2: g" entorno="GitHub Actions · GitHub CLI" entrega="no" >}}

#### Objetivo

Conocer cada pieza de un flujo de GitHub Actions observando su comportamiento: eventos, trabajos en paralelo y en serie, contextos, salidas, condiciones y resumen.

#### Desarrollo

{{% steps %}}

1. **Un flujo de laboratorio.** En un repositorio de pruebas (`gh repo create laboratorio-ci --public --clone`), crea `.github/workflows/anatomia.yml`:

    ```yaml
    name: anatomia
    on:
      push:
      workflow_dispatch:
        inputs:
          saludo:
            description: "Texto que se mostrará"
            default: "hola"
    permissions:
      contents: read
    jobs:
      a:
        runs-on: ubuntu-latest
        outputs:
          numero: ${{ steps.calcular.outputs.numero }}
        steps:
          - name: Contexto del evento
            env:
              EVENTO: ${{ github.event_name }}
              RAMA: ${{ github.ref_name }}
              SALUDO: ${{ inputs.saludo || 'sin entrada' }}
            run: echo "Evento $EVENTO en $RAMA. Saludo: $SALUDO"
          - id: calcular
            run: echo "numero=$((RANDOM % 10))" >> "$GITHUB_OUTPUT"
      b:
        runs-on: ubuntu-latest
        steps:
          - run: sleep 20 && echo "b termina"
      c:
        needs: [a, b]
        runs-on: ubuntu-latest
        steps:
          - run: echo "a calculó ${{ needs.a.outputs.numero }}"
          - if: needs.a.outputs.numero > 5
            run: echo "número alto"
          - run: |
              echo "## Resultado" >> "$GITHUB_STEP_SUMMARY"
              echo "- Número: ${{ needs.a.outputs.numero }}" >> "$GITHUB_STEP_SUMMARY"
    ```

2. **Obsérvalo.** Súbelo y mira el **grafo**: `a` y `b` en paralelo, `c` esperando a los dos. Abre el resumen de la ejecución.

3. **A mano.** `gh workflow run anatomia -f saludo="buenos días"` y `gh run watch`. ¿Qué cambia en el primer paso?

4. **Condiciones de fallo.** Añade a `c` un paso `run: exit 1` y, después, uno con `if: failure()` y otro con `if: always()`. ¿Cuáles se ejecutan?

5. **El contexto completo.** Añade temporalmente un paso que muestre todo el contexto `github`:

    ```yaml
          - env:
              CONTEXTO: ${{ toJSON(github) }}
            run: echo "$CONTEXTO" | head -40
    ```

6. **Inyección.** Crea una *issue* titulada `` hola"; echo PELIGRO; echo " `` y un flujo `on: issues` que haga `run: echo "${{ github.event.issue.title }}"`. Mira el registro: se ha ejecutado `echo PELIGRO`. Corrígelo pasando el título por `env:` y comprueba que ya no ocurre. Pasa **actionlint** a las dos versiones.

{{% /steps %}}

#### Comprobación

- [ ] Sabes explicar el grafo de trabajos y por qué `c` empieza el último.
- [ ] Has usado una salida de un trabajo en otro.
- [ ] Has reproducido y corregido la inyección de órdenes, y actionlint la detecta.

---

## Práctica 3.2 · Pruebas de integración con servicios reales

{{< practica num="3.2" tipo="Guiada" duracion="2 h" nivel="2" ra="RA2: h" entorno="GitHub Actions · contenedores de servicio · PostgreSQL 17 · Redis 7" entrega="no" >}}

#### Objetivo

Verificar en la compilación la integración de la API con sus dependencias externas, usando las mismas versiones que en producción.

#### Desarrollo

{{% steps %}}

1. **Las pruebas.** Añade a `api/tests/`:

    {{< descarga "recursos/mitienda/api/tests/test_integracion.py" >}}

    En local se saltan solas si no hay base de datos (`pytest -m integracion` → *skipped*). Con Docker puedes ejecutarlas:

    ```bash
    docker compose up -d db cache        # necesita publicar los puertos 5432 y 6379 en local
    DB_HOST=localhost DB_PASSWORD=$(cat secrets/db_password.txt) REDIS_HOST=localhost pytest -m integracion
    ```

2. **El trabajo de integración.** Añade a `ci.yml` el trabajo `integracion` del [pipeline de referencia](/guia/proyecto-mitienda/), con los servicios `db` y `cache` y la carga de `db/init.sql`. Fíjate en las opciones `--health-cmd`: el trabajo no empieza hasta que PostgreSQL está listo.

3. **Misma versión que producción.** Añade un paso que **compruebe** que la imagen de los servicios coincide con la de `compose.yaml`:

    ```yaml
          - name: Las versiones de los servicios coinciden con compose.yaml
            run: |
              grep -q "image: postgres:17-alpine" compose.yaml
              grep -q "image: redis:7-alpine" compose.yaml
    ```

    Mejor aún: guarda las versiones en un único sitio (variables del repositorio `vars.POSTGRES_IMAGEN`) y úsalas en los dos.

4. **Configuración que falta.** Quita `REDIS_HOST` del trabajo. ¿Qué prueba falla y con qué mensaje? ¿Se entiende la causa? Mejora la API para que registre al arrancar qué configuración ha leído (sin mostrar secretos).

5. **Un servicio externo simulado.** MiTienda va a consultar los gastos de envío a una API de una empresa de transporte. En la CI no se debe llamar a la de verdad. Añade un tercer servicio con un servidor simulado:

    ```yaml
          envios:
            image: wiremock/wiremock:3.13.0
            ports: ["8089:8080"]
    ```

    Y un paso que registre la respuesta simulada antes de las pruebas:

    ```bash
    curl -s -X POST localhost:8089/__admin/mappings -d '{
      "request": {"method": "GET", "urlPath": "/tarifa"},
      "response": {"status": 200, "jsonBody": {"precio": 4.95}}
    }'
    curl -s localhost:8089/tarifa
    ```

6. **El Dockerfile usa lo probado.** Comprueba que la imagen instala el mismo `requirements.txt` con *hashes* que han usado las pruebas.

{{% /steps %}}

#### Comprobación

- [ ] `pytest -m integracion` pasa en la CI con PostgreSQL y Redis reales.
- [ ] Un cambio de versión de PostgreSQL en un solo sitio hace fallar la comprobación.
- [ ] El servicio simulado responde y ninguna prueba llama a Internet.

#### Errores habituales

- **`connection refused` a `localhost:5432`.** Falta `ports:` en el servicio o el trabajo empezó antes de que estuviera listo (revisa `--health-cmd`).
- **Las tablas no existen.** No se ha cargado `db/init.sql` antes de las pruebas.

---

## Práctica 3.3 · Un pipeline rápido

{{< practica num="3.3" tipo="Guiada" duracion="2 h" nivel="2" ra="RA2: g" entorno="GitHub Actions · caché · matrices · artefactos · Buildx" entrega="no" >}}

#### Objetivo

Medir el rendimiento del pipeline y mejorarlo con caché, paralelismo, matrices y filtros, guardando los informes como artefactos.

#### Desarrollo

{{% steps %}}

1. **Línea base.** Ejecuta el pipeline actual tres veces y apunta la duración de cada trabajo y del total.

2. **Caché de dependencias.** En los pasos `setup-python`, añade `cache: pip` y `cache-dependency-path: api/requirements*.txt`. Compara la duración del paso de instalación en la segunda ejecución. En el registro verás `Cache restored`.

3. **Matriz.** Prueba la API con Python 3.12 y 3.13 a la vez con `strategy.matrix`, y con `fail-fast: false` para ver los dos resultados aunque uno falle.

4. **Imágenes con caché de capas.** Añade el trabajo `imagenes` del pipeline de referencia (matriz `api` y `web`, `docker/build-push-action` con `cache-from/to: type=gha`). Cambia solo `app.py` y mira cuántas capas se reconstruyen.

5. **Artefactos.** Sube los informes de pytest (`junit.xml`, `coverage.xml`) con `actions/upload-artifact` y `retention-days: 14`. Descárgalos con `gh run download`.

6. **No ejecutar lo innecesario.**
    - `concurrency` con `cancel-in-progress: true` para que un *push* nuevo cancele la ejecución anterior del mismo PR.
    - `paths-ignore: ["docs/**", "**.md"]` en el evento `pull_request`.

    > [!WARNING]
    > Si una comprobación **obligatoria** no se ejecuta por un filtro de rutas, el PR se queda esperándola para siempre. Solución: un trabajo «resumen» que siempre se ejecuta y que es el único obligatorio, o usar filtros dentro de los pasos.

7. **Tabla final.** Compara la duración antes y después y escribe qué técnica ha ahorrado más.

{{% /steps %}}

#### Comprobación

- [ ] La segunda ejecución restaura la caché de pip y de las capas de Docker.
- [ ] Los informes de pruebas se descargan como artefactos.
- [ ] El pipeline completo dura menos que la línea base y tienes los números.

---

## Práctica 3.4 · Plantillas reutilizables e idempotentes

{{< practica num="3.4" tipo="Guiada" duracion="2 h" nivel="3" ra="RA2: f" entorno="Flujos reutilizables · acciones compuestas" entrega="no" >}}

#### Objetivo

Extraer el código de integración común a plantillas versionadas, usarlas desde el proyecto y verificar que son idempotentes.

#### Contexto

La organización va a tener más servicios en Python además de MiTienda. Todos deben validarse igual.

#### Desarrollo

{{% steps %}}

1. **El repositorio de plantillas.** `gh repo create <org>/plantillas-ci --public --clone`.

2. **Una acción compuesta.** `acciones/preparar-python/action.yml`:

    ```yaml
    name: Preparar Python
    description: Instala Python con caché y las dependencias de un directorio
    inputs:
      directorio:
        default: "."
      python:
        default: "3.13"
    runs:
      using: composite
      steps:
        - uses: actions/setup-python@v6
          with:
            python-version: ${{ inputs.python }}
            cache: pip
            cache-dependency-path: ${{ inputs.directorio }}/requirements*.txt
        - shell: bash
          working-directory: ${{ inputs.directorio }}
          run: pip install --require-hashes -r requirements.txt && pip install -r requirements-dev.txt
    ```

3. **Un flujo reutilizable.** `.github/workflows/python.yml` con `on: workflow_call` y entradas `directorio`, `python` y `cobertura-minima`, que use la acción compuesta y ejecute las pruebas unitarias con cobertura (modelo en la [teoría](/ud03-pipelines/ud03-teoria/#5-plantillas-código-de-integración-reutilizable)). Añade una **salida** `cobertura` con el porcentaje obtenido.

4. **Versionarlas.** `git tag v1.0.0 && git tag v1 && git push --tags`. La etiqueta `v1` se moverá a cada versión compatible.

5. **Usarlas desde MiTienda.** Sustituye el trabajo `unitarias` por:

    ```yaml
      unitarias:
        uses: <org>/plantillas-ci/.github/workflows/python.yml@v1
        with:
          directorio: api
          cobertura-minima: 80
    ```

6. **Idempotencia.** Comprueba con hechos que el pipeline es idempotente:
    - Pulsa **Re-run all jobs** sobre el mismo *commit*: mismo resultado.
    - Construye la imagen dos veces con `--no-cache` y compara los *digests* de las capas de dependencias (`docker history`). ¿Cambian? ¿Por qué? (Pista: fechas dentro de la imagen.)
    - Añade `SOURCE_DATE_EPOCH: ${{ github.event.head_commit.timestamp }}`… ¿mejora? Documenta el resultado.

7. **Un cambio incompatible.** Cambia el nombre de una entrada en la plantilla y publícalo como `v2.0.0`. MiTienda, que usa `@v1`, sigue funcionando. Actualízala después a `@v2` en un PR.

{{% /steps %}}

#### Comprobación

- [ ] MiTienda usa el flujo reutilizable `@v1` y su pipeline sigue en verde.
- [ ] La plantilla devuelve la cobertura como salida y MiTienda la muestra en el resumen.
- [ ] Publicar `v2` no rompe a quien usa `v1`.

#### Errores habituales

- **`workflow was not found`.** El repositorio de plantillas debe ser público (o permitir el acceso desde **Settings → Actions → Access**) y la ruta incluye `.github/workflows/`.
- **Los secretos no llegan a la plantilla.** Hay que pasarlos con `secrets:` o `secrets: inherit`.

---

## Práctica 3.5 · Crear servicios por línea de órdenes y API

{{< practica num="3.5" tipo="Guiada" duracion="2 h" nivel="2" ra="RA2: a" entorno="GitHub CLI · API REST · GitHub Actions" entrega="no" >}}

#### Objetivo

Crear de forma automatizada un servicio nuevo (repositorio, reglas, entornos, secretos, tablero) con la línea de órdenes, la API REST y un flujo de trabajo.

#### Desarrollo

{{% steps %}}

1. **Repositorio plantilla.** Marca `mitienda` como plantilla (**Settings → Template repository**) o crea uno más limpio, `plantilla-servicio`, con el esqueleto: `api/`, `ci.yml` que usa `plantillas-ci@v1`, `.pre-commit-config.yaml`, `README.md`.

2. **A mano con `gh`.** Crea un servicio nuevo:

    ```bash
    gh repo create <org>/catalogo --template <org>/plantilla-servicio --public --clone
    cd catalogo
    gh label create historia --color 0E8A16
    gh secret set SEMGREP_APP_TOKEN --body "no-usar-en-produccion"
    ```

3. **Con la API REST.** Lo que `gh` no tiene como orden propia se hace con `gh api`:

    ```bash
    # Entornos
    gh api -X PUT repos/<org>/catalogo/environments/revision
    gh api -X PUT repos/<org>/catalogo/environments/produccion --input - <<'EOF'
    { "deployment_branch_policy": { "protected_branches": true, "custom_branch_policies": false } }
    EOF

    # Ruleset de main
    gh api -X POST repos/<org>/catalogo/rulesets --input - <<'EOF'
    {
      "name": "proteger-main",
      "target": "branch",
      "enforcement": "active",
      "conditions": { "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] } },
      "rules": [
        { "type": "deletion" },
        { "type": "non_fast_forward" },
        { "type": "pull_request", "parameters": {
            "required_approving_review_count": 1,
            "dismiss_stale_reviews_on_push": true,
            "require_code_owner_review": false,
            "require_last_push_approval": false,
            "required_review_thread_resolution": true } }
      ]
    }
    EOF
    gh api repos/<org>/catalogo/rulesets --jq '.[].name'
    ```

4. **Idempotente.** Vuelve a ejecutar el bloque del ruleset: crea **otro** igual. Escribe un script `crear-servicio.sh` que **compruebe antes** si existe (por nombre) y lo actualice con `PUT` en lugar de duplicarlo. Ejecútalo tres veces: debe quedar un solo ruleset.

5. **El automatismo.** En el repositorio de la organización `plataforma`, crea un flujo `nuevo-servicio.yml` con `workflow_dispatch` y una entrada `nombre`, que ejecute `crear-servicio.sh` con un token de la **GitHub App** de la práctica 1.3 (con permisos de administración de repositorios) y deje en el resumen el enlace al repositorio creado.

6. Borra los repositorios de prueba con `gh repo delete <org>/catalogo --yes` (necesita el permiso `delete_repo`: `gh auth refresh -s delete_repo`).

{{% /steps %}}

#### Comprobación

- [ ] El servicio creado por el flujo tiene sus entornos, su ruleset y sus etiquetas.
- [ ] Ejecutar `crear-servicio.sh` varias veces no duplica nada.
- [ ] El flujo no usa ningún token personal.

---

## Práctica 3.6 · Reto: cinco pipelines rotos

{{< practica num="3.6" tipo="Reto" duracion="1 h" nivel="3" ra="RA2: g" entorno="GitHub Actions · actionlint" entrega="Informe de diagnóstico en ud03/p3.6.md" >}}

#### Enunciado

La profesora te da acceso a un repositorio con cinco ramas, `roto-1` a `roto-5`, cada una con un pipeline que falla por un motivo distinto: uno de **ejecución**, uno de **calidad**, uno de **seguridad**, uno de **rendimiento** (supera el tiempo límite) y uno **intermitente**. Para cada rama:

1. Localiza el primer error y clasifícalo.
2. Reprodúcelo (en local, con `act` o con el registro de depuración activado).
3. Corrígelo en un PR que explique la causa.
4. Indica qué comprobación habría evitado que llegara a la rama.

Si no dispones del repositorio de la profesora, crea tú los cinco casos para tu pareja y resolved los del otro.

---

## Tarea del proyecto · El pipeline de MiTienda

{{< practica etiqueta="Proyecto" num="UD03" tipo="Proyecto" duracion="0,5 h" nivel="2" ra="RA2: f, g, h" entorno="GitHub Actions" entrega="Enlace a una ejecución en verde" >}}

`ci.yml` de MiTienda debe tener: `estatico` → `unitarias` (plantilla `@v1`, matriz de Python) → `integracion` (servicios reales y simulado) → `imagenes` (caché de capas y Trivy), con `permissions` mínimos, `concurrency`, informes como artefactos y un resumen con la cobertura. Debe durar **menos de 5 minutos** con la caché caliente.
