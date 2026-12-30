---
title: "UD06 · Teoría"
weight: 1
bookToc: true
---

# UD06 · Comunicación y colaboración

## Resumen del tema

La integración continua produce información constantemente: un PR aprobado, una CI que falla, una *release* nueva, una alerta en producción. Si esa información se queda en GitHub, nadie la ve a tiempo. En esta unidad conectas el repositorio con el **canal del equipo**, decides **qué merece un aviso** y aprendes a seguir el rastro de un error hasta el **cambio que lo introdujo**.

{{< ra "RA3:a,b,c,d" >}}

### Objetivos de aprendizaje

- Usar una plataforma de comunicación y una herramienta de gestión de proyectos con el equipo.
- Conectarlas con el repositorio en los dos sentidos: avisos que llegan al chat y órdenes que salen de él.
- Configurar notificaciones útiles sobre la CI, las tareas, las versiones y las alertas.
- Relacionar cada error con el *commit* que lo provocó y con el que lo corrige.

---

## 1. Plataformas de comunicación y de gestión

Un equipo DevOps trabaja con dos tipos de herramientas que se complementan:

| Tipo | Para qué | Ejemplos |
|---|---|---|
| **Comunicación** (chat de equipo) | Conversación diaria, avisos automáticos, coordinación durante un incidente | Mattermost, Slack, Microsoft Teams, Rocket.Chat, Zulip |
| **Gestión de proyectos** | Qué hay que hacer, quién lo hace, en qué estado está | GitHub Projects, GitLab Issues, Jira, Taiga, OpenProject |

En este módulo usarás **Mattermost**, que es de código abierto y se instala con Docker en tu máquina, y **GitHub Projects**, que ya conoces de la UD05. Los conceptos se trasladan a cualquier otra pareja de herramientas.

### Cómo se organiza el chat

- **Canales por propósito**, no por persona: `#mitienda` (conversación), `#mitienda-ci` (avisos automáticos), `#alertas` (producción), `#incidentes` (solo mientras dura uno).
- **Hilos** para cada tema: la respuesta a un aviso va en su hilo y el canal sigue legible.
- **Los avisos automáticos, en su propio canal**: si se mezclan con la conversación, el equipo deja de leerlos.
- **Decisiones fuera del chat**: lo que se decide en una conversación se apunta en la *issue* o en el PR, que es donde se buscará dentro de seis meses.

### El tablero

Un tablero de GitHub Projects muestra las *issues* y los PR con campos propios (estado, prioridad, iteración, estimación). Sus **flujos de trabajo integrados** mueven las tarjetas solos: una *issue* nueva entra en *Todo*, un PR enlazado la pasa a *In progress* y al cerrarla pasa a *Done*. Así, el estado del tablero se deriva del trabajo real y nadie tiene que actualizarlo a mano.

## 2. Interconectar el repositorio y el chat

La comunicación entre herramientas se apoya en dos mecanismos HTTP:

```mermaid
flowchart LR
    GH[GitHub<br/>repositorio y CI] -- "webhook saliente<br/>(evento → JSON)" --> R[Receptor]
    R -- "webhook entrante<br/>(POST JSON)" --> MM[Mattermost<br/>canal]
    MM -- "orden /mitienda<br/>(POST con token)" --> A[Servicio de órdenes]
    A -- "API REST<br/>(token de grano fino)" --> GH
```

| Mecanismo | Dirección | Cómo funciona |
|---|---|---|
| **Webhook entrante** | Exterior → chat | Mattermost da una URL secreta. Quien hace un `POST` con JSON a esa URL publica un mensaje en el canal. |
| **Webhook saliente / evento** | Repositorio → exterior | GitHub envía un `POST` con el evento (push, issue, release…) a una URL o lanza un flujo de trabajo de Actions. |
| **Orden con barra** (*slash command*) | Chat → exterior | Al escribir `/mitienda ci`, Mattermost hace un `POST` a un servicio con el texto, el usuario y un **token** que identifica la orden. |
| **API REST** | Cualquiera → repositorio | El servicio actúa sobre GitHub (lanzar un flujo, comentar, etiquetar) con un token de permisos mínimos. |
| **Aplicación o *plugin*** | Ambas | Integración ya hecha (por ejemplo, el *plugin* de GitHub para Mattermost). Cómoda, pero necesita que GitHub alcance el servidor desde Internet. |

