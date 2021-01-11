import uvicorn
import sys
from loguru import logger
import logging


if __name__ == "__main__":
    uvicorn.run("core.app:app", host="127.0.0.1", port=8000, reload=True,)
