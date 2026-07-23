from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

#LOOKUP TABLES FOR EMPLOYEE LOCATION
   
class Division(models.Model):
    name = models.CharField(max_length=200)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
    
class StationUnit(models.Model):
    name = models.CharField(("Station or Unit"),max_length=200)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
    
#EMPLOYEE TABLE

class Employee(models.Model):
    user = models.OneToOneField(User,on_delete=models.SET_NULL,null=True,blank=True,related_name="employee")
    employee_id = models.PositiveIntegerField(unique=True,db_index=True)
    employee_type = models.CharField(max_length=100)
    badge_no = models.PositiveIntegerField(blank=True, null=True,unique=True, db_index=True)
    first_name = models.CharField(max_length=100, db_index=True)
    last_name = models.CharField(max_length=100, db_index=True)
    rank = models.CharField(max_length=150,null=True,blank=True)
    position = models.CharField(max_length=150,null=True,blank=True)
    division = models.ForeignKey(Division,on_delete=models.SET_NULL,null=True,blank=True)
    station_unit = models.ForeignKey(StationUnit,on_delete=models.SET_NULL,null=True,blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)

    class Meta:
        ordering = ['last_name','first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

#LOOKUP TABLES FOR TICKETS

class TicketCategory(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        ordering = ['name']
        verbose_name = 'Ticket Category'
        verbose_name_plural = "Ticket Categories"

    def __str__(self):
        return self.name
    
class TicketStatus(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        ordering = ['name']
        verbose_name = 'Ticket Status'
        verbose_name_plural = 'Ticket Status'

    def __str__(self):
        return self.name
    
class TicketDestination(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
    
class TicketAction(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
    
#TICKET TABLES    

class Ticket(models.Model):
    ticket_no = models.CharField(max_length=20, unique=True,editable=False,blank=True)
    employee = models.ForeignKey(Employee,on_delete=models.PROTECT, related_name="tickets")
    category = models.ForeignKey(TicketCategory,on_delete=models.SET_NULL,null=True)
    status = models.ForeignKey(TicketStatus,on_delete=models.SET_NULL,null=True, blank=True)
    subject = models.CharField(max_length=250)
    description = models.TextField()
    assigned_to = models.CharField(max_length=60, null=True, blank=True)
    created_by = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True,related_name="created_tickets")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):

        if not self.status:
            open_status = (
                TicketStatus.objects.filter(name ='Open')
                .first()
            )
            if open_status:
                self.status = open_status


        is_new = self.pk is None
        super().save(*args,**kwargs)
        if is_new and not self.ticket_no:
            year = timezone.now().year
            self.ticket_no = (
                f"TTPS-{year}-{self.pk:06d}"
            )
            super().save(update_fields=['ticket_no'])

    class Meta:
        ordering = ['-ticket_no']

    def __str__(self):
        return self.ticket_no

class TicketUpdate(models.Model):
    ticket = models.ForeignKey(Ticket,on_delete=models.CASCADE, related_name="updates")
    action = models.ForeignKey(TicketAction,on_delete=models.SET_NULL,null=True)
    status_from = models.ForeignKey(TicketStatus,on_delete=models.SET_NULL,null=True,blank=True,related_name="+")
    status_to = models.ForeignKey(TicketStatus,on_delete=models.SET_NULL,null=True,blank=True,related_name="+")
    note = models.TextField()
    updated_by = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True, related_name='ticket_updates')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.ticket.ticket_no}"