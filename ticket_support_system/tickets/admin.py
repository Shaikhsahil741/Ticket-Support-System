from django.contrib import admin
from .models import Ticket, TicketReply, TicketLog


class TicketReplyInline(admin.TabularInline):
    model = TicketReply
    extra = 1
    readonly_fields = ('user', 'message', 'created_at')
    can_delete = False


class TicketLogInline(admin.TabularInline):
    model = TicketLog
    extra = 0
    readonly_fields = ('user', 'action', 'timestamp')
    can_delete = False


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'category', 'priority', 'status', 'created_at')
    list_filter = ('status', 'category', 'priority', 'created_at')
    search_fields = ('title', 'description', 'user__username')
    inlines = [TicketReplyInline, TicketLogInline]
    ordering = ('-created_at',)
    list_per_page = 20

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        action = "Updated ticket details" if change else "Created new ticket"
        TicketLog.objects.create(ticket=obj, user=request.user, action=action)


@admin.register(TicketReply)
class TicketReplyAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'user', 'created_at')
    search_fields = ('ticket__title', 'user__username', 'message')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)


@admin.register(TicketLog)
class TicketLogAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'user', 'action', 'timestamp')
    search_fields = ('ticket__title', 'user__username', 'action')
    readonly_fields = ('timestamp',)
    ordering = ('-timestamp',)
