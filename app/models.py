from typing import Literal

from pydantic import BaseModel


class TransactionIn(BaseModel):
    amount_cents: int
    label: str
    reference: str
    type: Literal["transfer", "card_pending", "card_settled"]