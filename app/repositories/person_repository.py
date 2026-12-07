from sqlalchemy.orm import Session, joinedload

from app.models.face_embedding import FaceEmbedding
from app.models.person import Person


class PersonRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, person_id: int, client_id: int) -> Person | None:
        return (
            self.db.query(Person)
            .options(joinedload(Person.embedding))
            .filter(Person.id == person_id, Person.client_id == client_id)
            .first()
        )

    def get_by_external(self, client_id: int, group_id: int, external_id: str) -> Person | None:
        return (
            self.db.query(Person)
            .options(joinedload(Person.embedding))
            .filter(
                Person.client_id == client_id,
                Person.group_id == group_id,
                Person.external_id == external_id,
            )
            .first()
        )

    def list(self, client_id: int, *, active_only: bool = True) -> list[Person]:
        q = (
            self.db.query(Person)
            .options(joinedload(Person.embedding))
            .filter(Person.client_id == client_id)
        )
        if active_only:
            q = q.filter(Person.active.is_(True))
        return q.order_by(Person.id.asc()).all()

    def create(self, person: Person) -> Person:
        self.db.add(person)
        self.db.commit()
        self.db.refresh(person)
        return person

    def save(self, person: Person) -> Person:
        self.db.add(person)
        self.db.commit()
        self.db.refresh(person)
        return person


class FaceEmbeddingRepository:
    def __init__(self, db: Session):
        self.db = db

    def upsert(
        self,
        *,
        person_id: int,
        client_id: int,
        vector: list[float],
        dim: int,
        model_name: str,
        model_version: str,
    ) -> FaceEmbedding:
        row = self.db.query(FaceEmbedding).filter(FaceEmbedding.person_id == person_id).first()
        if row is None:
            row = FaceEmbedding(
                person_id=person_id,
                client_id=client_id,
                embedding=vector,
                dim=dim,
                model_name=model_name,
                model_version=model_version,
            )
            self.db.add(row)
        else:
            row.embedding = vector
            row.dim = dim
            row.model_name = model_name
            row.model_version = model_version
            row.client_id = client_id
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_active_registry(
        self,
        client_id: int,
        *,
        group_id: int | None = None,
    ) -> list[tuple[Person, FaceEmbedding]]:
        q = (
            self.db.query(Person, FaceEmbedding)
            .join(FaceEmbedding, FaceEmbedding.person_id == Person.id)
            .filter(
                Person.client_id == client_id,
                Person.active.is_(True),
                FaceEmbedding.client_id == client_id,
            )
            .options(joinedload(Person.embedding))
        )
        if group_id is not None:
            q = q.filter(Person.group_id == group_id)
        return list(q.all())
