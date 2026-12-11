---
title: "UD01 · Prácticas"
weight: 2
bookToc: true
---

# UD01 · Prácticas

{{< ra "RA1:a,b,e" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [1.1 Ramas, fusiones y conflictos](#práctica-11--ramas-fusiones-y-conflictos) | Guiada | ●○○ | 2 | RA1: a |
| [1.2 Versiones con etiquetas y SemVer](#práctica-12--versiones-con-etiquetas-y-semver) | Guiada | ●○○ | 1,5 | RA1: a |
| [1.3 Accesos a la medida de cada integración](#práctica-13--accesos-a-la-medida-de-cada-integración) | Guiada | ●●○ | 2 | RA1: b |
| [1.4 Un repositorio grande](#práctica-14--un-repositorio-grande) | Guiada | ●●○ | 1,5 | RA1: e |
| [1.5 Copia programada y restauración comprobada](#práctica-15--copia-programada-y-restauración-comprobada) | Guiada | ●●○ | 2 | RA1: e |
| [1.6 Política de ramas del equipo](#práctica-16--política-de-ramas-del-equipo) | Autónoma | ●○○ | 0,5 | RA1: a |
| [Tarea del proyecto · El repositorio de MiTienda](#tarea-del-proyecto--el-repositorio-de-mitienda) | Proyecto | ●○○ | 0,5 | RA1: a, b, e |
| **Total** | | | **10 h** | |

## Preparación

Máquina `ci` con Git, GitHub CLI y Git LFS ([entorno](/guia/entorno/)). Las prácticas 1.1 y 1.3 se hacen **por parejas**.

```bash
sudo apt install -y git-lfs && git lfs install
git config --global init.defaultBranch main
git config --global pull.rebase true
git config --global rerere.enabled true
mkdir -p ~/ci/ud01 && cd ~/ci/ud01
```

---

## Práctica 1.1 · Ramas, fusiones y conflictos

{{< practica num="1.1" tipo="Guiada" duracion="2 h" nivel="1" ra="RA1: a" entorno="Git · GitHub" entrega="no" >}}

#### Objetivo

Trabajar con una rama estable y ramas de trabajo, comparar las tres formas de fusionar y resolver conflictos reales.

#### Contexto

Dos personas cambian a la vez el cálculo de precios de MiTienda. Alguien va a tener un conflicto.

#### Desarrollo

{{% steps %}}

1. **El repositorio.** Una persona de la pareja crea `mitienda` en su organización (o usa el de [Metodología DevOps](https://lorenalresusta.github.io/Metodologia-DevOps/)), sube el código de la [aplicación](/guia/proyecto-mitienda/) y da permiso de escritura a la otra.

    ```bash
    gh repo create <org>/mitienda --public --clone && cd mitienda
    # copia api/, web/, db/ y compose.yaml
    git add . && git commit -m "Código inicial" && git push
    ```

2. **Dos ramas a la vez.** Persona A:

    ```bash
    git switch -c feat/iva-configurable
    sed -i 's/"precio": float(f\[3\]),/"precio": round(float(f[3]) * (1 + float(os.environ.get("IVA", "0.21"))), 2),/' api/app.py
    git commit -am "feat: IVA configurable en el catálogo" && git push -u origin feat/iva-configurable
    ```

    Persona B, a la vez y sin descargar lo de A:

    ```bash
    git switch -c fix/redondeo-precio
    sed -i 's/"precio": float(f\[3\]),/"precio": round(float(f[3]), 2),/' api/app.py
    git commit -am "fix: redondear el precio a dos decimales" && git push -u origin fix/redondeo-precio
    ```

3. **Primera fusión.** B abre su PR y lo fusiona con **Squash and merge**. Mirad el historial de `main` en GitHub: un *commit* por PR.

4. **El conflicto.** A actualiza su rama con `main`:

    ```bash
    git fetch origin
    git rebase origin/main        # CONFLICT (content): Merge conflict in api/app.py
    git status
    git diff
    ```

    Edita `api/app.py`: decide la línea correcta (precio con IVA **y** redondeado), borra los marcadores `<<<<<<<`, `=======` y `>>>>>>>`, y comprueba que el fichero es Python válido:

    ```bash
    python3 -m py_compile api/app.py
    git add api/app.py && git rebase --continue
    git push --force-with-lease
    ```

5. **Comparar las tres fusiones.** Repetid el ciclo tres veces con cambios pequeños en `README.md`, fusionando una vez con **Create a merge commit**, otra con **Squash and merge** y otra con **Rebase and merge**. Después:

    ```bash
    git switch main && git pull
    git log --graph --oneline --all | head -20
    ```

6. **`--force-with-lease` en acción.** B sube un *commit* a la rama de A; A, sin descargarlo, intenta `git push --force-with-lease`: se rechaza. Con `--force` se habría perdido el trabajo de B.

{{% /steps %}}

#### Comprobación

- [ ] El conflicto está resuelto con una línea que combina los dos cambios y el fichero compila.
- [ ] Sabes señalar en el grafo qué *commit* viene de cada tipo de fusión.
- [ ] El *push* con `--force-with-lease` se ha rechazado al haber trabajo ajeno.

#### Errores habituales

- **Has hecho `git commit` con los marcadores dentro.** El fichero no compila: corrígelo y haz otro *commit*. Las validaciones de la UD02 lo detectarán solas.
- **Te pierdes en mitad del *rebase*.** `git rebase --abort` lo deja todo como estaba.

#### Ampliación

Con `rerere` activado, repite el mismo conflicto en otra rama: Git lo resolverá solo. Comprueba qué ha guardado en `.git/rr-cache/`.

---

## Práctica 1.2 · Versiones con etiquetas y SemVer

{{< practica num="1.2" tipo="Guiada" duracion="1,5 h" nivel="1" ra="RA1: a" entorno="Git · GitHub Releases" entrega="no" >}}

#### Objetivo

Marcar versiones estables con etiquetas anotadas y firmadas, aplicar el versionado semántico y mantener una rama de corrección para una versión antigua.

#### Desarrollo

{{% steps %}}

1. **Primera versión.** Con la firma SSH configurada (`gpg.format ssh`):

    ```bash
    git switch main && git pull
    git tag -s v1.0.0 -m "MiTienda 1.0.0: catálogo, compras y visitas"
    git push origin v1.0.0
    git tag -v v1.0.0
    ```

2. **Publicación.** `gh release create v1.0.0 --generate-notes`. Mira las notas que genera a partir de los PR.

3. **¿Qué versión toca?** Para cada cambio, decide la versión siguiente y justifica: añadir `/api/categorias`; corregir un error en `/api/visitas`; cambiar `/api/comprar/<id>` para que exija un cuerpo JSON.

4. **Rama de mantenimiento.** Sale la 2.0.0 con un cambio incompatible, pero un cliente sigue en la 1.x y aparece un fallo:

    ```bash
    git tag -s v2.0.0 -m "2.0.0" && git push origin v2.0.0
    git switch -c release/1.x v1.0.0
    # corrige el fallo y haz commit
    git tag -s v1.0.1 -m "1.0.1: corrección" && git push origin release/1.x v1.0.1
    git switch main && git cherry-pick <hash-de-la-corrección>
    ```

5. **Proteger las etiquetas.** Crea un *ruleset* de tipo **Tag** para `v*` que impida borrarlas o moverlas.

{{% /steps %}}

#### Comprobación

- [ ] `git tag -v v1.0.0` verifica la firma.
- [ ] Existen `v1.0.0`, `v1.0.1` y `v2.0.0`, y la corrección está también en `main`.
- [ ] Intentar `git push --delete origin v1.0.0` se rechaza.

#### Errores habituales

- **`error: gpg failed to sign the data`.** Falta `git config --global gpg.format ssh` o `user.signingkey`.

---

## Práctica 1.3 · Accesos a la medida de cada integración

{{< practica num="1.3" tipo="Guiada" duracion="2 h" nivel="2" ra="RA1: b" entorno="GitHub Apps · tokens fine-grained · claves de despliegue · GITHUB_TOKEN" entrega="no" >}}

#### Objetivo

Configurar la autenticación y la autorización de distintas herramientas que se integran con el repositorio, con el mínimo privilegio y con caducidad.

#### Contexto

Cuatro integraciones necesitan acceso a `mitienda`: un servidor que solo clona, un script de informes que lee *issues*, un bot del equipo y los flujos de la CI.

#### Desarrollo

{{% steps %}}

1. **Servidor que solo clona: clave de despliegue.**

    ```bash
    ssh-keygen -t ed25519 -N "" -f ~/.ssh/despliegue_mitienda -C "servidor-mitienda"
    gh repo deploy-key add ~/.ssh/despliegue_mitienda.pub --title "servidor (solo lectura)"
    GIT_SSH_COMMAND="ssh -i ~/.ssh/despliegue_mitienda -o IdentitiesOnly=yes" \
      git clone git@github.com:<org>/mitienda.git /tmp/prueba-clave
    ```

    Intenta hacer *push* con esa clave: debe fallar.

2. **Script de informes: token *fine-grained*.** Crea un token con propietario la organización, solo `mitienda`, permiso **Issues: Read-only** y caducidad de 7 días. Úsalo:

    ```bash
    GH_TOKEN=<token> gh issue list -R <org>/mitienda
    GH_TOKEN=<token> gh issue create -R <org>/mitienda -t prueba -b prueba     # 403
    ```

    Si la organización lo exige, el token queda **pendiente de aprobación** del propietario: compruébalo en **Settings → Personal access tokens**.

3. **Bot del equipo: GitHub App.** En la organización, **Settings → Developer settings → GitHub Apps → New**:
    - Nombre `mitienda-bot-<tu-usuario>`, sin *webhook* de momento.
    - Permisos: **Issues: Read and write**, **Pull requests: Read**, **Metadata: Read**.
    - Instálala **solo** en `mitienda`. Genera una **clave privada** y guárdala fuera del repositorio.

4. **Un token de la App desde un flujo.** Guarda el *App ID* como variable `BOT_APP_ID` y la clave privada como secreto `BOT_CLAVE`. Crea `.github/workflows/bot.yml`:

    ```yaml
    name: bot
    on:
      issues:
        types: [opened]
    permissions: {}
    jobs:
      saludar:
        runs-on: ubuntu-latest
        steps:
          - uses: actions/create-github-app-token@v2
            id: token
            with:
              app-id: ${{ vars.BOT_APP_ID }}
              private-key: ${{ secrets.BOT_CLAVE }}
          - env:
              GH_TOKEN: ${{ steps.token.outputs.token }}
            run: gh issue comment ${{ github.event.issue.number }} -R ${{ github.repository }} -b "Gracias, el equipo la revisará en la próxima reunión."
    ```

    Abre una *issue*: el comentario lo firma `mitienda-bot[bot]`, no una persona.

5. **La CI: `GITHUB_TOKEN` con permisos mínimos.** En **Settings → Actions → General → Workflow permissions**, marca **Read repository contents and packages permissions**. En cada flujo, declara `permissions:` y amplíalo solo en el trabajo que lo necesite.

6. **Inventario.** Rellena en `docs/integraciones.md` una tabla con cada integración: identidad, permisos, caducidad, dónde se guarda la credencial y cómo se revoca.

{{% /steps %}}

#### Comprobación

- [ ] La clave de despliegue clona pero no puede hacer *push*.
- [ ] El token *fine-grained* lee *issues* pero no puede crearlas.
- [ ] El comentario automático aparece firmado por el bot.
- [ ] Los permisos por defecto de los flujos son de solo lectura.

#### Errores habituales

- **`Resource not accessible by integration`.** Falta un permiso en la App o en `permissions:`. Lee qué permiso pide el mensaje.
- **El token *fine-grained* no ve el repositorio.** El propietario del token es tu usuario, no la organización.

#### Ampliación

Revoca la App (**Uninstall**) y comprueba que el flujo `bot` deja de funcionar sin tocar ningún otro acceso.

---

## Práctica 1.4 · Un repositorio grande

{{< practica num="1.4" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA1: e" entorno="Git · Git LFS · git-filter-repo" entrega="no" >}}

#### Objetivo

Medir y reducir el coste de trabajar con repositorios grandes y gestionar ficheros binarios con Git LFS.

#### Desarrollo

{{% steps %}}

1. **Un repositorio real y grande.** Mide qué cuesta clonarlo de tres formas:

    ```bash
    cd ~/ci/ud01
    time git clone https://github.com/prometheus/prometheus.git completo
    time git clone --depth 1 https://github.com/prometheus/prometheus.git superficial
    time git clone --filter=blob:none https://github.com/prometheus/prometheus.git parcial
    du -sh completo/.git superficial/.git parcial/.git
    ```

2. ***Sparse checkout*.** Trabaja solo con una carpeta:

    ```bash
    git clone --filter=blob:none --sparse https://github.com/prometheus/prometheus.git solo-docs
    cd solo-docs && git sparse-checkout set documentation && ls && cd ..
    ```

3. **Git LFS.** En `mitienda`, las imágenes de producto van a pesar mucho:

    ```bash
    cd ~/ci/ud01/mitienda
    git lfs track "web/img/*.jpg"
    git add .gitattributes
    mkdir -p web/img && head -c 5M /dev/urandom > web/img/producto-1.jpg
    git add web/img && git commit -m "chore: imágenes de producto en LFS" && git push
    git lfs ls-files
    ```

    En GitHub, el fichero aparece con la etiqueta **Stored with Git LFS**.

4. **Un error histórico.** Alguien subió hace tiempo un volcado de 50 MB de la base de datos. Simúlalo en un repositorio de prueba y límpialo:

    ```bash
    sudo apt install -y git-filter-repo
    git init /tmp/historial && cd /tmp/historial
    head -c 50M /dev/urandom > volcado.sql && git add . && git commit -qm "volcado"
    echo hola > README.md && git add . && git commit -qm "readme"
    git count-objects -vH
    git filter-repo --path volcado.sql --invert-paths --force
    git count-objects -vH && git log --oneline
    ```

5. **Mantenimiento.** `git maintenance start` en tu clon de trabajo y mira qué tareas programa (`crontab -l` o `systemctl --user list-timers`).

{{% /steps %}}

#### Comprobación

- [ ] Tienes la tabla de tiempos y tamaños de los tres clones y sabes cuál usarías en la CI.
- [ ] `git lfs ls-files` muestra la imagen y el repositorio solo guarda un puntero.
- [ ] Tras `filter-repo`, el volcado ya no está en ningún *commit*.

#### Ampliación

¿Por qué `git filter-repo` no basta si el fichero era un **secreto**? Escribe los pasos completos de respuesta.

---

## Práctica 1.5 · Copia programada y restauración comprobada

{{< practica num="1.5" tipo="Guiada" duracion="2 h" nivel="2" ra="RA1: e" entorno="Git · GitHub CLI · GitHub Actions" entrega="no" >}}

#### Objetivo

Programar copias de seguridad completas del repositorio (código, LFS, *issues* y PR) y una restauración de prueba que demuestre que sirven.

#### Desarrollo

{{% steps %}}

1. **Script de copia.** En `~/ci/copias/copiar.sh`:

    ```bash
    #!/bin/bash
    # Copia de seguridad de un repositorio de GitHub: código, LFS, issues y PR.
    set -euo pipefail
    REPO="$1"                                   # p. ej. miorg/mitienda
    DESTINO="${2:-$HOME/copias}"
    FECHA=$(date +%F)
    NOMBRE=$(basename "$REPO")
    mkdir -p "$DESTINO/$NOMBRE"
    cd "$DESTINO/$NOMBRE"

    if [ -d espejo.git ]; then
      git -C espejo.git remote update --prune
    else
      git clone --mirror "https://github.com/$REPO.git" espejo.git
    fi
    git -C espejo.git lfs fetch --all
    git -C espejo.git bundle create "../$NOMBRE-$FECHA.bundle" --all
    gh issue list -R "$REPO" --state all --limit 1000 --json number,title,state,body,labels,comments > "../$NOMBRE-$FECHA-issues.json"
    gh pr list -R "$REPO" --state all --limit 1000 --json number,title,state,body,mergedAt,headRefName > "../$NOMBRE-$FECHA-prs.json"
    find .. -maxdepth 1 -name "$NOMBRE-*" -mtime +30 -delete    # retención: 30 días
    echo "Copia de $REPO terminada: $FECHA"
    ```

    ```bash
    chmod +x ~/ci/copias/copiar.sh
    ~/ci/copias/copiar.sh <org>/mitienda
    ls -lh ~/copias
    ```

2. **Programarla.** Con un temporizador de *systemd* de usuario (o con `cron`):

    ```ini
    # ~/.config/systemd/user/copia-mitienda.service
    [Service]
    Type=oneshot
    ExecStart=%h/ci/copias/copiar.sh <org>/mitienda
    ```

    ```ini
    # ~/.config/systemd/user/copia-mitienda.timer
    [Timer]
    OnCalendar=*-*-* 03:00
    Persistent=true

    [Install]
    WantedBy=timers.target
    ```

    ```bash
    systemctl --user daemon-reload && systemctl --user enable --now copia-mitienda.timer
    loginctl enable-linger $USER
    systemctl --user list-timers
    ```

3. **Restauración de prueba.** Simula la pérdida y restaura en un repositorio nuevo:

    ```bash
    B=$(ls -t ~/copias/mitienda-*.bundle | head -1)
    git bundle verify "$B"
    gh repo create <org>/mitienda-restaurado --private
    git clone --mirror "$B" /tmp/restaurado.git
    git -C /tmp/restaurado.git push --mirror https://github.com/<org>/mitienda-restaurado.git
    gh api repos/<org>/mitienda-restaurado/tags --jq '.[].name'
    ```

4. **Comprobación automática.** Añade al script, al final, una restauración en `/tmp` que compare el último *commit* de `main` de la copia con el de GitHub y salga con error si no coinciden.

5. **Copia en la nube del propio GitHub.** Como segunda copia, crea `.github/workflows/copia.yml` que cada noche genere el *bundle* y lo guarde como artefacto con `retention-days: 7` (verás la retención de artefactos en la UD04).

6. Borra `mitienda-restaurado` al terminar.

{{% /steps %}}

#### Comprobación

- [ ] La copia contiene el *bundle*, los objetos LFS y los JSON de *issues* y PR.
- [ ] El temporizador aparece en `list-timers` con la próxima ejecución.
- [ ] El repositorio restaurado tiene todas las ramas y etiquetas.
- [ ] El script detecta una copia que no coincide con GitHub.

#### Errores habituales

- **El temporizador no se ejecuta con la sesión cerrada.** Falta `loginctl enable-linger`.
- **`gh` pide autenticación en el temporizador.** El servicio no tiene tu entorno: usa `gh auth login` con almacenamiento en fichero o un token en `~/.config/gh`.

#### Ampliación

Cifra los *bundles* con `age` antes de guardarlos y documenta dónde está la clave para restaurarlos.

---

## Práctica 1.6 · Política de ramas del equipo

{{< practica num="1.6" tipo="Autónoma" duracion="0,5 h" nivel="1" ra="RA1: a" entorno="Markdown" entrega="docs/ramas.md" >}}

#### Enunciado

Escribe la política de ramas de MiTienda en `docs/ramas.md`: estrategia elegida y por qué, ramas estables y quién puede fusionar en ellas, convención de nombres de las ramas de trabajo, vida máxima de una rama, forma de fusión, política de versiones y etiquetas, y qué hacer ante un conflicto. Incluye un diagrama `gitGraph` de Mermaid con un ejemplo.

---

## Tarea del proyecto · El repositorio de MiTienda

{{< practica etiqueta="Proyecto" num="UD01" tipo="Proyecto" duracion="0,5 h" nivel="1" ra="RA1: a, b, e" entorno="GitHub" entrega="Enlace al repositorio" >}}

El repositorio `mitienda` debe tener al terminar la unidad: `main` protegida, ruleset de etiquetas `v*`, la versión `v1.0.0` publicada, `docs/ramas.md`, `docs/integraciones.md` con el inventario de accesos, permisos por defecto de solo lectura para los flujos y el flujo `copia.yml`.
