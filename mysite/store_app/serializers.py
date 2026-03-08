from rest_framework import serializers
from unicodedata import category

from .models import (UserProfile, Category,SubCategory,
                     Product, ImageProduct, Review, Cart, CartItem, Favorite)
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['username', 'email', 'password', 'first_name', 'last_name', 'age',
                  'phone_number', 'status']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = UserProfile.objects.create_user(**validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(**data)
        if user and user.is_active:
            return user
        raise serializers.ValidationError("Неверные учетные данные")

    def to_representation(self, instance):
        refresh = RefreshToken.for_user(instance)
        return {
            'user': {
                'username': instance.username,
                'email': instance.email,
            },
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['id', 'username', 'phone_number']

class SubCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SubCategory
        fields = ['id', 'sub_category_name']

class CategoryListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'category_name', 'category_image']

class CategoryDetailSerializer(serializers.ModelSerializer):
    sub_categories = SubCategorySerializer(read_only=True, many=True)
    class Meta:
        model = Category
        fields = ['id', 'category_name', 'category_image', 'sub_categories']


class ProductListSerializer(serializers.ModelSerializer):
    get_avg_rating = serializers.SerializerMethodField()
    get_count_rating = serializers.SerializerMethodField()
    class Meta:
        model = Product
        fields = ['id', 'get_avg_rating', 'get_count_rating', 'product_name',
                  'product_image', 'price']

    def get_avg_rating(self, obj):
        return obj.get_avg_reting()

    def get_count_rating(self, obj):
        return obj.get_count_rating()

class ImageProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImageProduct
        fields = '__all__'


class ReviewSerializer(serializers.ModelSerializer):
    user = UserProfileSerializer
    class Meta:
        model = Review
        fields = ['id', 'user', 'comment', 'stars', 'image', 'video']


class ProductDetailSerializer(serializers.ModelSerializer):
    sub_category = SubCategorySerializer()
    category = CategoryListSerializer()
    images_product = ImageProductSerializer(read_only=True, many=True)
    reviews = ReviewSerializer(read_only=True, many=True)
    owner = UserProfileSerializer()
    get_avg_reting = serializers.SerializerMethodField()
    get_count_rating = serializers.SerializerMethodField()
    class Meta:
        model = Product
        fields = ['id', 'category', 'sub_category', 'get_avg_reting' , 'get_count_rating' , 'product_name',
                  'product_image', 'description', 'price', 'owner', 'images_product',
                  'reviews']
    def get_avg_reting(self, obj):
        return obj.get_avg_reting()

    def get_count_rating(self, obj):
        return obj.get_count_rating()

class CartItemSimpleSerializer(serializers.ModelSerializer):
    product = ProductListSerializer()
    get_product_all_sum = serializers.SerializerMethodField

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'qantity']

        def get_product_all_sum(self, obj):
            return obj.get_product_all_sum()

class CartItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'qantity']


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSimpleSerializer(read_only=True, many=True)
    user = UserProfileSerializer()
    get_all_sum = serializers.SerializerMethodField

    class Meta:
        model = Cart
        fields = ['id', 'user', 'get_all_sum']

    def get_all_sum(self, obj):
        return obj.get_all_sum()


class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = '__all__'