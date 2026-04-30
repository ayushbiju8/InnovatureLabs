from rest_framework import serializers
from .models import Product, Category, Cart, CartItem, ProductImage

class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def create(self, validated_data):
        from django.contrib.auth.models import User
        return User.objects.create_user(**validated_data)

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'thumbnail', 'created_at']

class ProductSerializer(serializers.ModelSerializer):
    category = serializers.CharField()
    price = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)
    images = ProductImageSerializer(many=True, read_only=True)
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'price', 'category', 'description', 'stock', 'images']

    def _get_or_create_category(self, category_data):
        if isinstance(category_data, int) or (isinstance(category_data, str) and category_data.isdigit()):
            try:
                return Category.objects.get(id=int(category_data))
            except Category.DoesNotExist:
                pass
        category, _ = Category.objects.get_or_create(name=str(category_data))
        return category

    def create(self, validated_data):
        category_data = validated_data.pop('category')
        validated_data['category'] = self._get_or_create_category(category_data)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if 'category' in validated_data:
            category_data = validated_data.pop('category')
            validated_data['category'] = self._get_or_create_category(category_data)
        return super().update(instance, validated_data)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['category'] = instance.category.name if instance.category else None
        return representation

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']
    

class CartSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cart
        fields = ['id', 'user']

class CartItemSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'quantity']

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['product'] = instance.product.name if instance.product else None
        return representation
