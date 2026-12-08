from django.contrib import admin
from .models import IncidentReport, ResidentProfile


@admin.register(ResidentProfile)
class ResidentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'is_verified', 'valid_id')
    list_filter = ('is_verified',)
    search_fields = ('user__username', 'user__first_name', 'user__last_name')


@admin.register(IncidentReport)
class IncidentReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'category', 'complainant', 'status', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'location', 'complainant__username')