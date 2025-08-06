from django.contrib import admin
from .models import Service, TeamMember, Project, Testimonial, ContactInquiry, FAQ


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'is_featured', 'price_range', 'created_at']
    list_filter = ['category', 'is_featured', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_featured']
    ordering = ['category', 'name']


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ['name', 'position', 'years_experience', 'is_active', 'display_order']
    list_filter = ['is_active', 'position']
    search_fields = ['name', 'position', 'specializations']
    list_editable = ['is_active', 'display_order']
    ordering = ['display_order', 'name']


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['title', 'client_name', 'project_type', 'status', 'is_featured', 'completion_date']
    list_filter = ['status', 'is_featured', 'start_date', 'project_type']
    search_fields = ['title', 'client_name', 'description']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_featured', 'status']
    date_hierarchy = 'start_date'
    ordering = ['-completion_date', '-start_date']


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['client_name', 'client_position', 'rating', 'is_featured', 'approved', 'created_at']
    list_filter = ['rating', 'is_featured', 'approved', 'created_at']
    search_fields = ['client_name', 'testimonial_text']
    list_editable = ['is_featured', 'approved']
    ordering = ['-created_at']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('project')


@admin.register(ContactInquiry)
class ContactInquiryAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'email', 'project_type', 'status', 'priority', 'created_at']
    list_filter = ['status', 'priority', 'project_type', 'created_at']
    search_fields = ['first_name', 'last_name', 'email', 'message']
    list_editable = ['status', 'priority']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Contact Information', {
            'fields': ('first_name', 'last_name', 'email', 'phone')
        }),
        ('Inquiry Details', {
            'fields': ('project_type', 'message')
        }),
        ('Management', {
            'fields': ('status', 'priority', 'assigned_to', 'follow_up_date', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('assigned_to')


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'category', 'is_active', 'display_order', 'updated_at']
    list_filter = ['category', 'is_active', 'created_at']
    search_fields = ['question', 'answer']
    list_editable = ['is_active', 'display_order']
    ordering = ['display_order', 'question']
