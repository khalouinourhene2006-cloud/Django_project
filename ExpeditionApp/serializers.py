from rest_framework import serializers
from django.utils import timezone

from .models import Expedition


class ExpeditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expedition
        fields = '__all__'
        read_only_fields = ('reference', 'entreprise', 'created_at', 'updated_at')

    def validate_poids_kg(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le poids doit être supérieur à zéro.")
        return value

    def validate(self, attrs):
        instance = self.instance
        ville_depart = attrs.get(
            'ville_depart', instance.ville_depart if instance else None
        )
        ville_arrive = attrs.get(
            'ville_arrive', instance.ville_arrive if instance else None
        )
        if (
            ville_depart
            and ville_arrive
            and ville_depart.strip().casefold() == ville_arrive.strip().casefold()
        ):
            raise serializers.ValidationError({
                'ville_arrive': "La ville d'arrivée doit être différente de la ville de départ."
            })

        if 'date_souhaitee' in attrs and attrs['date_souhaitee'] <= timezone.now():
            raise serializers.ValidationError({
                'date_souhaitee': "La date souhaitée doit être dans le futur."
            })
        return attrs
