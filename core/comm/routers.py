from fastapi import APIRouter, Body, Request, Header
from fastapi.responses import HTMLResponse, RedirectResponse
# import requests

router = APIRouter()


@router.get("/test")
async def get_test(request: Request):
    response = RedirectResponse('http://rn-or09.samberi.com/lkp/hs/api/undersupplyTableComposition/224/%D0%9D%D0%B5%D0%B4%D0%BE%D0%BF%D0%BE%D1%81%D1%82%D0%B0%D0%B2%D0%BA%D0%B0/')
    response.headers['Authorization'] = 'Basic YWRtaW46MTIz'
    print(response.headers)
    return response


# @app.get("/data/")
# async def api_data(request: Request):
#     params = str(request.query_params)
#     url = f'http://some.other.api/{params}'
#     headers = {'Authorization': "some_long_key"}
#     r = requests.get(url, headers=headers)
#     return Response(content=r.content)