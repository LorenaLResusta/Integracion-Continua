---
title: "UD06 · Prácticas"
weight: 2
bookToc: true
---

# UD06 · Prácticas

{{< ra "RA3:a,b,c,d" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [6.1 El canal y el tablero del equipo](#práctica-61--el-canal-y-el-tablero-del-equipo) | Guiada | ●○○ | 2 | RA3: a |
| [6.2 El repositorio en el chat, y el chat en el repositorio](#práctica-62--el-repositorio-en-el-chat-y-el-chat-en-el-repositorio) | Guiada | ●●○ | 2 | RA3: b |
| [6.3 Notificaciones de la CI, las tareas y las alertas](#práctica-63--notificaciones-de-la-ci-las-tareas-y-las-alertas) | Guiada | ●●○ | 2 | RA3: c |
| [6.4 De un error a su commit](#práctica-64--de-un-error-a-su-commit) | Guiada | ●●○ | 1,5 | RA3: d |
| [6.5 Métricas DORA del equipo](#práctica-65--métricas-dora-del-equipo) | Autónoma | ●●● | 1 | RA3: c |
| [Proyecto final · MiTienda integrada](#proyecto-final--mitienda-integrada) | Proyecto | ●●● | 0,5 | RA1-RA3 |
| **Total** | | | **9 h** | |

---

## Práctica 6.1 · El canal y el tablero del equipo

{{< practica num="6.1" tipo="Guiada" duracion="2 h" nivel="1" ra="RA3: a" entorno="Mattermost en Docker · GitHub Projects" entrega="no" >}}

#### Objetivo

Poner en marcha la plataforma de comunicación del equipo y organizar el trabajo de MiTienda en un tablero que se actualiza solo.

#### Desarrollo

{{% steps %}}

1. **Descarga las herramientas del equipo** en la máquina `ci`, en una carpeta `~/equipo` (fuera del repositorio de MiTienda):

    {{< descarga "recursos/mitienda/chat/compose.yaml" >}}
    {{< descarga "recursos/mitienda/chat/.env.ejemplo" >}}
    {{< descarga "recursos/mitienda/chat/alertmanager.yml" >}}
    {{< descarga "recursos/mitienda/chat/avisos/Dockerfile" >}}
    {{< descarga "recursos/mitienda/chat/avisos/hooks.json" >}}
    {{< descarga "recursos/mitienda/chat/avisos/mitienda.sh" >}}

    Los tres últimos van en la subcarpeta `avisos/`.

2. **Prepara las variables y los secretos.** Copia `.env.ejemplo` como `.env` y pon una contraseña de base de datos solo con letras y números (`openssl rand -hex 16`). Deja `GH_REPO`, `GH_TOKEN` y `MM_SLASH_TOKEN` con un valor provisional: los rellenarás en la práctica 6.2. Crea también el fichero que leerá Alertmanager en la 6.3:

    ```bash
    mkdir -p secretos && touch secretos/mm_webhook && chmod 600 .env secretos/mm_webhook
    printf '.env\nsecretos/\n' > .gitignore
    ```

3. **Arranca Mattermost:**

    ```bash
    docker compose up -d db mattermost
    docker compose logs -f mattermost   # espera a «Server is listening on :8065» y pulsa Ctrl+C
    ```

    Abre `http://localhost:8065` (o la IP de la máquina `ci`). La **primera cuenta** que creas es la de administración del sistema. Crea el equipo **MiTienda**.

4. **Organiza los canales.** Crea `#mitienda` (conversación), `#mitienda-ci` (avisos automáticos) y `#alertas` (producción). Invita a tu pareja de proyecto con un enlace de invitación del equipo y escribe en cada canal su propósito (*Edit channel header*).

5. **Practica los hilos.** Uno escribe en `#mitienda` una pregunta sobre el proyecto; el otro responde **en el hilo**, no en el canal. Fija con *Pin* el mensaje con los acuerdos del equipo.

6. **Configura el tablero.** En la organización de GitHub, crea el proyecto **MiTienda** (*Projects → New project → Board*) con:
    - Campo **Estado**: *Todo*, *In progress*, *In review*, *Done*.
    - Campo **Prioridad** (*Single select*): Alta, Media, Baja.
    - Campo **Iteración** de una semana.

7. **Activa los flujos de trabajo integrados** del proyecto (*⋯ → Workflows*): *Auto-add to project* (las *issues* del repositorio `mitienda` entran solas), *Item closed* → *Done* y *Pull request merged* → *Done*.

8. **Comprueba el ciclo.** Crea una *issue*, asígnatela, abre un PR con `Closes #n` y fusiónalo. La tarjeta debe recorrer el tablero sin que la muevas a mano.

{{% /steps %}}

#### Comprobación

- [ ] Mattermost funciona tras `docker compose restart` y conserva los mensajes.
- [ ] Hay tres canales con su propósito escrito y al menos un hilo con respuesta.
- [ ] Una *issue* nueva aparece sola en el tablero y llega a *Done* al fusionar su PR.
- [ ] `.env` y `secretos/` no están en ningún repositorio.

---

## Práctica 6.2 · El repositorio en el chat, y el chat en el repositorio

{{< practica num="6.2" tipo="Guiada" duracion="2 h" nivel="2" ra="RA3: b" entorno="Mattermost · runner autoalojado · webhook · API REST de GitHub" entrega="no" >}}

#### Objetivo

Recibir en el canal los cambios de estado y de contenido del repositorio, y lanzar acciones sobre el repositorio desde el chat.

#### Desarrollo

{{% steps %}}

1. **Crea el webhook entrante.** En Mattermost: *Product menu → Integrations → Incoming Webhooks → Add*, canal `#mitienda-ci`, nombre *GitHub*. Copia la URL y pruébala desde la máquina `ci`:

    ```bash
    curl -fsS -H 'Content-Type: application/json' \
      -d '{"text": "Hola desde **curl** :wave:"}' "$URL_WEBHOOK"
    ```

    Esa URL es un secreto: quien la tenga puede escribir en el canal.

2. **Guárdala en GitHub** como *secret* del repositorio `mitienda`, con el nombre `MATTERMOST_WEBHOOK`:

    ```bash
    gh secret set MATTERMOST_WEBHOOK --repo ORGANIZACION/mitienda
    ```

3. **Registra un runner autoalojado en la máquina `ci`** (*Settings → Actions → Runners → New self-hosted runner*, Linux x64). Sigue los pasos que muestra GitHub y, en `./config.sh`, añade la etiqueta `avisos`. Instálalo como servicio:

    ```bash
    sudo ./svc.sh install && sudo ./svc.sh start
    ```

    En el apartado de seguridad de *Settings → Actions → General*, comprueba que los PR de colaboradores externos **necesitan aprobación** para ejecutar flujos.

4. **Añade el flujo de avisos** como `.github/workflows/avisos.yml`:

    {{< descarga "recursos/mitienda/flujos/avisos.yml" >}}

    Fíjate en tres decisiones:
    - Se ejecuta en `[self-hosted, avisos]` y solo con `workflow_run`, `issues` y `release`: ningún código de un PR llega a tu máquina.
    - El mensaje se compone con `jq` leyendo `$GITHUB_EVENT_PATH`. Ningún texto del evento pasa por `${{ }}` dentro del script.
    - `permissions: {}`: el flujo no necesita ningún permiso sobre el repositorio.

5. **Pruébalo.** Abre una *issue* con el título `Prueba"; echo INYECTADO; "`. El aviso llega a `#mitienda-ci` con el título tal cual y en el registro del runner no aparece `INYECTADO`. Después rompe una prueba en una rama: llega el aviso rojo de la CI con el enlace a la ejecución.

6. **Ahora en sentido contrario: la orden `/mitienda`.** Crea un **token de grano fino** (*Settings → Developer settings → Fine-grained tokens*) con acceso solo al repositorio `mitienda`, permiso *Actions: Read and write* y caducidad de 30 días. Ponlo en `GH_TOKEN` del `.env` y el repositorio en `GH_REPO`.

7. **Crea la orden con barra** en Mattermost (*Integrations → Slash Commands → Add*):

    | Campo | Valor |
    |---|---|
    | Command Trigger Word | `mitienda` |
    | Request URL | `http://avisos:9000/hooks/mitienda` |
    | Request Method | POST |
    | Autocomplete | activado, con la pista `ci · estado` |

    Copia el **token** que genera y ponlo en `MM_SLASH_TOKEN`. Arranca el servicio:

    ```bash
    docker compose up -d --build avisos
    ```

    Mattermost solo puede llamar a `avisos` porque `compose.yaml` lo autoriza en `MM_SERVICESETTINGS_ALLOWEDUNTRUSTEDINTERNALCONNECTIONS`, y el servicio no publica ningún puerto: no se puede alcanzar desde fuera.

8. **Lee el script** `mitienda.sh`: compara el texto con una **lista cerrada** (`ci`, `estado`) y nunca lo ejecuta. `hooks.json` rechaza cualquier petición cuyo token no coincida.

9. **Pruébalo** en `#mitienda`: `/mitienda estado` responde solo a ti; `/mitienda ci` anuncia en el canal que has lanzado la CI y, al terminar, el flujo de avisos publica el resultado en `#mitienda-ci`. Comprueba en GitHub que la ejecución aparece como lanzada por `workflow_dispatch`. `/mitienda borrar` debe responder con la ayuda.

{{% /steps %}}

#### Comprobación

- [ ] Los avisos de *issues*, CI y *releases* llegan a `#mitienda-ci` con enlace.
- [ ] El título con comillas e `echo` no se ejecuta en el runner.
- [ ] `/mitienda ci` lanza la CI de `main` y el resultado vuelve al canal.
- [ ] Un `curl` a `http://avisos:9000/hooks/mitienda` con un token incorrecto no hace nada.

---

## Práctica 6.3 · Notificaciones de la CI, las tareas y las alertas

{{< practica num="6.3" tipo="Guiada" duracion="2 h" nivel="2" ra="RA3: c" entorno="GitHub Actions · Alertmanager · Mattermost" entrega="no" >}}

#### Objetivo

Ajustar los avisos para que cada uno pida una acción: fallos de la CI, cambios de estado de las tareas, *releases* y alertas de producción con su resolución.

#### Desarrollo

{{% steps %}}

1. **Revisa el filtro de la CI.** La condición `if:` de `avisos.yml` avisa de **todos los fallos** y solo de los **éxitos en `main`**, para saber cuándo se ha arreglado. Haz tres *pushes* en una rama con la CI en verde: no debe llegar ningún aviso. Rompe `main` en la cola de fusión (UD05) y arréglalo: llegan el aviso rojo y el verde.

2. **Avisos de las tareas.** El flujo ya avisa cuando una *issue* se abre, se asigna, se etiqueta o se cierra. Reduce el ruido: cambia el evento `issues` para que solo avise de las *issues* con la etiqueta `error` o `urgente`, o cuando se asignan. Añade al trabajo una condición como esta:

    ```yaml
    if: >-
      github.event_name != 'issues' ||
      github.event.action == 'assigned' ||
      contains(github.event.issue.labels.*.name, 'error') ||
      contains(github.event.issue.labels.*.name, 'urgente')
    ```

    Combínala con la condición que ya existe usando `&&` y paréntesis.

3. **Menciona a quien le toca.** Si en Mattermost usáis los mismos nombres de usuario que en GitHub, añade al texto del aviso de *issues* las menciones: `([$i.assignees[].login] | map("@" + .) | join(" "))`. Comprueba que la persona asignada recibe la notificación.

4. **Avisos de alertas de producción.** Crea un segundo webhook entrante, en el canal `#alertas`, y guarda su URL en el fichero del secreto:

    ```bash
    printf '%s' "$URL_WEBHOOK_ALERTAS" > secretos/mm_webhook
    docker compose up -d alertmanager
    ```

    Lee `alertmanager.yml`: usa `slack_configs` porque Mattermost entiende ese formato, agrupa por `alertname` y `entorno`, avisa de la resolución (`send_resolved`), manda las alertas `info` a un receptor vacío e inhibe los avisos `warning` cuando ya hay uno `critical` del mismo problema.

5. **Dispara alertas de prueba** con `amtool`, que viene en la imagen:

    ```bash
    docker compose exec alertmanager amtool alert add ApiCaida \
      severity=critical entorno=produccion \
      --annotation=summary="La API de MiTienda no responde" \
      --end="$(date -u -d '+3 min' +%Y-%m-%dT%H:%M:%SZ)" \
      --alertmanager.url=http://localhost:9093
    docker compose exec alertmanager amtool alert add ApiCaida \
      severity=warning entorno=produccion \
      --annotation=summary="La API responde lento" --alertmanager.url=http://localhost:9093
    ```

    En `#alertas` llega **un** aviso rojo (el *warning* queda inhibido) y, cuando pasa el `--end`, el verde de *RESUELTA*.

6. **Silencia durante un mantenimiento.** Crea un silencio de 30 minutos para `entorno=revision` en `http://localhost:9093` (*New Silence*) y comprueba que una alerta de ese entorno no llega al canal.

7. **Si cursas Metodología DevOps**, apunta el Alertmanager de tu monitorización de la máquina `ctl` a este mismo webhook: las alertas reales de MiTienda llegarán al canal del equipo.

8. **Documenta la política de avisos** en `docs/avisos.md` del repositorio: qué se avisa, en qué canal, a quién y qué se espera que haga quien lo lee.

{{% /steps %}}

#### Comprobación

- [ ] Una CI en verde en una rama de trabajo no genera ningún aviso.
- [ ] Una *issue* sin etiqueta y sin asignar no genera aviso; una con `error`, sí, y menciona a la persona asignada.
- [ ] La alerta crítica llega una vez, agrupada, y después llega su resolución; la de aviso queda inhibida.
- [ ] `docs/avisos.md` describe todos los avisos que llegan al chat.

---

## Práctica 6.4 · De un error a su commit

{{< practica num="6.4" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA3: d" entorno="Git · GitHub Issues" entrega="no" >}}

#### Objetivo

Recoger un error con toda la información necesaria, encontrar el *commit* que lo introdujo y dejar enlazados el error, su causa y su corrección.

#### Desarrollo

{{% steps %}}

1. **Descarga el formulario de errores** y léelo: pide qué ocurre, cómo reproducirlo, la versión o *commit* donde aparece y la última versión buena, y pone solo las etiquetas `error` y `sin-revisar`.

    {{< descarga "recursos/mitienda/plantillas/error.yml" >}}

2. **Genera el historial de ejemplo.** Este script crea un repositorio local de 40 *commits* con una función de precios y su prueba; uno de los *commits* introduce un error:

    {{< descarga "recursos/mitienda/reto/historial.sh" >}}

    ```bash
    sh historial.sh ~/precios-demo && cd ~/precios-demo
    python3 prueba.py   # falla
    mkdir -p .github/ISSUE_TEMPLATE && cp /ruta/a/error.yml .github/ISSUE_TEMPLATE/    # el que has descargado
    git add .github && git commit -m "chore: formulario de errores"
    gh repo create ORGANIZACION/precios-demo --private --source . --push
    gh label create error --color d73a4a; gh label create sin-revisar --color ededed
    gh label create regresion --color b60205
    ```

3. **Informa del error** en `precios-demo` con el formulario: versión donde aparece (el SHA de `main`), última buena (el primer *commit*) y pasos para reproducirlo. Comprueba que se le ponen solas las etiquetas `error` y `sin-revisar`.

4. **Busca el culpable con `git bisect` a mano** durante tres o cuatro pasos para entender la búsqueda binaria:

    ```bash
    git bisect start
    git bisect bad HEAD
    git bisect good "$(git rev-list --max-parents=0 HEAD)"
    python3 prueba.py && git bisect good || git bisect bad
    ```

5. **Termina con `git bisect run`**, que hace lo mismo de forma automática:

    ```bash
    git bisect reset
    git bisect start HEAD "$(git rev-list --max-parents=0 HEAD)"
    git bisect run python3 prueba.py
    git bisect log > ~/bisect.log && git bisect reset
    ```

    Anota el SHA del primer *commit* malo. ¿Cuántos pasos ha necesitado con 40 *commits*?

6. **Contrasta con `blame` y `log -S`:**

    ```bash
    git blame -w -C precios.py
    git log -S 'int(bruto' --oneline
    git show <sha>
    ```

    Las tres herramientas deben señalar el mismo *commit*. Su mensaje, `refactor:`, decía que no cambiaba el comportamiento: por eso una prueba que cubra el caso es imprescindible.

7. **Corrige con trazabilidad completa.** En `precios-demo`, en una rama `fix/redondeo`:
    - Primero, la **prueba** del caso que ha destapado el error, con un nombre que lo explique y un *commit* `test:` propio.
    - Después la corrección, con este mensaje (sustituye el SHA y el número de la *issue*):

    ```text
    fix: redondea el total en lugar de truncarlo

    El descuento vuelve a aplicarse antes del IVA.
    Introducido en <sha> (refactor: simplifica el cálculo del total).

    Fixes #23
    ```

8. **Comenta en la *issue*** el *commit* culpable (GitHub lo enlaza solo al escribir el SHA) y pon la etiqueta `regresion`. En un proyecto con versiones, como MiTienda, añade también las afectadas, que da `git tag --contains <sha>`. Abre el PR y fusiónalo: la *issue* se cierra y queda enlazada con la corrección.

9. **Llévalo a MiTienda.** Añade el mismo formulario a `mitienda` como `.github/ISSUE_TEMPLATE/error.yml` y crea allí las tres etiquetas. A partir de ahora, cada error del proyecto se informa así y su corrección sigue estos pasos.

{{% /steps %}}

#### Comprobación

- [ ] La *issue* tiene versión, pasos y última versión buena, y la etiqueta `regresion`.
- [ ] `git bisect run` encuentra el mismo *commit* que `blame` y `log -S`.
- [ ] El *commit* de corrección incluye la prueba, cita el *commit* culpable y cierra la *issue*.
- [ ] Desde la *issue* cerrada se llega a la corrección y al *commit* culpable.
- [ ] `mitienda` tiene el formulario de errores y las etiquetas.

---

## Práctica 6.5 · Métricas DORA del equipo

{{< practica num="6.5" tipo="Autónoma" duracion="1 h" nivel="3" ra="RA3: c" entorno="GitHub Actions · API REST · Mattermost" entrega="Flujo metricas.yml + captura del mensaje" >}}

#### Enunciado

Crea el flujo `.github/workflows/metricas.yml`, programado los lunes a las 8:00 (hora peninsular) y con `workflow_dispatch`, que calcule con la API de GitHub (`gh api` o `curl` + `jq`) las cuatro métricas DORA de MiTienda en los **últimos 28 días** y publique un resumen en `#mitienda` por el runner `avisos`:

- **Frecuencia de despliegue**: *releases* publicadas.
- **Tiempo de espera de los cambios**: mediana, en horas, entre el primer *commit* de cada PR fusionado y la publicación de la *release* que lo incluye.
- **Tasa de fallos de los cambios**: *issues* con la etiqueta `regresion` abiertas en el periodo, divididas entre las *releases*.
- **Tiempo de recuperación**: mediana, en horas, entre la apertura y el cierre de las *issues* con la etiqueta `incidente`.

El mensaje muestra cada métrica junto al valor de las cuatro semanas anteriores, con una flecha que indica si ha mejorado. Explica en `docs/metricas.md` cómo se calcula cada una, sus limitaciones (por ejemplo, que una *release* no siempre es un despliegue a producción) y por qué el equipo no debe usarlas para evaluar a las personas.

---

## Proyecto final · MiTienda integrada

{{< practica etiqueta="Proyecto" num="UD06" tipo="Proyecto" duracion="0,5 h" nivel="3" ra="RA1-RA3" entorno="GitHub · Mattermost" entrega="Defensa en clase (10 min)" >}}

Cierra el proyecto. El canal `#mitienda` del equipo debe estar conectado al repositorio, a la CI y a las alertas, con la orden `/mitienda` operativa y la política de avisos documentada.

En la **defensa** (10 minutos, en pareja) recorres en directo el ciclo completo:

1. Alguien informa de un error con el formulario y llega el aviso al canal.
2. Encontráis el *commit* culpable con `git bisect run`.
3. Abrís el PR de corrección: la validación local, el análisis y las pruebas pasan, y la CI construye la imagen y la escanea.
4. El PR entra por la cola de fusión, la *issue* se cierra y release-please publica la versión de parche con su imagen firmada.
5. El resultado de cada paso aparece en `#mitienda-ci` y la tarjeta llega a *Done* en el tablero.

Después responded a dos preguntas sobre las decisiones del pipeline (por qué cada comprobación está donde está y qué haríais si la CI tardara 20 minutos).
