users = []
current_id = 1


def get_user_level(points):
    if points >= 100:
        return "Ouro"
    if points >= 50:
        return "Prata"
    return "Bronze"


def get_all_users():
    return users


def get_user_by_id(user_id):
    return next((u for u in users if u["id"] == user_id), None)


def create_user(data):
    global current_id

    if "name" not in data:
        return None

    # prevent duplicate names
    existing_user = next((u for u in users if u["name"] == data["name"]), None)
    if existing_user:
        return None

    role = data.get("role", "user")
    status = data.get("status", "active")
    points = data.get("points", 0)
    user = {
        "id": current_id,
        "name": data["name"],
        "role": role,
        "status": status,
        "points": points,
        "level": get_user_level(points),
    }
    users.append(user)
    current_id += 1
    return user


def promote_user(user_id):
    user = get_user_by_id(user_id)
    if not user:
        return None
    user["role"] = "admin"
    return user


def deactivate_user(user_id):
    user = get_user_by_id(user_id)
    if not user:
        return None
    user["status"] = "inactive"
    return user


def reactivate_user(user_id):
    user = get_user_by_id(user_id)
    if not user:
        return None
    user["status"] = "active"
    return user


def award_user_points(user_id, amount=10):
    user = get_user_by_id(user_id)
    if not user or amount <= 0:
        return None
    user["points"] += amount
    user["level"] = get_user_level(user["points"])
    return user


def update_user(user_id, data):
    user = get_user_by_id(user_id)
    if not user:
        return None

    if "name" in data:
        # ensure new name doesn't collide with other users
        existing = next(
            (u for u in users if u["name"] == data["name"] and u["id"] != user_id), None
        )
        if existing:
            return None
        user["name"] = data["name"]

    if "role" in data:
        user["role"] = data["role"]

    if "status" in data:
        user["status"] = data["status"]

    if "points" in data:
        user["points"] = data["points"]
        user["level"] = get_user_level(user["points"])

    return user


def delete_user(user_id):
    global users
    users = [u for u in users if u["id"] != user_id]
