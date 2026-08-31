from django.urls import path
from . import views

urlpatterns = [
    path("tracking/", views.tracking, name="tracking"),
    path("quote/", views.quote, name="quote"),
    path("quote/success/<uuid:public_id>/", views.quote_success, name="quote_success"),
    path("dashboard/shipments/<str:tracking_number>/", views.shipment_detail, name="customer_shipment_detail"),
    path("dashboard/quotes/<uuid:public_id>/", views.quote_detail, name="customer_quote_detail"),
    path("dashboard/documents/<int:pk>/download/", views.document_download, name="document_download"),
    path("api/v1/tracking/", views.tracking_api, name="tracking_api"),
    path("api/v1/quotes/", views.quote_api, name="quote_api"),
]
