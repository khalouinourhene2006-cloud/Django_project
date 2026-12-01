from rest_framework import serializers

from .models import Entreprise


class EntrepriseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Entreprise
        fields = (
            'id',
            'raison_social',
            'matricule_fiscal',
            'adresse',
            'type_entreprise',
            'created_at',
            'updated_at',
        )
        read_only_fields = fields
