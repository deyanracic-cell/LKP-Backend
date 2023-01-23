from loguru import logger


async def startup_event():
    logger.info("Server has been successfully started")


async def shutdown_event():
    logger.info("Server has been successfully stopped")
