from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrChargeurOwner(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in {'admin', 'c'}

    def has_object_permission(self, request, view, obj):
        return (
            request.user.role == 'admin'
            or obj.entreprise.gerant_id == request.user.pk
        )


class IsAdminOrTransporteurOwner(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in {'admin', 't'}

    def has_object_permission(self, request, view, obj):
        return (
            request.user.role == 'admin'
            or obj.entreprise.gerant_id == request.user.pk
        )


class IsAdminChargeurOwnerOrTransporteurReadOnly(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.role in {'admin', 'c'}
            or (request.user.role == 't' and request.method in SAFE_METHODS)
        )

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        if request.user.role == 'c':
            return obj.entreprise.gerant_id == request.user.pk
        return request.method in SAFE_METHODS and obj.statut == 'publiee'


class IsAdminOrChargeurExpeditionOwner(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in {'admin', 'c'}

    def has_object_permission(self, request, view, obj):
        return (
            request.user.role == 'admin'
            or obj.entreprise.gerant_id == request.user.pk
        )


class IsAdminTransporteurOwnerOrChargeurReadOnly(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.role == 'admin'
            or request.user.role == 't'
            or (request.user.role == 'c' and request.method in SAFE_METHODS)
        )

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        if request.user.role == 't':
            return obj.entreprise.gerant_id == request.user.pk
        return (
            request.method in SAFE_METHODS
            and obj.expedition.entreprise.gerant_id == request.user.pk
        )
