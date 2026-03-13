from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Project, Client, Calculation, Profile
from .forms import RegisterForm, ClientForm
from .decorators import subscription_required
import json
import uuid
import httpx

def index(request):
    return render(request, 'index.html')

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('project_list')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def project_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            Project.objects.create(user=request.user, name=name)
            return redirect('project_list')
    return render(request, 'project_create.html')

@login_required
def project_list(request):
    projects = request.user.projects.all()
    return render(request, 'project_list.html', {'projects': projects})

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    clients = project.clients.all()
    return render(request, 'project_detail.html', {'project': project, 'clients': clients})

@login_required
def client_create(request, project_id):
    project = get_object_or_404(Project, pk=project_id, user=request.user)
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save(commit=False)
            client.project = project
            client.save()
            return redirect('client_list', project_id=project.id)
    else:
        form = ClientForm()
    return render(request, 'client_create.html', {'form': form, 'project': project})

@login_required
def client_list(request, project_id):
    project = get_object_or_404(Project, pk=project_id, user=request.user)
    clients = project.clients.all()
    return render(request, 'client_list.html', {'project': project, 'clients': clients})

@login_required
def client_detail(request, pk):
    client = get_object_or_404(Client, pk=pk, project__user=request.user)
    calculations = client.calculations.all()
    return render(request, 'client_detail.html', {'client': client, 'calculations': calculations})

@login_required
def add_calculation(request, client_id):
    client = get_object_or_404(Client, pk=client_id, project__user=request.user)
    if request.method == 'POST':
        revenue = request.POST.get('revenue')
        expenses = request.POST.get('expenses')
        tax_rate = request.POST.get('tax_rate')
        if revenue and expenses and tax_rate:
            Calculation.objects.create(
                client=client,
                revenue=revenue,
                expenses=expenses,
                tax_rate=tax_rate
            )
            return redirect('client_detail', pk=client.id)
    return render(request, 'add_calculation.html', {'client': client})

@login_required
def create_payment(request):
    amount = 1000  # например, стоимость подписки
    idempotence_key = str(uuid.uuid4())
    payment_data = {
        "amount": {"value": amount, "currency": "RUB"},
        "capture": True,
        "confirmation": {
            "type": "redirect",
            "return_url": request.build_absolute_uri('/payment/success/')
        },
        "description": "Оплата подписки на Бизнес калькулятор"
    }
    headers = {"Idempotence-Key": idempotence_key}
    auth = (settings.YOOKASSA_SHOP_ID, settings.YOOKASSA_SECRET_KEY)
    response = httpx.post(
        "https://api.yookassa.ru/v3/payments",
        json=payment_data,
        headers=headers,
        auth=auth
    )
    if response.status_code == 200:
        payment = response.json()
        request.user.profile.last_payment_id = payment['id']
        request.user.profile.save()
        return redirect(payment['confirmation']['confirmation_url'])
    else:
        messages.error(request, 'Ошибка при создании платежа. Попробуйте позже.')
        return redirect('subscription_required')

@csrf_exempt
def payment_webhook(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return HttpResponse(status=400)
        event = data.get('event')
        if event == 'payment.succeeded':
            payment_id = data['object']['id']
            profile = Profile.objects.filter(last_payment_id=payment_id).first()
            if profile:
                from django.utils import timezone
                profile.subscription_status = 'paid'
                profile.subscription_end_date = timezone.now() + timezone.timedelta(days=30)
                profile.save()
            return HttpResponse(status=200)
    return HttpResponse(status=400)

def payment_success(request):
    messages.success(request, 'Оплата прошла успешно! Ваша подписка активирована.')
    return redirect('project_list')

def subscription_required(request):
    return render(request, 'subscription_required.html')