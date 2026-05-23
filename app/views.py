from django.shortcuts import render, redirect, get_object_or_404
from .models import Public_Detail, Rise_Complaint, Feedback, Department, Category_Detail, ChatMessage
from django.contrib import messages
from django.core.mail import send_mail, EmailMessage
from django.db import connection, models
from django.db.models import Count, Q
from django.utils import timezone
from django.db.models import Count, Q, Max
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models.functions import TruncMonth
from datetime import datetime, timedelta
import json
from django.utils.safestring import mark_safe
from django.urls import reverse
from django.contrib.auth.models import User
import random
import string

def home(request):
	return render(request,'landing_page.html',{})
def public_register(request):
    if request.method == 'POST':
        email = request.POST.get('email')  # Changed from 'lastname'
        uname = request.POST.get('username')
        psw = request.POST.get('password')
        confirm_psw = request.POST.get('confirm_password')
        pnum = request.POST.get('phone')  # Changed from 'mail'
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        user_type = request.POST.get('user_type')
        agree_terms = request.POST.get('agree_terms', False)
        agree_terms = True if agree_terms else False
        
        country = request.POST.get('country', '')
        state = request.POST.get('state', '')
        city = request.POST.get('city', '')
        addr = request.POST.get('addr', '')
        employee_id = request.POST.get('employee_id', '')
        
        if pnum is None:  # Check if phone number is None
            messages.error(request, 'Phone number is required')
            return redirect('public_register_with_slash')
            
        if user_type in ['User', 'Engineer'] and not employee_id:
            messages.error(request, 'Employee ID is required for User and Engineer accounts.')
            return redirect('public_register_with_slash')

        try:
            phone = len(pnum)
            if psw != confirm_psw:
                messages.error(request, 'Passwords do not match')
            elif phone == 10:
                crt = Public_Detail.objects.create(
                    email=email,
                    phone_number=pnum,
                    username=uname,
                    password=psw,
                    first_name=first_name,
                    last_name=last_name,
                    user_type=user_type,
                    country=country,
                    state=state,
                    city=city,
                    address=addr,
                    employee_id=employee_id if user_type in ['User', 'Engineer'] else None,
                    status='Pending',
                )
                messages.success(request, 'Registration successful! Please wait for admin approval.')
                return redirect('public_login')
            else:
                messages.error(request, 'Phone number must be 10 digits')
        except Exception as e:
            messages.error(request, f'An error occurred: {str(e)}')
            
    return render(request, 'public_register.html', {})
def verify(request):
	cursor=connection.cursor()
	sql=''' SELECT p.id from app_public_detail as p ORDER BY p.id DESC'''
	res=cursor.execute(sql)
	row=cursor.fetchone()
	ids=row[0]
	Public_Detail.objects.filter(id=int(ids)).update(status='Verified')
	return render(request,'verify_email.html',{})
def public_login(request):
    # Debug: Print session data
    print("\n=== Login Debug Info ===")
    print(f"Session data: {request.session.keys()}")
    
    if request.session.has_key('public'):
        # Check if all necessary session keys are present
        if 'p_id' in request.session and 'user_type' in request.session:
            print("User already logged in, redirecting to dashboard")
            return redirect("public_dashboard")
        else:
            # If session is incomplete, clear it and force re-login
            print("Incomplete session, flushing and redirecting to login")
            request.session.flush()
            return redirect("public_login")
    
    if request.method == 'POST':
        username = request.POST.get('uname')
        password = request.POST.get('psw')
        user_type = request.POST.get('user_type', 'User')
        
        print(f"\nLogin attempt - Username/Email: {username}, Type: {user_type}")
        print(f"Password provided: {'*' * len(password) if password else 'None'}")
        print(f"User type from form: {user_type}")
        
        # Check if user exists
        user_by_username = None
        user_by_email = None
        
        if '@' in username:
            print("Email login detected")
            user_by_email = Public_Detail.objects.filter(email=username).first()
            print(f"User found by email: {user_by_email}")
        else:
            print("Username login detected")
            user_by_username = Public_Detail.objects.filter(username=username).first()
            print(f"User found by username: {user_by_username}")
        
        # Debug: Print user details if found
        user = user_by_email or user_by_username
        if user:
            print(f"User found - ID: {user.id}, Username: {user.username}, Status: {user.status}")
            print(f"Stored password: {user.password}")
            print(f"User type from DB: {user.user_type}")
        else:
            print("No user found with provided credentials")
        
        # Check credentials
        if '@' in username:
            post = Public_Detail.objects.filter(email=username, password=password, status='Verified', user_type=user_type)
        else:
            post = Public_Detail.objects.filter(username=username, password=password, status='Verified', user_type=user_type)
        
        print(f"Post exists check: {post.exists()}")
        if post.exists():
            user = post.first()
            print(f"Login successful for user: {user.username}")
            request.session['public'] = user.username
            request.session['user_type'] = user.user_type
            request.session['p_id'] = user.id
            request.session['user_image_url'] = user.image.url if user.image else None
            print(f"Session set - Username: {user.username}, User Type: {user.user_type}")
            # Use the URL name instead of hardcoded path
            from django.urls import reverse
            return redirect(reverse('public_dashboard'))
        else:
            print("Login failed - Invalid credentials or account not verified")
            messages.error(request, 'Invalid credentials or account not verified')
    
    print("Rendering login page")
    return render(request, 'public_login.html', {})

def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = Public_Detail.objects.get(email=email)
            # Generate a unique token for password reset
            token = ''.join(random.choices(string.ascii_letters + string.digits, k=30))
            # In a real application, you would save this token to the user's profile
            # and associate it with an expiration time.
            # For this example, we'll just use it in the URL.

            reset_link = request.build_absolute_uri(reverse('reset_password') + f'?email={email}&token={token}')
            subject = 'Password Reset Request for Fixora Account'
            message = f'Hi {user.first_name} {user.last_name},\n\nYou have requested to reset your password for your Fixora account. Please click on the following link to reset your password:\n\n{reset_link}\n\nIf you did not request a password reset, please ignore this email.\n\nThanks,\nFixora Team'
            from_email = settings.EMAIL_HOST_USER
            recipient_list = [email]
            send_mail(subject, message, from_email, recipient_list)
            messages.success(request, 'Password reset link sent to your email.')
            return redirect('/public_login/')
        except Public_Detail.DoesNotExist:
            messages.error(request, 'No user found with that email address.')
            return redirect('/forgot_password/')
    return render(request, 'forgot_password.html')

