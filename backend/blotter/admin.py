from django.contrib import admin
from .models import IncidentReport

@admin.register(IncidentReport)
class IncidentReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'category', 'complainant', 'status', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'location', 'complainant__username')