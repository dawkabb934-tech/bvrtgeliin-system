from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from itertools import groupby
from datetime import date, datetime
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import (
    Officer, Car, CarCheck, Visitor,
    OfficerMovement, DailyNote, UserProfile
)
from .forms import (
    CarCheckForm, VisitorForm, OfficerMovementForm
)

# ==========================
# LOGIN / LOGOUT
# ==========================
def login_user(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            if hasattr(user, "userprofile"):
                if user.userprofile.role == "boss":
                    messages.success(request, "Та дарга эрхээр нэвтэрлээ.")
                else:
                    messages.info(request, "Та ажилтан эрхээр нэвтэрлээ.")
            else:
                messages.info(request, "Энгийн хэрэглэгчээр нэвтэрлээ.")
            return redirect("list_visitors")

        messages.error(request, "Нэвтрэх нэр/нууц үг буруу!")
        return redirect("login")

    return render(request, "visitors/login.html")


def logout_user(request):
    logout(request)
    return redirect("login")


@login_required
def home(request):
    return render(request, "visitors/home.html")


# ==========================
# DAILY NOTE
# ==========================
@login_required
def daily_note_create(request, module, date):
    if request.user.userprofile.role != "boss":
        messages.error(request, "Та тэмдэглэл бичих эрхгүй.")
        return redirect("home")

    try:
        date_obj = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        messages.error(request, "Оруулсан огноо буруу байна (YYYY-MM-DD).")
        return redirect("home")

    note_obj, _ = DailyNote.objects.get_or_create(
        module=module,
        date=date_obj,
        created_by=request.user
    )

    if request.method == "POST":
        note_text = request.POST.get("note", "").strip()
        if note_text:
            note_obj.note = note_text
            note_obj.save()
            messages.success(request, "Тэмдэглэл хадгалагдлаа.")
            redirect_map = {
                "visitor": "list_visitors",
                "visitors": "list_visitors",
                "car": "car_check_list",
                "officer": "officer_movement_list"
            }
            return redirect(redirect_map.get(module, "home"))

    return render(request, "visitors/daily_note_form.html", {
        "note": note_obj,
        "date": date_obj,
        "module": module,
    })


@login_required
def daily_note_edit(request, module, date):
    if request.user.userprofile.role != "boss":
        messages.error(request, "Та тэмдэглэл засах эрхгүй.")
        return redirect("home")

    try:
        date_obj = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        messages.error(request, "Оруулсан огноо буруу байна (YYYY-MM-DD).")
        return redirect("home")

    note_obj, _ = DailyNote.objects.get_or_create(
        module=module,
        date=date_obj,
        created_by=request.user
    )

    if request.method == "POST":
        note_text = request.POST.get("note", "").strip()
        if note_text:
            note_obj.note = note_text
            note_obj.save()
            messages.success(request, "Тэмдэглэл хадгалагдлаа.")
            redirect_map = {
                "visitor": "list_visitors",
                "visitors": "list_visitors",
                "car": "car_check_list",
                "officer": "officer_movement_list"
            }
            return redirect(redirect_map.get(module, "home"))

    return render(request, "visitors/daily_note_form.html", {
        "note": note_obj,
        "date": date_obj,
        "module": module,
    })


# ==========================
# OFFICER MOVEMENT
# ==========================
@login_required
def officer_movement_list(request):
    q = request.GET.get("q", "")
    date_from = request.GET.get("date_from")
    date_to = request.GET.get("date_to")

    qs = OfficerMovement.objects.select_related("officer").all().order_by("-created_at")

    if q:
        qs = qs.filter(
            Q(officer__firstname__icontains=q) |
            Q(officer__lastname__icontains=q) |
            Q(officer__rank__icontains=q) |
            Q(officer__position__icontains=q)
        )

    if date_from:
        qs = qs.filter(created_at__date__gte=date_from)
    if date_to:
        qs = qs.filter(created_at__date__lte=date_to)

    grouped_data = []
    for d in qs.dates("created_at", "day", order="DESC"):
        items = qs.filter(created_at__date=d)
        notes = DailyNote.objects.filter(module="officer", date=d)
        grouped_data.append({
            "date": d,
            "items": items,
            "daily_notes": notes
        })

    return render(request, "visitors/officer_movement.html", {
        "grouped_data": grouped_data,
        "q": q,
        "date_from": date_from,
        "date_to": date_to,
        "today": date.today()
    })


@login_required
def officer_movement_add(request):
    if request.method == "POST":
        form = OfficerMovementForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Бүртгэл амжилттай нэмэгдлээ!")
            return redirect("officer_movement_list")
        else:
            messages.error(request, "Формаа зөв бөглөнө үү!")
    else:
        form = OfficerMovementForm()
    return render(request, "visitors/officer_movement_add.html", {"form": form})


@login_required
def officer_movement_edit(request, id):
    item = get_object_or_404(OfficerMovement, id=id)
    form = OfficerMovementForm(request.POST or None, instance=item)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Бүртгэл амжилттай засагдлаа!")
            return redirect("officer_movement_list")
    return render(request, "visitors/officer_movement_edit.html", {"form": form})


@login_required
def officer_movement_delete(request, id):
    if request.user.userprofile.role != "boss":
        messages.error(request, "Та устгах эрхгүй!")
        return redirect("officer_movement_list")
    item = get_object_or_404(OfficerMovement, id=id)
    item.delete()
    return redirect("officer_movement_list")


@login_required
def officer_movement_detail(request, pk):
    item = get_object_or_404(OfficerMovement, pk=pk)
    return render(request, "visitors/officer_movement_detail.html", {"item": item})


# ==========================
# CAR CHECK
# ==========================
@login_required
def car_check_list(request):
    q = request.GET.get("q", "").strip()
    date_from = request.GET.get("date_from", "")
    date_to = request.GET.get("date_to", "")

    checks = CarCheck.objects.all()
    if q:
        checks = checks.filter(
             Q(car__mark__icontains=q) |
             Q(car__number__icontains=q) |
             Q(note__icontains=q) |
             Q(officer__username__icontains=q)
        )

    if date_from:
        checks = checks.filter(start_datetime__date__gte=date_from)
    if date_to:
        checks = checks.filter(start_datetime__date__lte=date_to)

    checks = checks.order_by("start_datetime", "-created_at")

    grouped_data = []
    for dt, items in groupby(checks, key=lambda x: x.start_datetime.date()):
        daily_notes = DailyNote.objects.filter(module="car", date=dt).order_by("-created_at")
        grouped_data.append({
            "date": dt,
            "items": list(items),
            "daily_notes": daily_notes
        })

    grouped_data.reverse()
    today = timezone.now().date()

    return render(request, "visitors/car_check_list.html", {
        "grouped_data": grouped_data,
        "q": q,
        "date_from": date_from,
        "date_to": date_to,
        "today": today,
    })


@login_required
def car_check_add(request):
    if request.method == "POST":
        form = CarCheckForm(request.POST)
        if form.is_valid():
            car_mark = request.POST.get("car_mark")
            car_number = request.POST.get("car_number")
            officer_id = request.POST.get("officer")  # autocomplete-аас ирсэн id

            car, _ = Car.objects.get_or_create(mark=car_mark, number=car_number)
            car_check = form.save(commit=False)
            car_check.car = car

            if officer_id:
                car_check.officer = Officer.objects.get(id=officer_id)  # ⚡ User → Officer

            car_check.save()
            messages.success(request, "Бүртгэл амжилттай нэмэгдлээ")
            return redirect("car_check_list")
    else:
        form = CarCheckForm()

    return render(request, "visitors/car_check_add.html", {"form": form})


@login_required
def car_check_edit(request, pk):
    item = get_object_or_404(CarCheck, pk=pk)
    form = CarCheckForm(request.POST or None, instance=item)

    if request.method == "POST":
        if form.is_valid():
            car_mark = request.POST.get("car_mark")
            car_number = request.POST.get("car_number")
            officer_id = request.POST.get("officer")

            car, _ = Car.objects.get_or_create(mark=car_mark, number=car_number)
            obj = form.save(commit=False)
            obj.car = car

            if officer_id:
                obj.officer = Officer.objects.get(id=officer_id)  # ⚡ User → Officer

            obj.save()
            messages.success(request, "Бүртгэл амжилттай засагдлаа")
            return redirect("car_check_list")

    return render(request, "visitors/car_check_edit.html", {
        "form": form,
        "item": item
    })


@login_required
def car_check_delete(request, pk):
    obj = get_object_or_404(CarCheck, pk=pk)
    today = timezone.now().date()
    if obj.start_datetime.date() != today:
        messages.error(request, "Өмнөх өдрийн бүртгэлийг устгах боломжгүй")
        return redirect("car_check_list")
    if request.method == "POST":
        obj.delete()
    return redirect("car_check_list")


@login_required
def car_check_detail(request, pk):
    item = get_object_or_404(CarCheck, pk=pk)
    return render(request, "visitors/car_check_detail.html", {"item": item})


# ==========================
# VISITORS
# ==========================
@login_required
def list_visitors(request):
    q = request.GET.get('q', '').strip()
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')

    visitors = Visitor.objects.all()
    if q:
        visitors = visitors.filter(
            Q(name__icontains=q) |
            Q(phone__icontains=q) |
            Q(purpose__icontains=q) |
            Q(register__icontains=q)
        )
    if date_from:
        visitors = visitors.filter(created_at__date__gte=date_from)
    if date_to:
        visitors = visitors.filter(created_at__date__lte=date_to)

    visitors = visitors.order_by("created_at")

    grouped_data = []
    for dt, items in groupby(visitors, key=lambda x: x.created_at.date()):
        daily_notes = DailyNote.objects.filter(module="visitor", date=dt).order_by("-created_at")
        grouped_data.append({
            "date": dt,
            "items": list(items),
            "daily_notes": daily_notes
        })

    grouped_data.reverse()
    today = timezone.now().date()

    return render(request, "visitors/list_visitors.html", {
        "grouped_data": grouped_data,
        "q": q,
        "date_from": date_from,
        "date_to": date_to,
        "today": today,
    })


@login_required
def add_visitor(request):
    form = VisitorForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Иргэн амжилттай нэмэгдлээ")
        return redirect('list_visitors')
    return render(request, "visitors/add_visitor.html", {"form": form})


@login_required
def edit_visitor(request, id):
    visitor = get_object_or_404(Visitor, id=id)
    form = VisitorForm(request.POST or None, instance=visitor)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Иргэн амжилттай засагдлаа")
        return redirect("visitor_detail", id=visitor.id)
    return render(request, "visitors/edit_visitor.html", {"form": form, "visitor": visitor})


@login_required
def visitor_detail(request, id):
    visitor = get_object_or_404(Visitor, id=id)
    return render(request, "visitors/visitor_detail.html", {"visitor": visitor})


@login_required
def delete_visitor(request, id):
    if request.user.userprofile.role != "boss":
        messages.error(request, "Та устгах эрхгүй!")
        return redirect("list_visitors")
    visitor = get_object_or_404(Visitor, id=id)
    visitor.delete()
    messages.success(request, "Иргэн устгагдлаа")
    return redirect("list_visitors")


# ==========================
# USER REGISTER
# ==========================
@login_required
def register_user(request):
    if request.user.userprofile.role != "boss":
        messages.error(request, "Та хэрэглэгч нэмэх эрхгүй.")
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        role = request.POST.get("role")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Энэ хэрэглэгчийн нэр бүртгэлтэй байна!")
            return redirect("register")

        user = User.objects.create(username=username, password=make_password(password))
        UserProfile.objects.create(user=user, role=role)
        messages.success(request, "Хэрэглэгч нэмэгдлээ!")
        return redirect("home")

    return render(request, "visitors/register.html")


# ==========================
# AUTOCOMPLETE / API
# ==========================
@require_GET
def mark_autocomplete(request):
    q = request.GET.get("q", "")
    cars = Car.objects.filter(mark__icontains=q)[:10]
    data = [{"mark": c.mark, "number": c.number} for c in cars]
    return JsonResponse(data, safe=False)


@require_GET
def last_km_api(request):
    number = request.GET.get("number")
    last_check = CarCheck.objects.filter(car__number=number).order_by("-end_datetime").first()
    last_km = last_check.km_out if last_check else 0
    return JsonResponse({"last_km": last_km})


@login_required
@require_GET
def officer_autocomplete(request):
    """
    Officer model дээр autocomplete
    Аль ч хуудсанд ашиглаж болно: officer_movement_add, car_check_add
    """
    q = request.GET.get("q", "")
    officers = Officer.objects.filter(
        Q(firstname__icontains=q) | Q(lastname__icontains=q) | Q(rank__icontains=q)
    )[:15]

    data = [
        {
            "id": o.id,
            "label": f"{o.rank} {o.lastname} {o.firstname} – {o.position}",
            "rank": o.rank,
            "lastname": o.lastname,
            "firstname": o.firstname,
            "position": o.position
        }
        for o in officers
    ]
    return JsonResponse(data, safe=False)
