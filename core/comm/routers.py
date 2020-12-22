from fastapi import APIRouter, Body, Request, Header
from fastapi.responses import HTMLResponse, RedirectResponse


router = APIRouter()


@router.get("/test")
async def get_test(request: Request):
    request.headers.__setattr__('Authorization', 'Basic YWRtaW46MTIz')
    return RedirectResponse('http://rn-or09.samberi.com/lkp/hs/api/undersupplyTableComposition/224/%D0%9D%D0%B5%D0%B4%D0%BE%D0%BF%D0%BE%D1%81%D1%82%D0%B0%D0%B2%D0%BA%D0%B0/')