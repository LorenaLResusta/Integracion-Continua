---
title: "UD04 · Prácticas"
weight: 2
bookToc: true
---

# UD04 · Prácticas

{{< ra "RA2:b,c,d,e" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [4.1 Imágenes versionadas desde Git](#práctica-41--imágenes-versionadas-desde-git) | Guiada | ●●○ | 2 | RA2: c |
| [4.2 SBOM, firma y procedencia](#práctica-42--sbom-firma-y-procedencia) | Guiada | ●●● | 2 | RA2: c |
| [4.3 Ciclo de vida de los artefactos y de los datos](#práctica-43--ciclo-de-vida-de-los-artefactos-y-de-los-datos) | Guiada | ●●○ | 2 | RA2: b |
| [4.4 Ciclo de vida de la infraestructura](#práctica-44--ciclo-de-vida-de-la-infraestructura) | Guiada | ●●○ | 2 | RA2: d |
| [4.5 Parámetros reutilizables y únicos](#práctica-45--parámetros-reutilizables-y-únicos) | Guiada | ●●○ | 2 | RA2: e |
| [4.6 Plantilla de servicio parametrizada](#práctica-46--plantilla-de-servicio-parametrizada) | Autónoma | ●●○ | 0,5 | RA2: a, e |
| [Tarea del proyecto · Los artefactos de MiTienda](#tarea-del-proyecto--los-artefactos-de-mitienda) | Proyecto | ●●○ | 0,5 | RA2: b-e |
| **Total** | | | **11 h** | |

---

## Práctica 4.1 · Imágenes versionadas desde Git

{{< practica num="4.1" tipo="Guiada" duracion="2 h" nivel="2" ra="RA2: c" entorno="Docker Buildx · metadata-action · ghcr.io" entrega="no" >}}

#### Objetivo

Definir los parámetros que integran la versión del software y su configuración en el artefacto, de forma que cada imagen se pueda relacionar con su *commit* y su versión.

#### Desarrollo

{{< ilustra id="ud04-p-version" alt="La versión y el commit de Git entran en la construcción como argumentos y quedan escritos en la etiqueta y en los metadatos de la imagen. Al revés, desde una imagen se puede llegar al commit exacto." pie="Al terminar, desde cualquier imagen tienes que poder volver a su commit." >}}

{{% steps %}}

1. **La versión entra en la imagen.** Cambia el `Dockerfile` de la API para recibir la versión y la revisión como argumentos:

    ```dockerfile
    ARG VERSION=dev
    ARG REVISION=desconocida
    LABEL org.opencontainers.image.title="mitienda-api" \
          org.opencontainers.image.version="${VERSION}" \
          org.opencontainers.image.revision="${REVISION}" \
          org.opencontainers.image.source="https://github.com/<org>/mitienda"
    ENV APP_VERSION=${VERSION}
    ```

    (Colócalo en la segunda etapa y quita el `APP_VERSION=1.0.0` fijo.)

2. **En local.**

    ```bash
    docker buildx build api/ --build-arg VERSION=1.1.0 --build-arg REVISION=$(git rev-parse HEAD) -t mitienda-api:prueba --load
    docker inspect mitienda-api:prueba --format '{{json .Config.Labels}}' | jq
    docker run --rm -d --name p -p 8000:8000 mitienda-api:prueba && sleep 2 && curl -s localhost:8000/api/info; docker rm -f p
    ```

2. **El flujo de publicación.** Sustituye `publicar.yml` por esta versión:

    {{< descarga "recursos/mitienda/flujos/publicar.yml" >}}

    Fíjate en cómo `metadata-action` decide las etiquetas: en un *push* a `main` → `sha-xxxxxxx` y `main`; en una etiqueta `v1.1.0` → `1.1.0` y `1.1`.

3. **Publica una versión.** Fusiona el PR (se publican `sha-…` y `main`) y después:

    ```bash
    git switch main && git pull
    git tag -s v1.1.0 -m "1.1.0" && git push origin v1.1.0
    gh run watch
    ```

4. **Inspecciona el resultado.**

    ```bash
    docker buildx imagetools inspect ghcr.io/<org>/mitienda-api:1.1.0
    ```

    Comprueba las dos plataformas (`linux/amd64`, `linux/arm64`), el *digest* del índice y que `1.1.0`, `1.1` y `sha-…` apuntan al **mismo *digest***.

5. **Trazabilidad.** A partir de una imagen en marcha, llega al *commit*: `docker inspect` → `org.opencontainers.image.revision` → `git show <revision>`.

{{% /steps %}}

#### Comprobación

- [ ] `/api/info` devuelve la versión con la que se construyó la imagen.
- [ ] La etiqueta `v1.1.0` de Git produce las etiquetas `1.1.0` y `1.1` en el registro, con el mismo *digest*.
- [ ] La imagen es multiarquitectura.

---

## Práctica 4.2 · SBOM, firma y procedencia

{{< practica num="4.2" tipo="Guiada" duracion="2 h" nivel="3" ra="RA2: c" entorno="BuildKit · cosign · GitHub attestations · Trivy" entrega="no" >}}

#### Objetivo

Documentar qué contiene cada imagen y demostrar quién y cómo la construyó, verificándolo antes de usarla.

#### Desarrollo

{{% steps %}}

1. **El SBOM adjunto.** El flujo publica el SBOM con `sbom: true`. Consúltalo:

    ```bash
    docker buildx imagetools inspect ghcr.io/<org>/mitienda-api:1.1.0 --format '{{ json (index .SBOM "linux/amd64").SPDX.packages }}' | jq -r '.[].name' | head -20
    ```

2. **Analizar a partir del SBOM.** Trivy puede buscar vulnerabilidades en un SBOM sin descargar la imagen:

    ```bash
    trivy image --format cyclonedx -o sbom.json ghcr.io/<org>/mitienda-api:1.1.0
    trivy sbom sbom.json --severity HIGH,CRITICAL
    ```

3. **Verificar la firma.** Instala cosign y comprueba que la imagen la firmó **tu flujo**:

    ```bash
    cosign verify ghcr.io/<org>/mitienda-api:1.1.0 \
      --certificate-identity-regexp "^https://github.com/<org>/mitienda/.github/workflows/publicar.yml@" \
      --certificate-oidc-issuer https://token.actions.githubusercontent.com | jq '.[0].optional'
    ```

    Prueba con otro repositorio en el patrón: la verificación debe fallar.

4. **Verificar la procedencia.**

    ```bash
    gh attestation verify oci://ghcr.io/<org>/mitienda-api:1.1.0 --owner <org>
    ```

    ¿Qué *commit*, qué flujo y qué evento la construyeron?

5. **Una imagen falsificada.** Construye en local una imagen con la misma etiqueta y súbela con tu usuario (`docker push`). La verificación de firma falla: ningún flujo de confianza la firmó. Bórrala después desde **Packages**.

{{% /steps %}}

#### Comprobación

- [ ] Has listado los paquetes del SBOM y analizado sus vulnerabilidades.
- [ ] `cosign verify` y `gh attestation verify` pasan con la imagen buena y fallan con la falsificada.

---

## Práctica 4.3 · Ciclo de vida de los artefactos y de los datos

{{< practica num="4.3" tipo="Guiada" duracion="2 h" nivel="2" ra="RA2: b" entorno="API de paquetes de GitHub · Alembic · PostgreSQL" entrega="no" >}}

#### Objetivo

Definir y aplicar los parámetros del ciclo de vida de los artefactos y de los datos de la aplicación: retención, limpieza y migraciones versionadas.

#### Desarrollo

{{% steps %}}

1. **Inventario de versiones.**

    ```bash
    gh api "orgs/<org>/packages/container/mitienda-api/versions" --paginate \
      --jq '.[] | [.id, .created_at, (.metadata.container.tags | join(","))] | @tsv' | head
    ```

2. **La política, como parámetros.** Crea `parametros/retencion.yml`:

    ```yaml
    imagenes:
      conservar_versiones: true        # etiquetas X.Y.Z
      sha_dias: 90
      sha_minimo: 20
      sin_etiqueta: borrar
    artefactos_ci_dias: 14
    copias_repositorio_dias: 30
    ```

3. **El flujo de limpieza.** Crea `.github/workflows/limpieza.yml`, programado cada domingo, que lea esos parámetros y borre las versiones que no cumplen la política. Empieza en **modo simulación** (solo lista lo que borraría):

    ```yaml
    name: limpieza
    on:
      schedule: [{cron: "0 5 * * 0"}]
      workflow_dispatch:
        inputs:
          simular: {type: boolean, default: true}
    permissions:
      packages: write
    jobs:
      imagenes:
        runs-on: ubuntu-latest
        steps:
          - uses: actions/checkout@v5
          - env:
              GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
              SIMULAR: ${{ inputs.simular || 'true' }}
            run: |
              DIAS=$(yq '.imagenes.sha_dias' parametros/retencion.yml)
              LIMITE=$(date -d "-$DIAS days" +%FT%TZ)
              for svc in api web; do
                gh api "orgs/${{ github.repository_owner }}/packages/container/mitienda-$svc/versions" --paginate \
                  --jq ".[] | select((.metadata.container.tags | map(test(\"^[0-9]+\\\\.[0-9]+\\\\.[0-9]+$\")) | any | not) and .created_at < \"$LIMITE\") | .id" |
                while read -r id; do
                  echo "Borrar mitienda-$svc versión $id"
                  [ "$SIMULAR" = "true" ] || gh api -X DELETE "orgs/${{ github.repository_owner }}/packages/container/mitienda-$svc/versions/$id"
                done
              done
    ```

    > [!NOTE]
    > Esta versión aplica el límite de días. Completa tú la regla del mínimo de 20 imágenes `sha-*` (ordena por fecha y salta las 20 primeras).

4. **Retención de artefactos de la CI.** Revisa que todos los `upload-artifact` tienen `retention-days` igual al parámetro, y ajusta el valor por defecto del repositorio en **Settings → Actions → General → Artifact and log retention**.

5. **Migraciones versionadas.** Añade Alembic a la API para que el esquema evolucione con la aplicación:

    ```bash
    cd api && pip install alembic && alembic init migraciones
    ```

    Configura `sqlalchemy.url` a partir de las variables de entorno en `migraciones/env.py` y crea dos migraciones: la inicial (tabla `producto` de `init.sql`) y una que añade la columna `descripcion` con un valor por defecto. Aplícalas en la base de datos de integración:

    ```bash
    alembic upgrade head && alembic current && alembic history
    ```

6. **En la CI.** El trabajo `integracion` ejecuta `alembic upgrade head` en lugar de cargar `init.sql`, y otro paso comprueba que `alembic downgrade -1 && alembic upgrade head` funciona (la migración se puede deshacer).

{{% /steps %}}

#### Comprobación

- [ ] La simulación lista solo versiones `sha-*` antiguas y nunca una `X.Y.Z`.
- [ ] Las migraciones se aplican y se deshacen en la CI.
- [ ] Los parámetros de retención están en un único fichero y los usan los flujos.

---

## Práctica 4.4 · Ciclo de vida de la infraestructura

{{< practica num="4.4" tipo="Guiada" duracion="2 h" nivel="2" ra="RA2: d" entorno="cloud-init · ShellCheck · bats · GitHub Releases" entrega="no" >}}

#### Objetivo

Definir y validar en la CI los parámetros del ciclo de vida de la infraestructura que acompaña a la aplicación: imagen de contenedor base, máquina virtual, *scripts* y binarios.

#### Desarrollo

{{% steps %}}

1. **Imagen base como parámetro.** En lugar de escribir `python:3.13-slim` en el `Dockerfile`, recíbela como argumento y fíjala por *digest* en un fichero de parámetros:

    ```dockerfile
    ARG IMAGEN_BASE=python:3.13-slim
    FROM ${IMAGEN_BASE} AS deps
    ```

    ```yaml
    # parametros/infraestructura.yml
    imagen_base_python: "python:3.13-slim@sha256:<digest>"
    vm:
      sistema: debian-13
      cpu: 2
      memoria_mb: 2048
      disco_gb: 20
    entornos_efimeros_horas: 48
    ```

    Dependabot actualiza el *digest* con un PR que pasa por toda la CI.

2. **Máquina virtual reproducible con cloud-init.** Crea `infra/cloud-init.yml` que deje un servidor Debian listo para MiTienda (usuario `devops` con tu clave, Docker desde el repositorio oficial, cortafuegos). Valídalo en la CI:

    ```bash
    sudo apt install -y cloud-init
    cloud-init schema --config-file infra/cloud-init.yml
    ```

    Pruébalo en local con una VM de Debian *genericcloud* y un disco `seed` (`cloud-localds`), o en el Learner Lab como *user data*. Para una versión nueva **no se modifica** el servidor: se crea otro con el `cloud-init` nuevo y se destruye el viejo.

3. ***Scripts* probados.** Los *scripts* de operación (`copiar.sh` de la UD01, un `migrar.sh`) se validan con ShellCheck y se prueban con **bats**:

    ```bash
    sudo apt install -y bats
    cat > tests/copiar.bats <<'EOF'
    @test "falla sin repositorio" {
      run ./scripts/copiar.sh
      [ "$status" -ne 0 ]
    }
    EOF
    bats tests/
    ```

4. **Un binario con su ciclo de vida.** MiTienda tiene una pequeña herramienta de línea de órdenes (`mitienda-cli`, un *script* de Python empaquetado con `zipapp`). Crea un flujo que, con cada etiqueta `v*`, la construya, calcule su *checksum*, la publique en una *release* y marque como **pre-release** las versiones `-rc`:

    ```bash
    python -m zipapp cli/ -o mitienda-cli.pyz -p "/usr/bin/env python3"
    sha256sum mitienda-cli.pyz > SHA256SUMS
    gh release create "$GITHUB_REF_NAME" mitienda-cli.pyz SHA256SUMS --generate-notes
    ```

5. **Retirar.** Documenta en `docs/ciclo-de-vida.md`, para cada tipo (contenedor, VM, *script*, binario): cómo se crea, cómo se versiona, cómo se actualiza y cómo se retira.

{{% /steps %}}

#### Comprobación

- [ ] La imagen base está fijada por *digest* en un único fichero de parámetros.
- [ ] `cloud-init schema` pasa en la CI.
- [ ] Los *scripts* pasan ShellCheck y bats.
- [ ] La *release* incluye el binario y su *checksum*.

---

## Práctica 4.5 · Parámetros reutilizables y únicos

{{< practica num="4.5" tipo="Guiada" duracion="2 h" nivel="2" ra="RA2: e" entorno="JSON Schema · check-jsonschema · Python" entrega="no" >}}

#### Objetivo

Definir parámetros reutilizables (nombre, región, recursos, permisos) en un único fichero y comprobar automáticamente su validez y su unicidad.

#### Desarrollo

{{% steps %}}

1. **Los ficheros.** Crea `parametros/` con:

    {{< descarga "recursos/mitienda/parametros/servicios.yml" >}}
    {{< descarga "recursos/mitienda/parametros/esquema.json" >}}
    {{< descarga "recursos/mitienda/parametros/comprobar_unicidad.py" >}}

2. **Validar el esquema.**

    ```bash
    pipx install check-jsonschema
    check-jsonschema --schemafile parametros/esquema.json parametros/servicios.yml
    ```

    Introduce errores uno a uno y lee el mensaje: un nombre con mayúsculas, una región `usa`, una talla `xl`, un entorno repetido, un campo de más.

3. **Validar la unicidad.**

    ```bash
    python3 parametros/comprobar_unicidad.py parametros/servicios.yml
    ```

    Añade un tercer servicio llamado `mitienda`: debe fallar. ¿Por qué el esquema JSON **no** puede detectar este error por sí solo?

4. **En la CI.** Añade un trabajo `parametros` que ejecute las dos comprobaciones en cada PR que toque `parametros/`. El formato `::error file=…::` del script hace que el error aparezca **anotado** en el fichero del PR.

5. **Dos PR a la vez.** Tú y tu pareja añadís, cada uno en su rama, un servicio `pagos`. Git no da conflicto si lo añadís en sitios distintos del fichero. El primer PR se fusiona; el segundo, tras actualizarse con `main` (obligatorio por el ruleset), falla la comprobación de unicidad.

6. **Reutilizar los parámetros.** Haz que el flujo `publicar.yml` lea la talla del servicio para fijar los límites del contenedor en la prueba de humo, en lugar de escribirlos a mano:

    ```bash
    TALLA=$(yq '.servicios[] | select(.nombre == "mitienda") | .talla' parametros/servicios.yml)
    ```

{{% /steps %}}

#### Comprobación

- [ ] Cada tipo de error del paso 2 produce un mensaje claro.
- [ ] El segundo PR con el servicio repetido queda bloqueado con la anotación en el fichero.
- [ ] Al menos un flujo lee sus valores de `parametros/`.

---

## Práctica 4.6 · Plantilla de servicio parametrizada

{{< practica num="4.6" tipo="Autónoma" duracion="0,5 h" nivel="2" ra="RA2: a, e" entorno="Copier" entrega="Repositorio plantilla-servicio + captura" >}}

#### Enunciado

Convierte `plantilla-servicio` (práctica 3.5) en una plantilla **parametrizada** con [Copier](https://copier.readthedocs.io/): al generar un servicio nuevo, pregunta el nombre, la región, la talla y el equipo propietario, **valida** cada respuesta con las mismas reglas que `esquema.json` y escribe los valores en el `README`, en el `Dockerfile` y en `parametros/servicios.yml`. Genera un servicio de prueba con `copier copy` y comprueba que su CI pasa.

---

## Tarea del proyecto · Los artefactos de MiTienda

{{< practica etiqueta="Proyecto" num="UD04" tipo="Proyecto" duracion="0,5 h" nivel="2" ra="RA2: b, c, d, e" entorno="GitHub" entrega="Enlace a la release v1.1.0" >}}

MiTienda debe tener: imágenes multiarquitectura etiquetadas desde Git, con SBOM, procedencia y firma verificables; el flujo de limpieza en modo real; migraciones versionadas aplicadas en la CI; `parametros/` con servicios, retención e infraestructura validados en cada PR; y `docs/ciclo-de-vida.md`.
