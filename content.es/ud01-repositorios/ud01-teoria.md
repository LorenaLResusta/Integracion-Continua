---
title: "UD01 · Teoría"
weight: 1
bookToc: true
---

# UD01 · Git y gestión de repositorios

## Resumen del tema

La integración continua empieza en Git: **cómo** se organizan las ramas decide cuántas veces al día se integra el código y cuántos conflictos aparecen. Además, el repositorio se conecta con muchas herramientas (CI, chat, gestor de proyectos, escáneres), y cada una necesita **un acceso a su medida**. Y como el repositorio es el activo más valioso del equipo, hay que poder **copiarlo y recuperarlo**, también cuando es grande.

{{< ra "RA1:a,b,e" >}}

> [!TIP]
> **Desde cero.** Una rama es como una **fotocopia de trabajo** de un documento: escribes en ella sin estropear el original. Integrar es pasar tus cambios al original. Si lo haces cada día, son cuatro líneas; si lo haces cada mes, es un documento distinto y hay que reconciliarlo a mano (el **conflicto**).

### Objetivos de aprendizaje

- Organizar el código en ramas de código estable y ramas de cambios en proceso.
- Fusionar, rebasar y resolver conflictos.
- Versionar con etiquetas y versionado semántico.
- Configurar la autenticación y la autorización de las herramientas que se integran con el repositorio.
- Hacer copias de seguridad y recuperaciones de repositorios, también de gran tamaño.

---

## 1. Ramas estables y ramas de trabajo

### 1.1 Tipos de rama

| Tipo | Vida | Ejemplos | Regla |
|---|---|---|---|
| **Estable** | Permanente | `main`, a veces `release/1.x` | Siempre compila, pasa las pruebas y se puede desplegar. Protegida |
| **De trabajo** | Horas o días | `feat/stock-agotado`, `fix/redondeo-precio`, `chore/actualizar-flask` | Una por cambio. Se borra al fusionar |
| **De mantenimiento** | Mientras se soporte la versión | `release/1.4` | Solo correcciones, que se llevan también a `main` |

Una **convención de nombres** (`tipo/descripcion-corta`) permite automatizar: por ejemplo, etiquetar el PR según el prefijo o exigir revisión de seguridad en las ramas `sec/*`.

### 1.2 Estrategias de ramas

```mermaid
gitGraph
    commit id: "A"
    branch feat/stock
    commit id: "B"
    checkout main
    branch fix/precio
    commit id: "C"
    checkout main
    merge fix/precio
    checkout feat/stock
    commit id: "D"
    checkout main
    merge feat/stock
    commit id: "v1.1.0" tag: "v1.1.0"
```

| Estrategia | Integración | Ventaja | Inconveniente |
|---|---|---|---|
| **Desarrollo basado en el tronco** | Varias veces al día a `main`, ramas de horas | Casi sin conflictos; es la que recomienda DORA | Exige muchas pruebas automáticas y ocultar lo inacabado con *feature flags* |
| **GitHub Flow** | Ramas cortas fusionadas con PR | Sencilla, encaja con CI/CD | Si las ramas se alargan, vuelven los conflictos |
| **Git Flow** | `develop`, `release/*`, `hotfix/*` | Versiones planificadas | Ramas largas: integración tardía, lo contrario de la CI |
| **Ramas por entorno** (`dev`, `staging`, `prod`) | Se fusiona de una a otra | Intuitiva | Desaconsejada: los entornos divergen. Los entornos se separan con **parámetros**, no con ramas |

> [!NOTE]
> **Integración continua** significa literalmente integrar en la rama principal **al menos una vez al día**. Una rama que vive tres semanas no es integración continua aunque tenga un pipeline.

### 1.3 *Feature flags*

Para integrar código inacabado sin mostrárselo al usuario se usa un **interruptor de funcionalidad**: el código nuevo está en `main` pero solo se activa con una variable de configuración.

```python
if os.environ.get("FUNCION_RECOMENDACIONES") == "on":
    productos = ordenar_por_recomendacion(productos)
```

{{< ilustra id="ud01-feature-flag" alt="El código nuevo ya está desplegado, pero detrás de un interruptor. Con el interruptor apagado, los usuarios ven la versión de siempre; encendido para el 10 por ciento, solo ellos ven la nueva." pie="Desplegar y activar son dos cosas distintas." >}}

