from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
from .models import Ticket, TicketReply, TicketLog, Notification
from .forms import TicketForm

User = get_user_model()

@login_required
def create_ticket(request):
    if request.method == 'POST':
        form = TicketForm(request.POST, request.FILES)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.user = request.user
            ticket.save()
            return redirect('ticket_list')
    else:
        form = TicketForm()
    return render(request, 'tickets/create_ticket.html', {'form': form})

@login_required
def ticket_list(request):
    if request.user.is_staff:
        tickets = Ticket.objects.all()
    else:
        tickets = Ticket.objects.filter(user=request.user)

    unread_count = request.user.notifications.filter(is_read=False).count() if request.user.is_authenticated else 0
    
    context = {
        'tickets': tickets,
        'unread_count': unread_count,
    }
    return render(request, 'tickets/ticket_list.html', context)


def send_ticket_notification(user, ticket, message):
    Notification.objects.create(recipient=user, ticket=ticket, message=message)
    send_mail(
        subject=f'Ticket Update: {ticket.title}',
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=True
    )

@login_required
def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    if not request.user.is_staff and ticket.user != request.user:
        messages.error(request, "You don't have permission to view this ticket.")
        return redirect('ticket_list')

    if request.method == 'POST':
        message = request.POST.get('message')
        if message:
            TicketReply.objects.create(ticket=ticket, user=request.user, message=message)
            TicketLog.objects.create(ticket=ticket, user=request.user, action=f"Reply added: {message[:50]}")
            
            if request.user.is_staff:
                send_ticket_notification(ticket.user, ticket, f"Admin replied: {message[:50]}")
            else:
                for admin in User.objects.filter(is_staff=True):
                    send_ticket_notification(admin, ticket, f"{request.user.username} replied: {message[:50]}")
            
            messages.success(request, "Reply added successfully!")
            return redirect('ticket_detail', ticket_id=ticket.id)

    replies = ticket.replies.all().order_by('created_at')
    logs = ticket.logs.all().order_by('-timestamp')
    unread_count = request.user.notifications.filter(is_read=False).count() if request.user.is_authenticated else 0

    return render(request, 'tickets/ticket_detail.html', {
        'ticket': ticket,
        'replies': replies,
        'logs': logs,
        'unread_count': unread_count,
    })

@staff_member_required
def admin_dashboard(request):
    status_filter = request.GET.get('status')
    category_filter = request.GET.get('category')
    priority_filter = request.GET.get('priority')

    tickets = Ticket.objects.all().order_by('-created_at')

    if status_filter:
        tickets = tickets.filter(status=status_filter)
    if category_filter:
        tickets = tickets.filter(category=category_filter)
    if priority_filter:
        tickets = tickets.filter(priority=priority_filter)

    unread_count = request.user.notifications.filter(is_read=False).count() if request.user.is_authenticated else 0

    context = {
        'tickets': tickets,
        'status_choices': Ticket.STATUS_CHOICES,
        'category_choices': Ticket.CATEGORY_CHOICES,
        'priority_choices': Ticket.PRIORITY_CHOICES,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'priority_filter': priority_filter,
        'unread_count': unread_count,
    }
    return render(request, 'tickets/admin_dashboard.html', context)

@staff_member_required
def admin_ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status and new_status != ticket.status:
            old_status = ticket.status
            ticket.status = new_status
            ticket.save()

            TicketLog.objects.create(
                ticket=ticket,
                user=request.user,
                action=f"Status changed from '{old_status}' to '{new_status}'"
            )
            messages.success(request, f"Ticket status updated to {new_status}")
            return redirect('admin_ticket_detail', ticket_id=ticket.id)

    logs = ticket.logs.all().order_by('-timestamp')
    unread_count = request.user.notifications.filter(is_read=False).count() if request.user.is_authenticated else 0

    context = {
        'ticket': ticket,
        'logs': logs,
        'status_choices': Ticket.STATUS_CHOICES,
        'unread_count': unread_count,
    }
    return render(request, 'tickets/admin_ticket_detail.html', context)

def home(request):
    unread_count = request.user.notifications.filter(is_read=False).count() if request.user.is_authenticated else 0
    return render(request, 'tickets/home.html', {'unread_count': unread_count})