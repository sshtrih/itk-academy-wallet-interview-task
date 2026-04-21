from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.schemas.wallet import WalletOperationRequest, WalletResponse
from app.services.wallet_service import (
    InsufficientFundsError,
    WalletNotFoundError,
    apply_wallet_operation,
    get_wallet_balance,
)

router = APIRouter(prefix="/wallets", tags=["wallets"])


@router.post("/{wallet_uuid}/operation", response_model=WalletResponse)
async def perform_wallet_operation(
    wallet_uuid: UUID,
    payload: WalletOperationRequest,
    session: AsyncSession = Depends(get_db_session),
) -> WalletResponse:
    try:
        balance = await apply_wallet_operation(
            session,
            wallet_uuid,
            payload.operation_type,
            payload.amount,
        )
    except WalletNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found",
        ) from exc
    except InsufficientFundsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Insufficient funds",
        ) from exc
    return WalletResponse(wallet_id=wallet_uuid, balance=balance)


@router.get("/{wallet_uuid}", response_model=WalletResponse)
async def get_wallet(
    wallet_uuid: UUID,
    session: AsyncSession = Depends(get_db_session),
) -> WalletResponse:
    try:
        balance = await get_wallet_balance(session, wallet_uuid)
    except WalletNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found",
        ) from exc
    return WalletResponse(wallet_id=wallet_uuid, balance=balance)
