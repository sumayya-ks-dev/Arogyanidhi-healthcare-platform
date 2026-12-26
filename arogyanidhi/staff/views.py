from django.shortcuts import render,redirect
from django.shortcuts import render, get_object_or_404
from Patient.models import PatMedStat, PatRequire,PatCard
from .models import  LbStaff
from Accounts.models import Patient,Staff
from django.contrib import messages
from Accounts.models import Login,Designation,District,LocalBody
from datetime import date
# Create your views here.

def staff_dash(request):
    username = request.session.get('username')
    if not username:
        return redirect('login')

    # Get logged-in user
    user = get_object_or_404(Login, username=username)

    # Get staff profile
    try:
        staff = Staff.objects.get(userid=user)
    except Staff.DoesNotExist:
        return redirect('staff_add_details')

    # Get LocalBodies assigned to this staff
    lb_links = LbStaff.objects.filter(staff_id=staff)

    # Map LocalBody -> patients
    lb_patients = {}
    for link in lb_links:
        patients = Patient.objects.filter(lb=link.lb_id)
        lb_patients[link.lb_id] = patients

    return render(request, 'Staff/staff_dashboard.html', {
        'staff': staff,
        'lb_patients': lb_patients
    })


def staff_add_details(request):
    username = request.session.get('username')
    if not username:
        return redirect('login')

    user = get_object_or_404(Login, username=username)

    try:
        staff = Staff.objects.get(userid=user)
    except Staff.DoesNotExist:
        staff = None

    districts = District.objects.all()
    designations = Designation.objects.all()
    localbodies = LocalBody.objects.all()

    if request.method == 'POST':
        if not staff:
            staff = Staff(userid=user)

        staff.name = request.POST.get('name')
        staff.add_11 = request.POST.get('add_11')
        staff.add_12 = request.POST.get('add_12')
        staff.place = request.POST.get('place')
        staff.mobile = request.POST.get('mobile')
        staff.gender = request.POST.get('gender')
        staff.join_date = request.POST.get('join_date')
        staff.aadhaar = request.POST.get('aadhaar')
        staff.dist = District.objects.get(id=int(request.POST.get('dist')))
        staff.designation = Designation.objects.get(id=int(request.POST.get('designation')))
        photo = request.FILES.get('photo')
        if photo:
            staff.photo = photo

        staff.save()

        # --- Assign Local Body ---
        lb_id = request.POST.get('lb')
        if lb_id:
            lb = LocalBody.objects.get(id=int(lb_id))
            # Check if link already exists
            if not LbStaff.objects.filter(staff_id=staff, lb_id=lb).exists():
                LbStaff.objects.create(staff_id=staff, lb_id=lb)

        

        return redirect('staff_dashboard')

    return render(request, 'Staff/staff_add_details.html', {
        'staff': staff,
        'districts': districts,
        'designations': designations,
        'localbodies': localbodies
    })


def patient_view_details(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    login_user = patient.userid  # The linked Login object

    med_statuses = PatMedStat.objects.filter(userid=login_user)
    requirements = PatRequire.objects.filter(userid=login_user)
    cards = PatCard.objects.filter(user_id=login_user)

    return render(request, 'staff/patient_view_details.html', {
        'patient': patient,
        'med_statuses': med_statuses,
        'requirements': requirements,
        'cards': cards,
    })

def allocate_amount(request):
    if request.method == "POST":
        username = request.POST.get('username')
        app_amt = request.POST.get('app_amt')

        # Find the Login user
        user = get_object_or_404(Login, username=username)

        # Find the patient's requirement
        requirement = get_object_or_404(PatRequire, userid=user)

        # Save approved amount
        requirement.app_amt = app_amt
        requirement.save()

        # Find the patient
        patient = get_object_or_404(Patient, userid=user)

        # Go to patient details page
        return redirect('patient_view_details', patient_id=patient.id)

    return render(request, 'Staff/allocate_amount.html')

 
def staff_view_profile(request):
    username = request.session.get('username')
    if not username:
        return redirect('login')

    user = get_object_or_404(Login, username=username)

    try:
        staff = Staff.objects.get(userid=user)
    except Staff.DoesNotExist:
        
        return redirect('staff_add_details')

    # Get all Local Bodies assigned to this staff
    lb_links = LbStaff.objects.filter(staff_id=staff)
    local_bodies = [link.lb_id for link in lb_links]

    return render(request, 'staff/staff_view_profile.html', {
        'staff': staff,
        'local_bodies': local_bodies,
    })


def staff_edit_profile(request):
    username = request.session.get('username')
    if not username:
        return redirect('login')

    user = get_object_or_404(Login, username=username)
    staff = get_object_or_404(Staff, userid=user)

    # Dropdowns
    districts = District.objects.all()
    designations = Designation.objects.all()

    if request.method == 'POST':
        # Update staff fields
        staff.name = request.POST.get('name')
        staff.add_11 = request.POST.get('add_11')
        staff.add_12 = request.POST.get('add_12')
        staff.place = request.POST.get('place')
        staff.mobile = request.POST.get('mobile')
        staff.gender = request.POST.get('gender')
        staff.aadhaar = request.POST.get('aadhaar')

        dist_id = request.POST.get('dist')
        if dist_id:
            staff.dist = District.objects.get(id=int(dist_id))

        desig_id = request.POST.get('designation')
        if desig_id:
            staff.designation = Designation.objects.get(id=int(desig_id))

        # Photo update
        photo = request.FILES.get('photo')
        if photo:
            staff.photo = photo

        staff.save()
       
        return redirect('staff_view_profile')

    return render(request, 'staff/staff_edit_profile.html', {
        'staff': staff,
        'districts': districts,
        'designations': designations,
    })


def assign_priority(request, patient_id):
    # Get Patient object
    patient = get_object_or_404(Patient, id=patient_id)

    # Get the medical status record for this patient
    med_status = get_object_or_404(PatMedStat, userid=patient.userid)

    if request.method == "POST":
        new_priority = int(request.POST.get('priority'))

        # Shift existing priorities if needed
        existing = PatMedStat.objects.filter(priority__gte=new_priority).exclude(id=med_status.id).order_by('-priority')
        for med in existing:
            med.priority += 1
            med.save()

        # Assign new priority to this patient
        med_status.priority = new_priority
        med_status.save()
        return redirect('patient_view_details', patient_id=patient.id)

       



