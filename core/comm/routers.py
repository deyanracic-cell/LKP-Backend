from fastapi import APIRouter, Body, Request, Header
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, Response
import requests

router = APIRouter()


@router.get("/test")
async def get_test(request: Request):
    response = RedirectResponse('http://rn-or09.samberi.com/lkp/hs/api/undersupplyTableComposition/224/%D0%9D%D0%B5%D0%B4%D0%BE%D0%BF%D0%BE%D1%81%D1%82%D0%B0%D0%B2%D0%BA%D0%B0/')
    response.headers['Authorization'] = 'Basic YWRtaW46MTIz'
    print(response.headers)
    return response


@router.get("/data/")
async def api_data(request: Request):
    # params = str(request.query_params)
    url = 'http://rn-or09.samberi.com/lkp/hs/api/undersupplyTableComposition/224/%D0%9D%D0%B5%D0%B4%D0%BE%D0%BF%D0%BE%D1%81%D1%82%D0%B0%D0%B2%D0%BA%D0%B0/'
    headers = {'Authorization': 'Basic YWRtaW46MTIz'}
    r = requests.get(url, headers=headers)
    content = {'ResultCode': 0, 'messages': [], 'data': r.content.decode('utf-8')}
    return Response(content=content)
