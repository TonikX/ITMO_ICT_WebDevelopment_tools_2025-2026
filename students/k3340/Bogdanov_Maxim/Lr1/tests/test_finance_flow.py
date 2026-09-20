from fastapi.testclient import TestClient


def test_full_finance_flow(client: TestClient, auth_headers: dict[str, str]) -> None:
    account = client.post(
        "/accounts",
        headers=auth_headers,
        json={
            "name": "Main card",
            "type": "debit_card",
            "currency": "RUB",
            "opening_balance_kopecks": 1_000_000,
        },
    )
    assert account.status_code == 201
    assert account.json()["opening_balance_kopecks"] == 1_000_000
    account_id = account.json()["id"]

    category = client.post(
        "/categories",
        headers=auth_headers,
        json={"name": "Food", "type": "expense"},
    )
    assert category.status_code == 201
    category_id = category.json()["id"]

    label = client.post(
        "/labels",
        headers=auth_headers,
        json={"name": "Everyday", "color": "#25A55F"},
    )
    assert label.status_code == 201
    label_id = label.json()["id"]

    transaction = client.post(
        "/transactions",
        headers=auth_headers,
        json={
            "account_id": account_id,
            "category_id": category_id,
            "type": "expense",
            "amount_kopecks": 124_050,
            "occurred_at": "2026-09-20T10:30:00Z",
            "merchant": "Local cafe",
            "description": "Lunch and coffee",
            "labels": [{"label_id": label_id, "confidence": 95, "note": "manual"}],
        },
    )
    assert transaction.status_code == 201
    transaction_body = transaction.json()
    assert transaction_body["amount_kopecks"] == 124_050
    assert transaction_body["account"]["name"] == "Main card"
    assert transaction_body["category"]["name"] == "Food"
    assert transaction_body["label_links"][0]["label"]["name"] == "Everyday"
    assert transaction_body["label_links"][0]["confidence"] == 95

    budget = client.post(
        "/budgets",
        headers=auth_headers,
        json={"category_id": category_id, "period_start": "2026-09-01", "limit_amount_kopecks": 2_500_000},
    )
    assert budget.status_code == 201
    assert budget.json()["limit_amount_kopecks"] == 2_500_000
    assert budget.json()["category"]["name"] == "Food"

    goal = client.post(
        "/goals",
        headers=auth_headers,
        json={
            "account_id": account_id,
            "title": "Emergency fund",
            "target_amount_kopecks": 10_000_000,
            "current_amount_kopecks": 1_500_000,
            "due_date": "2027-01-31",
            "status": "active",
        },
    )
    assert goal.status_code == 201
    assert goal.json()["target_amount_kopecks"] == 10_000_000
    assert goal.json()["account"]["name"] == "Main card"


def test_user_cannot_read_another_users_account(client: TestClient, auth_headers: dict[str, str]) -> None:
    account = client.post(
        "/accounts",
        headers=auth_headers,
        json={"name": "Private wallet", "type": "cash", "currency": "RUB", "opening_balance_kopecks": 50_000},
    )
    assert account.status_code == 201
    account_id = account.json()["id"]

    other_user = client.post(
        "/auth/register",
        json={
            "email": "other@example.com",
            "full_name": "Other User",
            "password": "strong-password",
        },
    )
    other_headers = {"Authorization": f"Bearer {other_user.json()['access_token']}"}

    forbidden = client.get(f"/accounts/{account_id}", headers=other_headers)
    assert forbidden.status_code == 404


def test_unique_conflicts_are_reported(client: TestClient, auth_headers: dict[str, str]) -> None:
    account_payload = {
        "name": "Daily card",
        "type": "debit_card",
        "currency": "RUB",
        "opening_balance_kopecks": 0,
    }
    assert client.post("/accounts", headers=auth_headers, json=account_payload).status_code == 201
    assert client.post("/accounts", headers=auth_headers, json=account_payload).status_code == 409

    category_payload = {"name": "Transport", "type": "expense"}
    category = client.post("/categories", headers=auth_headers, json=category_payload)
    assert category.status_code == 201
    assert client.post("/categories", headers=auth_headers, json=category_payload).status_code == 409

    label_payload = {"name": "City", "color": "#3366AA"}
    assert client.post("/labels", headers=auth_headers, json=label_payload).status_code == 201
    assert client.post("/labels", headers=auth_headers, json=label_payload).status_code == 409

    budget_payload = {
        "category_id": category.json()["id"],
        "period_start": "2026-09-01",
        "limit_amount_kopecks": 500_000,
    }
    assert client.post("/budgets", headers=auth_headers, json=budget_payload).status_code == 201
    assert client.post("/budgets", headers=auth_headers, json=budget_payload).status_code == 409


