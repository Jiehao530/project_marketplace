def profile_scheme(data) -> dict:
    return {
        "id": str(data["_id"]),
        "user_id": str(data["user_id"]),
        "username": data["username"],
        "following": data["following"],
        "followers": data["followers"]
    }