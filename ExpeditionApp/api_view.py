from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from config.permissions import (
    IsAdminChargeurOwnerOrTransporteurReadOnly,
    IsAdminOrChargeurExpeditionOwner,
)
from EntrepriseApp.api import get_user_entreprise
from OffreApp.models import offre
from OffreApp.serializers import OffreSerializer

from .models import Expedition
from .serializers import ExpeditionSerializer


class ExpeditionViewSet(viewsets.ModelViewSet):
    serializer_class = ExpeditionSerializer
    permission_classes = (IsAdminChargeurOwnerOrTransporteurReadOnly,)
    filterset_fields = ('statut', 'ville_depart', 'ville_arrive')

    def get_queryset(self):
        queryset = Expedition.objects.select_related('entreprise').order_by('-created_at')
        if self.request.user.role == 'admin':
            return queryset
        if self.request.user.role == 'c':
            return queryset.filter(entreprise__gerant=self.request.user)
        return queryset.filter(statut='publiee')

    def perform_create(self, serializer):
        if self.request.user.role not in {'admin', 'c'}:
            raise PermissionDenied("Seuls les chargeurs peuvent créer une expédition.")
        serializer.save(entreprise=get_user_entreprise(self.request.user, 'c'))

    @action(
        detail=True,
        methods=('get',),
        permission_classes=(IsAdminOrChargeurExpeditionOwner,),
    )
    def offres(self, request, pk=None):
        expedition = self.get_object()
        queryset = offre.objects.filter(expedition=expedition).select_related(
            'entreprise', 'vehicule', 'expedition'
        )
        serializer = OffreSerializer(queryset, many=True, context=self.get_serializer_context())
        return Response(serializer.data, status=status.HTTP_200_OK)
