from rest_framework.viewsets import ModelViewSet
from django.db.models import Q
from rest_framework.pagination import PageNumberPagination
from .models import Product
from .serializers import ProductSerializer,LoginSerializer,RegisterSerializer,CartItemSerializer,CartItem,Cart
from django.contrib.auth.models import User
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.views import APIView
import re
from rest_framework.permissions import IsAuthenticated

class RegisterView(APIView):
    serializer_class = RegisterSerializer

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        if len(password) < 8:
            return Response(
                {'error': 'Password must be at least 8 characters long'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if not re.search(r'[A-Z]', password):
            return Response(
                {'error': 'Password must contain at least one uppercase letter'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if not re.search(r'[a-z]', password):
            return Response(
                {'error': 'Password must contain at least one lowercase letter'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if not re.search(r'\d', password):
            return Response(
                {'error': 'Password must contain at least one digit'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if not re.search(r'[@$!%*?&]', password):
            return Response(
                {'error': 'Password must contain at least one special character'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {'error': 'Username already exists'},
                status=status.HTTP_400_BAD_REQUEST
            )

        User.objects.create_user(username=username, password=password)

        return Response(
            {'message': 'User created successfully'},
            status=status.HTTP_201_CREATED
        )


class LoginView(APIView):
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        user = authenticate(username=username, password=password)

        if not user:
            return Response(
                {"error": "Invalid credentials"},
                status=status.HTTP_400_BAD_REQUEST
            )

        refresh = RefreshToken.for_user(user)

        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        })



class ProductPagination(PageNumberPagination):
    page_size = 5


class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    pagination_class = ProductPagination

    def get_queryset(self):
        queryset = Product.objects.all()

        search = self.request.query_params.get('search', '')
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        category = self.request.query_params.get('category')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(description__icontains=search)
            )

        if min_price:
            queryset = queryset.filter(price__gte=float(min_price))

        if max_price:
            queryset = queryset.filter(price__lte=float(max_price))

        if category:
            queryset = queryset.filter(category=category)

        return queryset

    @action(detail=True, methods=['post'], url_path='upload-images')
    def upload_images(self, request, pk=None):
        product = self.get_object()
        images = request.FILES.getlist('images')
        
        if not images:
            return Response({'error': 'No images provided.'}, status=status.HTTP_400_BAD_REQUEST)
        
        from .models import ProductImage
        from django.core.exceptions import ValidationError
        
        created_images = []
        errors = []
        
        for image in images:
            try:
                product_image = ProductImage(product=product, image=image)
                # full_clean will run model validators to check size and extension
                product_image.full_clean()
                product_image.save()
                created_images.append(product_image)
            except ValidationError as e:
                errors.append({'image': image.name, 'error': e.messages})
                
        if errors:
            # Revert any saved images if validation failed on any
            for pi in created_images:
                pi.delete()
            return Response({'errors': errors}, status=status.HTTP_400_BAD_REQUEST)
            
        from .serializers import ProductImageSerializer
        return Response(
            {
                'message': 'Images uploaded successfully.',
                'images': ProductImageSerializer(created_images, many=True, context={'request': request}).data
            },
            status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=['get'], url_path=r'converted-price/(?P<currency>\w+)')
    def get_converted_price(self, request, pk=None, currency=None):
        product = self.get_object()
        from .utils import get_exchange_rate
        
        try:
            rate = get_exchange_rate(currency, base_currency="USD")
            converted_price = float(product.price) * rate
            return Response({
                "product_id": product.id,
                "base_currency": "USD",
                "target_currency": currency.upper(),
                "exchange_rate": rate,
                "original_price": product.price,
                "converted_price": round(converted_price, 2)
            }, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except ConnectionError as e:
            return Response({"error": "Service temporarily unavailable."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class CartItemViewSet(ModelViewSet):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user)

    def perform_create(self, serializer):
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        serializer.save(cart=cart)
