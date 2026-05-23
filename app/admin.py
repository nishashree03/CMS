from django.contrib import admin
from . models import *


# Custom admin for ChatMessage
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'recipient', 'message', 'timestamp', 'is_from_admin', 'is_read']
    list_filter = ['is_from_admin', 'is_read', 'timestamp']
    search_fields = ['sender__username', 'recipient__username', 'message']
    ordering = ['-timestamp']
    readonly_fields = ['timestamp']

admin.site.register(Rise_Complaint)
admin.site.register(Category_Detail)
admin.site.register(Public_Detail)
admin.site.register(Feedback)
admin.site.register(ChatMessage, ChatMessageAdmin)
