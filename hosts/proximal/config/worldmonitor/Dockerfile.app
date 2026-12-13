FROM ghcr.io/koala73/worldmonitor-selfhosted@sha256:6e5a7b9e3b77c8f4c17b432a7f91782dd9103b3f50bbc6838fc81a3dd3153b82
# 2026-12-12. RSS requests can occupy all six upstream slots longer than
# Redis's 1s rate-limit deadline. Keep only this stack's cache off that queue.
# URL validation, session checks and the rate limiter itself are unchanged.
RUN echo '543b1058f3026a7b513807bdfe6882399e22caa3eba06ade24aeebb4af51e901  /app/local-api-server.mjs' | sha256sum -c - && \
    sed -i "s@const holdsUpstreamSlot = @const holdsUpstreamSlot = url.origin !== 'http://redis-rest' \&\& @" /app/local-api-server.mjs && \
    grep -Fq "url.origin !== 'http://redis-rest' && !sidecarSelfFetchOrigins.has(url.origin)" /app/local-api-server.mjs && \
    node --check /app/local-api-server.mjs
USER root
COPY worldmonitor-source.tar.gz /usr/share/nginx/html/
RUN cd /usr/share/nginx/html && \
    sed -i 's|</body>|<a href="/worldmonitor-source.tar.gz" download style="position:fixed;bottom:1px;right:10px;z-index:5000;font:12px/20px monospace;color:inherit;background:inherit">Source (AGPL)</a></body>|' dashboard*.html && \
    rm -f dashboard*.html.br dashboard*.html.gz
USER appuser
