from sales.models import Sale
from django.shortcuts import get_object_or_404, redirect, render
from crm.models import Lead
from django.contrib import messages
from django.contrib.auth.decorators import login_required


@login_required
def convert_to_sale(request, lead_id):
    lead = get_object_or_404(Lead, id=lead_id)

    print("Converting Lead:", lead.name)

    if not Sale.objects.filter(lead=lead).exists():
        Sale.objects.create(
            lead=lead,
            owner=lead.owner,
            amount=lead.budget if lead.budget else 0,
            description=lead.requirement or "No description"
        )

    lead.status = 'converted'
    lead.save()

    messages.success(request, "Lead converted to sale successfully!")
    return redirect('/crm/')


    

