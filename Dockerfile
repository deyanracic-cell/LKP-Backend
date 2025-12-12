FROM python:3.10

# COPY .pip.conf /etc/pip.conf
# COPY .uv.toml /etc/uv/uv.toml
RUN pip install uv

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv export --format=requirements-txt --output-file=requirements.txt --no-hashes

RUN uv pip install --system -r requirements.txt
RUN uv pip install --system gunicorn

COPY ./ /app

EXPOSE 8009

RUN mkdir -p /app/media
RUN mkdir -p /app/logs
RUN mkdir -p /app/docs

COPY ./entrypoint-web.sh /app/entrypoint-web.sh
RUN ["chmod", "+x", "/app/entrypoint-web.sh"]