## 2. Fusionar, rebasar y resolver conflictos

| Operación | Qué hace | Historial |
|---|---|---|
| `git merge` | Crea un *commit* de fusión que une dos ramas | Conserva todo, con bifurcaciones |
| `git merge --squash` / *Squash and merge* | Junta todos los *commits* de la rama en uno | Lineal; un *commit* por PR |
| `git rebase main` | Reescribe tus *commits* encima de la última versión de `main` | Lineal, como si hubieras empezado ahora |
| *Rebase and merge* | GitHub rebasa y añade los *commits* uno a uno | Lineal, con todos los *commits* |

> [!WARNING]
> **Nunca rebases una rama que otras personas estén usando**: reescribe *commits* que ellos ya tienen. Rebasa solo tus ramas de trabajo, y para subirlas usa `git push --force-with-lease`, que se niega si alguien ha subido algo que no tienes.

### 2.1 Anatomía de un conflicto

Un conflicto aparece cuando dos ramas cambian **las mismas líneas** de un fichero:

```text
<<<<<<< HEAD
    precio = round(precio * 1.21, 2)
=======
    precio = round(precio * (1 + IVA), 2)
>>>>>>> feat/iva-configurable
```

Resolverlo es **decidir** cuál es el código correcto (a veces una mezcla), borrar los marcadores, comprobar que compila y pasa las pruebas, y hacer `git add` + `git commit` (o `git rebase --continue`). Herramientas útiles: `git diff`, `git mergetool`, el editor de conflictos de VS Code y `git rerere`, que recuerda cómo resolviste un conflicto para repetirlo.

**Cómo evitar conflictos**: ramas cortas, integrar a menudo, `git pull --rebase` antes de empezar, y cambios de formato masivos en PR separados.

{{< ilustra id="ud04-conflicto" alt="Dos ramas cambian la misma línea: una pone altura 753 metros y otra 752. Git no sabe cuál es la buena y deja las dos entre marcas para que decida una persona." pie="Git junta solo los cambios que no se pisan. Si tocan la misma línea, decides tú." >}}

> [!TIP]
> **¿Has perdido un commit?** Antes de asustarte, escribe `git reflog`. Git recuerda dónde estabas y casi siempre se puede volver.

## 3. Versiones y etiquetas

Una **etiqueta** (*tag*) marca un *commit* concreto. Las **anotadas** (`git tag -a`) guardan autor, fecha y mensaje, y se pueden **firmar**: son las que se usan para versiones.

### 3.1 Versionado semántico

