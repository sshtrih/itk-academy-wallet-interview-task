from uuid import uuid4

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_deposit_success(client: AsyncClient) -> None:
    wallet_id = uuid4()
    response = await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": "100.00"},
    )
    assert response.status_code == 200
    assert response.json()["balance"] == "100.00"


@pytest.mark.asyncio
async def test_withdraw_success(client: AsyncClient) -> None:
    wallet_id = uuid4()
    await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": "100.00"},
    )
    response = await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "WITHDRAW", "amount": "30.00"},
    )
    assert response.status_code == 200
    assert response.json()["balance"] == "70.00"


@pytest.mark.asyncio
async def test_withdraw_insufficient_funds(client: AsyncClient) -> None:
    wallet_id = uuid4()
    await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": "50.00"},
    )
    response = await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "WITHDRAW", "amount": "60.00"},
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "Insufficient funds"


@pytest.mark.asyncio
async def test_get_wallet_not_found(client: AsyncClient) -> None:
    wallet_id = uuid4()
    response = await client.get(f"/api/v1/wallets/{wallet_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Wallet not found"
