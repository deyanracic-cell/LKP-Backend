from fastapi import APIRouter, Response


v1_0 = APIRouter()


@v1_0.get("/invoices"
         )
async def api_get_invoices(response: Response):
    """
    Получает список накладных
    """
    return {'test': 'success!'}
