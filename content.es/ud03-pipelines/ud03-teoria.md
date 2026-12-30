---
title: "UD03 · Teoría"
weight: 1
bookToc: true
---

# UD03 · Pipelines de integración continua

## Resumen del tema

Un **pipeline** de integración continua es un programa que se ejecuta cada vez que cambia el código: descarga el repositorio, prepara el entorno, valida, prueba y construye. Como cualquier programa, puede ser lento, frágil, inseguro o imposible de mantener. En esta unidad aprendes a escribirlo bien: con trabajos que dependen unos de otros, servicios reales para las pruebas de integración, caché, matrices, **plantillas reutilizables** que todos los repositorios comparten, creación automatizada de servicios y un método para **diagnosticar** cuando falla.

{{< ra "RA2:a,f,g,h" >}}

> [!TIP]
> **Desde cero.** Un pipeline es una **cadena de montaje**: cada puesto (trabajo) hace una tarea, algunos en paralelo y otros esperando al anterior. Si un puesto encuentra un defecto, la cadena se para y suena una alarma. Las **plantillas** son los moldes que comparten todas las fábricas del grupo.

### Objetivos de aprendizaje

- Escribir flujos de GitHub Actions con eventos, trabajos, pasos, contextos y expresiones.
- Verificar la integración con dependencias externas usando contenedores de servicio.
- Acelerar el pipeline con caché, paralelismo y matrices, y guardar artefactos.
- Extraer plantillas reutilizables y verificar su idempotencia.
- Crear servicios de forma automatizada con línea de órdenes, API y automatismos.
- Diagnosticar y resolver fallos de ejecución, calidad, seguridad y rendimiento.

---

## 1. Herramientas de integración continua

| Herramienta | Dónde se define el pipeline | Dónde se ejecuta | Observaciones |
|---|---|---|---|
| **GitHub Actions** | `.github/workflows/*.yml` | Ejecutores de GitHub o autoalojados | Integrado con GitHub; gratuito en repositorios públicos. **Lo usamos** |
| **GitLab CI/CD** | `.gitlab-ci.yml` | *Runners* de GitLab o propios | Muy completo; se puede instalar en casa |
| **Forgejo / Gitea Actions** | `.forgejo/workflows/` o `.gitea/workflows/` | *Runner* propio | Sintaxis casi idéntica a GitHub Actions; 100 % autoalojado |
| **Jenkins** | `Jenkinsfile` (Groovy) | Servidor Jenkins y agentes | El clásico; miles de *plugins* |
| **Tekton**, **Argo Workflows** | Recursos de Kubernetes | Pods en un clúster | Nativos de Kubernetes |

Los conceptos son los mismos en todas: **disparadores**, **etapas o trabajos**, **pasos**, **ejecutores**, **variables y secretos**, **artefactos** y **caché**.

## 2. GitHub Actions a fondo

### 2.1 Estructura

```yaml
name: ci                                  # nombre del flujo
on:                                       # eventos que lo disparan
  pull_request:
  push:
    branches: [main]
    paths-ignore: ["docs/**"]
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
env:                                      # variables para todo el flujo
  PYTHON: "3.13"
jobs:
  unitarias:                              # identificador del trabajo
    name: pruebas unitarias
    runs-on: ubuntu-latest                # ejecutor
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v5         # una acción
      - uses: actions/setup-python@v6
        with:
          python-version: ${{ env.PYTHON }}
      - name: Pruebas
        run: pytest                       # una orden de shell
        working-directory: api
  imagenes:
    needs: unitarias                      # espera a que termine bien
    if: github.event_name == 'push'       # solo en main
    runs-on: ubuntu-latest
    steps:
      - run: echo "construyendo…"
```

| Concepto | Qué es |
|---|---|
| **Evento** (`on`) | `push`, `pull_request`, `schedule`, `workflow_dispatch` (a mano), `workflow_call` (desde otro flujo), `release`, `issues`, `merge_group`… con filtros de ramas y rutas |
| **Trabajo** (`jobs`) | Se ejecuta en un ejecutor limpio. Los trabajos van **en paralelo** salvo que se encadenen con `needs` |
| **Paso** (`steps`) | `uses:` (una acción) o `run:` (una orden). Comparten disco dentro del trabajo |
| **Contextos** | `github` (evento, rama, *commit*), `env`, `vars`, `secrets`, `matrix`, `steps`, `needs`, `runner` |
| **Expresiones** | `${{ … }}` con funciones `contains()`, `startsWith()`, `success()`, `failure()`, `always()`, `hashFiles()` |
| **Salidas** | Un paso escribe `echo "clave=valor" >> "$GITHUB_OUTPUT"`; otro lo lee con `steps.<id>.outputs.clave` o `needs.<trabajo>.outputs.clave` |
| **Resumen** | `$GITHUB_STEP_SUMMARY` admite Markdown que aparece en la página de la ejecución |

