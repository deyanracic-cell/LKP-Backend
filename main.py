import uvicorn
import sys
from loguru import logger
import logging


if __name__ == "__main__":
    # handler = logging.handlers.SysLogHandler(address=('localhost', 514))
    # logger.add(handler)
    # logger.debug("That's it, beautiful and simple logging!")
    # logger.add(sys.stdout, format="{time} {level} {message}", filter="my_module", level="INFO")
    # logger.add("log_file.log", rotation="12:00")
    uvicorn.run("core.app:app", host="127.0.0.1", port=8000, reload=True,)
