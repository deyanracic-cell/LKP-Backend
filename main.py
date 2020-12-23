import uvicorn


log_config = uvicorn.config.LOGGING_CONFIG



if __name__ == "__main__":

    uvicorn.run("core.app:app", host="127.0.0.1", port=8000, reload=True, log_level="info",
                proxy_headers=True,)