def test_duplicate_transaction_labels_are_rejected(client: TestClient, auth_headers: dict[str, str]) -> None:
    account = client.post(
        "/accounts",
        headers=auth_headers,
        json={"name": "Card", "type": "debit_card", "currency": "RUB", "opening_balance_kopecks": 0},
    )
    category = client.post(
        "/categories",
        headers=auth_headers,
        json={"name": "Groceries", "type": "expense"},
    )
    label = client.post(
        "/labels",
        headers=auth_headers,
        json={"name": "Home", "color": "#11AA22"},
    )

    response = client.post(
        "/transactions",
        headers=auth_headers,
        json={
            "account_id": account.json()["id"],
            "category_id": category.json()["id"],
            "type": "expense",
            "amount_kopecks": 30_000,
            "occurred_at": "2026-09-20T12:00:00Z",
            "labels": [
                {"label_id": label.json()["id"], "confidence": 90},
                {"label_id": label.json()["id"], "confidence": 80},
            ],
        },
    )
    assert response.status_code == 422


def test_domain_validation_rules(client: TestClient, auth_headers: dict[str, str]) -> None:
    account = client.post(
        "/accounts",
        headers=auth_headers,
        json={"name": "Validation card", "type": "debit_card", "currency": "RUB", "opening_balance_kopecks": 0},
    )
    assert account.status_code == 201

    income_category = client.post(
        "/categories",
        headers=auth_headers,
        json={"name": "Salary", "type": "income"},
    )
    assert income_category.status_code == 201

    expense_category = client.post(
        "/categories",
        headers=auth_headers,
        json={"name": "Rent", "type": "expense"},
    )
    assert expense_category.status_code == 201

    wrong_transaction = client.post(
        "/transactions",
        headers=auth_headers,
        json={
            "account_id": account.json()["id"],
            "category_id": income_category.json()["id"],
            "type": "expense",
            "amount_kopecks": 10_000,
            "occurred_at": "2026-09-20T12:00:00Z",
        },
    )
    assert wrong_transaction.status_code == 400

    wrong_budget = client.post(
        "/budgets",
        headers=auth_headers,
        json={
            "category_id": income_category.json()["id"],
            "period_start": "2026-09-01",
            "limit_amount_kopecks": 100_000,
        },
    )
    assert wrong_budget.status_code == 400

    wrong_goal = client.post(
        "/goals",
        headers=auth_headers,
        json={
            "account_id": account.json()["id"],
            "title": "Vacation",
            "target_amount_kopecks": 100_000,
            "current_amount_kopecks": 150_000,
        },
    )
    assert wrong_goal.status_code == 400

    goal = client.post(
        "/goals",
        headers=auth_headers,
        json={
            "account_id": account.json()["id"],
            "title": "Laptop",
            "target_amount_kopecks": 10_000_000,
            "current_amount_kopecks": 1_000_000,
        },
    )
    assert goal.status_code == 201

    wrong_goal_update = client.patch(
        f"/goals/{goal.json()['id']}",
        headers=auth_headers,
        json={"current_amount_kopecks": 12_000_000},
    )
    assert wrong_goal_update.status_code == 400

    self_parent = client.patch(
        f"/categories/{expense_category.json()['id']}",
        headers=auth_headers,
        json={"parent_id": expense_category.json()["id"]},
    )
    assert self_parent.status_code == 400


def test_category_type_change_is_rejected_after_usage(client: TestClient, auth_headers: dict[str, str]) -> None:
    account = client.post(
        "/accounts",
        headers=auth_headers,
        json={"name": "Stable card", "type": "debit_card", "currency": "RUB", "opening_balance_kopecks": 0},
    )
    category = client.post(
        "/categories",
        headers=auth_headers,
        json={"name": "Bills", "type": "expense"},
    )
    transaction = client.post(
        "/transactions",
        headers=auth_headers,
        json={
            "account_id": account.json()["id"],
            "category_id": category.json()["id"],
            "type": "expense",
            "amount_kopecks": 90_000,
            "occurred_at": "2026-09-20T12:00:00Z",
        },
    )
    assert transaction.status_code == 201

    response = client.patch(
        f"/categories/{category.json()['id']}",
        headers=auth_headers,
        json={"type": "income"},
    )
    assert response.status_code == 400


def test_money_values_must_be_whole_kopecks(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.post(
        "/accounts",
        headers=auth_headers,
        json={
            "name": "Precise account",
            "type": "cash",
            "currency": "RUB",
            "opening_balance_kopecks": "10.999",
        },
    )
    assert response.status_code == 422