### 2.2 Seguridad del propio pipeline

- `permissions:` mínimos en cada flujo y trabajo.
- **Nunca** meter datos del evento directamente en `run:`: `run: echo "${{ github.event.pull_request.title }}"` permite **inyección de órdenes** con un título malicioso. Se pasa por una variable de entorno:

    ```yaml
    - env:
        TITULO: ${{ github.event.pull_request.title }}
      run: echo "$TITULO"
    ```

- Los PR desde **bifurcaciones** no reciben secretos (correcto). No uses `pull_request_target` con código del PR salvo que sepas exactamente lo que haces.
- Fijar acciones de terceros por *hash* y revisar sus actualizaciones.

## 3. Dependencias externas: contenedores de servicio

Las pruebas de integración necesitan PostgreSQL y Redis **de verdad**. GitHub Actions puede arrancarlos como **contenedores de servicio** junto al trabajo:

```yaml
  integracion:
    runs-on: ubuntu-latest
    services:
      db:
        image: postgres:17-alpine
        env:
          POSTGRES_PASSWORD: solo-para-pruebas
        ports: ["5432:5432"]
        options: >-
          --health-cmd "pg_isready" --health-interval 5s --health-retries 10
    steps:
      - run: pytest -m integracion
        env:
          DB_HOST: localhost
```

{{< ilustra id="ud03-servicios" alt="El trabajo de pruebas levanta un contenedor con la base de datos, espera a que esté lista, ejecuta las pruebas contra ella y al terminar lo borra todo." pie="Una base de datos de usar y tirar para cada ejecución." >}}

Verificar la integración con dependencias externas **en la compilación** incluye además:

- Que las **versiones** de los servicios de prueba coinciden con las de producción (`postgres:17`, no `postgres:latest`).
- Que la **configuración** que espera la aplicación (variables, puertos, esquema de la base de datos) es la que se le da: si falta una variable, la prueba debe fallar con un mensaje claro.
- Que las **API de terceros** se simulan (con *mocks* o servidores de prueba como WireMock) para que la CI no dependa de servicios ajenos, y se prueban de verdad en un trabajo aparte, programado.
- Que el `Dockerfile` construye con las **mismas dependencias** que se han probado.

## 4. Rendimiento: caché, paralelismo, matrices y artefactos

Un pipeline lento se ejecuta menos y se espera menos: objetivo, **menos de 10 minutos**, idealmente menos de 5.

| Técnica | Cómo | Ahorro típico |
|---|---|---|
| **Caché de dependencias** | `actions/setup-python` con `cache: pip`, o `actions/cache` con una clave basada en `hashFiles('**/requirements.txt')` | Minutos de descarga |
| **Caché de capas de Docker** | `docker/build-push-action` con `cache-from/to: type=gha` | Reconstrucciones casi instantáneas |
| **Paralelismo** | Trabajos sin `needs` entre ellos | Suma → máximo |
| **Matrices** | `strategy.matrix` para probar varias versiones o servicios | Una definición, muchas ejecuciones |
| **Fallar rápido** | Lo barato primero (`estatico` antes que `integracion`) | No gastar en lo que ya ha fallado |
| **Filtrar** | `paths`, `paths-ignore`, `concurrency` con `cancel-in-progress` | No ejecutar lo innecesario |
| **Artefactos** | `actions/upload-artifact` para pasar ficheros entre trabajos o guardar informes, con `retention-days` | — |

{{< ilustra id="ud03-paralelo" alt="En serie, cuatro trabajos de dos, tres, cuatro y un minuto tardan diez. En paralelo, los tres primeros se hacen a la vez y el último espera: cinco minutos en total." pie="En paralelo se tarda lo que tarde el más lento, más lo que tenga que esperar." >}}

## 5. Plantillas: código de integración reutilizable

Si cada repositorio copia su pipeline, en un año habrá veinte versiones distintas del mismo flujo. Las plantillas lo evitan:

