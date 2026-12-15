from django.contrib import admin
from .models import OutfitHistory


@admin.register(OutfitHistory)
class OutfitHistoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'occasion')
    list_filter = ('occasion',)
    search_fields = ('user__username', 'occasion')
