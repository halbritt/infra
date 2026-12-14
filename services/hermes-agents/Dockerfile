ARG PYTHON=python:3.14-slim-trixie
FROM ${PYTHON}
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/opt/hermes:/opt/packages \
    HOME=/opt/data HERMES_HOME=/opt/data API_SERVER_ENABLED=true \
    API_SERVER_HOST=127.0.0.1 API_SERVER_PORT=8642
COPY libsqlite3.so.0 /opt/lib/libsqlite3.so.0
ENV LD_LIBRARY_PATH=/opt/lib
COPY packages /opt/packages
COPY app /opt/hermes
COPY bridge.py /opt/bridge.py
WORKDIR /opt/data
RUN HOME=/tmp HERMES_HOME=/tmp python -c "import sqlite3, aiohttp, hermes_cli.main, gateway.platforms.api_server; assert sqlite3.sqlite_version >= '3.53.4'"
USER 61001:61001
ENTRYPOINT ["python","/opt/bridge.py"]
