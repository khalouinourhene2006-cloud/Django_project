from rest_framework.exceptions import PermissionDenied

from .models import Entreprise


def get_user_entreprise(user, expected_type):
    try:
        entreprise = user.entreprise
    except Entreprise.DoesNotExist as exc:
        raise PermissionDenied("Aucune entreprise n'est associée à cet utilisateur.") from exc

    if entreprise.type_entreprise != expected_type:
        raise PermissionDenied("Le rôle de l'utilisateur ne correspond pas à son entreprise.")
    return entreprise
