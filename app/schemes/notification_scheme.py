def notification_scheme(data) -> dict:
    return {
        "id": str(data["_id"]),
        "user_id": str(data["user_id"]),
        "username": data["username"],
        "menssage": data["message"],
        "notification_date": data["notification_date"]
    }

def notifications_scheme(notifications_list) -> list:
    return [notification_scheme(notification) for notification in notifications_list]