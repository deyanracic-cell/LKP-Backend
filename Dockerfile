FROM python:3.10

ARG REQUIREMENTS_FILE=requirements.txt

RUN apt-get update

WORKDIR /app

COPY ./ /app

RUN cp .pip.conf /etc/pip.conf && pip install -r ${REQUIREMENTS_FILE}

RUN pip install gunicorn

EXPOSE 8080

RUN mkdir -p /app/media
RUN mkdir -p /app/logs
RUN mkdir -p /app/docs

COPY ./entrypoint-web.sh /app/entrypoint-web.sh
RUN ["chmod", "+x", "/app/entrypoint-web.sh"]