import os
from socket import gethostname


def is_production():
    production_servers = ['rn-lkp02', 'lkp-new']
    return gethostname().lower() in production_servers


def set_settings():
    production = is_production()

    if production:
        os.environ['SERVER_URL'] = 'https://rn-lkp02.samberi.com'
        os.environ['LKP_AUTHORIZATION'] = 'SFRUUFNlcnZpY2UxYzpoSHNuZDIzOXNTVUBmamRkM3JlZmd2dHJlZGM='
        os.environ['SERVER_DC'] = 'http://rn-datacenter01.samberi.com/'
        os.environ['DC_AUTHORIZATION'] = 'TG95YWxpdHk6ODcyNjQ4MTIz'
        os.environ['MONGODB_IP'] = '10.21.11.197'
        os.environ['LKP_1C_URL'] = 'http://rn-lkp.samberi.com/lkp/hs/api/'
        os.environ['LOGS_DIR'] = '/var/share/logs'
        os.environ['DOCS_DIR'] = '/var/share/docs'
    else:
        os.environ['SERVER_URL'] = 'https://rn-lkp-fe01-test.samberi.com'
        os.environ['LKP_AUTHORIZATION'] = 'SFRUUFNlcnZpY2UxYzpoSHNuZDIzOXNTVUBmamRkM3JlZmd2dHJlZGM='
        os.environ['SERVER_DC'] = 'http://rn-datacenter01.samberi.com/'
        os.environ['DC_AUTHORIZATION'] = 'TG95YWxpdHk6ODcyNjQ4MTIz'
        os.environ['MONGODB_IP'] = '10.21.11.198'
        os.environ['LKP_1C_URL'] = 'http://or-server.samberi.com/test_LKP_zavarin/hs/api/'
        os.environ['DOCS_DIR'] = '/var/share/docs'
        # os.environ['LKP_1C_URL'] = 'http://or-server.samberi.com/LKP_Bogomyakov/hs/api/'
