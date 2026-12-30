---
title: "UD05 · Teoría"
weight: 1
bookToc: true
---

# UD05 · Integrar en la rama estable

## Resumen del tema

El código ha pasado todas las validaciones. Falta el último paso: **publicarlo en la rama estable** sin romperla, aunque otras diez personas estén haciendo lo mismo, y dejar constancia de **qué incidencia resuelve** para cerrarla. Los mensajes de *commit* con formato, la cola de fusión y las versiones automáticas convierten este paso en algo rutinario.

{{< ra "RA2:i,j" >}}

### Objetivos de aprendizaje

- Escribir mensajes de *commit* convencionales y elegir la estrategia de fusión.
- Publicar en la rama estable con una cola de fusión, resolviendo los conflictos.
- Generar versiones y notas de versión automáticamente y cerrar las incidencias.

---

## 1. Commits convencionales

La especificación [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/) da formato a los mensajes para que las **máquinas** también los entiendan:

```text
<tipo>(<ámbito opcional>): <descripción>

<cuerpo opcional>

<pie opcional: BREAKING CHANGE: …, Closes #12>
```

| Tipo | Significado | Efecto en la versión |
|---|---|---|
| `feat` | Funcionalidad nueva | MENOR |
| `fix` | Corrección | PARCHE |
| `feat!` o pie `BREAKING CHANGE:` | Cambio incompatible | MAYOR |
| `docs`, `test`, `ci`, `chore`, `refactor`, `perf`, `build`, `style` | Otros cambios | Ninguno (o PARCHE para `perf`, según configuración) |

Con *Squash and merge*, el **título del PR** se convierte en el mensaje del *commit*: basta con validar el título del PR en la CI.

> [!TIP]
> **Completa la frase:** «si aplico este commit, se…». «Se corrige el total del carrito» funciona. «Se cosas varias», no.

## 2. Estrategias de fusión en la rama estable

| Estrategia | Resultado | Cuándo |
|---|---|---|
| ***Squash and merge*** | Un *commit* por PR, con el título del PR | La más habitual con commits convencionales |
| ***Rebase and merge*** | Los *commits* del PR uno a uno, lineales | Cuando cada *commit* del PR es significativo |
| ***Merge commit*** | Un *commit* de fusión | Historial completo con bifurcaciones |

{{< ilustra id="ud05-estrategias" alt="Tres formas de llevar una rama con dos commits a main. Merge conserva los dos y añade uno de fusión. Squash los convierte en uno. Rebase los copia detrás del último, en línea." pie="El mismo trabajo, tres historias distintas." >}}

## 3. La cola de fusión

Con la regla «la rama debe estar actualizada», si cinco PR están aprobados a la vez, cada uno tiene que actualizarse y volver a pasar la CI cuando se fusiona el anterior: se forma un atasco. Sin esa regla, dos PR que pasan por separado pueden romper `main` **juntos** (el «*semantic conflict*»).

La **cola de fusión** (*merge queue*) lo resuelve: los PR aprobados entran en una cola, GitHub crea ramas temporales con `main` + PR1, `main` + PR1 + PR2… y ejecuta la CI sobre ellas (evento `merge_group`). Solo se fusiona lo que pasa **combinado** con lo anterior.

```mermaid
flowchart LR
    A[PR aprobado] --> Q[Cola de fusión]
    Q --> T1[main + PR1<br/>CI]
    Q --> T2[main + PR1 + PR2<br/>CI]
    T1 -->|verde| M[main]
    T2 -->|rojo| X[PR2 sale de la cola]
```

## 4. Conflictos al integrar

Un PR con conflictos no puede entrar. El autor:

1. Actualiza su rama con `main` (`git rebase origin/main` o *Update branch*).
2. Resuelve el conflicto entendiendo **ambos** cambios (si no entiende el otro, habla con su autor).
3. Ejecuta las pruebas en local.
4. Sube la rama y la CI vuelve a validar.

Los **conflictos semánticos** no los detecta Git (ninguna línea coincide, pero juntos no funcionan): los detectan las **pruebas** ejecutadas sobre el resultado combinado, que es lo que hace la cola de fusión.

## 5. Versiones, notas de versión y cierre de incidencias

Herramientas como **release-please** o **semantic-release** leen los *commits* convencionales desde la última versión y:

- Calculan la **versión siguiente** (feat → menor, fix → parche, `!` → mayor).
- Generan el **CHANGELOG** y las **notas de versión**.
- Crean la **etiqueta** y la ***release***, que a su vez dispara la publicación de la imagen (UD04).

**Cerrar la incidencia** forma parte de la integración:

- `Closes #12`, `Fixes #12` o `Resolves #12` en la descripción del PR o en el *commit*: GitHub cierra la *issue* al fusionar en la rama por defecto y deja el enlace en los dos sentidos.
- El tablero del proyecto la mueve a **Done** automáticamente.
- La *release* enumera los PR y, a través de ellos, las *issues* resueltas: **trazabilidad completa** de la petición al despliegue.

## Resumen

- **Commits convencionales** (`feat`, `fix`, `!`) para que la versión y las notas se calculen solas.
- **Cola de fusión**: la CI se ejecuta sobre la combinación de PR, evitando atascos y conflictos semánticos.
- Conflictos: actualizar, entender ambos cambios, probar y volver a validar.
- **release-please** genera versión, CHANGELOG y *release*; `Closes #n` cierra la incidencia.

## Autoevaluación

{{< quiz >}}
- q: "¿Qué versión calcula release-please si desde la 1.4.2 hay un `fix:` y un `feat:`?"
  options: ["1.4.3", "1.5.0", "2.0.0", "1.4.2"]
  answer: 1
  explain: "El cambio de mayor nivel manda: hay una funcionalidad nueva, así que sube la menor."
- q: "Dos PR pasan la CI por separado pero juntos rompen main sin que Git dé conflicto. ¿Qué lo evita?"
  options: ["El linter", "La cola de fusión, que prueba la combinación", "Squash and merge", "CODEOWNERS"]
  answer: 1
  explain: "La cola ejecuta la CI sobre main más los PR que van delante."
- q: "¿Dónde hay que escribir `Closes #12` para que la issue se cierre al fusionar?"
  options: ["En el nombre de la rama", "En la descripción del PR o en el mensaje del commit", "En un comentario de la issue", "En el README"]
  answer: 1
  explain: "GitHub cierra la issue cuando el PR o commit con la palabra clave llega a la rama por defecto."
{{< /quiz >}}

## Recursos

{{< recurso tipo="Docs" titulo="Conventional Commits (en español)" autor="conventionalcommits.org" url="https://www.conventionalcommits.org/es/v1.0.0/" desc="La especificación completa con ejemplos." >}}
{{< recurso tipo="Docs" titulo="Administrar una cola de fusión" autor="GitHub Docs" url="https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue" desc="Cómo activarla y adaptar la CI con merge_group." >}}
{{< recurso tipo="Docs" titulo="release-please" autor="Google" url="https://github.com/googleapis/release-please" desc="Versiones, CHANGELOG y releases a partir de los commits." >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud05-rama-estable/ud05-juego/): quiz, parejas y caza de errores.
