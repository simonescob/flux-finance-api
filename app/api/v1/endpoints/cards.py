from uuid import UUID
from decimal import Decimal
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.api.v1.schemas.card import (
    VirtualCardCreate,
    VirtualCardUpdate,
    VirtualCardResponse,
    VirtualCardListResponse,
)
from app.models.user import User
from app.core.security import get_current_user
from app.services.card import CardService


router = APIRouter(prefix="/cards", tags=["Virtual Cards"])


@router.get("", response_model=VirtualCardListResponse)
async def list_cards(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = CardService(db)
    cards = await service.get_cards(current_user)
    return VirtualCardListResponse(
        items=[VirtualCardResponse.model_validate(c) for c in cards],
        total=len(cards),
    )


@router.post("", response_model=VirtualCardResponse, status_code=status.HTTP_201_CREATED)
async def create_card(
    data: VirtualCardCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = CardService(db)
    card = await service.create_card(
        user=current_user,
        spending_limit=data.spending_limit,
        name=data.name,
    )
    return VirtualCardResponse.model_validate(card)


@router.get("/{card_id}", response_model=VirtualCardResponse)
async def get_card(
    card_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = CardService(db)
    card = await service.card_repo.get_by_id(card_id)
    return VirtualCardResponse.model_validate(card)


@router.put("/{card_id}/limit", response_model=VirtualCardResponse)
async def update_card_limit(
    card_id: UUID,
    spending_limit: Decimal,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = CardService(db)
    card = await service.update_card_limit(current_user, str(card_id), spending_limit)
    return VirtualCardResponse.model_validate(card)


@router.delete("/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_card(
    card_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = CardService(db)
    await service.delete_card(current_user, str(card_id))