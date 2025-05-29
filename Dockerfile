FROM python:3.10

ARG REQUIREMENTS_FILE=requirements.txt

RUN apt-get update && apt-get install -y supervisor

WORKDIR /app

COPY ./ /app

RUN cp .pip.conf /etc/pip.conf && pip install -r ${REQUIREMENTS_FILE}

RUN pip install gunicorn

EXPOSE 8080

RUN mkdir -p /var/log/supervisor

RUN mkdir -p /app/media
RUN mkdir -p /app/logs
RUN mkdir -p /app/docs

COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

RUN ["chmod", "+x", "/app/entrypoint-web.sh"]