import uvicorn
from loguru import logger


logger.add('log.csv', format="{time}; {level}; {message};", rotation="00:00", compression="zip")



if __name__ == "__main__":
    logger.debug("That's it, beautiful and simple logging!")
    uvicorn.run("core.app:app", host="127.0.0.1", port=8000, reload=True,)