def reset_password(request):
    if request.method == 'GET':
        email = request.GET.get('email')
        token = request.GET.get('token')
        # In a real application, you would validate the token against a stored token
        # and check for expiration.
        # For this example, we'll just pass the email and token to the template.
        return render(request, 'reset_password.html', {'email': email, 'token': token})
    elif request.method == 'POST':
        email = request.POST.get('email')
        token = request.POST.get('token')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'reset_password.html', {'email': email, 'token': token})

        try:
            user = Public_Detail.objects.get(email=email)
            # In a real application, you would also validate the token here before resetting the password.
            user.password = new_password  # This is highly insecure. In a real app, hash the password.
            user.save()
            messages.success(request, 'Your password has been reset successfully. Please login.')
            return redirect('/public_login/')
        except Public_Detail.DoesNotExist:
            messages.error(request, 'Invalid reset link or user not found.')
            return redirect('/public_login/')
def public_dashboard(request):
    print("\n===== DEBUG - PUBLIC DASHBOARD VIEW =====")
    print("Request path:", request.path)
    print("Session data:", dict(request.session))
    print("User authenticated:", request.user.is_authenticated)
    print("Session keys:", request.session.keys())
    
    # Debug session state
    print("\n===== SESSION STATE =====")
    print(f"Session modified: {request.session.modified}")
    print(f"Session exists: {'p_id' in request.session}")
    if 'p_id' in request.session:
        print(f"Session p_id: {request.session['p_id']}")
    print("\n===== END SESSION DEBUG =====\n")
    
    # Check if user is properly authenticated
    if not request.session.get('public') or not request.session.get('user_type') or not request.session.get('p_id'):
        messages.error(request, 'Please login to continue')
        return redirect('public_login')
        
    try:
        try:
            print(f"\nLooking for user with ID: {request.session['p_id']}")
            user = Public_Detail.objects.get(id=request.session['p_id'])
            print(f"Found user: {user.id}, Username: {user.username}, Type: {user.user_type}")
            print(f"User status: {getattr(user, 'status', 'No status')}")
            print(f"Session user_type: {request.session.get('user_type')}")
            print(f"Session public: {request.session.get('public')}")
            
            # Get complaint statistics for the user
            if user.user_type == 'User':
                total_complaints = Rise_Complaint.objects.filter(public_id=user.id).count()
                pending_complaints = Rise_Complaint.objects.filter(public_id=user.id, status='Pending').count()
                completed_complaints = Rise_Complaint.objects.filter(public_id=user.id, status='Completed').count()
                in_progress_complaints = Rise_Complaint.objects.filter(public_id=user.id, status='In Progress').count()
                
                context = {
                    'user': user,
                    'total_complaints': total_complaints,
                    'pending_complaints': pending_complaints,
                    'completed_complaints': completed_complaints,
                    'in_progress_complaints': in_progress_complaints,
                }
                print("DEBUG - Rendering template with context:", context)
                response = render(request, 'public_dashboard.html', context)
                print("DEBUG - Response status code:", response.status_code)
                return response
            elif user.user_type == 'Engineer':
                # Get all tasks for the engineer
                all_tasks = Rise_Complaint.objects.filter(assigned_to=user)
                total_tasks = all_tasks.count()
                
                # Get recent tasks (last 5)
                recent_tasks = all_tasks.order_by('-date')[:5]
                
                # Get counts by status - using the exact status values from the model
                pending_tasks = all_tasks.filter(status='pending').count()
                in_progress_tasks = all_tasks.filter(status='In Progress').count()
                completed_tasks = all_tasks.filter(status='Completed').count()
                
                # Calculate completion rate (avoid division by zero)
                completion_rate = 0
                if total_tasks > 0:
                    completion_rate = round((completed_tasks / total_tasks) * 100)
                
                # Get tasks by status for the chart
                tasks_by_status = all_tasks.values('status').annotate(
                    count=models.Count('reference_id')
                ).order_by('status')
                
                context = {
                    'user': user,
                    'total_tasks': total_tasks,
                    'pending_tasks': pending_tasks,
                    'in_progress_tasks': in_progress_tasks,
                    'completed_tasks': completed_tasks,
                    'recent_tasks': recent_tasks,
                    'tasks_by_status': tasks_by_status,
                    'completion_rate': completion_rate,
                    'tasks_due_soon': 0,  # Not available in the current model
                    'is_engineer': True  # Add this flag to identify engineer in template
                }
                print(f"Engineer dashboard context: {context}")
                return render(request, 'public_dashboard.html', context)
                
            elif user.user_type == 'Admin':
                # Get all complaints
                all_complaints = Rise_Complaint.objects.all()
                total_complaints = all_complaints.count()
                
                # Get counts by status
                pending_complaints = all_complaints.filter(status='Pending').count()
                in_progress_complaints = all_complaints.filter(status='In Progress').count()
                completed_complaints = all_complaints.filter(status='Completed').count()
                
                # Get user and engineer counts
                total_users = Public_Detail.objects.filter(user_type='User').count()
                total_engineers = Public_Detail.objects.filter(user_type='Engineer').count()
                
                # Calculate completion rate (avoid division by zero)
                completion_rate = 0
                if total_complaints > 0:
                    completion_rate = round((completed_complaints / total_complaints) * 100)
                
                context = {
                    'user': user,
                    'total_complaints': total_complaints,
                    'pending_complaints': pending_complaints,
                    'in_progress_complaints': in_progress_complaints,
                    'completed_complaints': completed_complaints,
                    'completion_rate': completion_rate,
                    'total_users': total_users,
                    'total_engineers': total_engineers
                }
                return render(request, 'public_dashboard.html', context)
            else:
                context = {'user': user}
                return render(request, 'public_dashboard.html', context)
            
        except Public_Detail.DoesNotExist:
            messages.error(request, 'User not found')
            request.session.flush()
            return redirect('public_login')
    except Exception as e:
        print(f"Error in public_dashboard: {str(e)}")
        messages.error(request, 'An error occurred. Please try again.')
        request.session.flush()
        return redirect('public_login')
    return redirect('public_login')
