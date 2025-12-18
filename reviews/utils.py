def is_admin(user):
    return user.is_superuser or getattr(user, "role", None) == "admin"

def is_commission(user):
    return getattr(user, "role", None) == "commission"

def is_tutor(user):
    return getattr(user, "role", None) == "tutor"
