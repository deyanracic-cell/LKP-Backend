import os

from fastapi import APIRouter, HTTPException, Request

from core.srv.config import ROOT_DIR

router = APIRouter()
cmd = 'git pull origin develop && cd ' + str(ROOT_DIR) +\
      ' && pip install -r requirements.txt && uvicorn core.app:app --reload'


@router.get("/release/")
async def release(request: Request):
    print(request.headers)
    try:
        if request.headers['X-Gitlab-Token'] == 'secret-token':
            pass
            # os.system(cmd)
        else:
            raise HTTPException(status_code=403, detail="Не валидный токен")
    except KeyError:
        raise HTTPException(status_code=403, detail="Отсутствует токен")
