import dataclasses

import core.api.apps.outsourcing.utils as utils
from core.api.apps.auth.models import User
from core.api.apps.outsourcing.schemas.body import OutsourcingAddPretensionBody
from core.api.apps.outsourcing.services.v1.services import OutsourcingPretensionService
from core.api.apps.outsourcing.utils import add_parameter
from core.srv.config import LKP_1C_URL
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


@dataclasses.dataclass
class OutsourcingPretensionServiceImpl(OutsourcingPretensionService):
    _client1C: AbstractClient1c
    
    async def get_pretensions(self, supplier_id: str,
                              date_from=None, date_to=None,
                              stores = None,
                              pretension_guid = None):
        params = {}
        params = add_parameter('dateFrom', date_from, params)
        params = add_parameter('dateTo', date_to, params)
        params = add_parameter('stores', stores, params)
        params = add_parameter('pretensionGuid', pretension_guid, params)
        url = f'{LKP_1C_URL}outsourcing/pretensions/{supplier_id}/'
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        utils.validate(content)

        return content.get('data')

    async def get_pretension_info(self, pretension_id: str):
        url = f'{LKP_1C_URL}outsourcing/pretensions/{pretension_id}/info'
        content = await self._client1C.get(url, MethodResult.Data)
        utils.validate(content)

        return content.get('data')

    async def add_pretension(self, supplier_id: str, body: OutsourcingAddPretensionBody, user: User) -> str:
        url = f'{LKP_1C_URL}outsourcing/pretensions/{supplier_id}/'
        content = await self._client1C.post(url, keys_to_camelcase(utils.add_user_body(body, user)))
        utils.validate(content)

        return content.get('data')

    async def send_to_approve_pretension(self, pretension_id: str, user: User):
        params = {}
        params = add_parameter('userUuid', user.UUID, params)
        params = add_parameter('userLogin', user.login, params)
        url = f"{LKP_1C_URL}outsourcing/pretension/{pretension_id}/sendToApprove"
        content = await self._client1C.put(url, params=params)
        utils.validate(content)

    async def get_pretension_attachments(self, application_id, file_id=None):
        params = {}
        params = add_parameter('fileId', file_id, params)
        url = f'{LKP_1C_URL}outsourcing/pretension/{application_id}/attachments'
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        utils.validate(content)
        return content.get('data')

    async def post_pretension_attachment(self, application_id, body):
        url = f"{LKP_1C_URL}outsourcing/pretension/{application_id}/attachments"
        content = await self._client1C.post(url, keys_to_camelcase(body.dict()))
        utils.validate(content)
        return content.get('data')

    async def del_pretension_attachment(self, application_id, file_id, user: User):
        url = f"{LKP_1C_URL}outsourcing/pretension/{application_id}/attachments"
        params = {}
        params = add_parameter('fileId', file_id, params)
        params = add_parameter('userUuid', user.UUID, params)
        params = add_parameter('userLogin', user.login, params)
        content = await self._client1C.delete(url, params=params)
        utils.validate(content)
