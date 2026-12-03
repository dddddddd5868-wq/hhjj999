from django.utils import timezone
from rest_framework import serializers

from .models import Game, Developer, Platform

class DeveloperSerializer(serializers.ModelSerializer):
    founded_year = serializers.IntegerField(required=False, allow_null=True)

    class Meta:
        model = Developer

        fields = [
            "id",
            "name",
            "country",
            "founded_year",
        ]

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError("Имя не может быть пустым.")
        return value.strip()

    def validate_founded_year(self, value):
        current_year = timezone.localdate().year
        if value is not None and not 1900 <= value <= current_year:
            raise serializers.ValidationError(
                f"Год должен быть от 1900 до {current_year}."
            )
        return value

class PlatformSerializer(serializers.ModelSerializer):

    class Meta:
        model = Platform

        fields = [
            "id",
            "name",
            "manufacturer",
        ]

class GameSerializer(serializers.ModelSerializer):

    developer = DeveloperSerializer(read_only=True)

    platforms = PlatformSerializer(
        many=True,
        read_only=True
    )

    developer_id = serializers.PrimaryKeyRelatedField(
        source="developer",
        queryset=Developer.objects.all(),
        write_only=True,
        required=False,
        allow_null=True
    )

    platform_ids = serializers.PrimaryKeyRelatedField(
        source="platforms",
        queryset=Platform.objects.all(),
        many=True,
        write_only=True,
        required=False
    )

    class Meta:
        model = Game

        fields = [
            "id",
            "title",
            "genre",
            "rating",
            "released",
            "developer",
            "developer_id",
            "platforms",
            "platform_ids",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]