def public_logout(request):
    try:
        # Clear all session data
        request.session.flush()
    except:
        pass
    messages.success(request, 'You have been successfully logged out.')
    return redirect('public_login')

# ========== User Views ==========

def user_profile(request):
    if 'p_id' not in request.session:
        return redirect('public_login')
        
    user = get_object_or_404(Public_Detail, id=request.session['p_id'])
    
    if request.method == 'POST':
        # Handle profile update
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        user.country = request.POST.get('country', user.country)
        user.state = request.POST.get('state', user.state)
        user.city = request.POST.get('city', user.city)
        user.address = request.POST.get('address', user.address)
        
    if request.method == 'POST':
        if 'image' in request.FILES:
            user.image = request.FILES['image']
            user.save()
            request.session['user_image_url'] = user.image.url if user.image else None
            messages.success(request, 'Profile updated successfully!')
            return redirect('user_profile')
        
    return render(request, 'user_profile.html', {'user': user})

# ========== Admin Views ==========

def admin_profile(request):
    if 'p_id' not in request.session:
        return redirect('public_login')
        
    user = get_object_or_404(Public_Detail, id=request.session['p_id'])
    
    if user.user_type != 'Admin':
        messages.error(request, 'Access denied. Admins only.')
        return redirect('public_dashboard')
    
    if request.method == 'POST':
        # Handle profile update
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        
        if 'image' in request.FILES:
            user.image = request.FILES['image']
            
        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('admin_profile')
        
    return render(request, 'admin_profile.html', {'user': user})

def verify_user(request, user_id):
    if 'p_id' not in request.session:
        return redirect('public_login')
    
    try:
        admin_user = Public_Detail.objects.get(id=request.session['p_id'])
        if admin_user.user_type != 'Admin':
            messages.error(request, 'Access denied. Admins only.')
            return redirect('public_dashboard')
            
        user_to_verify = get_object_or_404(Public_Detail, id=user_id, user_type='User')
        user_to_verify.status = 'Verified'
        user_to_verify.save()
        
        messages.success(request, f'User {user_to_verify.username} has been verified successfully.')
        return redirect('all_users')
        
    except Public_Detail.DoesNotExist:
        messages.error(request, 'User not found.')
        return redirect('all_users')

def view_user(request, user_id):
    if 'p_id' not in request.session:
        return redirect('public_login')
    
    try:
        admin_user = Public_Detail.objects.get(id=request.session['p_id'])
        if admin_user.user_type != 'Admin':
            messages.error(request, 'Access denied. Admins only.')
            return redirect('public_dashboard')
            
        user_detail = get_object_or_404(Public_Detail, id=user_id, user_type='User')
        return render(request, 'view_user.html', {'user_detail': user_detail, 'user': admin_user})
        
    except Public_Detail.DoesNotExist:
        messages.error(request, 'User not found.')
        return redirect('all_users')

def update_user(request, user_id):
    if 'p_id' not in request.session:
        return redirect('public_login')
    
    try:
        admin_user = Public_Detail.objects.get(id=request.session['p_id'])
        if admin_user.user_type != 'Admin':
            messages.error(request, 'Access denied. Admins only.')
            return redirect('public_dashboard')
            
        user_detail = get_object_or_404(Public_Detail, id=user_id, user_type='User')
        
        if request.method == 'POST':
            # task_id is passed as a positional argument, not from kwargs
            # task_id = kwargs.get('task_id') # This line is incorrect
            # The task_id is directly available as an argument to the function
            # No change needed here, task_id is already the correct value.
            # Update user details
            user_detail.username = request.POST.get('username', user_detail.username)
            user_detail.email = request.POST.get('email', user_detail.email)
            user_detail.first_name = request.POST.get('first_name', user_detail.first_name)
            user_detail.last_name = request.POST.get('last_name', user_detail.last_name)
            user_detail.phone_number = request.POST.get('phone_number', user_detail.phone_number)
            user_detail.status = request.POST.get('status', user_detail.status)
            user_detail.address = request.POST.get('address', user_detail.address)
            
            # Handle profile image upload
            if 'image' in request.FILES:
                user_detail.image = request.FILES['image']
                
            user_detail.save()
            messages.success(request, 'User details updated successfully!')
            return redirect('view_user', user_id=user_detail.id)
            
        return render(request, 'update_user.html', {'user_detail': user_detail, 'user': admin_user})
        
    except Public_Detail.DoesNotExist:
        messages.error(request, 'User not found.')
        return redirect('all_users')

def delete_user(request, user_id):
    if 'p_id' not in request.session:
        return redirect('public_login')
    
    try:
        admin_user = Public_Detail.objects.get(id=request.session['p_id'])
        if admin_user.user_type != 'Admin':
            messages.error(request, 'Access denied. Admins only.')
            return redirect('public_dashboard')
            
        user_to_delete = get_object_or_404(Public_Detail, id=user_id, user_type='User')
        username = user_to_delete.username
        user_to_delete.delete()
        
        messages.success(request, f'User {username} has been deleted successfully.')
        return redirect('all_users')
        
    except Public_Detail.DoesNotExist:
        messages.error(request, 'User not found.')
        return redirect('all_users')
    except Exception as e:
        messages.error(request, f'Error deleting user: {str(e)}')
        return redirect('all_users')

