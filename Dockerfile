FROM node:24-bookworm-slim AS frontend

WORKDIR /build/web_app
ENV NEXT_TELEMETRY_DISABLED=1
RUN corepack enable && corepack prepare pnpm@10.32.1 --activate
COPY web_app/package.json web_app/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY web_app/ ./
ENV DA301_STATIC_EXPORT=1
RUN pnpm build

FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLCONFIGDIR=/tmp/da301-matplotlib \
    OPENBLAS_NUM_THREADS=1 \
    OMP_NUM_THREADS=1 \
    DA301_STATIC_DIR=/opt/da301/web_app/out \
    DA301_ALLOWED_ORIGINS=https://da301-nbvt.vercel.app,https://da301-three.vercel.app

WORKDIR /opt/da301
COPY web_app/requirements.txt /tmp/da301-requirements.txt
RUN pip install --no-cache-dir --no-compile -r /tmp/da301-requirements.txt \
    && useradd --system --uid 10001 --no-create-home da301

COPY agent_core/ agent_core/
COPY skills/ skills/
COPY tests/independent_kpi_audit.py tests/independent_kpi_audit.py
COPY web_app/api/ web_app/api/
COPY web_app/assets/de07.zip web_app/assets/de07.zip
COPY --from=frontend /build/web_app/out/ web_app/out/

USER da301
EXPOSE 10000
CMD ["sh", "-c", "exec python -m uvicorn web_app.api.index:app --host 0.0.0.0 --port \"${PORT:-10000}\""]
