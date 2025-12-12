import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.forms.models import model_to_dict
from .models import Car, Favorite, CarImage


def serialize_car(car, user=None):
    data = {
        'id': car.id,
        'title': car.title,
        'make': car.make,
        'model': car.model,
        'year': car.year,
        'price': float(car.price),
        'mileage': car.mileage,
        'fuel_type': car.fuel_type,
        'transmission': car.transmission,
        'description': car.description,
        'images': [image.get_image_url() for image in car.images.all()],
        'dealer': {
            'id': car.dealer.id,
            'username': car.dealer.username,
            'phone_number': car.dealer.phone_number,
            'address': car.dealer.address,
        },
        'created_at': car.created_at.isoformat(),
    }

    if user and user.is_authenticated:
        data['is_favorite'] = Favorite.objects.filter(user=user, car=car).exists()
    else:
        data['is_favorite'] = False

    return data


def list_cars(request):
    qs = Car.objects.all().order_by('-created_at')

    make = request.GET.get('make')
    model = request.GET.get('model')
    year = request.GET.get('year')
    max_price = request.GET.get('price')
    fuel_type = request.GET.get('fuel_type')
    transmission = request.GET.get('transmission')

    if make:
        qs = qs.filter(make__icontains=make)
    if model:
        qs = qs.filter(model__icontains=model)
    if year:
        qs = qs.filter(year=year)
    if max_price:
        try:
            qs = qs.filter(price__lte=float(max_price))
        except ValueError:
            pass
    if fuel_type:
        qs = qs.filter(fuel_type__icontains=fuel_type)
    if transmission:
        qs = qs.filter(transmission__icontains=transmission)

    paginator = Paginator(qs, 12)
    page_number = request.GET.get('page') or 1
    page_obj = paginator.get_page(page_number)

    cars_data = [serialize_car(car, request.user) for car in page_obj.object_list]

    return JsonResponse({
        'results': cars_data,
        'page': page_obj.number,
        'num_pages': paginator.num_pages,
        'total': paginator.count,
    })


def car_detail(request, car_id):
    try:
        car = Car.objects.get(id=car_id)
    except Car.DoesNotExist:
        return JsonResponse({'error': 'Car not found'}, status=404)

    car_data = serialize_car(car, request.user)
    return JsonResponse({'car': car_data})


@csrf_exempt
def create_car(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    if request.user.role != 'dealer':
        return JsonResponse({'error': 'Only dealers can create cars'}, status=403)

    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)

    title = request.POST.get('title', '').strip()
    make = request.POST.get('make', '').strip()
    model = request.POST.get('model', '').strip()
    year = request.POST.get('year')
    price = request.POST.get('price')
    mileage = request.POST.get('mileage') or 0
    fuel_type = request.POST.get('fuel_type', '').strip()
    transmission = request.POST.get('transmission', '').strip()
    description = request.POST.get('description', '').strip()

    image_files = request.FILES.getlist('images') 

    if not title or not make or not model or not year or not price:
        return JsonResponse({'error': 'Missing required fields'}, status=400)

    try:
        year = int(year)
        price = float(price)
        mileage = int(mileage)
    except ValueError:
        return JsonResponse({'error': 'Invalid numeric fields'}, status=400)

    car = Car.objects.create(
        dealer=request.user,
        title=title,
        make=make,
        model=model,
        year=year,
        price=price,
        mileage=mileage,
        fuel_type=fuel_type,
        transmission=transmission,
        description=description,
    )

    for image in image_files:
        CarImage.objects.create(car=car, image=image)

    return JsonResponse(serialize_car(car, request.user), status=201)


@csrf_exempt
def update_car(request, car_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    try:
        car = Car.objects.get(id=car_id, dealer=request.user)
    except Car.DoesNotExist:
        return JsonResponse({'error': 'Car not found or not owned by you'}, status=404)

    if request.method != 'PUT':
        return JsonResponse({'error': 'PUT required'}, status=400)

    title = request.POST.get('title')
    make = request.POST.get('make')
    model = request.POST.get('model')
    year = request.POST.get('year')
    price = request.POST.get('price')
    mileage = request.POST.get('mileage', 0)
    fuel_type = request.POST.get('fuel_type')
    transmission = request.POST.get('transmission')
    description = request.POST.get('description')

    car.title = title
    car.make = make
    car.model = model
    car.year = year
    car.price = price
    car.mileage = mileage
    car.fuel_type = fuel_type
    car.transmission = transmission
    car.description = description

    removed_images = request.POST.getlist('removed_images') 
    for image_url in removed_images:
        image = car.images.filter(url=image_url).first()
        if image:
            image.delete()

    for image in request.FILES.getlist('images'):
        CarImage.objects.create(car=car, image=image)

    car.save()

    return JsonResponse(serialize_car(car, request.user))



@csrf_exempt
def delete_car(request, car_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    if request.user.role != 'dealer':
        return JsonResponse({'error': 'Only dealers can delete cars'}, status=403)
    if request.method != 'DELETE':
        return JsonResponse({'error': 'DELETE required'}, status=400)

    try:
        car = Car.objects.get(id=car_id, dealer=request.user)
    except Car.DoesNotExist:
        return JsonResponse({'error': 'Car not found or not owned by you'}, status=404)

    car.delete()
    return JsonResponse({'success': True})


def my_cars(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    cars = Car.objects.filter(dealer=request.user).order_by('-created_at')
    cars_data = [serialize_car(car, request.user) for car in cars]
    return JsonResponse({'results': cars_data})


def list_favorites(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    favorites = Favorite.objects.filter(user=request.user).select_related('car')
    data = [serialize_car(fav.car, request.user) for fav in favorites]
    return JsonResponse({'results': data})


@csrf_exempt
def toggle_favorite(request, car_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)

    try:
        car = Car.objects.get(id=car_id)
    except Car.DoesNotExist:
        return JsonResponse({'error': 'Car not found'}, status=404)

    fav, created = Favorite.objects.get_or_create(user=request.user, car=car)
    if not created:
        fav.delete()
        return JsonResponse({'favorited': False})
    return JsonResponse({'favorited': True})
