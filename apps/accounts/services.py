"""Business logic for user accounts."""

import logging

from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()
logger = logging.getLogger("apps.accounts.services")


@transaction.atomic
def create_user(
    *,
    username: str,
    password: str,
    email: str = "",
    first_name: str = "",
    last_name: str = "",
    role: str = User.Role.STUDENT,
    is_active: bool = True,
) -> User:
    """Create a user with the specified role."""
    user = User(
        username=username,
        email=email,
        first_name=first_name,
        last_name=last_name,
        role=role,
        is_active=is_active,
        is_staff=role in (User.Role.ADMIN, User.Role.STAFF),
    )
    user.set_password(password)
    user.save()
    logger.info(
        "user_created",
        extra={"event": "user_created", "user_id": user.pk, "role": user.role},
    )
    return user


@transaction.atomic
def update_user_role(*, user: User, role: str, actor: User | None = None) -> User:
    """Update a user's RBAC role and align Django's is_staff flag."""
    old_role = user.role
    user.role = role
    user.is_staff = role in (User.Role.ADMIN, User.Role.STAFF) or user.is_superuser
    user.save(update_fields=["role", "is_staff", "updated_at"])
    logger.info(
        "user_role_updated",
        extra={
            "event": "user_role_updated",
            "user_id": user.pk,
            "old_role": old_role,
            "new_role": role,
            "actor_id": actor.pk if actor else None,
        },
    )
    return user
