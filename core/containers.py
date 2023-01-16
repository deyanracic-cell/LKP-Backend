from core.srv.services.client_1c.containers import Client1cContainer
from core.srv.services.security.services.permissions.container.security import SecurityContainer

containers = {
    'security': SecurityContainer(),
    'client1c': Client1cContainer()
}