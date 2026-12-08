import json
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import IncidentReport, ResidentProfile
from .forms import ResidentRegisterForm, IncidentReportForm


# ================= WEB APP VIEWS (RESIDENTS) =================

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = ResidentRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            ResidentProfile.objects.create(
                user=user,
                valid_id=form.cleaned_data.get('valid_id'),
                is_verified=False,
                verification_remarks="Pending Barangay ID verification."
            )
            login(request, user)
            messages.success(request, "Account created! Your Valid ID is pending barangay verification.")
            return redirect('dashboard')
    else:
        form = ResidentRegisterForm()
    return render(request, 'blotter/register.html', {'form': form})


@login_required
def dashboard_view(request):
    profile, _ = ResidentProfile.objects.get_or_create(user=request.user)

    # Allow resident to upload or re-upload Barangay ID if missing or cancelled
    if request.method == 'POST' and request.FILES.get('new_valid_id'):
        profile.valid_id = request.FILES.get('new_valid_id')
        profile.is_verified = False
        profile.verification_remarks = "New ID uploaded. Pending Barangay ID verification."
        profile.save()
        messages.success(request, "Barangay ID uploaded! Please wait for desk officer approval.")
        return redirect('dashboard')

    reports = IncidentReport.objects.filter(complainant=request.user)
    return render(request, 'blotter/dashboard.html', {
        'reports': reports,
        'profile': profile
    })


@login_required
def create_report_view(request):
    profile, _ = ResidentProfile.objects.get_or_create(user=request.user)
    if not profile.is_verified or not profile.valid_id:
        messages.error(
            request,
            "You cannot file an incident report yet. Please upload your Valid ID and wait for Barangay Desk verification."
        )
        return redirect('dashboard')

    if request.method == 'POST':
        form = IncidentReportForm(request.POST, request.FILES)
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
    reports = IncidentReport.objects.select_related('complainant', 'complainant__profile').all()
    data = []
    for r in reports:
        full_name = f"{r.complainant.first_name} {r.complainant.last_name}".strip()
        profile, _ = ResidentProfile.objects.get_or_create(user=r.complainant)
        evidence_url = request.build_absolute_uri(r.evidence_photo.url) if r.evidence_photo else None
        valid_id_url = request.build_absolute_uri(profile.valid_id.url) if profile.valid_id else None

        data.append({
            'id': r.id,
            'complainant_id': r.complainant.id,
            'complainant': full_name if full_name else r.complainant.username,
            'resident_verified': profile.is_verified,
            'valid_id_url': valid_id_url,
            'evidence_url': evidence_url,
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


def api_get_residents(request):
    residents = User.objects.filter(is_staff=False).order_by('-date_joined')
    data = []
    for u in residents:
        profile, _ = ResidentProfile.objects.get_or_create(user=u)
        full_name = f"{u.first_name} {u.last_name}".strip()
        valid_id_url = request.build_absolute_uri(profile.valid_id.url) if profile.valid_id else None
        data.append({
            'id': u.id,
            'username': u.username,
            'full_name': full_name if full_name else u.username,
            'email': u.email,
            'is_verified': profile.is_verified,
            'verification_remarks': profile.verification_remarks,
            'valid_id_url': valid_id_url,
            'date_joined': u.date_joined.strftime('%Y-%m-%d %H:%M'),
        })
    return JsonResponse({'status': 'success', 'residents': data})


@csrf_exempt
def api_verify_resident(request, user_id):
    if request.method == 'POST':
        try:
            user = User.objects.get(id=user_id)
            profile, _ = ResidentProfile.objects.get_or_create(user=user)
            profile.is_verified = True
            profile.verification_remarks = "Verified Barangay Payatas Resident."
            profile.save()
            return JsonResponse({'status': 'success', 'message': f'{user.username} is now a Verified Resident.'})
        except User.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Resident not found.'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'POST method required.'}, status=405)


@csrf_exempt
def api_reject_resident(request, user_id):
    if request.method == 'POST':
        try:
            user = User.objects.get(id=user_id)
            profile, _ = ResidentProfile.objects.get_or_create(user=user)
            data = json.loads(request.body) if request.body else {}
            raw_reason = data.get('remarks', '').strip()

            if not raw_reason or raw_reason == "Pending Barangay ID verification.":
                reason = "Verification Cancelled: Please upload a clear Barangay ID or Government Valid ID."
            elif not raw_reason.startswith("Verification Cancelled"):
                reason = f"Verification Cancelled: {raw_reason}"
            else:
                reason = raw_reason

            profile.is_verified = False
            profile.verification_remarks = reason
            profile.save()
            return JsonResponse({'status': 'success', 'message': f'Verification cancelled for {user.username}. Resident notified.'})
        except User.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Resident not found.'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'POST method required.'}, status=405)