from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.http import HttpResponseRedirect, HttpResponse
from django.shortcuts import get_object_or_404
from django.shortcuts import render
from django.urls import reverse

from concert.forms import LoginForm, SignUpForm
from concert.models import Concert, ConcertAttending
import os

import requests as req

SONGS_URL = os.environ.get("SONGS_URL", "http://localhost:5000").rstrip("/")
PICTURES_URL = os.environ.get("PICTURES_URL", "http://localhost:5001").rstrip("/")


# Create your views here.

def signup(request):
    message = ""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        if not username or len(password) < 3:
            message = "Enter a username and a password of at least 3 characters"
        elif User.objects.filter(username=username).exists():
            message = "User already exists"
        else:
            login(request, User.objects.create_user(username=username, password=password))
            return HttpResponseRedirect(reverse("index"))
    return render(request, "signup.html", {"form": SignUpForm, "message": message})


def index(request):
    return render(request, "index.html")


def songs(request):
    try:
        response = req.get(f"{SONGS_URL}/song", timeout=10)
        response.raise_for_status()
    except req.RequestException:
        return HttpResponse("Songs service is unavailable", status=502)
    return render(request, "songs.html", {"songs": response.json()["songs"]})


def photos(request):
    try:
        response = req.get(f"{PICTURES_URL}/picture/1", timeout=10)
        response.raise_for_status()
    except req.RequestException:
        return HttpResponse("Pictures service is unavailable", status=502)
    return render(request, "photos.html", {"photos": [response.json()]})


def login_view(request):
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return HttpResponseRedirect(reverse("index"))
    return render(request, "login.html", {"form": form})


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("login"))


def concerts(request):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))
    items = []
    for concert in Concert.objects.all():
        attendee = concert.attendee.filter(user=request.user).first()
        items.append({"concert": concert, "status": attendee.attending if attendee else "-"})
    return render(request, "concerts.html", {"concerts": items})


def concert_detail(request, id):
    if request.user.is_authenticated:
        obj = Concert.objects.get(pk=id)
        try:
            status = obj.attendee.filter(user=request.user).first().attending
        except:
            status = "-"
        return render(request, "concert_detail.html", {"concert_details": obj, "status": status, "attending_choices": ConcertAttending.AttendingChoices.choices})
    else:
        return HttpResponseRedirect(reverse("login"))
    pass


def concert_attendee(request):
    if request.user.is_authenticated:
        if request.method == "POST":
            concert_id = request.POST.get("concert_id")
            attendee_status = request.POST.get("attendee_choice")
            concert_attendee_object = ConcertAttending.objects.filter(
                concert_id=concert_id, user=request.user).first()
            if concert_attendee_object:
                concert_attendee_object.attending = attendee_status
                concert_attendee_object.save()
            else:
                ConcertAttending.objects.create(concert_id=concert_id,
                                                user=request.user,
                                                attending=attendee_status)

        return HttpResponseRedirect(reverse("concerts"))
    else:
        return HttpResponseRedirect(reverse("index"))
