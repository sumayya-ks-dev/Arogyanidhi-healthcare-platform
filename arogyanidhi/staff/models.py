from django.db import models
from Accounts.models import LocalBody,Staff
# Create your models here.
class LbStaff(models.Model):
    lb_id = models.ForeignKey(LocalBody, on_delete=models.CASCADE, related_name="lb_staffs")
    staff_id = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name="staff_localbodies")

    def __str__(self):
        return f"{self.staff_id.name} - {self.lb_id.lb_name}"

