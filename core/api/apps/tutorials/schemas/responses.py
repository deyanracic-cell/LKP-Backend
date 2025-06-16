from typing import List

from core.api.apps.tutorials.schemas.data import TutorialsData
from core.base.schemas.responses import SuccessResponseData


class TutorialsSuccessResponseData(SuccessResponseData):
    data: List[TutorialsData]
