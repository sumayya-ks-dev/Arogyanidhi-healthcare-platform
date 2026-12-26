from django.contrib import admin
from.models import Documents,PatCard,PatMedStat,PatRequire,Retrieving,Debiting
from .models import Notification

# Register your models here.
admin.site.register(Documents)
admin.site.register(PatCard)
admin.site.register(PatMedStat)
admin.site.register(PatRequire)
admin.site.register(Retrieving)
admin.site.register(Debiting)
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = (
        'sender',
        'receiver',
        'title',
        'created_at'
    )

    exclude = (
        'sender',
        'created_at',
    )


    def save_model(self, request, obj, form, change):
        obj.sender = request.user
        super().save_model(request, obj, form, change)



