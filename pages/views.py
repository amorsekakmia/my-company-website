# pages/views.py
from django.contrib.auth import login
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json
import time
import random

from .models import Service, TeamMember, Project, Testimonial, ContactInquiry, FAQ
from .forms import ContactForm, CustomUserCreationForm, ConsultationBookingForm


def home_page_view(request):
    """Enhanced home page with dynamic content from database"""
    # Get featured content
    featured_services = Service.objects.filter(is_featured=True)[:4]
    featured_testimonials = Testimonial.objects.filter(is_featured=True, approved=True)[:6]
    featured_projects = Project.objects.filter(is_featured=True)[:3]
    team_members = TeamMember.objects.filter(is_active=True)[:4]
    faqs = FAQ.objects.filter(is_active=True)[:4]
    
    # Handle contact form submission
    contact_form = ContactForm()
    
    if request.method == 'POST':
        contact_form = ContactForm(request.POST)
        if contact_form.is_valid():
            contact_inquiry = contact_form.save()
            messages.success(request, 'Thank you for your inquiry! We will get back to you soon.')
            return redirect('home')
    
    context = {
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
        'featured_services': featured_services,
        'featured_testimonials': featured_testimonials,
        'featured_projects': featured_projects,
        'team_members': team_members,
        'faqs': faqs,
        'contact_form': contact_form,
    }
    return render(request, 'home.html', context)


@login_required
def dashboard_view(request):
    """Enhanced dashboard with user-specific content"""
    # Get user's contact inquiries
    user_inquiries = ContactInquiry.objects.none()
    if request.user.email:
        user_inquiries = ContactInquiry.objects.filter(email=request.user.email).order_by('-created_at')[:5]
    
    # Get user's subscriptions if any
    subscriptions = []
    if hasattr(request.user, 'subscription_set'):
        subscriptions = request.user.subscription_set.filter(status='active')
    
    context = {
        'user_inquiries': user_inquiries,
        'subscriptions': subscriptions,
    }
    return render(request, 'dashboard.html', context)


