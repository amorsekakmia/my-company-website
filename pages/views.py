# pages/views.py
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.conf import settings
import json

# This is a placeholder for the actual API call logic.
# In a real scenario, you would use a library like 'requests'
# to call the Gemini API. For this example, we simulate the call.
import time
import random

def home_page_view(request):
    context = {
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY
    }
    return render(request, 'home.html', context)

@login_required
def dashboard_view(request):
    return render(request, 'dashboard.html')

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Log the user in immediately after signup
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

# ✨ New View for Gemini API integration
@login_required
def generate_idea_view(request):
    """
    This view is called by the JavaScript on the dashboard.
    It simulates a call to the Gemini API to generate a project idea
    and returns it as JSON.
    """
    if request.method == 'GET':
        # In a real implementation, you would construct a prompt and send it
        # to the Gemini API here.
        
        # Example project ideas to simulate the API response
        project_ideas = [
            "A comprehensive smart home installation for a luxury villa, featuring a Control4-based automation system for lighting, climate, and multi-room audio, integrated with a dedicated 4K home cinema room with Dolby Atmos sound.",
            "A complete network and cybersecurity overhaul for a mid-sized financial firm, including structured cabling, enterprise-grade Ubiquiti access points, and a multi-layered firewall and endpoint protection strategy.",
            "Design and implementation of an immersive audio-visual experience for a corporate boardroom, featuring a 4K video wall, Crestron control systems, and seamless video conferencing integration.",
            "A KNX-based building automation system for a new eco-friendly office complex, managing energy-efficient lighting, HVAC, and automated blinds to reduce the building's carbon footprint.",
            "A bespoke home entertainment system featuring a high-fidelity Sony sound system, custom acoustic paneling, and integration with smart lighting to create dynamic 'Movie Night' and 'Music' scenes."
        ]
        
        # Simulate network delay
        time.sleep(1.5) 
        
        # Pick a random idea
        idea = random.choice(project_ideas)
        
        return JsonResponse({'idea': idea})

def annual_maintenance_view(request):
    """Annual maintenance services page"""
    context = {
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY
    }
    return render(request, 'annual_maintenance.html', context)
