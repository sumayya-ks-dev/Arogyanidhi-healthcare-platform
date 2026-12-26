from django.shortcuts import render,redirect,get_object_or_404
from Accounts.models import Login,Contributor,Patient
from django.contrib import messages
from django.utils import timezone
from .models import AutoCrediting
from django.db.models import Sum
from io import BytesIO
from django.http import HttpResponse
from Patient.models import PatRequire, PatMedStat
from.models import Contribution
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

from django.db import models

# Create your views here.
def contributor_dash(request):
    username = request.session.get('username')
    if not username:
        return redirect('login')

    # Get logged-in user
    login_user = get_object_or_404(Login, username=username)

    # Try to get contributor profile
    try:
        contributor = Contributor.objects.get(userid=login_user)
    except Contributor.DoesNotExist:
        return redirect('contributor_add_details')   # <<< same behaviour as staff

    # Get contributions of this contributor
    contributions = Contribution.objects.filter(contributor=contributor).order_by('-datentime')

    return render(request, 'Contributor/contributor_dashboard.html', {
        'contributions': contributions
    })


def contributor_add_details(request):
    username = request.session.get('username')
    if not username:
        return redirect('login')

    login_user = get_object_or_404(Login, username=username)

    # check if profile already exists
    try:
        contributor = Contributor.objects.get(userid=login_user)
    except Contributor.DoesNotExist:
        contributor = None

    if request.method == 'POST':
        if not contributor:
            contributor = Contributor(userid=login_user)

        contributor.name = request.POST.get('name')
        contributor.mobile = request.POST.get('mobile')
        contributor.email = request.POST.get('email')

        contributor.save()

        return redirect('contributor_dashboard')

    return render(request, 'Contributor/contributor_add_details.html', {
        'contributor': contributor
    })

def contributor_view_profile(request):
    username = request.session.get('username')
    if not username:
        return redirect('login')

    user = get_object_or_404(Login, username=username)

    try:
        contributor = Contributor.objects.get(userid=user)
    except Contributor.DoesNotExist:
        return redirect('contributor_add_details')   # If profile missing → fill form first

    return render(request, 'Contributor/contributor_view_profile.html', {
        'contributor': contributor
    })


def contributor_edit_profile(request):
    username = request.session.get('username')
    if not username:
        return redirect('login')

    user = get_object_or_404(Login, username=username)
    contributor = get_object_or_404(Contributor, userid=user)

    if request.method == 'POST':
        contributor.name = request.POST.get('name')
        contributor.mobile = request.POST.get('mobile')
        contributor.email = request.POST.get('email')

        contributor.save()
        return redirect('contributor_view_profile')

    return render(request, 'Contributor/contributor_edit_profile.html', {
        'contributor': contributor
    })


