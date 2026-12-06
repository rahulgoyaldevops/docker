# syntax=docker/dockerfile:1.7
FROM nginxinc/nginx-unprivileged:1.27-alpine

LABEL org.opencontainers.image.title="edge-nginx" \
      org.opencontainers.image.description="Unprivileged NGINX reverse proxy hardened for read-only rootfs" \
      org.opencontainers.image.source="https://github.com/rahulgoyaldevops/docker" \
      org.opencontainers.image.licenses="MIT"

USER root
RUN apk upgrade --no-cache \
    && rm -f /etc/nginx/conf.d/default.conf
COPY --chown=101:101 nginx.conf /etc/nginx/nginx.conf

USER 101:101
EXPOSE 8080

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD ["wget", "--quiet", "--tries=1", "--spider", "http://127.0.0.1:8080/healthz"]
