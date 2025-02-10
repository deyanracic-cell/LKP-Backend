FROM python:3.10

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV APP__HOME_DIR=/app

RUN apt update -y && \
    apt install --no-install-recommends -y \
        libpython3-dev \
        libpq-dev \
        gcc && \
    rm -rf /var/lib/apt/lists/*

RUN pip install --upgrade pip

RUN apt-get update && apt-get install -y supervisor

WORKDIR $APP__HOME_DIR

COPY ./ $APP__HOME_DIR

RUN pip install -r requirements.txt

RUN pip install gunicorn

RUN mkdir -p /var/log/supervisor

RUN mkdir -p $APP__HOME_DIR/media
RUN mkdir -p $APP__HOME_DIR/logs
RUN mkdir -p $APP__HOME_DIR/docs

COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf
COPY migrate_db.py $APP__HOME_DIR/migrate_db.py

EXPOSE 8080

CMD ["/usr/bin/supervisord"]
