from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied

from config.permissions import IsAdminTransporteurOwnerOrChargeurReadOnly
from EntrepriseApp.api import get_user_entreprise

from .models import offre
from .serializers import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    serializer_class = OffreSerializer
    permission_classes = (IsAdminTransporteurOwnerOrChargeurReadOnly,)
    filterset_fields = ('statut', 'expedition')

    def get_queryset(self):
        queryset = offre.objects.select_related(
            'entreprise', 'vehicule', 'expedition', 'expedition__entreprise'
        ).order_by('-created_at')
        if self.request.user.role == 'admin':
            return queryset
        if self.request.user.role == 'c':
            return queryset.filter(expedition__entreprise__gerant=self.request.user)
        return queryset.filter(entreprise__gerant=self.request.user)

    def perform_create(self, serializer):
        if self.request.user.role != 't':
            raise PermissionDenied("Seuls les transporteurs peuvent créer une offre.")
        serializer.save(entreprise=get_user_entreprise(self.request.user, 't'))
