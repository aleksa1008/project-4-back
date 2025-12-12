import json
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from cars.models import Car
User = get_user_model()

def serialize_user(user):
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'role': user.role,
        'phone_number': user.phone_number, 
        'address': user.address, 
    }

@csrf_exempt
def register_view(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)

    try:
        data = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()
    role = data.get('role', 'buyer')
    phone_number = data.get('phone_number', '').strip()
    address = data.get('address', '').strip()

    if not username or not password:
        return JsonResponse({'error': 'Username and password are required'}, status=400)

    if role not in ['buyer', 'dealer']:
        role = 'buyer'

    if User.objects.filter(username=username).exists():
        return JsonResponse({'error': 'Username already exists'}, status=400)

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        role=role,
        phone_number=phone_number, 
        address=address, 
    )

    return JsonResponse({'user': serialize_user(user)}, status=201)

@csrf_exempt
def login_view(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)
    try:
        data = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    username = data.get('username')
    password = data.get('password')

    user = authenticate(request, username=username, password=password)
    if user is None:
        return JsonResponse({'error': 'Invalid credentials'}, status=400)

    login(request, user)
    return JsonResponse({'user': serialize_user(user)})

def me_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({'user': None})
    return JsonResponse({'user': serialize_user(request.user)})

@csrf_exempt
def logout_view(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)
    logout(request)
    return JsonResponse({'success': True})

@login_required
@csrf_exempt
def update_profile(request):
    if request.method != 'PATCH':
        return JsonResponse({'error': 'PATCH method required'}, status=400)
    
    user = request.user
    data = json.loads(request.body.decode('utf-8'))
    
    user.phone_number = data.get('phone_number', user.phone_number)
    user.address = data.get('address', user.address)
    
    user.save()
    
    return JsonResponse({'message': 'Profile updated successfully'})

@login_required
def my_profile(request):
    user = request.user
    data = {
        'username': user.username,
        'email': user.email,
        'phone_number': user.phone_number,
        'address': user.address,
        'role': user.role,
    }
    return JsonResponse({'user': data})