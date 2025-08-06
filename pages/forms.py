from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import ContactInquiry


class ContactForm(forms.ModelForm):
    """Enhanced contact form with better styling and validation"""
    
    class Meta:
        model = ContactInquiry
        fields = ['first_name', 'last_name', 'email', 'phone', 'project_type', 'message']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
                'placeholder': 'Enter your first name',
                'required': True
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
                'placeholder': 'Enter your last name',
                'required': True
            }),
            'email': forms.EmailInput(attrs={
                'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
                'placeholder': 'Enter your email address',
                'required': True
            }),
            'phone': forms.TextInput(attrs={
                'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
                'placeholder': 'Enter your phone number (optional)'
            }),
            'project_type': forms.Select(attrs={
                'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
                'required': True
            }),
            'message': forms.Textarea(attrs={
                'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent resize-none',
                'placeholder': 'Tell us about your project requirements...',
                'rows': 4,
                'required': True
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Customize project type choices
        self.fields['project_type'].choices = [
            ('', 'Select a service'),
            ('networking', 'Networking'),
            ('cybersecurity', 'Cyber Security'),
            ('home_cinema', 'Home Cinema'),
            ('smart_automation', 'Smart Automation'),
            ('annual_maintenance', 'Annual Maintenance'),
            ('multiple_services', 'Multiple Services'),
            ('consultation', 'Free Consultation'),
        ]
        
        # Add custom validation
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.fields['email'].required = True
        self.fields['project_type'].required = True
        self.fields['message'].required = True
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            email = email.lower().strip()
        return email
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            # Remove common formatting characters
            phone = ''.join(filter(str.isdigit, phone))
        return phone


class CustomUserCreationForm(UserCreationForm):
    """Enhanced user creation form with additional fields"""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
            'placeholder': 'Enter your email address'
        })
    )
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
            'placeholder': 'Enter your first name'
        })
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
            'placeholder': 'Enter your last name'
        })
    )
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
                'placeholder': 'Choose a username'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
            'placeholder': 'Enter your password'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
            'placeholder': 'Confirm your password'
        })
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user


class ConsultationBookingForm(forms.Form):
    """Form for booking consultations"""
    CONSULTATION_TYPES = [
        ('', 'Select consultation type'),
        ('network_assessment', 'Network Assessment'),
        ('security_audit', 'Security Audit'),
        ('home_cinema_design', 'Home Cinema Design'),
        ('smart_home_planning', 'Smart Home Planning'),
        ('maintenance_planning', 'Maintenance Planning'),
        ('general_consultation', 'General Consultation'),
    ]
    
    PREFERRED_TIMES = [
        ('', 'Select preferred time'),
        ('morning', 'Morning (9 AM - 12 PM)'),
        ('afternoon', 'Afternoon (12 PM - 5 PM)'),
        ('evening', 'Evening (5 PM - 7 PM)'),
    ]
    
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
            'placeholder': 'Enter your full name'
        })
    )
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
            'placeholder': 'Enter your email address'
        })
    )
    
    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent',
            'placeholder': 'Enter your phone number (optional)'
        })
    )
    
    consultation_type = forms.ChoiceField(
        choices=CONSULTATION_TYPES,
        widget=forms.Select(attrs={
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent'
        })
    )
    
    preferred_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent'
        })
    )
    
    preferred_time = forms.ChoiceField(
        choices=PREFERRED_TIMES,
        widget=forms.Select(attrs={
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent'
        })
    )
    
    location_preference = forms.ChoiceField(
        choices=[
            ('', 'Select location preference'),
            ('on_site', 'On-site visit'),
            ('virtual', 'Virtual consultation'),
            ('office', 'Our office'),
        ],
        widget=forms.Select(attrs={
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent'
        })
    )
    
    project_details = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'mt-2 block w-full px-4 py-3 rounded-md bg-black/20 border border-gray-700 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent resize-none',
            'placeholder': 'Please describe your project or consultation needs...',
            'rows': 4
        })
    )