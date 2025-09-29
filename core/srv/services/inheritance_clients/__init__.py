"""HTTP клиенты использующие подход наследования для внешних сервисов."""

from .client1c_client import Client1cHttpClient
from .corportal_client import CorPortalHttpClient
from .dadata_client import DaDataHttpClient
from .idoc_client import IdocHttpClient

__all__ = [
    "Client1cHttpClient",
    "CorPortalHttpClient",
    "DaDataHttpClient",
    "IdocHttpClient",
]
