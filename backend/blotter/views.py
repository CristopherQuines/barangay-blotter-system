import json
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import IncidentReport
from .forms import ResidentRegisterForm, IncidentReportForm

# ================= WEB APP VIEWS (RESIDENTS) =================

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = ResidentRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created! Welcome to the Barangay Blotter Portal.")
            return redirect('dashboard')
    else:
        form = ResidentRegisterForm()
    return render(request, 'blotter/register.html', {'form': form})

@login_required
def dashboard_view(request):
    # Data Privacy: Residents only see their own submitted reports
    reports = IncidentReport.objects.filter(complainant=request.user)
    return render(request, 'blotter/dashboard.html', {'reports': reports})

@login_required
def create_report_view(request):
    if request.method == 'POST':
        form = IncidentReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.complainant = request.user
            report.save()
            messages.success(request, "Incident report submitted successfully!")
            return redirect('dashboard')
    else:
        form = IncidentReportForm()
    return render(request, 'blotter/create_report.html', {'form': form})


# ================= API ENDPOINTS (TKINTER DESKTOP ADMIN) =================

@csrf_exempt
def api_admin_login(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            username = data.get('username')
            password = data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None and user.is_staff:
                return JsonResponse({
                    'status': 'success',
                    'username': user.username,
                    'full_name': f"{user.first_name} {user.last_name}".strip() or user.username
                })
            return JsonResponse({'status': 'error', 'message': 'Invalid credentials or not authorized staff.'}, status=401)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'POST method required.'}, status=405)

def api_get_reports(request):
    reports = IncidentReport.objects.select_related('complainant').all()
    data = []
    for r in reports:
        full_name = f"{r.complainant.first_name} {r.complainant.last_name}".strip()
        data.append({
            'id': r.id,
            'complainant': full_name if full_name else r.complainant.username,
            'title': r.title,
            'category': r.category,
            'location': r.location,
            'description': r.description,
            'status': r.status,
            'admin_remarks': r.admin_remarks,
            'created_at': r.created_at.strftime('%Y-%m-%d %H:%M'),
        })
    return JsonResponse({'status': 'success', 'reports': data})

@csrf_exempt
def api_update_report(request, report_id):
    if request.method == 'POST':
        try:
            report = IncidentReport.objects.get(id=report_id)
            data = json.loads(request.body)
            report.status = data.get('status', report.status)
            report.admin_remarks = data.get('admin_remarks', report.admin_remarks)
            report.save()
            return JsonResponse({'status': 'success', 'message': f'Report #{report.id} updated.'})
        except IncidentReport.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Report not found.'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'POST method required.'}, status=405)