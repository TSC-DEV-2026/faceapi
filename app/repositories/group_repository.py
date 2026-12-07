from sqlalchemy.orm import Session

from app.models.group import Group


class GroupRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, group_id: int, client_id: int) -> Group | None:
        return (
            self.db.query(Group)
            .filter(Group.id == group_id, Group.client_id == client_id)
            .first()
        )

    def get_by_slug(self, client_id: int, slug: str) -> Group | None:
        return (
            self.db.query(Group)
            .filter(Group.client_id == client_id, Group.slug == slug)
            .first()
        )

    def list(self, client_id: int) -> list[Group]:
        return (
            self.db.query(Group)
            .filter(Group.client_id == client_id)
            .order_by(Group.id.asc())
            .all()
        )

    def create(self, group: Group) -> Group:
        self.db.add(group)
        self.db.commit()
        self.db.refresh(group)
        return group

    def save(self, group: Group) -> Group:
        self.db.add(group)
        self.db.commit()
        self.db.refresh(group)
        return group
