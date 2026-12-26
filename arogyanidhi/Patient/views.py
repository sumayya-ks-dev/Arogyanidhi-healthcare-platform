from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from .models import PatCard, PatMedStat, PatRequire, Documents
import datetime
from Accounts.models import LocalBody, Patient, Login, District, IdType  # adjust import as per your project
from .models import Notification
from Accounts.models import Login
def phome(request):
    """Simple management page for approving treatment amounts.

    GET: displays a form where staff/admin can lookup a patient by username
    and assign an approved amount.  After submitting the form (POST) the
    corresponding PatRequire record is updated, and a message is shown.
    """
    # ensure user is logged in (ideally staff)
    username = request.session.get('username')
    if not username:
        return redirect('login')

    # only staff should access this management page
    try:
        current = Login.objects.get(username=username)
    except Login.DoesNotExist:
        return redirect('login')
    if current.usertype != 'Staff':
        messages.error(request, "Access denied")
        return redirect('login')

    context = {}
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        app_amt = request.POST.get('app_amt')
        # validate input
        if not username or not app_amt:
            context['error'] = "Both patient username and approved amount are required."
        else:
            try:
                user = Login.objects.get(username=username)
            except Login.DoesNotExist:
                context['error'] = f"Patient with username '{username}' not found."
            else:
                req = PatRequire.objects.filter(userid=user).first()
                if not req:
                    context['error'] = "No requirement record exists for this patient."
                else:
                    try:
                        req.app_amt = int(app_amt)
                        req.save()
                        context['message'] = (
                            f"Approved amount ₹{app_amt} has been set for {username}."
                        )
                        context['requirement'] = req
                    except ValueError:
                        context['error'] = "Approved amount must be a valid integer."
    # If the user comes with a query parameter, show their current info too
    elif request.method == 'GET' and 'username' in request.GET:
        username = request.GET.get('username').strip()
        if username:
            try:
                user = Login.objects.get(username=username)
            except Login.DoesNotExist:
                context['error'] = f"Patient with username '{username}' not found."
            else:
                context['requirement'] = PatRequire.objects.filter(userid=user).first()
                context['searched_username'] = username

    return render(request, 'p_home.html', context)


def patient_home(request):
    # Redirect to login if not logged in
    username = request.session.get('username')
    if not username:
        return redirect('login')

    # get login user object
    try:
        user = Login.objects.get(username=username)
    except Login.DoesNotExist:
        return redirect('login')

    # fetch patient record if exists to show in home
    patient = Patient.objects.filter(userid=user).first()

    return render(request, 'patient_home.html', {
        'patient': patient,
        'active_page': 'home',
    })

def patient_dash(request):
    username = request.session.get('username')
    if not username:
        return redirect('login')

    user = Login.objects.get(username=username)
    # Try to get patient; if none, we'll create a new one on POST
    try:
        patient = Patient.objects.get(userid=user)
    except Patient.DoesNotExist:
        patient = None

    # Dropdown lists
    lbs = LocalBody.objects.all()
    districts = District.objects.all()
    id_types = IdType.objects.all()

    if request.method == 'POST':
        if patient is None:
            # Create new patient
            patient = Patient(userid=user)
        
        # Common data for add/edit
        patient.name = request.POST.get('name')
        patient.add_11 = request.POST.get('add_11')
        patient.add_12 = request.POST.get('add_12')
        patient.place = request.POST.get('place')
        patient.pincode = request.POST.get('pincode')
        patient.wardno = request.POST.get('wardno')
        patient.mobile = request.POST.get('mobile')
        patient.dob = request.POST.get('dob')
        patient.id_no = request.POST.get('id_no')
        photo = request.FILES.get('photo')
        if photo:
            patient.photo = photo
        # handle income certificate upload
        income_cert = request.FILES.get('income_certificate')
        if income_cert:
            patient.income_certificate = income_cert

        # Assign related model objects properly
        lb_id = request.POST.get('lb')
        dist_id = request.POST.get('dist')
        id_type_id = request.POST.get('id_type')

        if lb_id:
            patient.lb = LocalBody.objects.get(id=int(lb_id))
        if dist_id:
            patient.dist = District.objects.get(id=int(dist_id))
        if id_type_id:
            patient.id_type = IdType.objects.get(id=int(id_type_id))

        patient.save()
        if 'add-btn' in request.POST:
            messages.success(request, "Profile added successfully!")
        else:
            messages.success(request, "Profile updated successfully!")
        return redirect('patient_dashboard')

    return render(request, 'Patient/patient_dashboard.html', {
        'patient': patient,
        'lbs': lbs,
        'districts': districts,
        'id_types': id_types,
        'active_page': 'dashboard'
    })

