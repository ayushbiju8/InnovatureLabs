from django.urls import path
from .views import ProductViewSet, LoginView, RegisterView,CartItemViewSet
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'cartitems', CartItemViewSet, basename='cartitem')

urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('login/', LoginView.as_view()),
]

urlpatterns += router.urls