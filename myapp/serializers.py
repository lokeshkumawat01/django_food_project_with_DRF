from rest_framework import serializers
from .models import *
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class ItemSerializer(serializers.ModelSerializer):
    user_name = UserSerializer(read_only=True)
    class Meta:
        model = Item
        fields = ['id', 'item_name','item_description','item_price','item_image','user_name']


    def validate_item_price(self, value):
        if value<0:
            raise serializers.ValidationError("Price must be greater then 0")
        return value
    
    def validate(self, data):
        name = data.get('item_name', '').strip().lower()
        desc = data.get('item_description', '').strip().lower()

        if name == desc:
            raise serializers.ValidationError(
                "Item name and description cannot be same"
            )

        return data



class OrderSerializer(serializers.ModelSerializer):
        items = ItemSerializer(many=True, read_only=True)
        user = serializers.StringRelatedField()
        class Meta:
            model = Order
            fields = ['id', 'user', 'created_at', 'items']