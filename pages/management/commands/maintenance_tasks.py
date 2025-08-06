from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from pages.models import ContactInquiry, Testimonial, Project
from payments.models import Subscription


class Command(BaseCommand):
    help = 'Perform maintenance tasks like cleanup, notifications, and reports'

    def add_arguments(self, parser):
        parser.add_argument(
            '--cleanup',
            action='store_true',
            help='Clean up old data and perform maintenance tasks',
        )
        parser.add_argument(
            '--report',
            action='store_true',
            help='Generate system status report',
        )

    def handle(self, *args, **options):
        if options['cleanup']:
            self.perform_cleanup()
        
        if options['report']:
            self.generate_report()
        
        if not options['cleanup'] and not options['report']:
            self.stdout.write(self.style.WARNING('No action specified. Use --cleanup or --report'))

    def perform_cleanup(self):
        """Perform various cleanup tasks"""
        self.stdout.write('Starting maintenance cleanup...')
        
        # Clean up old closed inquiries (older than 6 months)
        six_months_ago = timezone.now() - timedelta(days=180)
        old_inquiries = ContactInquiry.objects.filter(
            status='closed',
            updated_at__lt=six_months_ago
        )
        old_count = old_inquiries.count()
        if old_count > 0:
            # In a real system, you might archive instead of delete
            self.stdout.write(f'Found {old_count} old closed inquiries (older than 6 months)')
            self.stdout.write('In production, these would be archived rather than deleted')
        
        # Update inquiry priorities based on age
        three_days_ago = timezone.now() - timedelta(days=3)
        stale_inquiries = ContactInquiry.objects.filter(
            status='new',
            created_at__lt=three_days_ago,
            priority__in=['low', 'medium']
        )
        
        updated_count = 0
        for inquiry in stale_inquiries:
            if inquiry.priority == 'low':
                inquiry.priority = 'medium'
                updated_count += 1
            elif inquiry.priority == 'medium':
                inquiry.priority = 'high'
                updated_count += 1
            inquiry.save()
        
        if updated_count > 0:
            self.stdout.write(f'Updated priority for {updated_count} stale inquiries')
        
        # Flag testimonials that need review
        unreviewed_testimonials = Testimonial.objects.filter(approved=False)
        if unreviewed_testimonials.exists():
            self.stdout.write(f'Found {unreviewed_testimonials.count()} testimonials pending review')
        
        self.stdout.write(self.style.SUCCESS('Cleanup completed successfully!'))

    def generate_report(self):
        """Generate system status report"""
        self.stdout.write('Generating system status report...')
        self.stdout.write('-' * 50)
        
        # Contact Inquiries Statistics
        total_inquiries = ContactInquiry.objects.count()
        new_inquiries = ContactInquiry.objects.filter(status='new').count()
        in_progress_inquiries = ContactInquiry.objects.filter(status='in_progress').count()
        responded_inquiries = ContactInquiry.objects.filter(status='responded').count()
        closed_inquiries = ContactInquiry.objects.filter(status='closed').count()
        
        # Recent inquiries (last 7 days)
        week_ago = timezone.now() - timedelta(days=7)
        recent_inquiries = ContactInquiry.objects.filter(created_at__gte=week_ago).count()
        
        self.stdout.write('CONTACT INQUIRIES:')
        self.stdout.write(f'  Total: {total_inquiries}')
        self.stdout.write(f'  New: {new_inquiries}')
        self.stdout.write(f'  In Progress: {in_progress_inquiries}')
        self.stdout.write(f'  Responded: {responded_inquiries}')
        self.stdout.write(f'  Closed: {closed_inquiries}')
        self.stdout.write(f'  Recent (7 days): {recent_inquiries}')
        self.stdout.write('')
        
        # High priority inquiries that need attention
        urgent_inquiries = ContactInquiry.objects.filter(
            priority__in=['high', 'urgent'],
            status__in=['new', 'in_progress']
        ).count()
        
        if urgent_inquiries > 0:
            self.stdout.write(self.style.WARNING(f'ATTENTION: {urgent_inquiries} high/urgent priority inquiries need attention!'))
            self.stdout.write('')
        
        # Project Statistics
        total_projects = Project.objects.count()
        completed_projects = Project.objects.filter(status='completed').count()
        active_projects = Project.objects.filter(status='in_progress').count()
        
        self.stdout.write('PROJECTS:')
        self.stdout.write(f'  Total: {total_projects}')
        self.stdout.write(f'  Completed: {completed_projects}')
        self.stdout.write(f'  Active: {active_projects}')
        self.stdout.write('')
        
        # Testimonials Statistics
        total_testimonials = Testimonial.objects.count()
        approved_testimonials = Testimonial.objects.filter(approved=True).count()
        pending_testimonials = Testimonial.objects.filter(approved=False).count()
        featured_testimonials = Testimonial.objects.filter(is_featured=True, approved=True).count()
        
        self.stdout.write('TESTIMONIALS:')
        self.stdout.write(f'  Total: {total_testimonials}')
        self.stdout.write(f'  Approved: {approved_testimonials}')
        self.stdout.write(f'  Pending Review: {pending_testimonials}')
        self.stdout.write(f'  Featured: {featured_testimonials}')
        self.stdout.write('')
        
        # Subscription Statistics (if any)
        active_subscriptions = Subscription.objects.filter(status='active').count()
        total_subscriptions = Subscription.objects.count()
        
        self.stdout.write('SUBSCRIPTIONS:')
        self.stdout.write(f'  Total: {total_subscriptions}')
        self.stdout.write(f'  Active: {active_subscriptions}')
        self.stdout.write('')
        
        # System Health Checks
        self.stdout.write('SYSTEM HEALTH:')
        
        # Check for inquiries without follow-up dates
        inquiries_without_followup = ContactInquiry.objects.filter(
            status__in=['new', 'in_progress'],
            follow_up_date__isnull=True
        ).count()
        
        if inquiries_without_followup > 0:
            self.stdout.write(self.style.WARNING(f'  {inquiries_without_followup} active inquiries without follow-up dates'))
        else:
            self.stdout.write(self.style.SUCCESS('  All active inquiries have follow-up dates'))
        
        # Check for old unresponded inquiries
        week_ago = timezone.now() - timedelta(days=7)
        old_unresponded = ContactInquiry.objects.filter(
            status='new',
            created_at__lt=week_ago
        ).count()
        
        if old_unresponded > 0:
            self.stdout.write(self.style.WARNING(f'  {old_unresponded} inquiries older than 7 days still marked as "new"'))
        else:
            self.stdout.write(self.style.SUCCESS('  No old unresponded inquiries'))
        
        self.stdout.write('-' * 50)
        self.stdout.write(self.style.SUCCESS('Report generated successfully!'))