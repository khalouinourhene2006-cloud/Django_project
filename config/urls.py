from django.contrib import admin
from django.urls import include, path
from django.contrib.auth.views import LoginView
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

from EntrepriseApp.api_view import EntrepriseViewSet
from ExpeditionApp.api_view import ExpeditionViewSet
from OffreApp.api_view import OffreViewSet
from VehiculeApp.api_view import VehiculeViewSet

router = DefaultRouter()
router.register('entreprises', EntrepriseViewSet, basename='entreprise-api')
router.register('expeditions', ExpeditionViewSet, basename='expedition-api')
router.register('vehicules', VehiculeViewSet, basename='vehicule-api')
router.register('offres', OffreViewSet, basename='offre-api')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('entreprise/', include('EntrepriseApp.urls')),
    path('expedition/', include('ExpeditionApp.urls')),
    path('vehicule/', include('VehiculeApp.urls')),
    path('offre/', include('OffreApp.urls')),
    path('login/' , LoginView.as_view(template_name='login.html'),name='login'),
    path('api/', include(router.urls)),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('api-token-auth/', obtain_auth_token, name='api_token_auth'),
    path('api-auth/', include('rest_framework.urls')),
]
