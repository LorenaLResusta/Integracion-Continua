#!/bin/sh
# Orden /mitienda de Mattermost. La llama webhook con: <usuario> <texto>
# Solo acepta las órdenes de la lista: nunca ejecuta el texto recibido.
set -eu
usuario=${1:-desconocido}
orden=${2:-ayuda}
api="https://api.github.com/repos/${GH_REPO}"

responder() {   # $1 texto, $2 ephemeral (solo quien escribe) o in_channel (todo el canal)
  jq -nc --arg t "$1" --arg tipo "${2:-ephemeral}" '{response_type: $tipo, text: $t}'
}
github() {
  curl -fsS --max-time 8 \
    -H "Authorization: Bearer ${GH_TOKEN}" \
    -H "Accept: application/vnd.github+json" \
    -H "X-GitHub-Api-Version: 2022-11-28" "$@"
}

case "$orden" in
  ci)
    if github -X POST "$api/actions/workflows/ci.yml/dispatches" -d '{"ref":"main"}' >/dev/null; then
      responder "@${usuario} ha lanzado la CI de main. El resultado llegará a este canal." in_channel
    else
      responder "No se ha podido lanzar la CI. Revisa el token y que ci.yml tenga workflow_dispatch."
    fi ;;
  estado)
    if ultima=$(github "$api/actions/workflows/ci.yml/runs?branch=main&per_page=1" \
        | jq -r '.workflow_runs[0] | "\(.conclusion // .status) · \(.head_commit.message | split("\n")[0]) · \(.html_url)"'); then
      responder "Última CI de main: ${ultima}"
    else
      responder "No se ha podido consultar GitHub."
    fi ;;
  *)
    responder "Órdenes disponibles: /mitienda ci · /mitienda estado" ;;
esac
