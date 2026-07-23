from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from django.db.models import Count, Q
from .models import (Ticket,TicketStatus,TicketCategory,TicketUpdate,Employee)
from .forms import TicketUpdateForm, TicketCreateForm, EmployeeSearchForm, EmployeeUpdateForm

from django.contrib.auth.decorators import login_required
from .decorators import hr_required

@login_required
@hr_required
def dashboard(request):

    total_tickets = Ticket.objects.count()

    open_tickets = Ticket.objects.filter(
        status__name='Open'
    ).count()

    pending_tickets = Ticket.objects.filter(
        status__name='Pending'
    ).count()

    query_tickets = Ticket.objects.filter(
        status__name='Query'
    ).count()

    resolved_tickets = Ticket.objects.filter(
        status__name='Resolved'
    ).count()

    closed_tickets = Ticket.objects.filter(
        status__name = 'Closed'
    ).count()

    tickets_by_category = (Ticket.objects
                        .values('category__name')
                        .annotate(total=Count('id'))
                        .order_by('-total'))
    
    recent_tickets = (Ticket.objects
                      .select_related(
                          'employee',
                          'status',
                          'category'
                      )
                      .order_by('-created_at')[:10]
                    )
    
    context = {
        'total_tickets': total_tickets,
        'open_tickets': open_tickets,
        'pending_tickets': pending_tickets,
        'query_tickets': query_tickets,
        'resolved_tickets': resolved_tickets,
        'closed_tickets': closed_tickets,
        'tickets_by_category': tickets_by_category,
        'recent_tickets': recent_tickets,
    }

    return render(request, 'core/dashboard.html',context)

@login_required
def ticket_detail(request, pk):

    if request.user.groups.filter(name="Employees").exists():

        employee = request.user.employee

        ticket = get_object_or_404(
            Ticket,
            pk=pk,
            employee=employee
        )

    else:

        ticket = get_object_or_404(
        Ticket.objects.select_related(
            'employee',
            'category',
            'status',
        ),
        pk=pk
    )

    updates = (
        TicketUpdate.objects.filter(ticket=ticket)
        .select_related(
            'action',
            'updated_by'
        )
        .order_by('-created_at')
    )
    
    ticket_age = timezone.now()-ticket.created_at

    if request.user.groups.filter(name="Employees").exists():
        back_url = "my_profile"
    else:
        back_url = "ticket_list"

    context = {
        'ticket': ticket,
        'updates': updates,
        'ticket_age': ticket_age,
        'can_update': (
        request.user.is_superuser or
        request.user.groups.filter(name="HR Staff").exists()
        ),
        'back_url': back_url
    }

    return render(
        request,
        'core/ticket_detail.html',
        context
    )

@login_required
@hr_required
def ticket_list(request):

    tickets =(
        Ticket.objects.select_related(
            'employee',
            'status',
            'category',
        )
    )

    search = request.GET.get("search", "").strip()

    if search:
        query = Q()

    # ticket fields
        query |= Q(ticket_no__icontains=search)
        #query |= Q(subject__icontains=search)

    # employee name fields
        query |= Q(employee__first_name__icontains=search)
        query |= Q(employee__last_name__icontains=search)

    # ONLY numeric search handling
        if search.isdigit():
            query |= Q(employee__employee_id=int(search))
            query |= Q(employee__badge_no=int(search))

        tickets = tickets.filter(query)
    
    status = request.GET.get('status')

    if status:
        tickets = tickets.filter(status_id=status)

    category = request.GET.get('category')

    if category:
        tickets = tickets.filter(category_id=category)

    assigned_to = request.GET.get('assigned_to', '').strip()

    if assigned_to and assigned_to.lower() != "none":
        tickets = tickets.filter(assigned_to__icontains=assigned_to)

    created_from = request.GET.get("created_from")
    created_to = request.GET.get("created_to")

    if created_from:
        tickets = tickets.filter(
        created_at__date__gte=created_from
        )

    if created_to:
        tickets = tickets.filter(
        created_at__date__lte=created_to
        )

    tickets = tickets.order_by("-created_at")

    context = {
        "tickets": tickets,
        "statuses": TicketStatus.objects.all(),
        "categories": TicketCategory.objects.all(),
        "search": search,
        "selected_status": status,
        "selected_category": category,
        "assigned_to": assigned_to,
        "created_from": created_from,
        "created_to": created_to,
    }

    return render(
        request,
        "core/ticket_list.html",
        context
    )

