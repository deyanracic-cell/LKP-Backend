from fastapi import APIRouter, HTTPException, Request
import os
from core.srv.config import ROOT_DIR

router = APIRouter()
cmd = f'cd {str(ROOT_DIR)} && git pull origin develop && pip install -r requirements.txt'


@router.post("/release/")
async def release(request: Request):
    print(request.headers)
    try:
        if request.headers['X-Gitlab-Token'] == 'secret':
            os.system(cmd)
        else:
            raise HTTPException(status_code=403, detail="Не валидный токен")
    except KeyError:
        raise HTTPException(status_code=403, detail="Отсутствует токен")
