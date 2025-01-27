from odmantic import ObjectId

from core.srv.db.mongodb import engine


async def get_item_from_id(request, model):
    item_id = request.path_params["id"]
    if item_id == "new":
        item_id = "000000000000000000000000"

    item = await engine.find_one(model, model.id == ObjectId(item_id))
    return item