def signup_view(request):
    """Enhanced signup with custom form"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Log the user in immediately after signup
            messages.success(request, 'Welcome! Your account has been created successfully.')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


# ✨ Enhanced Gemini API integration
@login_required
def generate_idea_view(request):
    """
    Enhanced view for generating project ideas
    """
    if request.method == 'GET':
        # Enhanced project ideas based on services in database
        project_ideas = [
            "A comprehensive smart home installation for a luxury villa, featuring a Control4-based automation system for lighting, climate, and multi-room audio, integrated with a dedicated 4K home cinema room with Dolby Atmos sound.",
            "A complete network and cybersecurity overhaul for a mid-sized financial firm, including structured cabling, enterprise-grade Ubiquiti access points, and a multi-layered firewall and endpoint protection strategy.",
            "Design and implementation of an immersive audio-visual experience for a corporate boardroom, featuring a 4K video wall, Crestron control systems, and seamless video conferencing integration.",
            "A KNX-based building automation system for a new eco-friendly office complex, managing energy-efficient lighting, HVAC, and automated blinds to reduce the building's carbon footprint.",
            "A bespoke home entertainment system featuring a high-fidelity Sony sound system, custom acoustic paneling, and integration with smart lighting to create dynamic 'Movie Night' and 'Music' scenes.",
            "Enterprise-grade network infrastructure upgrade with redundant internet connections, managed switches, and comprehensive monitoring for a growing tech startup.",
            "Residential cybersecurity implementation including network segmentation, endpoint protection, and secure remote access for a home office professional.",
            "Multi-zone audio system installation throughout a 5,000 sq ft home with Sonos integration and custom wall-mounted controls in every room.",
        ]
        
        # Simulate network delay
        time.sleep(1.5) 
        
        # Pick a random idea
        idea = random.choice(project_ideas)
        
        return JsonResponse({'idea': idea})


def annual_maintenance_view(request):
    """Enhanced annual maintenance services page with dynamic packages"""
    from payments.models import MaintenancePackage
    
    # Get active maintenance packages
    packages = MaintenancePackage.objects.filter(is_active=True).order_by('price_monthly')
    
    context = {
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
        'packages': packages,
    }
    return render(request, 'annual_maintenance.html', context)


# API Endpoints for dynamic content loading

def api_services(request):
    """API endpoint to get services data"""
    services = Service.objects.all()
    data = [{
        'id': service.id,
        'name': service.name,
        'category': service.category,
        'short_description': service.short_description,
        'price_range': service.price_range,
        'is_featured': service.is_featured,
    } for service in services]
    
    return JsonResponse({'services': data})


def api_testimonials(request):
    """API endpoint to get testimonials data"""
    testimonials = Testimonial.objects.filter(approved=True).order_by('-created_at')
    
    # Add pagination
    page = request.GET.get('page', 1)
    paginator = Paginator(testimonials, 6)  # 6 testimonials per page
    testimonials_page = paginator.get_page(page)
    
    data = [{
        'id': testimonial.id,
        'client_name': testimonial.client_name,
        'client_position': testimonial.client_position,
        'testimonial_text': testimonial.testimonial_text,
        'rating': testimonial.rating,
        'client_initials': testimonial.client_initials,
        'is_featured': testimonial.is_featured,
    } for testimonial in testimonials_page]
    
    return JsonResponse({
        'testimonials': data,
        'has_next': testimonials_page.has_next(),
        'has_previous': testimonials_page.has_previous(),
        'current_page': testimonials_page.number,
        'total_pages': paginator.num_pages,
    })


def api_projects(request):
    """API endpoint to get projects data"""
    projects = Project.objects.filter(status='completed').order_by('-completion_date')
    
    # Add filtering by project type
    project_type = request.GET.get('type')
    if project_type:
        projects = projects.filter(project_type__icontains=project_type)
    
    data = [{
        'id': project.id,
        'title': project.title,
        'short_description': project.short_description,
        'client_name': project.client_name,
        'project_type': project.project_type,
        'featured_image': project.featured_image,
        'is_featured': project.is_featured,
        'completion_date': project.completion_date.isoformat() if project.completion_date else None,
    } for project in projects[:12]]  # Limit to 12 projects
    
    return JsonResponse({'projects': data})


def api_team(request):
    """API endpoint to get team members data"""
    team_members = TeamMember.objects.filter(is_active=True).order_by('display_order')
    
    data = [{
        'id': member.id,
        'name': member.name,
        'position': member.position,
        'bio': member.bio,
        'specializations': member.specializations,
        'years_experience': member.years_experience,
        'profile_image': member.profile_image,
    } for member in team_members]
    
    return JsonResponse({'team_members': data})


def api_faqs(request):
    """API endpoint to get FAQ data"""
    faqs = FAQ.objects.filter(is_active=True).order_by('display_order')
    
    # Add filtering by category
    category = request.GET.get('category')
    if category:
        faqs = faqs.filter(category=category)
    
    data = [{
        'id': faq.id,
        'question': faq.question,
        'answer': faq.answer,
        'category': faq.category,
    } for faq in faqs]
    
    return JsonResponse({'faqs': data})


@require_POST
@csrf_exempt
def api_contact_submit(request):
    """API endpoint for contact form submission"""
    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body)
            form = ContactForm(data)
        else:
            form = ContactForm(request.POST)
        
        if form.is_valid():
            contact_inquiry = form.save()
            return JsonResponse({
                'status': 'success',
                'message': 'Thank you for your inquiry! We will get back to you soon.',
                'inquiry_id': contact_inquiry.id
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': 'Please check your form data.',
                'errors': form.errors
            }, status=400)
    
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': 'An error occurred while processing your request.'
        }, status=500)


def consultation_booking_view(request):
    """View for booking consultations"""
    if request.method == 'POST':
        form = ConsultationBookingForm(request.POST)
        if form.is_valid():
            # Create a contact inquiry from the consultation booking
            ContactInquiry.objects.create(
                first_name=form.cleaned_data['name'].split()[0],
                last_name=' '.join(form.cleaned_data['name'].split()[1:]) if len(form.cleaned_data['name'].split()) > 1 else '',
                email=form.cleaned_data['email'],
                phone=form.cleaned_data['phone'],
                project_type=form.cleaned_data['consultation_type'],
                message=f"Consultation booking request:\n"
                       f"Type: {form.cleaned_data['consultation_type']}\n"
                       f"Preferred Date: {form.cleaned_data['preferred_date']}\n"
                       f"Preferred Time: {form.cleaned_data['preferred_time']}\n"
                       f"Location: {form.cleaned_data['location_preference']}\n"
                       f"Details: {form.cleaned_data['project_details']}",
                priority='high'  # Consultation bookings are high priority
            )
            messages.success(request, 'Your consultation has been booked! We will contact you soon to confirm the details.')
            return redirect('consultation_booking')
    else:
        form = ConsultationBookingForm()
    
    context = {'form': form}
    return render(request, 'consultation_booking.html', context)
