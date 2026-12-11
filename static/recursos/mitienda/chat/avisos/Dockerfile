FROM debian:13-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends webhook curl jq ca-certificates \
 && rm -rf /var/lib/apt/lists/*
COPY --chmod=0444 hooks.json /etc/webhook/hooks.json
COPY --chmod=0555 mitienda.sh /etc/webhook/mitienda.sh
USER nobody
EXPOSE 9000
CMD ["webhook", "-hooks", "/etc/webhook/hooks.json", "-template", "-port", "9000", "-verbose"]
