from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.wallet import Wallet
from app.schemas.wallet import OperationType


class InsufficientFundsError(Exception):
    pass


class WalletNotFoundError(Exception):
    pass


async def get_wallet_balance(session: AsyncSession, wallet_id: UUID) -> Decimal:
    wallet = await session.get(Wallet, wallet_id)
    if wallet is None:
        raise WalletNotFoundError
    return wallet.balance


async def apply_wallet_operation(
    session: AsyncSession,
    wallet_id: UUID,
    operation_type: OperationType,
    amount: Decimal,
) -> Decimal:
    async with session.begin():
        result = await session.execute(
            select(Wallet).where(Wallet.id == wallet_id).with_for_update()
        )
        wallet = result.scalar_one_or_none()

        if wallet is None:
            if operation_type == OperationType.WITHDRAW:
                raise WalletNotFoundError
            wallet = Wallet(id=wallet_id, balance=Decimal("0.00"))
            session.add(wallet)
            await session.flush()

        if operation_type == OperationType.WITHDRAW and wallet.balance < amount:
            raise InsufficientFundsError

        if operation_type == OperationType.DEPOSIT:
            wallet.balance += amount
        else:
            wallet.balance -= amount

        await session.flush()
        return wallet.balance