@login_required
@hr_required
def create_ticket_from_employee(request, pk):

    employee = get_object_or_404(Employee, pk=pk)

    if request.method == "POST":

        form = TicketCreateForm(request.POST)

        if form.is_valid():

            ticket = form.save(commit=False)

            ticket.employee = employee
            ticket.created_by = request.user

            ticket.save()

            return redirect(
                "ticket_detail",
                pk=ticket.pk
            )

    else:

        form = TicketCreateForm()

    return render(
        request,
        "core/create_ticket.html",
        {
            "employee": employee,
            "form": form,
        }
    )

@login_required
@hr_required
def add_update(request, pk):

    ticket = get_object_or_404(
        Ticket,
        pk=pk
    )

    if request.method == "POST":

        form = TicketUpdateForm(request.POST)

        if form.is_valid():

            update = form.save(commit=False)

            update.ticket = ticket
            update.updated_by = request.user

            # apply optional status change to the ticket
            new_status = form.cleaned_data.get("status")

            if new_status:

                update.status_from = ticket.status
                update.status_to = new_status

                ticket.status = new_status
                ticket.save(update_fields=["status"])

            update.save()

            return redirect(
                'ticket_detail',
                pk=ticket.pk
            )

    else:

        form = TicketUpdateForm()

    return render(
        request,
        'core/add_update.html',
        {
            'ticket': ticket,
            'form': form,
        }
    )

@login_required
@hr_required
def employee_search(request):

    query = request.GET.get("q", "").strip()

    employees = Employee.objects.none()

    if query:

        employees = Employee.objects.all()

        search = Q(
            first_name__icontains=query
        ) | Q(
            last_name__icontains=query
        )

        # Full name
        parts = query.split()

        if len(parts) >= 2:
            search |= (
                Q(first_name__icontains=parts[0]) &
                Q(last_name__icontains=" ".join(parts[1:]))
            )

        # Numeric searches
        if query.isdigit():

            value = int(query)

            search |= Q(employee_id=value)
            search |= Q(badge_no=value)

        employees = employees.filter(search)

    context = {
        "employees": employees,
        "query": query,
    }

    return render(
        request,
        "core/employee_search.html",
        context,
    )

@login_required
@hr_required
def employee_detail(request,pk):

    employee = get_object_or_404(
        Employee.objects.select_related(
            "division",
            "station_unit"
        ),
        pk=pk,
    )

    tickets = (
        Ticket.objects.filter(employee=employee)
        .select_related(
            "status",
            "category",
        )
        .order_by("-created_at")
    )

    open_ticket_count = tickets.filter(
        status__name="Open"
    ).count()

    total_ticket_count = tickets.count()

    context = {
        "employee": employee,
        "tickets": tickets,
        "open_ticket_count": open_ticket_count,
        "total_ticket_count": total_ticket_count
    }

    return render(
        request,
        "core/employee_detail.html",
        context,
    )

@login_required
def edit_employee(request,pk):

    employee = get_object_or_404(
        Employee,
        pk=pk
    )

    if request.method == 'POST':

        form=EmployeeUpdateForm(
            request.POST,
            instance=employee
        )
        
        if form.is_valid():
            form.save()

            if hasattr(request.user, 'employee') and employee == request.user.employee:
                return redirect('my_profile')

            return redirect(
                'employee_detail',
                pk=employee.pk
            )
        
    else:
        form = EmployeeUpdateForm(
            instance=employee
        )

    return render(
        request,
        'core/edit_employee.html',
        {
            'employee': employee,
            'form': form
        },
    )

@login_required
def my_profile(request):

    employee = get_object_or_404(
        Employee,
        user=request.user
    )

    tickets = (
        Ticket.objects.filter(employee=employee)
        .select_related(
            "status",
            "category"
        )
        .order_by("-created_at")
    )

    context = {
        "employee": employee,
        "tickets": tickets,
        "open_ticket_count": tickets.filter(status__name="Open").count(),
        "total_ticket_count": tickets.count(),
    }

    return render(
        request,
        "core/my_profile.html",
        context,
    )

@login_required
def home(request):

    if request.user.is_superuser:
        return redirect("dashboard")

    if request.user.groups.filter(name="HR Staff").exists():
        return redirect("dashboard")

    return redirect("my_profile")