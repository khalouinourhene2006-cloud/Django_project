from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from EntrepriseApp.models import Entreprise, Utilisateur
from ExpeditionApp.models import Expedition
from OffreApp.models import offre
from VehiculeApp.models import Vehicule


class ApiSecurityTests(APITestCase):
    def setUp(self):
        self.chargeur = self.create_company('chargeur', 'c', 'c')
        self.autre_chargeur = self.create_company('autrechargeur', 'c', 'c')
        self.transporteur = self.create_company('transporteur', 't', 't')
        self.autre_transporteur = self.create_company('autretransporteur', 't', 't')
        self.expedition = self.create_expedition(
            'EXP-API-001', self.chargeur, 'publiee'
        )
        self.autre_expedition = self.create_expedition(
            'EXP-API-002', self.autre_chargeur, 'publiee'
        )
        self.vehicule = self.create_vehicle(self.transporteur, 'API-T-001')
        self.autre_vehicule = self.create_vehicle(
            self.autre_transporteur, 'API-T-002'
        )
        self.offre = offre.objects.create(
            prix='100.00',
            delai_jours=3,
            statut='p',
            date_proposition=timezone.now(),
            entreprise=self.transporteur,
            expedition=self.expedition,
            vehicule=self.vehicule,
        )

    def create_company(self, username, role, company_type):
        company_number = getattr(self, '_company_number', 0) + 1
        self._company_number = company_number
        user = Utilisateur.objects.create_user(
            username=username,
            email=f'{username}@gmail.com',
            password='test-password',
            role=role,
        )
        company = Entreprise.objects.create(
            raison_social=username,
            matricule_fiscal=f'1234567A{chr(65 + company_number)}M001',
            adresse='12 rue de test, adresse suffisamment longue',
            type_entreprise=company_type,
            gerant=user,
        )
        return company

    def create_expedition(self, reference, company, status):
        return Expedition.objects.create(
            reference=reference,
            ville_depart='Paris',
            ville_arrive='Lyon',
            poids_kg=100,
            date_souhaitee=timezone.now() + timedelta(days=2),
            description='Expédition API de test',
            statut=status,
            entreprise=company,
        )

    def create_vehicle(self, company, registration):
        return Vehicule.objects.create(
            immatriculation=registration,
            type_vehicule='camionnette',
            capacite_kg=1000,
            disponible=True,
            entreprise=company,
        )

    def test_api_requires_authentication_and_jwt_endpoints_work(self):
        response = self.client.get('/api/expeditions/')
        self.assertEqual(response.status_code, 401)

        response = self.client.post('/api/token/', {
            'username': self.chargeur.gerant.username,
            'password': 'test-password',
        })
        self.assertEqual(response.status_code, 200)
        access = response.data['access']

        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        self.assertEqual(self.client.get('/api/expeditions/').status_code, 200)

        verify = self.client.post('/api/token/verify/', {'token': access})
        self.assertEqual(verify.status_code, 200)

    def test_chargeur_cannot_claim_another_company_when_creating_expedition(self):
        self.client.force_authenticate(self.chargeur.gerant)
        response = self.client.post('/api/expeditions/', {
            'ville_depart': 'Paris',
            'ville_arrive': 'Lyon',
            'poids_kg': '250.00',
            'date_souhaitee': (timezone.now() + timedelta(days=3)).isoformat(),
            'description': 'Nouvelle expédition',
            'entreprise': self.autre_chargeur.pk,
        })
        self.assertEqual(response.status_code, 201)
        created = Expedition.objects.get(reference=response.data['reference'])
        self.assertEqual(created.entreprise, self.chargeur)

    def test_users_only_see_expeditions_and_offers_they_are_allowed_to_see(self):
        self.client.force_authenticate(self.chargeur.gerant)
        expeditions = self.client.get('/api/expeditions/').data['results']
        self.assertEqual([item['reference'] for item in expeditions], ['EXP-API-001'])
        self.assertEqual(
            self.client.get(f'/api/expeditions/{self.expedition.pk}/offres/').status_code,
            200,
        )
        self.assertEqual(
            self.client.get(f'/api/expeditions/{self.autre_expedition.pk}/offres/').status_code,
            404,
        )

        self.client.force_authenticate(self.autre_transporteur.gerant)
        self.assertEqual(
            self.client.get(f'/api/offres/{self.offre.pk}/').status_code,
            404,
        )

    def test_transporteur_cannot_update_another_company_vehicle(self):
        self.client.force_authenticate(self.transporteur.gerant)
        response = self.client.patch(
            f'/api/vehicules/{self.autre_vehicule.pk}/',
            {'disponible': False},
            format='json',
        )
        self.assertEqual(response.status_code, 404)

    def test_company_api_does_not_expose_user_records(self):
        self.client.force_authenticate(self.chargeur.gerant)
        response = self.client.get(f'/api/entreprises/{self.chargeur.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('gerant', response.data)
