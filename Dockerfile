FROM python:3.12-slim AS base
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_DISABLE_PIP_VERSION_CHECK=1

FROM base AS deps
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM base
COPY --from=deps /install /usr/local
RUN groupadd --system hr && useradd --system --gid hr --home-dir /opt/hr hr
WORKDIR /opt/hr
COPY --chown=hr:hr alembic.ini ./
COPY --chown=hr:hr migrations migrations
COPY --chown=hr:hr app app
USER hr
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=15s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"
# python -m app: alembic upgrade head, затем uvicorn
CMD ["python", "-m", "app"]
