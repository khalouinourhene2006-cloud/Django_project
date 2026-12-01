from rest_framework import viewsets

from config.permissions import IsAdminOrTransporteurOwner
from EntrepriseApp.api import get_user_entreprise

from .models import Vehicule
from .serializers import VehiculeSerializer


class VehiculeViewSet(viewsets.ModelViewSet):
    serializer_class = VehiculeSerializer
    permission_classes = (IsAdminOrTransporteurOwner,)
    filterset_fields = ('type_vehicule', 'disponible')

    def get_queryset(self):
        queryset = Vehicule.objects.select_related('entreprise').order_by('-created_at')
        if self.request.user.role == 'admin':
            return queryset
        return queryset.filter(entreprise__gerant=self.request.user)

    def perform_create(self, serializer):
        serializer.save(entreprise=get_user_entreprise(self.request.user, 't'))
