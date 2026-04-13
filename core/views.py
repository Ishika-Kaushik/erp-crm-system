from django.contrib.auth.views import LoginView
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.db import models

from crm.models import Lead
from crm.forms import LeadForm
from sales.models import Sale
from django.conf import settings


class CustomLoginView(LoginView):
    template_name = 'core/login.html'
    next_page = '/'


@login_required
def home(request):
    print(settings.CURRENCY_SYMBOL)
    user = request.user

    if user.role == 'admin':
        leads = Lead.objects.all()
        sales = Sale.objects.all()

    elif user.role == 'manager':
        leads = Lead.objects.filter(owner=user)

        sales = Sale.objects.filter(lead__owner=user)

    else:
        leads = Lead.objects.filter(owner=user)
        sales = Sale.objects.filter(owner=user)

    total = leads.count()
    converted = leads.filter(status='converted').count()


    stats = {
        'total_leads': total,
        'converted_leads': converted,
        'pending_leads': total - converted,
        'revenue': sales.aggregate(total=Sum('amount'))['total'] or 0,
        'conversion_rate': (converted / total * 100) if total > 0 else 0
            
    }

    template_map = {
        'admin': 'core/dashboard/admin_dashboard.html',
        'manager': 'core/dashboard/manager_dashboard.html',
        'employee': 'core/dashboard/employee_dashboard.html'
    }

    template = template_map.get(user.role)

    return render(request, template, {
        'stats': stats,
        'currency': settings.CURRENCY_SYMBOL
        })



@login_required
def crm_page(request):
    user = request.user

    if user.role == 'admin':
        leads = Lead.objects.all()

    elif user.role == 'manager':
        leads = Lead.objects.filter(owner=user)

    else:
        leads = Lead.objects.filter(owner=user)

    return render(request, 'crm/leads.html', {'leads': leads})



@login_required
def add_lead(request):
    if request.method == 'POST':
        form = LeadForm(request.POST)
        if form.is_valid():
            lead = form.save(commit=False)
            lead.owner = request.user
            lead.save()

            messages.success(request, "Lead added successfully")
            return redirect('crm')
    else:
        form = LeadForm()

    return render(request, 'crm/add_lead.html', {'form': form})



@login_required
def edit_lead(request, id):
    user = request.user

    if user.role == 'admin':
        lead = get_object_or_404(Lead, id=id)

    elif user.role == 'manager':
        lead = get_object_or_404(
            Lead,
            models.Q(id=id),
            models.Q(owner=user) | models.Q(assigned_by=user)
        )

    else:
        lead = get_object_or_404(Lead, id=id, owner=user)

    if request.method == 'POST':
        print("FORM SUBMITTED")
        form = LeadForm(request.POST, instance=lead)
        if form.is_valid():
            print("FORM VALID")
            lead = form.save(commit=False)
            lead.owner = request.user
            lead.assigned_by = request.user
            lead.save()

            if lead.status == 'converted':
                sale, created = Sale.objects.get_or_create(lead=lead)
                sale.amount = lead.budget or 0
                sale.description = lead.requirement or ""
                sale.save()
            else:
                Sale.objects.filter(lead=lead).delete()

            return redirect('crm')
    else:
        form = LeadForm(instance=lead)

    return render(request, 'crm/add_lead.html', {'form': form})



@login_required
def delete_lead(request, id):
    user = request.user

    if user.role == 'admin':
        lead = get_object_or_404(Lead, id=id)

    elif user.role == 'manager':
        lead = get_object_or_404(
            Lead,
            models.Q(id=id),
            models.Q(owner=user) | models.Q(assigned_by=user)
        )

    else:
        lead = get_object_or_404(Lead, id=id, owner=user)

    lead.delete()
    return redirect('crm')