| Tipo | Qué es | Se usa con |
|---|---|---|
| **Flujo reutilizable** | Un flujo completo con `on: workflow_call`, `inputs`, `secrets` y `outputs` | `jobs.<id>.uses: org/plantillas/.github/workflows/python.yml@v1` |
| **Acción compuesta** | Varios pasos empaquetados en un `action.yml` | `steps: - uses: org/plantillas/acciones/preparar-python@v1` |
| **Plantilla de flujo de la organización** | Ficheros en el repositorio `.github` de la organización | Aparecen al crear un flujo nuevo |
| **Repositorio plantilla** | Un repositorio marcado como *template* | `gh repo create --template` (UD04) |

```yaml
# org/plantillas/.github/workflows/python.yml
on:
  workflow_call:
    inputs:
      directorio:
        type: string
        default: "."
      python:
        type: string
        default: "3.13"
      cobertura-minima:
        type: number
        default: 80
jobs:
  pruebas:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: ${{ inputs.directorio }}
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v6
        with:
          python-version: ${{ inputs.python }}
      - run: pip install -r requirements.txt -r requirements-dev.txt
      - run: pytest --cov --cov-fail-under=${{ inputs.cobertura-minima }}
```

Las plantillas se **versionan** con etiquetas (`@v1`) para que un cambio en la plantilla no rompa a la vez todos los repositorios que la usan.

### 5.1 Idempotencia del código de integración

Un pipeline o una plantilla son **idempotentes** si ejecutarlos dos veces sobre el mismo *commit* da **el mismo resultado** y no deja efectos acumulados:

- Las mismas entradas producen el mismo artefacto (versiones fijadas, sin `latest`, sin depender de la hora).
- Crear algo que ya existe no falla ni lo duplica (comprobar antes, o usar operaciones de tipo «crear o actualizar»).
- No quedan restos de la ejecución anterior (ejecutores limpios, `docker compose down -v` en `always()`).
- Volver a ejecutar un trabajo fallido (**Re-run failed jobs**) es seguro.

## 6. Crear servicios de forma automatizada

Todo lo que se hace en la web de GitHub se puede hacer con **línea de órdenes** (`gh`) o con la **API REST**, y por tanto **automatizarlo**:

| Acción | Línea de órdenes | API REST |
|---|---|---|
| Crear un repositorio desde una plantilla | `gh repo create org/nuevo --template org/plantilla-servicio --public` | `POST /repos/{plantilla}/generate` |
| Crear un entorno | — | `PUT /repos/{repo}/environments/{nombre}` |
| Guardar un secreto | `gh secret set NOMBRE --env revision` | `PUT …/secrets/{nombre}` (cifrado con la clave pública del repositorio) |
| Crear un ruleset | — | `POST /repos/{repo}/rulesets` |
| Lanzar un flujo | `gh workflow run ci.yml -f version=1.2.0` | `POST …/actions/workflows/{id}/dispatches` |
| Crear una *issue* | `gh issue create` | `POST /repos/{repo}/issues` |

Un **automatismo** combina estas llamadas: por ejemplo, un flujo `nuevo-servicio.yml` que, con un nombre como entrada, crea el repositorio desde la plantilla, sus entornos, su ruleset y una *issue* de bienvenida. A gran escala esto se hace como código con el **proveedor de GitHub para OpenTofu**.

## 7. Diagnosticar un pipeline que falla

```mermaid
flowchart TD
    A[Falla un trabajo] --> B{¿Qué paso?}
    B --> C[Lee el error completo<br/>la primera línea roja, no la última]
    C --> D{¿Tipo de fallo?}
    D -->|Ejecución| E[sintaxis YAML, acción inexistente,<br/>permisos, tiempo agotado]
    D -->|Calidad| F[prueba o linter:<br/>reproducir en local]
    D -->|Seguridad| G[hallazgo de escáner:<br/>entender, corregir o descartar]
    D -->|Rendimiento| H[duración por paso,<br/>caché que no acierta]
    E & F & G & H --> I[Reproducir en local<br/>o con depuración activada]
    I --> J[Corregir en una rama<br/>y comprobar en verde]
```

Herramientas de diagnóstico:

