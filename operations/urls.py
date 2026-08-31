from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="operations_dashboard"),
    path("shipments/", views.shipment_list, name="ops_shipment_list"),
    path("shipments/<int:pk>/", views.shipment_edit, name="ops_shipment_edit"),
    path("quotes/", views.quote_list, name="ops_quote_list"),
    path("quotes/<int:pk>/", views.quote_edit, name="ops_quote_edit"),
    path("messages/", views.message_list, name="ops_message_list"),
    path("messages/<int:pk>/", views.message_edit, name="ops_message_edit"),
]
