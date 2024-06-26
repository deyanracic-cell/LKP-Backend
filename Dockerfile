FROM python:3.10

RUN apt-get update && apt-get install -y supervisor

WORKDIR /app

COPY ./ /app

RUN pip install -r requirements.txt

RUN pip install gunicorn

EXPOSE 8080

RUN mkdir -p /var/log/supervisor

COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

CMD ["/usr/bin/supervisord"]
