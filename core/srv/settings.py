import os
from socket import gethostname


def is_production():
    production_servers = ["rn-lkp02", "lkp-new"]
    return gethostname().lower() in production_servers


def set_settings():
    production = is_production()

    if production:
        os.environ["SERVER_URL"] = "https://rn-lkp02.samberi.com"
        os.environ["LKP_AUTHORIZATION"] = "SFRUUFNlcnZpY2UxYzpoSHNuZDIzOXNTVUBmamRkM3JlZmd2dHJlZGM="
        os.environ["SERVER_DC"] = "http://rn-datacenter01.samberi.com/"
        os.environ["DC_AUTHORIZATION"] = "TG95YWxpdHk6ODcyNjQ4MTIz"
        os.environ["MONGODB_IP"] = "10.21.11.197"
        os.environ["MONGODB_PORT"] = "27017"
        os.environ["LKP_1C_URL"] = "http://rn-lkp.samberi.com/lkp/hs/api/"
        os.environ["LOGS_DIR"] = "/var/share/logs"
        os.environ["LKP_CORPORTAL_URL"] = "https://corportal.samberi.com/"
        os.environ["LKP_CORPORTAL_AUTHORIZATION"] = "bGtwOmttc2NRTHo/Vm4="
        os.environ["UNRELIABLE_URL"] = "http://rn-app03/unreliable/hs/outstaffers/"
        os.environ["UNRELIABLE_AUTHORIZATION"] = "Basic b3V0c3RhZmZlcjptQTF3bzBkdQ=="
        os.environ["REDIS_URL"] = "redis://localhost:6379/0"
        os.environ["REDIS_PORT"] = "6379"
        os.environ["REDIS_HOST"] = "localhost"

        kafka_urls = "rn-kafka11.samberi.com, rn-kafka12.samberi.com, rn-kafka13.samberi.com, "
        kafka_urls = kafka_urls + "rn-kafka14.samberi.com, rn-kafka15.samberi.com"
        os.environ["KAFKA_URL"] = kafka_urls
        os.environ["KAFKA_USER"] = "lkpweb"
        os.environ["KAFKA_PASSWORD"] = "nBSYRu"
        os.environ["KAFKA_FORM_STATUS_TOPIC"] = "nevada.rn.lkp.reactions"
        os.environ["KAFKA_WARES_GROUPS_TOPIC"] = "nevada.rn.operative.deferral-plan-sed"

    else:
        os.environ["SERVER_URL"] = "http://rn-webdev01.samberi.com:8080"
        os.environ["LKP_AUTHORIZATION"] = "SFRUUFNlcnZpY2UxYzpoSHNuZDIzOXNTVUBmamRkM3JlZmd2dHJlZGM="
        os.environ["SERVER_DC"] = "http://rn-datacenter01.samberi.com/"
        os.environ["DC_AUTHORIZATION"] = "TG95YWxpdHk6ODcyNjQ4MTIz"
        os.environ["MONGODB_IP"] = "rn-webdev01.samberi.com"
        os.environ["MONGODB_PORT"] = "27017"
        os.environ["LKP_1C_URL"] = "http://or-server.samberi.com/test_LKP_zavarin/hs/api/"
        # os.environ['LKP_1C_URL'] = 'http://or-server.samberi.com/LKP_Bogomyakov/hs/api/'
        os.environ["LKP_CORPORTAL_URL"] = "https://cp-w01-sand.samberi.com/"
        # os.environ['LKP_CORPORTAL_URL'] = 'https://corportal.samberi.com/api/lkp/'
        os.environ["LKP_CORPORTAL_AUTHORIZATION"] = "bGtwOmttc2NRTHo/Vm4="
        os.environ["UNRELIABLE_URL"] = "http://opt-buh-dev.sweetland.local/copy_unreliable_mitskevich/hs/outstaffers"
        # os.environ['UNRELIABLE_AUTHORIZATION'] = 'Basic 0JHQvtCz0L7QvNGP0LrQvtCy0JU6MTQxODYzMA=='
        os.environ["UNRELIABLE_AUTHORIZATION"] = "Basic T3V0c3RhZmY6MTIzMzIx"

        os.environ["KAFKA_URL"] = "rn-kafka-dev01.samberi.com:9092"
        os.environ["KAFKA_USER"] = "lkpweb"
        os.environ["KAFKA_PASSWORD"] = "nBSYRu"
        os.environ["KAFKA_FORM_STATUS_TOPIC"] = "test-nevada.rn.lkp.reactions"
        os.environ["KAFKA_WARES_GROUPS_TOPIC"] = "nevada.rn.operative.deferral-plan-sed"

    os.environ["IDOC_1C_BASE_URL"] = "http://rn-sed.samberi.com/rn_sed/hs"

    os.environ["SMS_SECRET_KEY"] = "LKPTokenProtected"

    os.environ["AUTH_SCHEMA"] = "JWT"  # JWT это формат токена, а схема должна быть Bearer
    os.environ["ACCESS_TOKEN_EXPIRES"] = "60"
    os.environ["REFRESH_TOKEN_EXPIRES"] = str(60 * 24 * 3)  # 3 days

    os.environ["IDOC_1C_USER"] = "WebLKP"
    os.environ["IDOC_1C_PASSWORD"] = "Su1ky1hi"

    os.environ[
        "LOCAL_SUBNETS"
    ] = """
    127.0.0.0/8
    10.0.0.0/8
    192.168.0.0/16
    172.16.0.0/12
    """

    os.environ[
        "WHITE_SUBNETS"
    ] = """
    37.29.0.0/16
    80.83.0.0/16
    85.26.0.0/16
    """
