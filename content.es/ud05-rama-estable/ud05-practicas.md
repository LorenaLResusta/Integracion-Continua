---
title: "UD05 · Prácticas"
weight: 2
bookToc: true
---

# UD05 · Prácticas

{{< ra "RA2:i,j" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [5.1 Commits convencionales y cola de fusión](#práctica-51--commits-convencionales-y-cola-de-fusión) | Guiada | ●●○ | 1,5 | RA2: i |
| [5.2 Conflictos en equipo](#práctica-52--conflictos-en-equipo) | Guiada | ●●○ | 1,5 | RA2: i |
| [5.3 Versiones automáticas y cierre de incidencias](#práctica-53--versiones-automáticas-y-cierre-de-incidencias) | Guiada | ●●○ | 1 | RA2: j |
| [Tarea del proyecto · De la issue a la release](#tarea-del-proyecto--de-la-issue-a-la-release) | Proyecto | ●●○ | 0,5 | RA2: i, j |
| **Total** | | | **4,5 h** | |

---

## Práctica 5.1 · Commits convencionales y cola de fusión

{{< practica num="5.1" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA2: i" entorno="GitHub rulesets · merge queue · GitHub Actions" entrega="no" >}}

#### Objetivo

Publicar el código validado en la rama estable mediante una cola de fusión, con títulos de PR convencionales comprobados por la CI.

#### Desarrollo

{{% steps %}}

1. **Validar el título del PR.** Crea `.github/workflows/titulo-pr.yml`:

    ```yaml
    name: titulo-pr
    on:
      pull_request:
        types: [opened, edited, synchronize, reopened]
    permissions:
      contents: read
    jobs:
      convencional:
        name: título convencional
        runs-on: ubuntu-latest
        steps:
          - env:
              TITULO: ${{ github.event.pull_request.title }}
            run: |
              if [[ ! "$TITULO" =~ ^(feat|fix|docs|test|ci|chore|refactor|perf|build|style)(\([a-z0-9-]+\))?!?:\ .{5,} ]]; then
                echo "::error::El título «$TITULO» no sigue Conventional Commits (p. ej. «feat(api): añadir categorías»)"
                exit 1
              fi
    ```

    Hazlo obligatorio y configura el repositorio para que solo permita **Squash merging** con **Default to pull request title** (**Settings → General → Pull Requests**).

2. **Plantilla de PR.** `.github/pull_request_template.md`:

    ```markdown
    ## Qué cambia
    ## Cómo se ha probado
    ## Incidencia
    Closes #
    ```

3. **Activar la cola de fusión.** En el ruleset de `main`: **Require merge queue** (método *Squash*, tamaño máximo del grupo 5). Añade `merge_group:` como evento en `ci.yml` (ya está en el [pipeline de referencia](/guia/proyecto-mitienda/)) para que las comprobaciones obligatorias se ejecuten en la cola.

    > [!NOTE]
    > La cola de fusión está disponible en repositorios **públicos de organizaciones**. Si tu repositorio es personal, muévelo a tu organización.

4. **Tres PR a la vez.** Entre la pareja, preparad tres PR pequeños y aprobados (por ejemplo, tres endpoints nuevos en ficheros distintos). Pulsad **Merge when ready** en los tres. Observad en **Branches → main → Merge queue** cómo se prueban combinados y se fusionan en orden.

5. **Un conflicto semántico.** Un PR renombra la función `conexion_db` a `abrir_conexion` en todo `app.py`; otro, a la vez, añade un endpoint nuevo que usa `conexion_db`. Git no da conflicto. Ponedlos en la cola: el segundo **falla** en el grupo combinado y sale de la cola. Corregidlo y volvedlo a encolar.

{{% /steps %}}

#### Comprobación

- [ ] Un PR con el título «arreglos varios» queda bloqueado.
- [ ] La cola fusiona varios PR seguidos sin que nadie pulse *Update branch*.
- [ ] El conflicto semántico se detecta en la cola y no llega a `main`.

---

## Práctica 5.2 · Conflictos en equipo

{{< practica num="5.2" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA2: i" entorno="Git · GitHub" entrega="no" >}}

#### Objetivo

Resolver conflictos reales en ficheros de código, configuración y parámetros, y volver a validar antes de integrar.

#### Desarrollo

{{% steps %}}

1. **Tres conflictos preparados.** Cada miembro de la pareja hace, en su rama y a la vez:
    - Cambia el puerto publicado de la web en `compose.yaml` (uno a 8081, otro a 8090).
    - Añade un producto distinto al final de `db/init.sql`.
    - Cambia la talla de `mitienda` en `parametros/servicios.yml` (uno a `l`, otro a `s`).

2. **El primero entra.** Uno fusiona por la cola. El otro ve **This branch has conflicts**.

3. **Resolver con criterio.**

    ```bash
    git fetch origin && git rebase origin/main
    git status                      # ficheros en conflicto
    git diff --name-only --diff-filter=U
    ```

    - En `init.sql`, los dos productos deben quedarse (es una **unión**).
    - En `compose.yaml` y `servicios.yml` hay que **decidir**: habladlo y anotad la decisión en el PR.
    - Comprueba que todo sigue siendo válido **antes** de continuar:

    ```bash
    docker compose config -q && check-jsonschema --schemafile parametros/esquema.json parametros/servicios.yml
    git add -A && git rebase --continue && git push --force-with-lease
    ```

4. **El editor de conflictos de GitHub.** Repite con un conflicto sencillo y resuélvelo desde la web (**Resolve conflicts**). ¿Qué ventajas e inconvenientes tiene frente a hacerlo en local?

5. **Registro.** En la descripción del PR, apartado «Conflictos», explica qué se decidió y por qué.

{{% /steps %}}

#### Comprobación

- [ ] Los tres conflictos están resueltos con la decisión documentada.
- [ ] La CI vuelve a pasar tras la resolución y el PR entra por la cola.

---

## Práctica 5.3 · Versiones automáticas y cierre de incidencias

{{< practica num="5.3" tipo="Guiada" duracion="1 h" nivel="2" ra="RA2: j" entorno="release-please · GitHub Issues y Projects" entrega="no" >}}

#### Objetivo

Generar versiones y notas de versión a partir de los *commits* y cerrar automáticamente las incidencias resueltas.

#### Desarrollo

{{% steps %}}

1. **release-please.** Crea `.github/workflows/version.yml`:

    ```yaml
    name: version
    on:
      push:
        branches: [main]
    permissions:
      contents: write
      pull-requests: write
    jobs:
      release-please:
        runs-on: ubuntu-latest
        steps:
          - uses: googleapis/release-please-action@v4
            with:
              release-type: simple
    ```

    Tras el siguiente `feat:` o `fix:` en `main`, release-please abre un **PR de versión** con el `CHANGELOG.md` y la versión siguiente. Al fusionarlo, crea la etiqueta y la *release*.

    > [!WARNING]
    > Las etiquetas que crea un flujo con `GITHUB_TOKEN` **no disparan otros flujos** (para evitar bucles). Para que la etiqueta lance `publicar.yml`, usa el token de la GitHub App de la práctica 1.3 en release-please.

2. **De la incidencia a la versión.** Crea una *issue* «Mostrar las categorías en la web», una rama `feat/categorias`, un PR titulado `feat(web): mostrar categorías` con `Closes #<n>` y fusiónalo.

3. **Comprueba la cadena completa**: la *issue* cerrada y enlazada al PR; el tablero en **Done**; el PR de versión con la entrada en el CHANGELOG; tras fusionarlo, la *release* `v1.2.0` y la imagen `1.2.0` publicada y firmada.

4. **Incidencias que no se cierran solas.** Si un PR resuelve una *issue* de **otro** repositorio, usa `Closes <org>/<repo>#<n>`. Si una *issue* se resuelve sin código, ciérrala con un comentario que explique por qué (`gh issue close <n> -c "…" -r "not planned"`).

{{% /steps %}}

#### Comprobación

- [ ] La versión se ha calculado sola a partir de los *commits*.
- [ ] El CHANGELOG enlaza cada entrada con su PR y su *commit*.
- [ ] La *issue* está cerrada y enlazada, y su tarjeta en **Done**.

---

## Tarea del proyecto · De la issue a la release

{{< practica etiqueta="Proyecto" num="UD05" tipo="Proyecto" duracion="0,5 h" nivel="2" ra="RA2: i, j" entorno="GitHub" entrega="Enlace a la release" >}}

MiTienda integra todo por la **cola de fusión** con títulos convencionales, y release-please publica las versiones. Entrega el enlace a una *release* cuyas notas permitan llegar, para cada cambio, a su PR y a su *issue*.
