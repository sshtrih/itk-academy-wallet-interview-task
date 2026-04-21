import asyncio
from uuid import uuid4

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_parallel_deposits_single_wallet(
    client: AsyncClient, require_postgres: None
) -> None:
    wallet_id = uuid4()
    request_count = 20
    amount = "10.00"
    bootstrap_amount = "1.00"

    bootstrap_response = await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": bootstrap_amount},
    )
    assert bootstrap_response.status_code == 200

    tasks = [
        client.post(
            f"/api/v1/wallets/{wallet_id}/operation",
            json={"operation_type": "DEPOSIT", "amount": amount},
        )
        for _ in range(request_count)
    ]
    responses = await asyncio.gather(*tasks)
    assert all(response.status_code == 200 for response in responses)

    balance_response = await client.get(f"/api/v1/wallets/{wallet_id}")
    assert balance_response.status_code == 200
    assert balance_response.json()["balance"] == "201.00"


@pytest.mark.asyncio
async def test_parallel_withdraws_do_not_overdraw(
    client: AsyncClient, require_postgres: None
) -> None:
    wallet_id = uuid4()
    bootstrap_response = await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": "100.00"},
    )
    assert bootstrap_response.status_code == 200

    request_count = 20
    tasks = [
        client.post(
            f"/api/v1/wallets/{wallet_id}/operation",
            json={"operation_type": "WITHDRAW", "amount": "10.00"},
        )
        for _ in range(request_count)
    ]
    responses = await asyncio.gather(*tasks)

    success_count = sum(response.status_code == 200 for response in responses)
    conflict_count = sum(response.status_code == 409 for response in responses)
    assert success_count == 10
    assert conflict_count == 10

    balance_response = await client.get(f"/api/v1/wallets/{wallet_id}")
    assert balance_response.status_code == 200
    assert balance_response.json()["balance"] == "0.00"
