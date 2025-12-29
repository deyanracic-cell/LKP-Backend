"""Tests for CommContainer."""

from core.api.apps.comm.containers import CommContainer
from core.api.apps.comm.service_v1 import CommService


class TestCommContainer:
    """Tests for CommContainer dependency injection."""

    def test_comm_service_creation(self) -> None:
        """Test that CommService can be created via container.

        Verifies that the dependency injection container properly wires
        all dependencies for CommService.
        """
        container = CommContainer()
        service = container.comm_service()

        assert isinstance(service, CommService)
        assert service._client1c is not None
        assert service._user_repository is not None

