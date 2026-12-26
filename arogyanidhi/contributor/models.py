from django.db import models
from Patient.models import PatCard
from Accounts.models import Patient,Contributor
# Create your models here.

class Contribution(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="contributions_received")
    contributor = models.ForeignKey(Contributor, on_delete=models.CASCADE, related_name="contributions_made")
    amount = models.IntegerField()
    datentime = models.DateTimeField()

    def __str__(self):
        return f"{self.contributor.name} → {self.patient.name} : {self.amount}"


class TransactionDetails(models.Model):
    contri = models.ForeignKey(Contribution, on_delete=models.CASCADE, related_name="transactions")
    cardholdername = models.CharField(max_length=20)
    cardno = models.ForeignKey(PatCard, on_delete=models.CASCADE, related_name="transactions")
    expdate = models.DateField()

    def __str__(self):
        return f"Transaction #{self.trans_id} - {self.cardholdername}"




class AutoCrediting(models.Model):
    contri = models.ForeignKey(
        Contribution,
        on_delete=models.CASCADE,
        related_name="auto_crediting"
    )
    auto_cr_to = models.CharField(max_length=20)
    amt_auto_cr = models.IntegerField()
    amt_need = models.IntegerField()

    def __str__(self):
        return f"{self.auto_cr_to} - {self.amt_auto_cr}"





        