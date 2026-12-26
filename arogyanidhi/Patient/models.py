from django.db import models
from django.utils import timezone
from Accounts.models import Login, District
from django.contrib.auth.models import User

# Create your models here.

# 1️⃣ Documents Table
class Documents(models.Model):
    documents = models.FileField(upload_to='documents/')

    def __str__(self):
        # Optional: show the file name
        return self.documents.name.split('/')[-1]


# 2️⃣ Patient Medical Status Table
class PatMedStat(models.Model):
    userid = models.ForeignKey(Login, on_delete=models.CASCADE, related_name="medical_statuses")
    disease_desc = models.CharField(max_length=20)
    hos_name = models.CharField(max_length=20)
    hos_place = models.CharField(max_length=20)
    hos_dist = models.ForeignKey(District, on_delete=models.CASCADE, related_name="hospital_districts")
    trtmnt_frm = models.DateField(default=timezone.now)
    docu = models.ForeignKey(Documents, on_delete=models.CASCADE, related_name="medical_documents")
    priority = models.IntegerField(null=True)

    def __str__(self):
        return f"{self.userid.username} - {self.disease_desc}"


# 3️⃣ Patient Requirement Table
class PatRequire(models.Model):
    userid = models.ForeignKey(Login, on_delete=models.CASCADE, related_name="requirements")
    req_amt = models.BigIntegerField()
    app_amt = models.BigIntegerField(null=True)

    def __str__(self):
        return f"{self.userid.username} - Required: {self.req_amt}, Approved: {self.app_amt}"


# 4️⃣ Patient Card Table
class PatCard(models.Model):
    card_no = models.IntegerField()
    user_id = models.ForeignKey(Login, on_delete=models.CASCADE, related_name="cards")
    amount = models.BigIntegerField()
    valid_from = models.DateField(default=timezone.now)
    valid_upto = models.DateField()

    def __str__(self):
        return f"Card #{self.card_no} - {self.user_id.username}"
    

class Debiting(models.Model):
    d_id = models.AutoField(primary_key=True)
    card_no = models.ForeignKey(PatCard, on_delete=models.CASCADE, related_name="debits")
    amount = models.IntegerField()
    datentime = models.DateTimeField(default=timezone.now)
    hospitalname = models.CharField(max_length=20)
    place = models.CharField(max_length=20)

    def __str__(self):
        return f"Debit #{self.d_id} - Card {self.card_no.card_no} - ₹{self.amount}"



class Retrieving(models.Model):
    r_id = models.AutoField(primary_key=True)
    card_no = models.ForeignKey(PatCard, on_delete=models.CASCADE, related_name="retrieves")
    amount = models.IntegerField()
    datentime = models.DateTimeField(default=timezone.now)
    remarks = models.CharField(max_length=20)

    def __str__(self):
        return f"Retrieve #{self.r_id} - Card {self.card_no.card_no} - ₹{self.amount}"

      

class Notification(models.Model):

    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sent_notifications"
    )

    receiver = models.ForeignKey(
        Login,
        on_delete=models.CASCADE,
        related_name="received_notifications"
    )

    title = models.CharField(max_length=100)

    message = models.TextField()

    created_at = models.DateTimeField(
        default=timezone.now
    )

    is_read = models.BooleanField(default=False)


    def __str__(self):
        return self.title 