def all_users(request):
    if 'p_id' not in request.session:
        return redirect('public_login')
    
    try:
        user = Public_Detail.objects.get(id=request.session['p_id'])
        if user.user_type != 'Admin':
            messages.error(request, 'Access denied. Admins only.')
            return redirect('public_dashboard')
            
        users = Public_Detail.objects.filter(user_type='User')
        return render(request, 'all_users.html', {'users': users, 'user': user})
        
    except Public_Detail.DoesNotExist:
        messages.error(request, 'User not found. Please log in again.')
        return redirect('public_login')

def view_engineer(request, user_id):
    if 'p_id' not in request.session:
        return redirect('public_login')
    
    try:
        admin_user = Public_Detail.objects.get(id=request.session['p_id'])
        if admin_user.user_type != 'Admin':
            messages.error(request, 'Access denied. Admins only.')
            return redirect('public_dashboard')
            
        engineer = get_object_or_404(Public_Detail, id=user_id, user_type='Engineer')
        return render(request, 'view_engineer.html', {'engineer': engineer, 'user': admin_user})
        
    except Public_Detail.DoesNotExist:
        messages.error(request, 'Engineer not found.')
        return redirect('all_engineers')

def update_engineer(request, user_id):
    if 'p_id' not in request.session:
        return redirect('public_login')
    
    try:
        admin_user = Public_Detail.objects.get(id=request.session['p_id'])
        if admin_user.user_type != 'Admin':
            messages.error(request, 'Access denied. Admins only.')
            return redirect('public_dashboard')
            
        engineer = get_object_or_404(Public_Detail, id=user_id, user_type='Engineer')
        
        if request.method == 'POST':
            # Update engineer details
            engineer.username = request.POST.get('username', engineer.username)
            engineer.email = request.POST.get('email', engineer.email)
            engineer.first_name = request.POST.get('first_name', engineer.first_name)
            engineer.last_name = request.POST.get('last_name', engineer.last_name)
            engineer.phone_number = request.POST.get('phone_number', engineer.phone_number)
            engineer.specialization = request.POST.get('specialization', engineer.specialization)
            engineer.status = request.POST.get('status', engineer.status)
            engineer.address = request.POST.get('address', engineer.address)
            
            # Handle profile image upload
            if 'image' in request.FILES:
                engineer.image = request.FILES['image']
                
            engineer.save()
            messages.success(request, 'Engineer details updated successfully!')
            return redirect('view_engineer', user_id=engineer.id)
            
        return render(request, 'update_engineer.html', {'engineer': engineer, 'user': admin_user})
        
    except Public_Detail.DoesNotExist:
        messages.error(request, 'Engineer not found.')
        return redirect('all_engineers')

def delete_engineer(request, user_id):
    if 'p_id' not in request.session:
        return redirect('public_login')
    
    try:
        admin_user = Public_Detail.objects.get(id=request.session['p_id'])
        if admin_user.user_type != 'Admin':
            messages.error(request, 'Access denied. Admins only.')
            return redirect('public_dashboard')
            
        engineer = get_object_or_404(Public_Detail, id=user_id, user_type='Engineer')
        username = engineer.username
        engineer.delete()
        
        messages.success(request, f'Engineer {username} has been deleted successfully.')
        return redirect('all_engineers')
        
    except Public_Detail.DoesNotExist:
        messages.error(request, 'Engineer not found.')
        return redirect('all_engineers')
    except Exception as e:
        messages.error(request, f'Error deleting engineer: {str(e)}')
        return redirect('all_engineers')

def verify_engineer(request, user_id):
    if 'p_id' not in request.session:
        return redirect('public_login')
    
    try:
        admin_user = Public_Detail.objects.get(id=request.session['p_id'])
        if admin_user.user_type != 'Admin':
            messages.error(request, 'Access denied. Admins only.')
            return redirect('public_dashboard')
            
        engineer = get_object_or_404(Public_Detail, id=user_id, user_type='Engineer')
        engineer.status = 'Verified'
        engineer.save()
        
        messages.success(request, f'Engineer {engineer.username} has been verified successfully.')
        return redirect('all_engineers')
        
    except Public_Detail.DoesNotExist:
        messages.error(request, 'Engineer not found.')
        return redirect('all_engineers')

def all_engineers(request):
    if 'p_id' not in request.session:
        return redirect('public_login')
    
    try:
        user = Public_Detail.objects.get(id=request.session['p_id'])
        if user.user_type != 'Admin':
            messages.error(request, 'Access denied. Admins only.')
            return redirect('public_dashboard')
            
        engineers = Public_Detail.objects.filter(user_type='Engineer')
        return render(request, 'all_engineers.html', {'engineers': engineers, 'user': user})
        
    except Public_Detail.DoesNotExist:
        messages.error(request, 'User not found. Please log in again.')
        return redirect('public_login')

