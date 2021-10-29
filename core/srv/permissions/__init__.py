import os, sys
from fastapi import FastAPI
class Permission:
    def __init__(self, app: FastAPI):
        dir = os.path.dirname(__file__)
        sys.path.append(dir)  # путь поиска модуляdef get():
        for file in os.listdir(dir):  # файлы+каталоги из folderif os.path.isfile(os.path.join(folder, file)):  # только файлы
            name, ext = os.path.splitext(file)
            if ext == '.py' and name != '__init__':  # расширения ".py"
                module = __import__(name)  # локальный импорт модуля
                if hasattr(module, 'register'):
                    register = getattr(module, 'register')
                    register(app)