### ¿Quién alcanza a quién?

GitHub está en Internet y tu Mattermost está en una máquina del laboratorio. GitHub **no puede** llamar a tu Mattermost, pero tu máquina **sí** puede llamar a GitHub. Por eso los avisos los envía un **runner autoalojado** instalado en la máquina `ci`: el flujo de trabajo se dispara en GitHub y se ejecuta en tu red, desde donde Mattermost es accesible. En una empresa, Mattermost tendría una dirección pública y se podrían usar los webhooks de GitHub directamente.

### Seguridad de las integraciones

Una integración es una puerta de entrada. Reglas mínimas:

- **Las URL de los webhooks y los tokens son secretos**: van en los *secrets* de GitHub o en un `.env` que no se sube.
- **Permisos mínimos**: el token del servicio de órdenes solo tiene *Actions: read and write* sobre un único repositorio.
- **Comprobar quién llama**: el servicio de órdenes solo responde si el token de Mattermost coincide.
- **Lista cerrada de órdenes**: el texto que llega del chat nunca se ejecuta; se compara con una lista (`ci`, `estado`).
- **Inyección en los flujos de trabajo**: el título de una *issue* lo escribe cualquiera. Nunca lo metas en un script con `${{ github.event.issue.title }}`; léelo del fichero del evento o pásalo por una variable de entorno.
- **Runner autoalojado solo con eventos seguros**: `issues`, `release`, `workflow_run`, `schedule`. Nunca `pull_request`, que ejecutaría en tu máquina el código de cualquier PR.

## 3. Notificaciones que sirven

Un aviso solo es útil si alguien tiene que **hacer algo** al leerlo. El exceso de avisos produce **fatiga**: el equipo silencia el canal y se pierde el aviso importante.

| Avisar | No avisar |
|---|---|
| La CI falla en `main` o en la cola de fusión | Cada CI que pasa en una rama de trabajo |
| La CI vuelve a pasar en `main` (se ha arreglado) | Cada *push* |
| Una *issue* con la etiqueta `error` o `urgente`, o que se te asigna | Cada comentario |
| Una *release* publicada | Cada etiqueta de imagen |
| Una alerta de producción que pide actuar, y cuando se resuelve | Alertas informativas, que van a un panel |

### Qué lleva un buen aviso

- **Qué** ha pasado, en el título (`CI failure · main`).
- **Dónde** mirar: un enlace directo a la ejecución, la *issue* o la alerta.
- **Quién** lo ha provocado o a quién le toca.
- **Gravedad**, con un color o una etiqueta coherentes en todos los avisos.

{{< ilustra id="ud06-aviso" alt="Dos avisos en el chat. El malo dice: ha fallado. El bueno dice qué ha fallado, dónde, desde cuándo, a quién le toca y lleva el enlace al registro." pie="Con el segundo se puede empezar a trabajar sin preguntar nada." >}}

### Alertas de producción

