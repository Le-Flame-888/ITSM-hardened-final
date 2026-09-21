from django.db.models import Q
from rest_framework.exceptions import PermissionDenied


GLOBAL_ASSET_ROLES = {"super_admin", "it_admin", "auditor"}


def is_globally_scoped(user):
    return bool(
        user
        and user.is_authenticated
        and user.role in GLOBAL_ASSET_ROLES
    )


def require_user_direction(user):
    if not getattr(user, "direction_id", None):
        raise PermissionDenied(
            "Aucune direction n'est associée à votre compte."
        )
    return user.direction_id


def scope_assets(queryset, user):
    if is_globally_scoped(user):
        return queryset
    return queryset.filter(direction_id=require_user_direction(user))


def scope_attributions(queryset, user):
    if is_globally_scoped(user):
        return queryset
    return queryset.filter(
        actif__direction_id=require_user_direction(user)
    )


def scope_licences(queryset, user):
    if is_globally_scoped(user):
        return queryset
    return queryset.filter(
        actif__direction_id=require_user_direction(user)
    )


def scope_attachments(queryset, user):
    if is_globally_scoped(user):
        return queryset
    direction_id = require_user_direction(user)
    return queryset.filter(
        Q(actif__direction_id=direction_id)
        | Q(ticket__actif__direction_id=direction_id)
    ).distinct()


def assert_direction_access(user, direction_id):
    if is_globally_scoped(user):
        return
    if not direction_id or str(direction_id) != str(require_user_direction(user)):
        raise PermissionDenied(
            "Vous ne pouvez accéder qu'aux données de votre direction."
        )