def distribute_excess_amount(contributor, source_patient, excess_amount):
    """
    Distribute excess amount to patients according to priority.
    """

    priority_patients = PatMedStat.objects.filter(
        priority__isnull=False
    ).exclude(
        userid=source_patient.userid
    ).order_by('priority')

    remaining = excess_amount

    for med in priority_patients:

        try:
            patient = Patient.objects.get(userid=med.userid)
            req = PatRequire.objects.get(userid=med.userid)
        except (Patient.DoesNotExist, PatRequire.DoesNotExist):
            continue

        total_received = Contribution.objects.filter(
            patient=patient
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0

        target_amount = req.app_amt if req.app_amt else req.req_amt

        needed = target_amount - total_received

        if needed <= 0:
            continue

        transfer_amount = min(remaining, needed)

        auto_contribution = Contribution.objects.create(
            contributor=contributor,
            patient=patient,
            amount=transfer_amount,
            datentime=timezone.now()
        )

        AutoCrediting.objects.create(
            contri=auto_contribution,
            auto_cr_to=patient.name,
            amt_auto_cr=transfer_amount,
            amt_need=needed
        )

        remaining -= transfer_amount

        if remaining <= 0:
            break


from django.db import transaction


@transaction.atomic
def add_contribution(request):
    username = request.session.get('username')

    if not username:
        return redirect('login')

    user = Login.objects.get(username=username)
    contributor = Contributor.objects.get(userid=user)

    patients = Patient.objects.prefetch_related(
        'userid__medical_statuses',
        'userid__requirements'
    )

    if request.method == 'POST':

        patient_id = request.POST.get('patient')
        amount = int(request.POST.get('amount'))

        patient = get_object_or_404(
            Patient,
            id=patient_id
        )


        # selected patient's requirement
        try:
            req = PatRequire.objects.get(
                userid=patient.userid
            )

        except PatRequire.DoesNotExist:
            messages.error(
                request,
                "Patient requirement not found"
            )
            return redirect('add_contribution')


        required_amount = (
            req.app_amt
            if req.app_amt
            else req.req_amt
        )


        # already received
        received = Contribution.objects.filter(
            patient=patient
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0



        remaining = required_amount - received


        # amount directly given to selected patient
        direct_amount = min(
            amount,
            remaining
        )


        # create selected patient contribution
        if direct_amount > 0:

            Contribution.objects.create(
                contributor=contributor,
                patient=patient,
                amount=direct_amount,
                datentime=timezone.now()
            )


        # excess amount
        excess = amount - direct_amount



        # distribute excess to priority patients
        if excess > 0:

            distribute_excess_amount(
                contributor,
                patient,
                excess
            )


        messages.success(
            request,
            "Contribution added successfully"
        )

        return redirect(
            'contributor_dashboard'
        )


    return render(
        request,
        'Contributor/add_contribution.html',
        {
            'patients': patients
        }
    )

def download_certificate(request):
    # Only contributors can access
    username = request.session.get('username')
    usertype = request.session.get('usertype')
    if not username or usertype != "Contributor":
        messages.error(request, "You are not authorized to view this page.")
        return redirect('login')

    contributions = Contribution.objects.filter(contributor__userid__username=username)
    return render(request, 'Contributor/download_certificate.html', {'contributions': contributions})


def generate_certificate(request, contribution_id):
    contribution = get_object_or_404(Contribution, id=contribution_id)

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Certificate Title
    p.setFont("Helvetica-Bold", 22)
    p.drawCentredString(width / 2, height - 100, "Certificate of Contribution")

    # Intro Text
    p.setFont("Helvetica", 14)
    p.drawCentredString(width / 2, height - 160, "This is to proudly recognize")

    # Contributor Name
    p.setFont("Helvetica-Bold", 18)
    p.drawCentredString(width / 2, height - 190, f"{contribution.contributor.name}")

    # Appreciation Line (no amount)
    p.setFont("Helvetica", 14)
    p.drawCentredString(
        width / 2,
        height - 230,
        f"for their generous support to patient {contribution.patient.name}"
    )

    p.drawCentredString(
        width / 2,
        height - 260,
        f"on {contribution.datentime.strftime('%d-%m-%Y')}"
    )

    # Thank-you message
    p.setFont("Helvetica-Oblique", 12)
    p.drawCentredString(width / 2, height - 320, "Your kindness brings hope and healing.")

    # Footer
    p.setFont("Helvetica", 10)
    p.drawCentredString(width / 2, 100, "Generated by Our Contribution System")

    p.showPage()
    p.save()

    buffer.seek(0)
    return HttpResponse(buffer, content_type='application/pdf')


    
def distribute_excess_amount(
        contributor,
        source_patient,
        excess_amount
    ):

    priority_list = PatMedStat.objects.filter(
        priority__isnull=False
    ).exclude(
        userid=source_patient.userid
    ).order_by('priority')


    remaining = excess_amount


    for med in priority_list:


        try:
            target_patient = Patient.objects.get(
                userid=med.userid
            )

            req = PatRequire.objects.get(
                userid=med.userid
            )

        except:
            continue



        required = (
            req.app_amt
            if req.app_amt
            else req.req_amt
        )


        received = Contribution.objects.filter(
            patient=target_patient
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0



        need = required - received


        if need <= 0:
            continue



        credit = min(
            remaining,
            need
        )



        new_contribution = Contribution.objects.create(
            contributor=contributor,
            patient=target_patient,
            amount=credit,
            datentime=timezone.now()
        )



        AutoCrediting.objects.create(
            contri=new_contribution,
            auto_cr_to=target_patient.name,
            amt_auto_cr=credit,
            amt_need=need
        )



        remaining -= credit



        if remaining <= 0:
            break