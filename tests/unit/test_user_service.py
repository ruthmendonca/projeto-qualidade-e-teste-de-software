from app.services import user_services


def setup_function():
    user_services.users.clear()
    user_services.current_id = 1


def test_create_user_success():
    user = user_services.create_user({"name": "Alice"})
    assert user is not None
    assert user["name"] == "Alice"
    assert user["role"] == "user"
    assert user["status"] == "active"
    assert user["points"] == 0
    assert user["level"] == "Bronze"


def test_create_user_with_role():
    user = user_services.create_user({"name": "Bob", "role": "moderator"})
    assert user is not None
    assert user["role"] == "moderator"


def test_create_duplicate_name_fails():
    user_services.create_user({"name": "Charlie"})
    user = user_services.create_user({"name": "Charlie"})
    assert user is None


def test_get_all_users_empty():
    assert len(user_services.get_all_users()) == 0


def test_get_all_users_with_entries():
    user_services.create_user({"name": "D1"})
    user_services.create_user({"name": "D2"})
    assert len(user_services.get_all_users()) == 2


def test_update_user_name_success():
    u = user_services.create_user({"name": "Eve"})
    updated = user_services.update_user(u["id"], {"name": "EveNew"})
    assert updated is not None
    assert updated["name"] == "EveNew"


def test_update_user_name_conflict_fails():
    user_services.create_user({"name": "F1"})
    u2 = user_services.create_user({"name": "F2"})
    res = user_services.update_user(u2["id"], {"name": "F1"})
    assert res is None


def test_promote_user_to_admin():
    u = user_services.create_user({"name": "Gina"})
    promoted = user_services.promote_user(u["id"])
    assert promoted is not None
    assert promoted["role"] == "admin"


def test_promote_nonexistent_returns_none():
    res = user_services.promote_user(999)
    assert res is None


def test_delete_user():
    u = user_services.create_user({"name": "Hank"})
    user_services.delete_user(u["id"])
    assert len(user_services.get_all_users()) == 0


def test_update_role_directly():
    u = user_services.create_user({"name": "Ivy"})
    updated = user_services.update_user(u["id"], {"role": "moderator"})
    assert updated["role"] == "moderator"


def test_create_user_with_status():
    user = user_services.create_user({"name": "Jane", "status": "inactive"})
    assert user["status"] == "inactive"


def test_deactivate_user():
    user = user_services.create_user({"name": "Karen"})
    deactivated = user_services.deactivate_user(user["id"])
    assert deactivated["status"] == "inactive"


def test_reactivate_user():
    user = user_services.create_user({"name": "Laura", "status": "inactive"})
    reactivated = user_services.reactivate_user(user["id"])
    assert reactivated["status"] == "active"


def test_update_status_directly():
    user = user_services.create_user({"name": "Marta"})
    updated = user_services.update_user(user["id"], {"status": "inactive"})
    assert updated["status"] == "inactive"


def test_deactivate_nonexistent_returns_none():
    assert user_services.deactivate_user(999) is None


def test_reactivate_nonexistent_returns_none():
    assert user_services.reactivate_user(999) is None


def test_get_user_level_bronze():
    assert user_services.get_user_level(49) == "Bronze"


def test_get_user_level_silver():
    assert user_services.get_user_level(50) == "Prata"


def test_get_user_level_gold():
    assert user_services.get_user_level(100) == "Ouro"


def test_award_user_points():
    user = user_services.create_user({"name": "Nina"})
    updated = user_services.award_user_points(user["id"], 10)
    assert updated["points"] == 10
    assert updated["level"] == "Bronze"


def test_award_user_points_updates_level():
    user = user_services.create_user({"name": "Otavio", "points": 45})
    updated = user_services.award_user_points(user["id"], 10)
    assert updated["points"] == 55
    assert updated["level"] == "Prata"


def test_award_user_points_rejects_negative_amount():
    user = user_services.create_user({"name": "Paula"})
    updated = user_services.award_user_points(user["id"], -5)
    assert updated is None


def test_update_points_recalculates_level():
    user = user_services.create_user({"name": "Rita"})
    updated = user_services.update_user(user["id"], {"points": 120})
    assert updated["points"] == 120
    assert updated["level"] == "Ouro"
