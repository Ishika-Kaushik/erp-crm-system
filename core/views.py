from django.contrib.auth.views import LoginView
from django.shortcuts import render , redirect
from django.contrib.auth.decorators import login_required
from crm.models import Lead
from crm.forms import LeadForm
from django.contrib import messages
from django.shortcuts import get_object_or_404


class CustomLoginView(LoginView):
    template_name = 'core/login.html'
    next_page = '/'


@login_required
def home(request):
    user = request.user

    total_leads = Lead.objects.count()
    converted_leads = Lead.objects.filter(status='converted').count()

    revenue = 0
    stats = {
        'total_leads': total_leads,
        'converted_leads': converted_leads,
        'revenue': revenue
    }
    if user.role == 'admin':
        template =  'core/admin_dashboard.html'
    elif user.role == 'manager':
        template = 'core/manager_dashboard.html'
    else:
        template = 'core/employee_dashboard.html'
    return render(request, template, {'stats': stats})

@login_required
def crm_page(request):
    leads = Lead.objects.all().order_by('-created_at')
    return render(request, 'core/crm.html', {'leads': leads})

def add_lead(request):
    if request.method == 'POST':
        form = LeadForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Lead added successfully")
            return redirect('crm')
    else:
        form = LeadForm()

    return render(request, 'core/add_lead.html', {'form': form})

def edit_lead(request, id):
    lead = get_object_or_404(Lead, id=id)

    if request.method == 'POST':
        form = LeadForm(request.POST, instance=lead)
        if form.is_valid():
            form.save()
            return redirect('crm')
    else:
        form = LeadForm(instance=lead)
    return render(request, 'core/add_lead.html', {'form':form})

def delete_lead(request, id):
    lead = get_object_or_404(Lead, id=id)
    lead.delete()
    return redirect('crm')

