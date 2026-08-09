from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('blog/', views.blog, name='blog'),
    path('blog-detail/<slug:slug>/', views.blog_single, name='blog_single'),
    path('contact/', views.contact, name='contact'),
    path('gallery/', views.gallery, name='gallery'),
    path('pricing/', views.pricing, name='pricing'),
    path('services/', views.services, name='services'),
    path('service-single/', views.service_single, name='service_single'),
    path('team/', views.team, name='team'),
    path('testimonials/', views.testimonials, name='testimonials'),
    path('load_more_testimonials/', views.load_more_testimonials, name='load_more_testimonials'),
]