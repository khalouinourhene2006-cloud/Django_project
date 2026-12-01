from django.urls import path

from .views import (
    CreateExpedition,
    DeleteExpedition,
    DetailExpedition,
    ListExpedition,
    UpdateExpedition,
    deleteExpedition,
    detailExpedition,
    home,
    listExpedition,
    welcome,
)

app_name = "Expedition"

urlpatterns = [
    path('home/', home, name='home'),
    path('welcome/<str:name>/', welcome, name='WelcomeFunction'),
    path('list/', listExpedition, name='list_expeditions'),
    path('details/<int:pk>/', detailExpedition, name='details_expeditions'),
    path('delete/<int:pk>/', deleteExpedition, name='delete_expeditions'),
    path('listclass/', ListExpedition.as_view(), name='listclass'),
    path('detailsclass/<int:pk>/', DetailExpedition.as_view(), name='detailsclass'),
    path('deleteclass/<int:pk>/', DeleteExpedition.as_view(), name='deleteclass'),
    path('create/', CreateExpedition.as_view(), name='create_expedition'),
    path('update/<int:pk>/', UpdateExpedition.as_view(), name='update_expedition'),
]