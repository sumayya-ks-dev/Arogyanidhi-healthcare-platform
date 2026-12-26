from django.contrib import admin
from.models import Contribution,TransactionDetails,AutoCrediting
# Register your models here.
admin.site.register(Contribution)
admin.site.register(TransactionDetails)
admin.site.register(AutoCrediting)