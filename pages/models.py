from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Service(models.Model):
    """Model for company services like Networking, Cyber Security, etc."""
    CATEGORY_CHOICES = [
        ('networking', 'Networking'),
        ('cybersecurity', 'Cyber Security'),
        ('home_cinema', 'Home Cinema'),
        ('smart_automation', 'Smart Automation'),
        ('annual_maintenance', 'Annual Maintenance'),
    ]
    
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField()
    short_description = models.CharField(max_length=200, help_text="Brief description for cards/previews")
    icon_class = models.CharField(max_length=100, blank=True, help_text="CSS class for icon")
    is_featured = models.BooleanField(default=False)
    price_range = models.CharField(max_length=100, blank=True, help_text="e.g., '$1,000 - $5,000'")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['category', 'name']
    
    def __str__(self):
        return self.name


class TeamMember(models.Model):
    """Model for team members displayed on the website"""
    name = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    bio = models.TextField(help_text="Professional background and expertise")
    email = models.EmailField(blank=True)
    specializations = models.TextField(help_text="Areas of expertise, comma-separated")
    years_experience = models.PositiveIntegerField(default=0)
    certifications = models.TextField(blank=True, help_text="Professional certifications")
    profile_image = models.URLField(blank=True, help_text="URL to profile image")
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['display_order', 'name']
    
    def __str__(self):
        return f"{self.name} - {self.position}"


class Project(models.Model):
    """Model for portfolio projects"""
    PROJECT_STATUS_CHOICES = [
        ('completed', 'Completed'),
        ('in_progress', 'In Progress'),
        ('planned', 'Planned'),
    ]
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    short_description = models.CharField(max_length=300, help_text="Brief description for cards")
    client_name = models.CharField(max_length=100, blank=True)
    project_type = models.CharField(max_length=50, help_text="e.g., 'Networking • Security'")
    status = models.CharField(max_length=20, choices=PROJECT_STATUS_CHOICES, default='completed')
    technologies_used = models.TextField(help_text="Technologies and tools used, comma-separated")
    project_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    start_date = models.DateField()
    completion_date = models.DateField(null=True, blank=True)
    featured_image = models.URLField(blank=True, help_text="URL to main project image")
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-completion_date', '-start_date']
    
    def __str__(self):
        return self.title


class Testimonial(models.Model):
    """Model for client testimonials"""
    client_name = models.CharField(max_length=100)
    client_position = models.CharField(max_length=100, help_text="Job title and company")
    testimonial_text = models.TextField()
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5
    )
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True)
    client_initials = models.CharField(max_length=3, help_text="For display purposes")
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Testimonial from {self.client_name}"


class ContactInquiry(models.Model):
    """Model for contact form submissions"""
    STATUS_CHOICES = [
        ('new', 'New'),
        ('in_progress', 'In Progress'),
        ('responded', 'Responded'),
        ('closed', 'Closed'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    project_type = models.CharField(max_length=50, help_text="Type of service needed")
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    follow_up_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True, help_text="Internal notes")
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Contact Inquiries"
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.project_type}"


class FAQ(models.Model):
    """Model for Frequently Asked Questions"""
    question = models.CharField(max_length=300)
    answer = models.TextField()
    category = models.CharField(max_length=50, blank=True, help_text="FAQ category")
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['display_order', 'question']
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"
    
    def __str__(self):
        return self.question
