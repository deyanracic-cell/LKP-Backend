from mongodb_migrations.cli import MigrationManager
from mongodb_migrations.config import Configuration

from core.srv.config import DB_NAME, MONGODB_URL

if __name__ == "__main__":
    manager = MigrationManager(
        Configuration(
            {
                "mongo_url": f"{MONGODB_URL}/{DB_NAME}",
            }
        )
    )
    manager.run()
