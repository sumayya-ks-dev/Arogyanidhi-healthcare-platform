from django.contrib import admin
from .models import Login,LbType,IdType,Contributor,LocalBody,Designation,District,Patient,Staff
# Register your models here.
admin.site.register(Login)
admin.site.register(LbType)
admin.site.register(IdType)
admin.site.register(Contributor)
admin.site.register(LocalBody)
admin.site.register(Designation)
admin.site.register(District)
admin.site.register(Patient)
admin.site.register(Staff)