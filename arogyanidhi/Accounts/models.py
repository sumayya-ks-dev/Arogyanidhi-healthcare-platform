from django.db import models
from django.utils import timezone

USERTYPE_CHOICES = [
    ("Patient", "Patient"),
    ("Staff", "Staff"),
    ("Contributor", "Contributor"),
]


class Login(models.Model):
    username = models.CharField(max_length=20, unique=True)
    password = models.CharField(max_length=20)
    usertype = models.CharField(max_length=20, choices=USERTYPE_CHOICES,default="Patient")
    sec_qstn = models.CharField(max_length=40)
    sec_ans = models.CharField(max_length=40)

    def __str__(self):
        return f'{self.username}-{self.usertype}'


class LbType(models.Model):
    lb_type = models.CharField(max_length=20)

    def __str__(self):
        return self.lb_type


class District(models.Model):
    dist_name = models.CharField(max_length=20)

    def __str__(self):
        return self.dist_name


class LocalBody(models.Model):
    lb_name = models.CharField(max_length=20)
    dist = models.ForeignKey(District, on_delete=models.CASCADE, related_name="localbodies")
    lb_type = models.ForeignKey(LbType, on_delete=models.CASCADE, related_name="localbodies")

    def __str__(self):
        return self.lb_name


class IdType(models.Model):
    id_type = models.CharField(max_length=20)

    def __str__(self):
        return self.id_type


class Patient(models.Model):
    userid = models.ForeignKey(Login, on_delete=models.CASCADE, related_name="patients")
    name = models.CharField(max_length=20)
    add_11 = models.CharField(max_length=20)
    add_12 = models.CharField(max_length=20, blank=True, null=True)
    place = models.CharField(max_length=20)
    pincode = models.IntegerField()
    wardno = models.IntegerField()
    lb = models.ForeignKey(LocalBody, on_delete=models.CASCADE, related_name="patients")
    dist = models.ForeignKey(District, on_delete=models.CASCADE, related_name="patients")
    gender = models.CharField(max_length=20)
    dob = models.DateField()
    mobile = models.BigIntegerField()
    reg_date = models.DateField(default=timezone.now)
    id_type = models.ForeignKey(IdType, on_delete=models.CASCADE, related_name="patients")
    id_no = models.CharField(max_length=20)
    status = models.CharField(max_length=20,choices=[("Active","Active"),("Inactive","Inactive")],default="Active")
    photo = models.FileField(upload_to="photos/", null=True, blank=True)
    income_certificate = models.FileField(upload_to="documents/", null=True, blank=True)

    def __str__(self):
        return self.name


class Contributor(models.Model):
    userid = models.ForeignKey(Login, on_delete=models.CASCADE, related_name="contributors")
    name = models.CharField(max_length=20)
    mobile = models.BigIntegerField()
    email = models.EmailField()

    def __str__(self):
        return self.name




class Designation(models.Model):
    designation = models.CharField(max_length=20)

    def __str__(self):
        return self.designation


class Staff(models.Model):
    userid = models.ForeignKey(Login, on_delete=models.CASCADE, related_name="staffs")
    name = models.CharField(max_length=20)
    add_11 = models.CharField(max_length=20)
    add_12 = models.CharField(max_length=20, blank=True, null=True)
    place = models.CharField(max_length=20)
    dist = models.ForeignKey(District, on_delete=models.CASCADE, related_name="staffs")
    mobile = models.BigIntegerField()
    photo = models.FileField(upload_to="staff/", null=True, blank=True)
    gender = models.CharField(max_length=20)
    join_date = models.DateField()
    designation = models.ForeignKey(Designation, on_delete=models.CASCADE, related_name="staffs")
    status = models.CharField(max_length=20,choices=[("Active","Active"),("Inactive","Inactive")],default="Active")
    aadhaar = models.BigIntegerField()

    def __str__(self):
        return self.name




