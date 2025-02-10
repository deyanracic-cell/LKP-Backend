FROM python:3.10

RUN apt-get update && apt-get install -y supervisor

WORKDIR /app

COPY ./ /app

RUN pip install -r requirements.txt

RUN pip install gunicorn

EXPOSE 8080

RUN mkdir -p /var/log/supervisor

RUN mkdir -p /app/media
RUN mkdir -p /app/logs
RUN mkdir -p /app/docs

COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf
COPY ./migrate_db.py /home/dev/www/lkp_fa/migrate_db.py

CMD ["/usr/bin/supervisord"]