def reports(request):
    # Check if user is logged in
    if 'p_id' not in request.session or 'user_type' not in request.session:
        return redirect('public_login')
        
    try:
        # Get the logged-in user from session
        logged_in_user = Public_Detail.objects.get(id=request.session['p_id'])
        
        # Ensure the user is an admin
        if logged_in_user.user_type != 'Admin' or request.session.get('user_type') != 'Admin':
            messages.error(request, 'Access denied. Admins only.')
            request.session.flush()
            return redirect('public_login')
            
        # Update session to maintain admin status
        request.session['user_type'] = 'Admin'
        request.session['public'] = logged_in_user.username
        
    except Public_Detail.DoesNotExist:
        request.session.flush()
        return redirect('public_login')
    
    # Get total counts
    total_users = Public_Detail.objects.filter(user_type='User').count()
    total_engineers = Public_Detail.objects.filter(user_type='Engineer').count()
    total_complaints = Rise_Complaint.objects.count()
    pending_complaints = Rise_Complaint.objects.filter(status__iexact='Pending').count()
    
    # Get complaint statistics by status
    complaints_by_status = Rise_Complaint.objects.values('status').annotate(
        count=Count('reference_id')
    ).order_by('-count')
    
    # Get top complainants with detailed status counts
    top_complainants = Public_Detail.objects.filter(
        rise_complaint__isnull=False
    ).annotate(
        total_complaints=Count('rise_complaint'),
        pending=Count('rise_complaint', filter=Q(rise_complaint__status__iexact='Pending')),
        in_progress=Count('rise_complaint', filter=Q(rise_complaint__status__iexact='In Progress')),
        completed=Count('rise_complaint', filter=Q(rise_complaint__status__iexact='Completed')),
        last_complaint=Max('rise_complaint__date')
    ).order_by('-total_complaints')[:10]
    
    # Get complaints by month for the overview chart
    six_months_ago = datetime.now() - timedelta(days=180)
    complaints_by_month = (
        Rise_Complaint.objects
        .filter(date__gte=six_months_ago)
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(count=Count('reference_id'))
        .order_by('month')
    )
    
    # Prepare data for charts
    status_labels = json.dumps([status['status'] for status in complaints_by_status])
    status_data = json.dumps([status['count'] for status in complaints_by_status])
    
    # Prepare data for the complaints overview chart
    months = []
    complaint_counts = []
    
    # Generate all months in the range
    current_date = six_months_ago.replace(day=1)
    while current_date <= datetime.now():
        month_str = current_date.strftime('%b %Y')
        months.append(month_str)
        
        # Find count for this month
        count = 0
        for item in complaints_by_month:
            if item['month'].month == current_date.month and item['month'].year == current_date.year:
                count = item['count']
                break
        complaint_counts.append(count)
        
        # Move to next month
        if current_date.month == 12:
            current_date = current_date.replace(year=current_date.year + 1, month=1)
        else:
            current_date = current_date.replace(month=current_date.month + 1)
    
    # Convert to JSON strings
    months_json = json.dumps(months)
    complaint_counts_json = json.dumps(complaint_counts)
    
    # Ensure we have all required fields for the template
    for complainant in top_complainants:
        complainant.pending_count = getattr(complainant, 'pending', 0)
        complainant.in_progress_count = getattr(complainant, 'in_progress', 0)
        complainant.completed_count = getattr(complainant, 'completed', 0)
        complainant.last_complaint_date = getattr(complainant, 'last_complaint', None)
    
    context = {
        'user': logged_in_user,  # Use the logged-in user from session
        'total_users': total_users or 0,
        'total_engineers': total_engineers or 0,
        'total_complaints': total_complaints or 0,
        'pending_complaints': pending_complaints or 0,
        'complaints_by_status': complaints_by_status,
        'top_complainants': top_complainants,
        'status_labels': mark_safe(status_labels),
        'status_data': mark_safe(status_data),      # Mark as safe since we've already escaped the content
        'months': mark_safe(months_json),           # Mark as safe since we've already escaped the content
        'complaint_counts': mark_safe(complaint_counts_json),  # Mark as safe since we've already escaped the content
    }
    
    return render(request, 'reports.html', context)

def manage_complaints(request):
    if 'p_id' not in request.session:
        return redirect('public_login')
        
    user = get_object_or_404(Public_Detail, id=request.session['p_id'])
    
    if user.user_type != 'Admin':
        messages.error(request, 'Access denied. Admins only.')
        return redirect('public_dashboard')
    
    complaints = Rise_Complaint.objects.select_related('public_id', 'assigned_to').all()
    engineers = Public_Detail.objects.filter(user_type='Engineer')
    
    if request.method == 'POST':
        complaint_id = request.POST.get('complaint_id')
        status = request.POST.get('status')
        engineer_id = request.POST.get('engineer_id')
        
        try:
            complaint = Rise_Complaint.objects.get(reference_id=complaint_id)
            complaint.status = status
            
            if engineer_id:
                engineer = Public_Detail.objects.get(id=engineer_id, user_type='Engineer')
                complaint.assigned_to = engineer
                
            complaint.save()

            # Send email if status is 'Completed'
            if status == 'Completed':
                try:
                    from django.core.mail import send_mail
                    from django.conf import settings

                    subject = f'Complaint {complaint.reference_id} Completed'
                    message = f'Dear {complaint.public_id.first_name} {complaint.public_id.last_name},\n\nYour complaint with reference ID {complaint.reference_id} has been marked as Completed by an administrator.\n\nThank you for your patience.\n\nRegards,\nFixora Team'
                    from_email = settings.EMAIL_HOST_USER
                    recipient_list = [complaint.public_id.email]
                    send_mail(subject, message, from_email, recipient_list, fail_silently=False)
                    messages.success(request, 'Email sent to user about complaint completion.')
                except Exception as e:
                    print(f"Error sending email: {e}")
                    messages.error(request, f'Error sending email: {e}')

            messages.success(request, 'Complaint updated successfully!')
        except Exception as e:
            messages.error(request, f'Error updating complaint: {str(e)}')
        
        return redirect('manage_complaints')
    
    context = {
        'user': user,
        'complaints': complaints,
        'engineers': engineers,
    }
    
    return render(request, 'manage_complaints.html', context)

# ========== Engineer Views ==========

