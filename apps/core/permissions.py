from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        # allow admin role or staff/superuser flags for compatibility
        import logging
        logging.getLogger(__name__).warning(
            'IsAdmin check user=%r, is_authenticated=%s, is_staff=%s, is_superuser=%s',
            request.user,
            getattr(request.user, 'is_authenticated', None),
            getattr(request.user, 'is_staff', None),
            getattr(request.user, 'is_superuser', None),
        )
        return (
            request.user.is_authenticated and
            (getattr(request.user, 'is_admin', False)
             or getattr(request.user, 'is_staff', False)
             or getattr(request.user, 'is_superuser', False))
        )


class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.is_admin


class IsOwnerOrAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_admin:
            return True
        if hasattr(obj, 'user'):
            return obj.user == request.user
        return obj == request.user
