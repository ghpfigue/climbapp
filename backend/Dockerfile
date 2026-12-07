FROM ghcr.io/astral-sh/uv:0.11.18 AS uv

FROM python:3.14-slim AS base
ENV PATH="/app/.venv/bin:${PATH}" \
    PYTHONUNBUFFERED=1 \
    UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY --from=uv /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

FROM base AS development
RUN uv sync --locked
COPY . .
ENTRYPOINT ["sh", "/app/entrypoint.sh"]

FROM base AS production
ENV DJANGO_SETTINGS_MODULE=config.settings.prod
COPY manage.py entrypoint.sh ./
COPY config/ ./config/
COPY apps/ ./apps/
COPY shared_kernel/ ./shared_kernel/
EXPOSE 8000
ENTRYPOINT ["sh", "/app/entrypoint.sh"]
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "config.wsgi:application"]
