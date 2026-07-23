from django.contrib import admin
from django.forms.models import BaseModelFormSet, ModelForm
from django.http import HttpRequest
from django.utils.html import format_html
from .models import (Division, StationUnit, Employee, TicketCategory, TicketStatus,
                     TicketDestination, TicketAction, Ticket, TicketUpdate)

admin.site.site_header = "HR Hub"

admin.site.site_title = "HR Hub Portal"

admin.site.index_title = "HR Hub Administration"

admin.site.register(Division)
admin.site.register(StationUnit)
admin.site.register(TicketCategory)
admin.site.register(TicketStatus)
admin.site.register(TicketDestination)
admin.site.register(TicketAction)

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):

    list_display = (
        'employee_id',
        'badge_no',
        'first_name',
        'last_name',
        'employee_type',
        'division'
    )

    search_fields = (
        'badge_no',
        'first_name',
        'last_name'
    )

    list_filter = (
        'employee_type',
    )

class TicketUpdateInline(admin.StackedInline):
    model = TicketUpdate
    extra = 0

    readonly_fields = (
        'created_at',
        'updated_by'
    )

    fields=(
        'action',
        'note',
    )


@admin.register(TicketUpdate)
class TicketUpdateAdmin(admin.ModelAdmin):

    list_display = (
        'action',
        'ticket__employee',
        'ticket__category',
        'ticket__status'
    )

    list_filter = (
        'ticket__status',
        'ticket__category'
    )

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    
    list_display = (
        'ticket_no',
        'employee__badge_no',
        'employee',
        'category',
        'status',
        #'created_at'
    )

    search_fields = (
        'ticket_no',
        'employee__badge_no',
        'employee__first_name',
        'employee__last_name'
    )

    list_filter = (
        'status',
        'category',
        'created_at'
    )

    readonly_fields= (
        'ticket_no',
        'created_by',
        'created_at',
        'updated_at'
        )
    
    ordering = (
        '-created_at',
    )

    def save_model(
            self,
            request,
            obj,
            form,
            change
    ):
        if not obj.created_by:
            obj.created_by = request.user

        super().save_model(
            request,
            obj,
            form,
            change
        )

    def save_formset(
            self,
            request,
            form,
            formset,
            change
    ):
        instances = formset.save(commit=False)

        for instance in instances:
            if not instance.updated_by:
                instance.updated_by=request.user

            instance.save()

        formset.save_m2m()


    inlines = [TicketUpdateInline]