def engineer_dashboard(request):
    if 'p_id' not in request.session:
        return redirect('public_login')
        
    user = get_object_or_404(Public_Detail, id=request.session['p_id'])
    
    if user.user_type != 'Engineer':
        messages.error(request, 'Access denied. Engineers only.')
        return redirect('public_dashboard')
    
    # Get all tasks for the engineer
    all_tasks = Rise_Complaint.objects.filter(assigned_to=user)
    total_tasks = all_tasks.count()
    
    # Get recent tasks (last 5)
    recent_tasks = all_tasks.order_by('-date')[:5]
    
    # Get counts by status - using the exact status values from the model
    pending_tasks = all_tasks.filter(status='pending').count()
    in_progress_tasks = all_tasks.filter(status='In Progress').count()
    completed_tasks = all_tasks.filter(status='Completed').count()
    
    # Calculate completion rate (avoid division by zero)
    completion_rate = 0
    if total_tasks > 0:
        completion_rate = round((completed_tasks / total_tasks) * 100)
    
    # Get tasks by status for the chart
    tasks_by_status = all_tasks.values('status').annotate(
        count=Count('reference_id')
    ).order_by('status')
    
    context = {
        'user': user,
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'in_progress_tasks': in_progress_tasks,
        'completed_tasks': completed_tasks,
        'recent_tasks': recent_tasks,
        'tasks_by_status': tasks_by_status,
        'completion_rate': completion_rate,
        'tasks_due_soon': 0,  # Not available in the current model
        'is_engineer': True
    }
    
    # Render the public_dashboard template with engineer context
    return render(request, 'public_dashboard.html', context)

def engineer_profile(request):
    if 'p_id' not in request.session:
        return redirect('public_login')
        
    user = get_object_or_404(Public_Detail, id=request.session['p_id'])
    
    if user.user_type != 'Engineer':
        messages.error(request, 'Access denied. Engineers only.')
        return redirect('public_dashboard')
    
    if request.method == 'POST':
        # Handle profile update
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        
        if 'image' in request.FILES:
            user.image = request.FILES['image']
            
        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('engineer_profile')
        
    return render(request, 'engineer_profile.html', {'user': user})

def update_availability(request):
    if 'p_id' not in request.session:
        return redirect('public_login')
    
    # For now, just render a placeholder page or redirect
    # In a real application, you would handle availability updates here
    messages.info(request, 'Update Availability functionality is under development.')
    return redirect('engineer_dashboard')

def assigned_tasks(request):
    if 'p_id' not in request.session:
        return redirect('public_login')
        
    user = get_object_or_404(Public_Detail, id=request.session['p_id'])
    
    if user.user_type != 'Engineer':
        messages.error(request, 'Access denied. Engineers only.')
        return redirect('public_dashboard')
    
    status_filter = request.GET.get('status', '')
    
    tasks = Rise_Complaint.objects.filter(assigned_to=user)
    
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    
    tasks = tasks.select_related('public_id', 'assigned_to').order_by('-date')
    
    context = {
        'user': user,
        'tasks': tasks,
        'status_filter': status_filter,
    }
    
    return render(request, 'assigned_tasks.html', context)

def update_task_status(request, task_id):
    print(f"Debug - update_task_status called with task_id: {task_id}")
    
    if 'p_id' not in request.session:
        messages.error(request, 'Not authenticated. Please log in.')
        return redirect('public_login')
        
    try:
        user = Public_Detail.objects.get(id=request.session['p_id'])
        
        if user.user_type != 'Engineer':
            messages.error(request, 'Access denied. Engineers only.')
            return redirect('engineer_dashboard')
        
        if request.method == 'POST':
            print(f"Debug - update_task_status called with task_id: {task_id}")
            print(f"Debug - Request POST data: {request.POST}")

            status = request.POST.get('status')
            comment = request.POST.get('comments', '')

            if not status:
                messages.error(request, 'Status is required.')
                return redirect('assigned_tasks')

            try:
                print(f"Debug - Before query: task_id={task_id}, type={type(task_id)}")
                task = Rise_Complaint.objects.get(reference_id=int(task_id))
                print(f"Debug - Found task: {task.reference_id}, Current Status: {task.status}")

                print(f"Debug - Before update - Task ID: {task.reference_id}, Old Status: {task.status}, Old Comment: {task.comment}")

                task.status = status
                if comment:
                    task.comment = comment
                task.save()

                print(f"Debug - After update - Task ID: {task.reference_id}, New Status: {task.status}, New Comment: {task.comment}")

                # Send email if status is 'Completed'
                if status == 'Completed':
                    try:
                        from django.core.mail import send_mail
                        from django.conf import settings

                        subject = f'Complaint {task.reference_id} Completed'
                        message = f'Dear {task.public_id.first_name},\n\nYour complaint with reference ID {task.reference_id} has been marked as Completed.\n\nComments: {task.comment}\n\nThank you for your patience.\n\nRegards,\nFixora Team'
                        from_email = settings.EMAIL_HOST_USER
                        recipient_list = [task.public_id.email]
                        send_mail(subject, message, from_email, recipient_list, fail_silently=False)
                        messages.success(request, 'Email sent to user about complaint completion.')
                    except Exception as e:
                        print(f"Error sending email: {e}")
                        messages.error(request, f'Error sending email: {e}')

                messages.success(request, 'Task status updated successfully!')
                return redirect('assigned_tasks')

            except Rise_Complaint.DoesNotExist:
                print(f"Error: Task with reference_id={task_id} not found")
                messages.error(request, f'Task with ID {task_id} not found.')
                return redirect('assigned_tasks')
            
        
    except Public_Detail.DoesNotExist:
        messages.error(request, 'User not found.')
        return redirect('public_login')
        
    except Exception as e:
        print(f"Error in update_task_status: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

def view_complaint_details(request, complaint_id):
    print(f"Debug - view_complaint_details called with complaint_id: {complaint_id}")
    """
    View details of a specific complaint for engineers.
    """
    if 'p_id' not in request.session:
        return JsonResponse({'status': 'error', 'message': 'Not authenticated'}, status=401)

    try:
        user = Public_Detail.objects.get(id=request.session['p_id'])
        if user.user_type != 'Engineer':
            return JsonResponse({'status': 'error', 'message': 'Access denied'}, status=403)

        complaint = Rise_Complaint.objects.select_related('public_id', 'service_id', 'assigned_to').get(reference_id=complaint_id)
        
        # Get the service name from the related Category_Detail model
        service_name = complaint.service_id.category_name if complaint.service_id else 'N/A'
        
        # Get customer details
        customer = complaint.public_id
        
        details = {
            'complaint_id': complaint.reference_id,
            'subject': complaint.subject if complaint.subject else 'N/A',
            'complaint_date': complaint.date.strftime('%Y-%m-%d %H:%M:%S'),
            'service_name': service_name,
            'category_name': complaint.service_id.category_name if complaint.service_id else 'N/A',
            'complaint_type': service_name,  # Assuming service_name can act as complaint_type
            'complaint_description': complaint.msg, # Using msg field for description
            'status': complaint.status,
            'comments': complaint.comment if complaint.comment else 'No comments yet.',
            'assigned_to': complaint.assigned_to.username if complaint.assigned_to else 'Not assigned',
            'customer_name': f"{customer.first_name} {customer.last_name}" if customer else 'N/A',
            'customer_email': customer.email if customer else 'N/A',
            'customer_phone': customer.phone_number if customer else 'N/A',
            'priority': complaint.priority if complaint.priority else 'N/A',
            'department_name': 'N/A',
            'area': complaint.area if complaint.area else 'N/A',
            'address': complaint.address if complaint.address else 'N/A',
            'priority_class': {
                'High': 'danger',
                'Medium': 'warning',
                'Low': 'info'
            }.get(complaint.priority, 'secondary'),
            'status_class': {
                'Pending': 'warning',
                'In Progress': 'info',
                'Completed': 'success',
                'Cancelled': 'danger'
            }.get(complaint.status, 'secondary'),
            'document': complaint.video.url if complaint.video and hasattr(complaint.video, 'url') else None
        }
        return JsonResponse({'status': 'success', 'complaint': details})

    except Rise_Complaint.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Complaint not found'}, status=404)
    except Public_Detail.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'User not found'}, status=404)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
