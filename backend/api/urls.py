from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    LoginView, 
    RegistrationViewSet, 
    OrderViewSet, 
    CourierViewSet, 
    OrderStatusHistoryViewSet
)

router = DefaultRouter()
router.register(r'register', RegistrationViewSet, basename='register')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'couriers', CourierViewSet, basename='courier')
router.register(r'order-history', OrderStatusHistoryViewSet, basename='order-history')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/login/', LoginView.as_view(), name='login'),
]