[SemVer](https://semver.org/lang/es/) usa `MAYOR.MENOR.PARCHE`:

| Cambio | Incrementa | Ejemplo |
|---|---|---|
| Incompatible con lo anterior (rompe la API) | **MAYOR** | 1.4.2 → 2.0.0 |
| Funcionalidad nueva compatible | **MENOR** | 1.4.2 → 1.5.0 |
| Corrección compatible | **PARCHE** | 1.4.2 → 1.4.3 |
| Versión preliminar | sufijo | 2.0.0-rc.1 |

Las versiones se pueden calcular **automáticamente** a partir de los mensajes de *commit* (UD05).

{{< ilustra id="ud08-semver" alt="La versión 2.4.1 por partes. 2 es la mayor: sube si algo deja de ser compatible. 4 es la menor: sube si se añade algo. 1 es el parche: sube si solo se arreglan fallos." pie="Qué número sube según el cambio." >}}

## 4. Autenticación y autorización de las integraciones

Un repositorio se integra con la CI, el registro de imágenes, el chat, el gestor de proyectos, Dependabot, escáneres… Cada integración necesita una **identidad** y unos **permisos**.

| Mecanismo | Identidad | Alcance | Caducidad | Uso recomendado |
|---|---|---|---|---|
| **Token clásico** (PAT) | Una persona | Todo lo que ella puede hacer | Opcional | **Evitar**: demasiado poder |
| **Token *fine-grained*** | Una persona | Repositorios y permisos elegidos | Obligatoria | Scripts personales |
| **Clave de despliegue** | Un repositorio | Un repositorio, lectura (o escritura) | No | Un servidor que clona un repositorio |
| **GitHub App** | La propia aplicación | Repositorios y permisos elegidos al instalarla | Tokens de 1 hora | **Integraciones del equipo**: bots, herramientas externas |
| **`GITHUB_TOKEN`** | El flujo | El repositorio, permisos de `permissions:` | Al acabar el trabajo | Todo lo que hace un flujo dentro del repositorio |
| **OIDC** | El flujo, con *claims* (repositorio, rama, entorno) | Lo que la nube conceda a esos *claims* | Minutos | Acceso de la CI a nubes y registros externos, **sin secretos guardados** |

```yaml
permissions:            # en un flujo: lo mínimo, y ampliarlo por trabajo
  contents: read
jobs:
  publicar:
    permissions:
      contents: read
      packages: write   # solo este trabajo puede publicar imágenes
      id-token: write   # solo este trabajo puede pedir un token OIDC
```

**Reglas:** una identidad por integración (para poder revocar solo esa), permisos mínimos, caducidad corta, secretos en el gestor de secretos (nunca en el código) y revisión periódica de qué integraciones siguen activas (**Settings → Integrations**, **Developer settings**, registro de auditoría).

## 5. Repositorios grandes

Un repositorio crece por **historial largo**, **ficheros binarios** o por ser un **monorepo** con muchos proyectos. Efectos: clonados lentos, pipelines lentos, disco lleno en los ejecutores.

| Técnica | Orden | Qué resuelve |
|---|---|---|
| **Clon superficial** | `git clone --depth 1` | Solo el último *commit*: ideal para la CI (`actions/checkout` lo hace por defecto) |
| **Clon parcial** | `git clone --filter=blob:none` | Historial completo pero los ficheros se descargan al necesitarlos |
| ***Sparse checkout*** | `git sparse-checkout set api/` | Solo algunas carpetas en el disco: monorepos |
| **Git LFS** | `git lfs track "*.psd"` | Los binarios grandes se guardan fuera y el repositorio solo lleva un puntero |
| **Mantenimiento** | `git maintenance start`, `git gc` | Compacta y optimiza el repositorio local |
| **Limpieza del historial** | `git filter-repo` | Quita del historial un fichero enorme o un secreto (reescribe todo: se coordina con el equipo) |

## 6. Copias de seguridad y recuperación

GitHub no es una copia de seguridad: una cuenta comprometida, un borrado accidental o un *force push* pueden destruir trabajo. Además, un repositorio no es solo Git: también hay *issues*, PR, *wiki*, *releases* y configuración.

| Qué copiar | Cómo |
|---|---|
| **El repositorio Git** completo (todas las ramas, etiquetas y referencias) | `git clone --mirror` y `git remote update` periódico; o `git bundle create copia.bundle --all` (un único fichero) |
| **Objetos LFS** | `git lfs fetch --all` en el espejo |
| ***Issues*, PR y comentarios** | API de GitHub (`gh api --paginate`) o la **exportación de la organización** (*migrations*) |
| **Configuración** (rulesets, entornos, secretos) | Como código: OpenTofu con el proveedor de GitHub. Los secretos no se pueden leer: se guardan en el gestor de secretos |

La regla **3-2-1**: tres copias, en dos soportes distintos, una fuera de la organización. Y sobre todo: **una copia que no se ha restaurado nunca no es una copia**. Se programa la restauración de prueba igual que la copia.

```bash
# Copia: espejo actualizado + paquete fechado
git -C /copias/mitienda.git remote update --prune
git -C /copias/mitienda.git bundle create /copias/mitienda-$(date +%F).bundle --all
# Verificación y restauración de prueba
git bundle verify /copias/mitienda-2027-01-15.bundle
git clone /copias/mitienda-2027-01-15.bundle /tmp/restaurado && git -C /tmp/restaurado log --oneline -1
```

## Resumen

- **Ramas estables** protegidas y **ramas de trabajo** cortas con nombres convencionales; integrar al menos una vez al día.
- *Merge*, *squash* y *rebase* producen historiales distintos; nunca rebases una rama compartida.
- Etiquetas anotadas y **SemVer** para las versiones.
- Cada integración con su **identidad y permisos mínimos**: GitHub Apps, `GITHUB_TOKEN` con `permissions:` y **OIDC** mejor que tokens personales.
- Repositorios grandes: clon superficial o parcial, *sparse checkout*, **LFS**, mantenimiento.
- **Copias** con `--mirror` o `bundle`, también de *issues* y configuración, y **restauraciones de prueba** programadas.

## Autoevaluación

{{< quiz >}}
- q: "Un equipo trabaja en ramas que duran tres semanas y tiene un pipeline que se ejecuta en cada push. ¿Hace integración continua?"
  options: ["Sí, porque tiene pipeline", "No: integración continua es integrar en la rama principal al menos una vez al día", "Sí, si las pruebas pasan", "Depende del lenguaje"]
  answer: 1
  explain: "El pipeline es una herramienta; la práctica es integrar a menudo en la rama principal."
- q: "Has rebasado tu rama de trabajo y GitHub rechaza el push. ¿Qué haces?"
  options: ["git push --force", "git push --force-with-lease", "Borrar el repositorio", "git merge main"]
  answer: 1
  explain: "--force-with-lease sobrescribe solo si nadie ha subido nada nuevo a esa rama desde tu última descarga."
- q: "La versión 2.3.1 añade un endpoint nuevo sin romper nada. ¿Qué versión toca?"
  options: ["2.3.2", "2.4.0", "3.0.0", "2.3.1-rc.1"]
  answer: 1
  explain: "Funcionalidad nueva compatible: se incrementa la versión menor y el parche vuelve a 0."
- q: "Una herramienta externa de análisis necesita leer el código de diez repositorios de la organización. ¿Qué mecanismo es más adecuado?"
  options: ["El token clásico de la profesora", "Una GitHub App instalada solo en esos repositorios con permiso de lectura", "Una clave SSH sin frase de paso", "La contraseña de un usuario compartido"]
  answer: 1
  explain: "Una GitHub App tiene identidad propia, permisos acotados y tokens de corta duración."
- q: "¿Qué permite OIDC en un flujo de GitHub Actions?"
  options: ["Firmar commits", "Que una nube o registro externo confíe en el flujo sin guardar secretos permanentes", "Clonar más rápido", "Ejecutar el flujo en local"]
  answer: 1
  explain: "El flujo obtiene un token firmado con datos del repositorio y la rama, que el servicio externo intercambia por credenciales temporales."
- q: "¿Qué orden genera un único fichero con todas las ramas y etiquetas, verificable y clonable?"
  options: ["git archive", "git bundle create copia.bundle --all", "git stash", "git gc"]
  answer: 1
  explain: "Un bundle contiene el repositorio completo en un fichero; se comprueba con git bundle verify y se puede clonar."
{{< /quiz >}}

## Vídeos y recursos para aprender desde cero

{{< recurso tipo="Interactivo" titulo="Learn Git Branching" autor="learngitbranching.js.org" url="https://learngitbranching.js.org/?locale=es_ES" desc="Ramas, rebase y cherry-pick jugando, en español." >}}
{{< recurso tipo="Libro" titulo="Pro Git (en español)" autor="Scott Chacon y Ben Straub" url="https://git-scm.com/book/es/v2" desc="Capítulos 3 (ramas) y 7 (herramientas) para esta unidad." >}}
{{< recurso tipo="Docs" titulo="Trunk Based Development" autor="trunkbaseddevelopment.com" url="https://trunkbaseddevelopment.com/" desc="La estrategia de ramas que acompaña a la integración continua." >}}
{{< recurso tipo="Docs" titulo="Endurecimiento de seguridad con OpenID Connect" autor="GitHub Docs" url="https://docs.github.com/es/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect" desc="Cómo un flujo accede a servicios externos sin secretos." >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud01-repositorios/ud01-juego/): quiz, parejas y caza de errores.

## Referencias

- Fowler, M. *Continuous Integration* (2024): <https://martinfowler.com/articles/continuousIntegration.html>
- Versionado semántico 2.0.0: <https://semver.org/lang/es/>
- GitHub Docs. *Acerca de la creación de GitHub Apps*.
- Git. *git-bundle*, *git-clone* (`--filter`, `--mirror`), *git-sparse-checkout*.
