from datetime import date, timedelta
from typing import Optional
from decimal import Decimal
import secrets
import hashlib
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.virtual_card import VirtualCard
from app.repositories.account import AccountRepository
from app.repositories.card import CardRepository
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.constants import CARD_NUMBER_LENGTH, CARD_EXPIRY_MONTHS


class CardService:
    def __init__(self, session: AsyncSession):
        self.account_repo = AccountRepository(session)
        self.card_repo = CardRepository(session)

    def _generate_card_number(self) -> tuple[str, str]:
        card_number = "".join(secrets.choice("0123456789") for _ in range(CARD_NUMBER_LENGTH))
        last_four = card_number[-4:]
        card_number_hash = hashlib.sha256(card_number.encode()).hexdigest()
        return card_number_hash, last_four

    async def create_card(
        self,
        user: User,
        spending_limit: Decimal,
        name: Optional[str] = None,
    ) -> VirtualCard:
        account = await self.account_repo.get_by_user_id(user.id)
        
        if not account:
            raise NotFoundException("Account", str(user.id))
        
        card_number_hash, last_four = self._generate_card_number()
        expires_at = date.today() + timedelta(days=CARD_EXPIRY_MONTHS * 30)
        
        card = await self.card_repo.create({
            "account_id": account.id,
            "card_number_hash": card_number_hash,
            "last_four": last_four,
            "spending_limit": spending_limit,
            "name": name,
            "expires_at": expires_at,
        })
        
        return card

    async def get_cards(self, user: User) -> list[VirtualCard]:
        account = await self.account_repo.get_by_user_id(user.id)
        
        if not account:
            raise NotFoundException("Account", str(user.id))
        
        return await self.card_repo.get_by_account(account.id)

    async def update_card_limit(
        self,
        user: User,
        card_id: str,
        spending_limit: Decimal,
    ) -> VirtualCard:
        card = await self.card_repo.get_by_id(card_id)
        
        if not card:
            raise NotFoundException("VirtualCard", card_id)
        
        return await self.card_repo.update(card_id, {"spending_limit": spending_limit})

    async def deactivate_card(self, user: User, card_id: str) -> VirtualCard:
        card = await self.card_repo.get_by_id(card_id)
        
        if not card:
            raise NotFoundException("VirtualCard", card_id)
        
        return await self.card_repo.update(card_id, {"is_active": False})

    async def delete_card(self, user: User, card_id: str) -> bool:
        card = await self.card_repo.get_by_id(card_id)
        
        if not card:
            raise NotFoundException("VirtualCard", card_id)
        
        card.is_deleted = True
        await self.card_repo.session.commit()
        return True