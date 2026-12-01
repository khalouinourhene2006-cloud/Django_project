from rest_framework import viewsets

from .models import Entreprise
from .serializers import EntrepriseSerializer


class EntrepriseViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = EntrepriseSerializer

    def get_queryset(self):
        queryset = Entreprise.objects.all().order_by('-created_at')
        if self.request.user.role == 'admin':
            return queryset
        return queryset.filter(gerant=self.request.user)
