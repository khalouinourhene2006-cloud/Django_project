from rest_framework import serializers
from django.core.exceptions import ObjectDoesNotExist

from .models import offre


class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model = offre
        fields = '__all__'
        read_only_fields = ('entreprise', 'created_at', 'updated_at')

    def validate(self, attrs):
        instance = self.instance
        user = self.context['request'].user
        try:
            entreprise = user.entreprise
        except ObjectDoesNotExist:
            entreprise = instance.entreprise if instance else None

        vehicule = attrs.get('vehicule', instance.vehicule if instance else None)
        expedition = attrs.get(
            'expedition', instance.expedition if instance else None
        )
        statut = attrs.get('statut', instance.statut if instance else 'p')

        if entreprise and entreprise.type_entreprise != 't':
            raise serializers.ValidationError({
                'entreprise': "Seul un transporteur peut proposer une offre."
            })
        if vehicule and entreprise and vehicule.entreprise_id != entreprise.pk:
            raise serializers.ValidationError({
                'vehicule': "Le véhicule doit appartenir à votre entreprise."
            })
        if expedition and statut == 'p' and expedition.statut != 'publiee':
            raise serializers.ValidationError({
                'expedition': "Une offre ne peut être proposée que pour une expédition publiée."
            })
        return attrs
