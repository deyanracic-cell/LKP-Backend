# Multi-stage Docker build for FastAPI application with UV
FROM python:3.10-slim AS base

RUN apt-get update && apt-get install -y \
    supervisor \
    curl \
    && curl -LsSf https://astral.sh/uv/install.sh | sh \
    && apt-get purge -y curl && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*

ENV PATH="/root/.local/bin:$PATH"

WORKDIR /app

FROM base AS builder

COPY --from=base /root/.local/bin/uv /root/.local/bin/uv

ENV PATH="/root/.local/bin:$PATH"

COPY pyproject.toml ./
COPY .pip.conf ./

ARG ENV_TYPE=base
RUN set -e; \
    export UV_INDEX_URL="https://nexus.samberi.com/repository/py-pi-proxy/simple" && \
    export UV_TRUSTED_HOST="nexus.samberi.com" && \
    if [ "${ENV_TYPE}" = "dev" ]; then \
        (uv pip install --system --no-cache -e ".[dev]" || \
         (echo "Nexus unavailable, falling back to PyPI" && \
          unset UV_INDEX_URL UV_TRUSTED_HOST && \
          uv pip install --system --no-cache -e ".[dev]")); \
    elif [ "${ENV_TYPE}" = "prod" ]; then \
        (uv pip install --system --no-cache -e ".[prod]" || \
         (echo "Nexus unavailable, falling back to PyPI" && \
          unset UV_INDEX_URL UV_TRUSTED_HOST && \
          uv pip install --system --no-cache -e ".[prod]")); \
    else \
        (uv pip install --system --no-cache -e . || \
         (echo "Nexus unavailable, falling back to PyPI" && \
          unset UV_INDEX_URL UV_TRUSTED_HOST && \
          uv pip install --system --no-cache -e .)); \
    fi

RUN uv pip install --system gunicorn

# Final stage
FROM base

RUN mkdir -p /var/log/supervisor \
    && mkdir -p /app/media \
    && mkdir -p /app/logs \
    && mkdir -p /app/docs

COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

COPY ./ /app

RUN chmod +x /app/entrypoint-web.sh

EXPOSE 8080

CMD ["/app/entrypoint-web.sh"]