def send_query(request):
    if request.session.has_key('public'):
        public_id = request.session['p_id']
        user = Public_Detail.objects.get(id=int(public_id))
        a = Category_Detail.objects.all()
        departments = Department.objects.all()
        
        if request.method == 'POST':
            try:
                subject = request.POST.get('subject')
                priority = request.POST.get('priority')
                department = request.POST.get('department')
                area = request.POST.get('area')
                address = request.POST.get('addr')
                service = request.POST.get('service')
                msg = request.POST.get('msg')
                
                required_fields = {
                    'subject': subject,
                    'priority': priority,
                    'department': department,
                    'area': area,
                    'addr': address,
                    'service': service,
                    'msg': msg
                }
                
                # Check for missing required fields
                missing_fields = [field for field, value in required_fields.items() if not value]
                if missing_fields:
                    messages.error(request, f'Please fill in all required fields. Missing: {", ".join(missing_fields)}')
                else:
                    crt = Rise_Complaint.objects.create(
                        public_id=user,
                        subject=subject,
                        priority=priority,
                        department=department,
                        area=area,
                        address=address,
                        service_id=Category_Detail.objects.get_or_create(category_name=service)[0],
                        msg=msg,
                        initial_status='Submitted',
                        status='Pending'
                    )
                    
                    if crt:
                        messages.success(request, 'Your complaint has been filed successfully. We will update you soon. Thank you!')
                        return redirect('send_query')
                        
            except Exception as e:
                messages.error(request, f'An error occurred: {str(e)}')
        
        return render(request, 'send_query.html', {
            'a': a,
            'user': user,
            'departments': departments
        })
    else:
        return redirect('public_login')
def manage_query(request):
    if request.session.has_key('public'):
        public_id = request.session['p_id']
        user = Public_Detail.objects.get(id=int(public_id))
        complaints = Rise_Complaint.objects.filter(public_id_id=public_id).order_by('-reference_id')
        return render(request, 'manage_query.html', {
            'complaints': complaints,
            'user': user
        })
    else:
        return redirect('public_login')

def admin_dashboard(request):
    if 'p_id' not in request.session:
        return redirect('public_login')
        
    user = get_object_or_404(Public_Detail, id=request.session['p_id'])
    
    if user.user_type != 'Admin':
        messages.error(request, 'Access denied. Admins only.')
        return redirect('public_dashboard')
    
    # User and engineer counts
    total_users = Public_Detail.objects.filter(user_type='User').count()
    total_engineers = Public_Detail.objects.filter(user_type='Engineer').count()
    
    # Complaint statistics
    total_complaints = Rise_Complaint.objects.all().count()
    pending_complaints = Rise_Complaint.objects.filter(status='Pending').count()
    in_progress_complaints = Rise_Complaint.objects.filter(status='In Progress').count()
    completed_complaints = Rise_Complaint.objects.filter(status='Completed').count()
    rejected_complaints = Rise_Complaint.objects.filter(status='Rejected').count()
    
    # Get complaints by category
    complaints_by_category = Rise_Complaint.objects.values('category__name').annotate(
        total=models.Count('id'),
        pending=models.Count('id', filter=models.Q(status='Pending')),
        in_progress=models.Count('id', filter=models.Q(status='In Progress')),
        completed=models.Count('id', filter=models.Q(status='Completed'))
    ).order_by('-total')
    
    # Recent complaints
    recent_complaints = Rise_Complaint.objects.select_related('public_id', 'category').order_by('-created_at')[:5]
    
    context = {
        'user': user,
        'total_users': total_users,
        'total_engineers': total_engineers,
        'total_complaints': total_complaints,
        'pending_complaints': pending_complaints,
        'in_progress_complaints': in_progress_complaints,
        'completed_complaints': completed_complaints,
        'rejected_complaints': rejected_complaints,
        'complaints_by_category': complaints_by_category,
        'recent_complaints': recent_complaints,
    }
    
    return render(request, 'admin_dashboard.html', context)
