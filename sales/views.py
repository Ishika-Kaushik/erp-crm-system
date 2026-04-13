from django.shortcuts import render
from .models import Sale
from django.db.models import Sum


def sales_list(request):
    sales = Sale.objects.all()

    total_revenue = Sale.objects.aggregate(total=Sum('amount'))['total'] or 0
    return render(request, 'sales/sales_list.html', {
        'sales':sales,   
        'total_revenue' : total_revenue     
        })
