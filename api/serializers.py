from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from catalog.models import Item
from loans.models import LoanRequest

class ItemSerializer(serializers.ModelSerializer):
    owner= serializers.StringRelatedField(read_only=True)
    average_rating = serializers.SerializerMethodField()
    class Meta:
        model = Item
        fields=(
            'id',
            'title',
            'description',
            'condition',
            'deposit','category',
            'tags', 'is_available', 'owner', 'average_rating', 'created_at',
        )
        read_only_fields = ('created_at',)

    @extend_schema_field(serializers.FloatField(allow_null=True))
    def get_average_rating(self, obj):
        value = getattr(obj, 'avg_rating', None)
        return round(value, 1) if value is not None else None

    def validate_deposit(self, value):
        if value > 1000:
            raise serializers.ValidationError('Deposit cannot be more than 1000 €.')
        return value

class LoanSerializer(serializers.ModelSerializer):
    item_title = serializers.CharField(source='item.title', read_only=True)
    borrower= serializers.StringRelatedField(read_only=True)
    duration_days=serializers.ReadOnlyField()
    class Meta:
        model = LoanRequest
        fields = (
            'id', 'item', 'item_title', 'borrower',
            'start_date', 'end_date', 'status', 'duration_days', 'created_at',
        )
        read_only_fields = ('status', 'created_at')