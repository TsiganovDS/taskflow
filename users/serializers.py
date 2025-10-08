from rest_framework import serializers
from .models import CustomUser


class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser

    fields = (
        'id', 'username', 'email', 'first_name', 'last_name',
        'avatar', 'bio', 'birth_date', 'groups'
    )
    read_only_fields = ('id', 'groups')

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['avatar'] = instance.avatar.url if instance.avatar else None
        return representation