- **Registros** de cada paso, con marcas de tiempo, y **anotaciones** en el PR.
- **Depuración**: volver a ejecutar con **Enable debug logging** (o la variable `ACTIONS_STEP_DEBUG=true`).
- **Reproducir en local** la misma orden, en un contenedor con la misma imagen; o con [`act`](https://github.com/nektos/act), que ejecuta flujos de GitHub Actions en Docker.
- **actionlint** para errores del propio YAML.
- **Duración por trabajo** en la vista de la ejecución y en **Insights → Actions usage metrics** para buscar los cuellos de botella.
- Si un fallo es intermitente, mirar el **historial** del flujo: ¿falla siempre la misma prueba? Es una prueba inestable.

## Resumen

- GitHub Actions: **eventos → trabajos (en paralelo o con `needs`) → pasos**; contextos, expresiones, salidas y `permissions` mínimos. Cuidado con la inyección en `run:`.
- Pruebas de integración con **contenedores de servicio** de las mismas versiones que producción.
- **Caché**, matrices, paralelismo, *fail fast* y filtros para un pipeline de menos de 10 minutos.
- **Flujos reutilizables** y **acciones compuestas** versionados; código de integración **idempotente**.
- Crear servicios con **`gh`**, la **API REST** y automatismos.
- Diagnóstico: leer el primer error, clasificar el fallo, reproducir, corregir.

## Autoevaluación

{{< quiz >}}
- q: "Dos trabajos de un flujo no tienen `needs`. ¿Cómo se ejecutan?"
  options: ["Uno detrás de otro, en orden", "En paralelo, cada uno en su ejecutor", "En el mismo ejecutor compartiendo disco", "Solo el primero"]
  answer: 1
  explain: "Sin dependencias, los trabajos se lanzan en paralelo en ejecutores distintos."
- q: "¿Por qué es peligroso `run: echo \"${{ github.event.pull_request.title }}\"`?"
  options: ["Porque es lento", "Porque un título malicioso puede inyectar órdenes en el shell", "Porque no funciona en Linux", "No es peligroso"]
  answer: 1
  explain: "La expresión se sustituye antes de ejecutar el shell; hay que pasarla por una variable de entorno."
- q: "¿Qué ventaja tiene versionar un flujo reutilizable con etiquetas (`@v1`)?"
  options: ["Ninguna", "Un cambio en la plantilla no rompe a la vez todos los repositorios que la usan", "Ejecuta más rápido", "Es obligatorio"]
  answer: 1
  explain: "Cada repositorio decide cuándo pasa a la versión nueva de la plantilla."
- q: "Vuelves a ejecutar un pipeline sobre el mismo commit y genera una imagen distinta. ¿Qué propiedad incumple?"
  options: ["La cobertura", "La idempotencia o reproducibilidad", "El paralelismo", "La concurrencia"]
  answer: 1
  explain: "Las mismas entradas deberían producir el mismo resultado; probablemente hay versiones sin fijar."
- q: "Un trabajo falla con `Error: Process completed with exit code 1` al final del registro. ¿Por dónde empiezas?"
  options: ["Por esa última línea", "Por el primer mensaje de error del paso que falla", "Volviendo a ejecutarlo hasta que pase", "Borrando la caché"]
  answer: 1
  explain: "La última línea solo dice que algo falló; la causa suele estar en el primer error del paso."
{{< /quiz >}}

## Vídeos y recursos para aprender desde cero

{{< recurso tipo="Vídeo" titulo="GitHub Actions desde cero" autor="YouTube (español)" url="https://www.youtube.com/results?search_query=github+actions+desde+cero+espa%C3%B1ol" desc="Eventos, trabajos y pasos con ejemplos." >}}
{{< recurso tipo="Docs" titulo="Sintaxis de flujos de trabajo" autor="GitHub Docs" url="https://docs.github.com/es/actions/writing-workflows/workflow-syntax-for-github-actions" desc="Referencia completa de la sintaxis." >}}
{{< recurso tipo="Docs" titulo="Reutilizar flujos de trabajo" autor="GitHub Docs" url="https://docs.github.com/es/actions/sharing-automations/reusing-workflows" desc="workflow_call, entradas, secretos y salidas." >}}
{{< recurso tipo="Docs" titulo="Fortalecimiento de seguridad para GitHub Actions" autor="GitHub Docs" url="https://docs.github.com/es/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions" desc="Inyección de órdenes, permisos y acciones de terceros." >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud03-pipelines/ud03-juego/): quiz, parejas y caza de errores.

## Referencias

- Humble, J. y Farley, D. *Continuous Delivery*. Addison-Wesley, 2010.
- GitHub Docs. *Acerca de los contenedores de servicio*.
- GitHub Docs. *API REST de GitHub*.
- actionlint: <https://github.com/rhysd/actionlint>
