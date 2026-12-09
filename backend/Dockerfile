FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN pip install --no-cache-dir uv && useradd --create-home appuser
COPY pyproject.toml uv.lock* ./
RUN uv sync --no-dev --no-install-project || (uv lock && uv sync --no-dev --no-install-project)
COPY app ./app
COPY migrations ./migrations
COPY alembic.ini ./alembic.ini
RUN chown -R appuser:appuser /app
USER appuser
EXPOSE 8000
CMD ["uv", "run", "--no-sync", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
