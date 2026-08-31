from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.services, name="services"),
    path("services/<slug:slug>/", views.service_detail, name="service_detail"),
    path("routes/", views.routes, name="routes"),
    path("routes/<slug:slug>/", views.route_detail, name="route_detail"),
    path("industries/", views.industries, name="industries"),
    path("industries/<slug:slug>/", views.industry_detail, name="industry_detail"),
    path("network/", views.network, name="network"),
    path("resources/", views.resources, name="resources"),
    path("resources/<slug:slug>/", views.article_detail, name="article_detail"),
    path("faq/", views.faq, name="faq"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("privacy/", views.privacy, name="privacy"),
    path("terms/", views.terms, name="terms"),
]
