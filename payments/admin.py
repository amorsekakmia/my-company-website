from django.contrib import admin
from .models import MaintenancePackage, Subscription, PaymentIntent


@admin.register(MaintenancePackage)
class MaintenancePackageAdmin(admin.ModelAdmin):
    list_display = ['name', 'package_type', 'price_monthly', 'price_yearly', 'is_featured', 'is_active']
    list_filter = ['package_type', 'is_featured', 'is_active']
    search_fields = ['name', 'description']
    list_editable = ['is_featured', 'is_active']
    ordering = ['price_monthly']


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'package', 'status', 'billing_cycle', 'current_period_end', 'cancel_at_period_end']
    list_filter = ['status', 'billing_cycle', 'cancel_at_period_end', 'created_at']
    search_fields = ['user__username', 'user__email', 'package__name', 'stripe_subscription_id']
    readonly_fields = ['stripe_subscription_id', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('user', 'package')


@admin.register(PaymentIntent)
class PaymentIntentAdmin(admin.ModelAdmin):
    list_display = ['stripe_payment_intent_id', 'user', 'amount', 'currency', 'status', 'created_at']
    list_filter = ['status', 'currency', 'created_at']
    search_fields = ['stripe_payment_intent_id', 'user__username', 'user__email', 'description']
    readonly_fields = ['stripe_payment_intent_id', 'created_at', 'updated_at', 'metadata']
    ordering = ['-created_at']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('user')
