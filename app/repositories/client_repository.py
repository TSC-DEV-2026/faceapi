from sqlalchemy.orm import Session

from app.models.client import Client


class ClientRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, client_id: int) -> Client | None:
        return self.db.get(Client, client_id)

    def get_by_slug(self, slug: str) -> Client | None:
        return self.db.query(Client).filter(Client.slug == slug).first()

    def get_by_key_hash(self, key_hash: str) -> Client | None:
        return self.db.query(Client).filter(Client.api_key_hash == key_hash).first()

    def list(self) -> list[Client]:
        return self.db.query(Client).order_by(Client.id.asc()).all()

    def create(self, client: Client) -> Client:
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client

    def save(self, client: Client) -> Client:
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client

    def bump_registry_version(self, client: Client) -> Client:
        client.registry_version = int(client.registry_version or 0) + 1
        return self.save(client)