def change_password(request):
    username = request.session.get('username')

    if not username:
        return redirect('login')

    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        try:
            user = Login.objects.get(username=username)
        except Login.DoesNotExist:
            messages.error(request, "User not found.")
            return redirect('login')

        # Check current password
        if user.password != current_password:
            messages.error(request, "Current password is incorrect.")
            return redirect('change_password')

        # Check new passwords match
        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return redirect('change_password')

        # Update password
        user.password = new_password
        user.save()

        messages.success(request, "Password changed successfully!")
        return redirect('change_password')

    return render(request, 'Patient/change_password.html', {
        'active_page': 'change_password'
    })

def view_status(request):
    if 'username' not in request.session:
        messages.error(request, "Please log in first.")
        return redirect('login')

    current_user = get_object_or_404(Login, username=request.session['username'])

    med_status = PatMedStat.objects.filter(userid=current_user).first()
    requirement = PatRequire.objects.filter(userid=current_user).first()
    card = PatCard.objects.filter(user_id=current_user).first()

    # Generate card automatically if approved amount exists and card not yet created
    if requirement and requirement.app_amt and not card:
        valid_from = timezone.now().date()
        valid_upto = valid_from + datetime.timedelta(days=365)
        new_card = PatCard.objects.create(
            card_no=int(datetime.datetime.now().timestamp()),  # simple unique number
            user_id=current_user,
            amount=requirement.app_amt,
            valid_from=valid_from,
            valid_upto=valid_upto,
        )
        card = new_card
        messages.success(request, "Patient card generated successfully!")

    context = {
        'med_status': med_status,
        'requirement': requirement,
        'card': card,
        'active_page': 'status'
    }
    return render(request, 'Patient/view_status.html', context)

def patient_add_details(request):
    username = request.session.get('username')
    if not username:
        return redirect('login')

    user = Login.objects.get(username=username)

    # Get existing records if any
    try:
        med_status = PatMedStat.objects.filter(userid=user).first()
    except PatMedStat.DoesNotExist:
        med_status = None

    try:
        requirement = PatRequire.objects.filter(userid=user).first()
    except PatRequire.DoesNotExist:
        requirement = None

    # Dropdown data
    districts = District.objects.all()

    if request.method == 'POST':
        # MEDICAL STATUS
        disease_desc = request.POST.get('disease_desc')
        hos_name = request.POST.get('hos_name')
        hos_place = request.POST.get('hos_place')
        hos_dist_id = request.POST.get('hos_dist')
        uploaded_file = request.FILES.get('docu')

        if not med_status:
            # Create a new Document record
            new_doc = Documents.objects.create(documents=uploaded_file)

            PatMedStat.objects.create(
                userid=user,
                disease_desc=disease_desc,
                hos_name=hos_name,
                hos_place=hos_place,
                hos_dist=District.objects.get(id=int(hos_dist_id)),
                docu=new_doc,  # link the new document
                trtmnt_frm=timezone.now(),
            )
        else:
            if uploaded_file:
                new_doc = Documents.objects.create(documents=uploaded_file)
                med_status.docu = new_doc

            med_status.disease_desc = disease_desc
            med_status.hos_name = hos_name
            med_status.hos_place = hos_place
            med_status.hos_dist = District.objects.get(id=int(hos_dist_id))
            med_status.save()

        # REQUIREMENT
        req_amt = request.POST.get('req_amt')

        if not requirement:
            PatRequire.objects.create(
                userid=user,
                req_amt=int(req_amt),
            )
        else:
            requirement.req_amt = int(req_amt)
            requirement.save()

        # Save income_certificate to the Patient record if uploaded and patient exists
        income_cert = request.FILES.get('income_certificate')
        try:
            patient = Patient.objects.filter(userid=user).first()
        except Exception:
            patient = None

        if income_cert and patient:
            patient.income_certificate = income_cert
            patient.save()

        return redirect('view_status')

    # pass patient to template so we can show existing income_certificate if any
    patient = Patient.objects.filter(userid=user).first()
    return render(request, 'Patient/add_details.html', {
        'med_status': med_status,
        'requirement': requirement,
        'districts': districts,
        'patient': patient,
        'active_page': 'add_details'
    })


def patient_notifications(request):

    username=request.session.get('username')

    if not username:
        return redirect('login')


    user=Login.objects.get(
        username=username
    )


    notifications = Notification.objects.filter(
        receiver=user
    ).order_by('-created_at')


    return render(
        request,
        "Patient/notifications.html",
        {
            "notifications":notifications
        }
    )