En [Metodología DevOps](https://lorenalresusta.github.io/Metodologia-DevOps/) Prometheus evaluaba las reglas y **Alertmanager** decidía a quién avisar. Alertmanager **agrupa** las alertas relacionadas en un solo mensaje, **inhibe** las menos graves cuando ya hay una crítica del mismo problema, permite **silenciarlas** durante un mantenimiento y avisa también cuando la alerta **se resuelve**. Mattermost acepta el formato de mensajes de Slack, así que Alertmanager le envía avisos con su receptor `slack_configs`.

### Estado de las tareas

Los cambios de estado relevantes de una tarea (abierta, asignada, etiquetada como error, cerrada) se pueden anunciar en el canal del equipo con los eventos `issues` de GitHub. Para el resto, el tablero es la fuente de verdad: el chat no sustituye al tablero.

> [!TIP]
> **Antes de crear un aviso, decide qué hará quien lo lea.** Si la respuesta es «nada», no es un aviso: es ruido.

## 4. Relacionar los errores con el código

Cuando aparece un error, hay que responder tres preguntas: **qué cambio lo introdujo**, **qué cambio lo corrige** y **qué versiones están afectadas**. La trazabilidad que has construido en las unidades anteriores lo hace posible.

```mermaid
flowchart LR
    I["Issue #23<br/>[error] total mal redondeado"] -- "Fixes #23" --> PR[PR de corrección]
    PR --> C2["commit fix:<br/>(incluye prueba)"]
    B[git bisect] -- "primer commit malo" --> C1["commit 3f2a1c9<br/>refactor: simplifica el cálculo"]
    C1 -. "introducido en" .-> I
    C2 --> R[release v1.2.1]
```

### La incidencia

Un **formulario de *issue*** (`.github/ISSUE_TEMPLATE/error.yml`) obliga a dar lo que se necesita para investigar: qué ocurre, cómo reproducirlo, en qué **versión o commit** aparece y cuál fue la **última versión buena**. Las etiquetas `error` y `sin-revisar` se ponen solas.

### Encontrar el *commit* culpable

| Herramienta | Pregunta que responde |
|---|---|
| `git bisect` | ¿Qué *commit* concreto rompió esto? Búsqueda binaria entre una versión buena y una mala: con 1000 *commits*, unas 10 pruebas. |
| `git bisect run <prueba>` | Lo mismo, automático: Git ejecuta la prueba en cada paso (0 = bueno, 1-127 = malo, 125 = no se puede probar). |
| `git blame -w -C <fichero>` | ¿Quién cambió por última vez cada línea, y en qué *commit*? `-w` ignora espacios y `-C` sigue el código movido. |
| `git log -S '<texto>'` | ¿En qué *commits* apareció o desapareció este texto? |
| `git log --grep 'Fixes #23'` | ¿Qué *commit* corrige esta incidencia? |

Las **versiones afectadas** se obtienen del *commit* culpable con `git tag --contains <sha>`.

### Cerrar el círculo

1. La corrección empieza por una **prueba** que reproduce el error y falla.
2. El *commit* es convencional, `fix:`, y enlaza la incidencia (`Fixes #23`) y el origen (`Introducido en 3f2a1c9`).
3. La incidencia recibe un comentario con el *commit* culpable y las versiones afectadas, y la etiqueta `regresion` si algo que funcionaba dejó de hacerlo.
4. release-please publica la versión de parche, y las notas enlazan la corrección.

## 5. Medir el equipo: las métricas DORA

Las cuatro métricas del programa de investigación **DORA** miden si la entrega funciona, con datos que ya tienes en GitHub:

| Métrica | Qué mide | De dónde sale |
|---|---|---|
| **Frecuencia de despliegue** | Cuántas veces se publica | *Releases* o despliegues a producción |
| **Tiempo de espera de los cambios** | Desde el *commit* hasta producción | Fecha del primer *commit* del PR → fecha de la *release* que lo incluye |
| **Tasa de fallos de los cambios** | Qué parte de las publicaciones causa un error | *Issues* con la etiqueta `regresion` / *releases* |
| **Tiempo de recuperación** | Cuánto se tarda en arreglar un fallo en producción | Apertura → cierre de las *issues* `incidente` |

Las métricas sirven para que el equipo **mejore su proceso**, comparándose consigo mismo a lo largo del tiempo. No sirven para comparar personas ni para ponerles nota: si se usan así, la gente aprende a maquillarlas.

{{< ilustra id="ud01-dora" alt="Las cuatro métricas DORA. Dos de velocidad: cada cuánto se despliega y cuánto tarda un cambio en llegar. Dos de estabilidad: qué parte de los cambios falla y cuánto se tarda en recuperar." pie="Dos miden rapidez y dos miden estabilidad: hacen falta las cuatro." >}}

## Resumen

- Chat para conversar y avisar; tablero para decidir y seguir el trabajo. Canales por propósito, avisos en su propio canal.
- **Webhooks entrantes** (al chat), **eventos** del repositorio y **órdenes con barra** (desde el chat), siempre con secretos fuera de Git, permisos mínimos y listas cerradas.
- Solo se avisa de lo que pide actuar, con qué, dónde, quién y gravedad. Alertmanager agrupa, inhibe y avisa también de la resolución.
- Formulario de error, `git bisect run`, `blame` y `log -S` para llegar al *commit* culpable; `fix:` + prueba + `Fixes #n` para cerrarlo.
- Las métricas DORA miden el proceso, no a las personas.

## Autoevaluación

{{< quiz >}}
- q: "Tu Mattermost está en la red del laboratorio. ¿Cómo llegan los avisos de GitHub al canal?"
  options: ["Con un webhook de GitHub apuntando a 192.168.56.10", "Con un flujo de trabajo que se ejecuta en un runner autoalojado del laboratorio", "No es posible", "Abriendo el puerto 8065 del router del instituto"]
  answer: 1
  explain: "GitHub no alcanza la red privada, pero el runner autoalojado sí alcanza GitHub y Mattermost."
- q: "¿Qué evento NO debe ejecutarse nunca en un runner autoalojado de un repositorio con colaboradores externos?"
  options: ["release", "issues", "pull_request", "schedule"]
  answer: 2
  explain: "pull_request ejecuta el código del PR, que puede venir de cualquiera, en tu máquina."
- q: "¿Por qué no se escribe `${{ github.event.issue.title }}` dentro de un `run:`?"
  options: ["Porque no funciona", "Porque el título lo escribe cualquiera y podría inyectar órdenes en el script", "Porque es más lento", "Porque los títulos no tienen acentos"]
  answer: 1
  explain: "La expresión se sustituye antes de ejecutar el script: un título malicioso se convierte en código."
- q: "Hay 512 commits entre la versión buena y la mala. ¿Cuántas pruebas necesita git bisect, aproximadamente?"
  options: ["512", "256", "9", "1"]
  answer: 2
  explain: "La búsqueda binaria divide el intervalo a la mitad en cada paso: log2(512) = 9."
- q: "¿Para qué NO deben usarse las métricas DORA?"
  options: ["Para ver si el equipo mejora", "Para detectar cuellos de botella", "Para evaluar a cada persona del equipo", "Para decidir dónde automatizar"]
  answer: 2
  explain: "Miden el sistema de entrega; usarlas para evaluar personas las distorsiona."
{{< /quiz >}}

## Recursos

{{< recurso tipo="Docs" titulo="Webhooks entrantes" autor="Mattermost" url="https://developers.mattermost.com/integrate/webhooks/incoming/" desc="Formato de los mensajes, adjuntos y opciones." >}}
{{< recurso tipo="Docs" titulo="Órdenes con barra" autor="Mattermost" url="https://developers.mattermost.com/integrate/slash-commands/custom/" desc="Qué envía Mattermost y cómo responder." >}}
{{< recurso tipo="Docs" titulo="Endurecimiento de seguridad de GitHub Actions" autor="GitHub Docs" url="https://docs.github.com/es/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions" desc="Inyección de scripts, secretos y runners autoalojados." >}}
{{< recurso tipo="Docs" titulo="git bisect" autor="Pro Git" url="https://git-scm.com/book/es/v2/Herramientas-de-Git-Depuraci%C3%B3n-con-Git" desc="Depuración con blame y bisect." >}}
{{< recurso tipo="Docs" titulo="Configuración de Alertmanager" autor="Prometheus" url="https://prometheus.io/docs/alerting/latest/configuration/" desc="Rutas, agrupación, inhibición y receptores." >}}
{{< recurso tipo="Web" titulo="DORA" autor="Google Cloud" url="https://dora.dev/" desc="Las métricas, la investigación y la guía para medirlas." >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud06-comunicacion/ud06-juego/): quiz, parejas y caza de errores.
