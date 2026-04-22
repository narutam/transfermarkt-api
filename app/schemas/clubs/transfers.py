from typing import Optional
from app.schemas.base import AuditMixin, TransfermarktBaseModel


class ClubTransferClub(TransfermarktBaseModel):
    id: Optional[str] = None
    name: Optional[str] = None
    image: Optional[str] = None


class ClubTransfer(TransfermarktBaseModel):
    player_id: Optional[str] = None
    player_name: Optional[str] = None
    player_image: Optional[str] = None
    position: Optional[str] = None
    age: Optional[str] = None
    nationality: Optional[str] = None
    club_from: Optional[ClubTransferClub] = None
    club_to: Optional[ClubTransferClub] = None
    fee: Optional[str] = None
    market_value: Optional[str] = None
    date: Optional[str] = None
    direction: Optional[str] = None  # "in" or "out"


class ClubTransfers(TransfermarktBaseModel, AuditMixin):
    id: str
    name: Optional[str] = None
    season_id: Optional[str] = None
    transfers: list[ClubTransfer] = []