def view_complaint(request):
	cursor=connection.cursor()
	sql='''SELECT r.reference_id,r.area,r.address,c.category_name,r.msg,r.date,r.video,p.username,p.email,
	p.phone_number,r.status,r.initial_status,c.id,r.comment from app_category_detail as c INNER JOIN app_rise_complaint as r ON c.id=r.service_id_id
	INNER JOIN app_public_detail as p ON r.public_id_id=p.id GROUP BY r.area, r.service_id_id '''
	res=cursor.execute(sql)
	row=cursor.fetchall()
	if request.method == 'POST':
		a=request.POST.get('search')
		sql1='''SELECT r.reference_id,r.area,r.address,c.category_name,r.msg,r.date,r.video,p.username,p.email,
		p.phone_number,r.status,r.initial_status,c.id from app_category_detail as c INNER JOIN app_rise_complaint as r ON c.id=r.service_id_id
		INNER JOIN app_public_detail as p ON r.public_id_id=p.id where r.area='%s' GROUP BY r.area, r.service_id_id ''' % (a)
		res1=cursor.execute(sql1)
		detail=cursor.fetchall()
		return render(request,'view_complaints.html',{'row':row,'detail':detail})
	return render(request,'view_complaints.html',{'row':row})
def pending_complaint(request):
	a=request.GET.get('status')
	cursor=connection.cursor()
	sql='''SELECT r.reference_id,r.area,r.address,c.category_name,r.msg,r.date,r.video,p.username,p.email,
	p.phone_number,r.status,r.initial_status,c.id from app_category_detail as c INNER JOIN app_rise_complaint as r ON c.id=r.service_id_id
	INNER JOIN app_public_detail as p ON r.public_id_id=p.id where r.status='%s' GROUP BY r.area, r.service_id_id   ''' % (a)
	res=cursor.execute(sql)
	row=cursor.fetchall()
	return render(request,'view_complaints.html',{'row':row})
def update(request,pk,ids):
	if request.method=='POST':
		a=request.POST.get('status')
		comment = request.POST.get('comment')
		row=Rise_Complaint.objects.filter(area__iexact=pk,service_id=ids).update(status=a,comment=comment)
		if row:
			messages.success(request,'All The Compliant Status Updated Successfully...')
			return render(request,'update.html',{})
	return render(request,'update.html',{})
def feedback(request):
	if request.method=='POST':
		name=request.POST.get('name')
		email=request.POST.get('email')
		mobile=request.POST.get('mobile')
		comment=request.POST.get('comment')
		row=Feedback.objects.create(name=name,email=email,mobile=mobile,comment=comment)
		if row:
			messages.success(request,'Thanks for your Valuable Feedback..')
	return render(request,'feedback.html',{})

def user_chat(request):
	if request.session.has_key('public'):
		public_id = request.session['p_id']
		user = Public_Detail.objects.get(id=int(public_id))
		
		if request.method == 'POST':
			message_text = request.POST.get('message')
			if message_text:
				ChatMessage.objects.create(
					sender=user,
					message=message_text,
					is_from_admin=False
				)
				return redirect('user_chat')
		
		# Get all messages for this user
		messages_list = ChatMessage.objects.filter(
			Q(sender=user) | Q(recipient=user)
		).order_by('timestamp')
		
		# Mark admin messages as read
		ChatMessage.objects.filter(recipient=user, is_from_admin=True, is_read=False).update(is_read=True)
		
		return render(request, 'user_chat.html', {'messages': messages_list, 'user': user})
	else:
		return render(request,'public_login.html',{})

def admin_chat(request):
	# Get all users who have sent messages
	users_with_messages = Public_Detail.objects.filter(
		Q(sent_messages__isnull=False) | Q(received_messages__isnull=False)
	).distinct()
	
	selected_user = None
	messages_list = []
	
	if request.method == 'GET' and 'user_id' in request.GET:
		user_id = request.GET.get('user_id')
		selected_user = Public_Detail.objects.get(id=int(user_id))
		
		# Get all messages with this user
		messages_list = ChatMessage.objects.filter(
			Q(sender=selected_user) | Q(recipient=selected_user)
		).order_by('timestamp')
		
		# Mark user messages as read
		ChatMessage.objects.filter(sender=selected_user, is_from_admin=False, is_read=False).update(is_read=True)
	
	if request.method == 'POST':
		user_id = request.POST.get('user_id')
		message_text = request.POST.get('message')
		
		if user_id and message_text:
			selected_user = Public_Detail.objects.get(id=int(user_id))
			ChatMessage.objects.create(
				recipient=selected_user,
				message=message_text,
				is_from_admin=True
			)
			return redirect(f'/admin_chat/?user_id={user_id}')
	
	# Get unread count for each user
	for user in users_with_messages:
		user.unread_count = ChatMessage.objects.filter(
			sender=user, is_from_admin=False, is_read=False
		).count()
	
	return render(request, 'admin_chat.html', {
		'users': users_with_messages,
		'selected_user': selected_user,
		'messages': messages_list
	})

from django.http import JsonResponse

def get_chat_messages(request):
	if request.session.has_key('public'):
		public_id = request.session['p_id']
		user = Public_Detail.objects.get(id=int(public_id))
		
		messages_list = ChatMessage.objects.filter(
			Q(sender=user) | Q(recipient=user)
		).order_by('timestamp')
		
		messages_data = []
		for msg in messages_list:
			messages_data.append({
				'message': msg.message,
				'is_from_admin': msg.is_from_admin,
				'timestamp': msg.timestamp.strftime('%Y-%m-%d %H:%M:%S')
			})
		
		return JsonResponse({'messages': messages_data})
	return JsonResponse({'messages': []})

def get_admin_chat_messages(request):
	user_id = request.GET.get('user_id')
	if user_id:
		selected_user = Public_Detail.objects.get(id=int(user_id))
		
		messages_list = ChatMessage.objects.filter(
			Q(sender=selected_user) | Q(recipient=selected_user)
		).order_by('timestamp')
		
		messages_data = []
		for msg in messages_list:
			messages_data.append({
				'message': msg.message,
				'is_from_admin': msg.is_from_admin,
				'timestamp': msg.timestamp.strftime('%Y-%m-%d %H:%M:%S')
			})
		
		return JsonResponse({'messages': messages_data})
	return JsonResponse({'messages': []})
