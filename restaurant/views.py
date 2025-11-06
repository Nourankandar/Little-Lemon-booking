# from django.http import HttpResponse
from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from .models import Menu
from django.core import serializers
from django.core.serializers import serialize
from .models import Booking
from datetime import datetime
import json
from .forms import BookingForm

def home(request):
    return render(request, 'index.html')

def about(request):
    return render(request, 'about.html')

def book(request):
    form = BookingForm()
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            form.save()
    context = {'form':form}
    return render(request, 'book.html', context)

@csrf_exempt 
def bookings(request):
    # الخطوة 6: معالجة طلب POST لإنشاء حجز جديد
    if request.method == 'POST':
        data = json.load(request)
        
        # إنشاء متغير exist والتحقق من وجود حجز سابق
        exist = Booking.objects.filter(
            reservation_date=data['reservation_date']
        ).filter(
            reservation_slot=data['reservation_slot']
        ).exists()

        if exist == False:
            # إنشاء متغير booking وحفظ الحجز الجديد
            booking = Booking(
                first_name=data['first_name'],
                reservation_date=data['reservation_date'],
                reservation_slot=data['reservation_slot'],
            )
            booking.save()
            # إرجاع رسالة نجاح بصيغة JSON
            return HttpResponse(json.dumps({'success': True}), content_type='application/json')
        else:
            # إرجاع رسالة الخطأ في حالة وجود حجز مسبق
            return HttpResponse('{"error":1}', content_type='application/json')
    
    date = request.GET.get('date') # جلب التاريخ

    if date:
        # 1. حالة طلب AJAX (عندما يتم تمرير تاريخ أو سلسلة فارغة): إرجاع JSON
        
        # التعديل الجديد: إذا كانت قيمة 'date' فارغة ('')، نستخدم تاريخ اليوم كقيمة افتراضية
        if date == '':
            from datetime import datetime
            date = datetime.today().date()

        bookings_data = Booking.objects.all().filter(reservation_date=date)
        # استخدام serializers.serialize لتسلسل البيانات
        booking_json = serializers.serialize('json', bookings_data)
        return HttpResponse(booking_json, content_type='application/json')
    else:
        # 2. حالة الطلب المباشر (عند النقر على رابط Reservations): عرض كل الحجوزات
        bookings_data = Booking.objects.all() 
        # استخدام serializers.serialize لتسلسل البيانات
        booking_json = serializers.serialize('json', bookings_data)
        return render (request, 'bookings.html', {"bookings":booking_json})

def menu(request):
    menu_data = Menu.objects.all()
    main_data = {"menu": menu_data}
    return render(request, 'menu.html', {"menu": main_data})


def display_menu_item(request, pk=None): 
    if pk: 
        menu_item = Menu.objects.get(pk=pk) 
    else: 
        menu_item = "" 
    return render(request, 'menu_item.html', {"menu_item": menu_item}) 