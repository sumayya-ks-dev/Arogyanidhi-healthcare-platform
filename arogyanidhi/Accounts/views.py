from django.shortcuts import render,redirect,get_object_or_404
from django.contrib import messages
from .models import Login,Patient
from django.contrib.auth import logout as auth_logout,login as auth_login,authenticate
from django.contrib.auth.decorators import login_required



# Register user
def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        usertype = request.POST['usertype']
        sec_qstn = request.POST['sec_qstn']
        sec_ans = request.POST['sec_ans']
        
        if Login.objects.filter(username=username).exists():
            messages.error(request, "username already registered.")
        else:
            Login.objects.create(username=username, password=password, usertype=usertype, sec_qstn=sec_qstn, sec_ans=sec_ans)
            return redirect('login')

    return render(request, "Accounts/register.html")




def logins(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            user = Login.objects.get(username=username, password=password)
            request.session['username'] = user.username
            request.session['usertype'] = user.usertype  # Save user type in session
        except Login.DoesNotExist:
            messages.error(request, "Invalid username or password.")
            return redirect('login')

        # Redirect based on user type
        if user.usertype == "Patient":
            from .models import Patient
            # Always send to the patient_home view; patient_home will show profile or links to add details
            if Patient.objects.filter(userid=user).exists():
                return redirect('patient_home')
            else:
                return redirect('patient_add_details')  # If no patient record yet

        elif user.usertype == "Staff":
            from .models import Staff
            if Staff.objects.filter(userid=user).exists():
                return redirect('staff_dashboard')
            else:
                return redirect('staff_add_details')  # If no staff record yet

        elif user.usertype == "Contributor":
            return redirect('contributor_dashboard')

        else:
            messages.error(request, "Invalid user type.")
            return redirect('login')

    return render(request, "Accounts/login.html")


def logout(request):
    auth_logout(request)  # Clears the session
    return redirect('index')  # Redirect to the login page


# Home page (Display products for sale)
def index(request):
    if 'username' in request.session:
        current_user = request.session['username']
        print(current_user)
        return render(request, "Accounts/index.html",{"current_user":current_user})
    return render(request, "Accounts/index.html")


def contact(request):
    return render(request,'Accounts/contact.html')

def about(request):
    return render(request,'Accounts/about.html')

def donate(request):
    return render(request,'Accounts/donate.html')


    
