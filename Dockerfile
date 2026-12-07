FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLCONFIGDIR=/tmp/da301-matplotlib \
    OPENBLAS_NUM_THREADS=1 \
    OMP_NUM_THREADS=1

WORKDIR /opt/da301
COPY web_app/requirements.txt /tmp/da301-requirements.txt
RUN pip install --no-cache-dir --no-compile -r /tmp/da301-requirements.txt \
    && useradd --system --uid 10001 --no-create-home da301

COPY agent_core/ agent_core/
COPY skills/ skills/
COPY tests/independent_kpi_audit.py tests/independent_kpi_audit.py
COPY web_app/api/ web_app/api/
COPY web_app/assets/de07.zip web_app/assets/de07.zip

USER da301
EXPOSE 10000
CMD ["sh", "-c", "exec python -m uvicorn web_app.api.index:app --host 0.0.0.0 --port \"${PORT:-10000}\""]
