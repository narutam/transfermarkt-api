from typing import Optional

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from app.schemas.base import AuditMixin, TransfermarktBaseModel


class ClubTransferClub(BaseModel):
    """Plain BaseModel — avoids the global parse_str_to_int validator on id/name."""
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    id: Optional[str] = None
    name: Optional[str] = None
    image: Optional[str] = None


class ClubTransfer(BaseModel):
    """
    Plain BaseModel intentionally — TransfermarktBaseModel has a global
    parse_str_to_int validator that matches 'age' and 'fee', converting
    strings to ints and crashing on values like 'Loan fee:€5.90m'.
    """
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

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
    direction: Optional[str] = None


class ClubTransfers(TransfermarktBaseModel, AuditMixin):
    id: str
    name: Optional[str] = None
    season_id: Optional[str] = None
    transfers: list[ClubTransfer] = []
