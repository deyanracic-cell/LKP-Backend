import uvicorn


if __name__ == "__main__":
    uvicorn.run("core.app:app", host="rn-lkp-fe01-test.samberi.com", port=8080, reload=True)
