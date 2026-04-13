from django.db import models
from crm.models import Lead

from django.conf import settings

class Sale(models.Model):
    lead = models.OneToOneField('crm.Lead', on_delete=models.CASCADE)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )  
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.lead.name} - {self.amount}"



    

