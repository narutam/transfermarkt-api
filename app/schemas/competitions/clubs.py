from typing import Optional

from app.schemas.base import AuditMixin, TransfermarktBaseModel


class CompetitionClub(TransfermarktBaseModel):
    id: Optional[str] = None
    name: Optional[str] = None


class CompetitionClubs(TransfermarktBaseModel, AuditMixin):
    id: str
    name: Optional[str] = None
    season_id: Optional[str] = None
    clubs: list[CompetitionClub] = []
