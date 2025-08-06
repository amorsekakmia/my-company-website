from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from pages.models import Service, TeamMember, Project, Testimonial, ContactInquiry, FAQ
from payments.models import MaintenancePackage


class Command(BaseCommand):
    help = 'Populate the database with sample data for the Charm Technology website'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before populating',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            Service.objects.all().delete()
            TeamMember.objects.all().delete()
            Project.objects.all().delete()
            Testimonial.objects.all().delete()
            ContactInquiry.objects.all().delete()
            FAQ.objects.all().delete()
            MaintenancePackage.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Existing data cleared.'))

        self.stdout.write('Creating sample data...')

        # Create Services
        services_data = [
            {
                'name': 'Network Infrastructure',
                'slug': 'network-infrastructure',
                'category': 'networking',
                'description': 'Complete network design and implementation for businesses and homes. Including structured cabling, switches, routers, and wireless systems.',
                'short_description': 'High-speed, reliable network infrastructure.',
                'is_featured': True,
                'price_range': '$2,000 - $15,000',
            },
            {
                'name': 'Cybersecurity Solutions',
                'slug': 'cybersecurity-solutions',
                'category': 'cybersecurity',
                'description': 'Comprehensive security solutions including firewalls, endpoint protection, network monitoring, and security audits.',
                'short_description': 'Protecting your digital assets with cutting-edge protocols.',
                'is_featured': True,
                'price_range': '$1,500 - $10,000',
            },
            {
                'name': 'Home Cinema Systems',
                'slug': 'home-cinema-systems',
                'category': 'home_cinema',
                'description': 'Premium home theater installations with 4K projection, surround sound, and smart automation integration.',
                'short_description': 'Bespoke audio-visual solutions for cinematic experiences.',
                'is_featured': True,
                'price_range': '$5,000 - $50,000',
            },
            {
                'name': 'Smart Home Automation',
                'slug': 'smart-home-automation',
                'category': 'smart_automation',
                'description': 'Intelligent building systems including lighting control, climate management, and integrated IoT solutions.',
                'short_description': 'Automated systems for modern living.',
                'is_featured': True,
                'price_range': '$3,000 - $25,000',
            },
            {
                'name': 'Annual Maintenance Plans',
                'slug': 'annual-maintenance-plans',
                'category': 'annual_maintenance',
                'description': 'Comprehensive yearly service packages to keep your systems running perfectly with regular updates and support.',
                'short_description': 'Comprehensive yearly service packages to keep your systems running perfectly.',
                'is_featured': True,
                'price_range': '$500 - $5,000/year',
            },
        ]

        for service_data in services_data:
            service, created = Service.objects.get_or_create(
                slug=service_data['slug'],
                defaults=service_data
            )
            if created:
                self.stdout.write(f'Created service: {service.name}')

        # Create Team Members
        team_data = [
            {
                'name': 'Michael Johnson',
                'position': 'Senior Network Engineer',
                'bio': '15+ years in enterprise networking and infrastructure design.',
                'email': 'michael@charmtech.com',
                'specializations': 'Enterprise networking, Cisco systems, network security',
                'years_experience': 15,
                'certifications': 'CCNP, CISSP, CompTIA Network+',
                'display_order': 1,
            },
            {
                'name': 'Sarah Evans',
                'position': 'Cybersecurity Specialist',
                'bio': 'Expert in threat detection and enterprise security solutions.',
                'email': 'sarah@charmtech.com',
                'specializations': 'Cybersecurity, threat analysis, compliance',
                'years_experience': 12,
                'certifications': 'CISSP, CEH, CISM',
                'display_order': 2,
            },
            {
                'name': 'David Wilson',
                'position': 'AV Systems Designer',
                'bio': 'Specialist in home cinema and commercial audio-visual systems.',
                'email': 'david@charmtech.com',
                'specializations': 'Home theater, commercial AV, system integration',
                'years_experience': 10,
                'certifications': 'CTS, CTS-I, THX Certified',
                'display_order': 3,
            },
            {
                'name': 'Lisa Thompson',
                'position': 'Smart Home Automation Lead',
                'bio': 'Pioneer in intelligent building systems and IoT integration.',
                'email': 'lisa@charmtech.com',
                'specializations': 'Smart automation, IoT, building management systems',
                'years_experience': 8,
                'certifications': 'Control4 Certified, KNX Certified, IoT Professional',
                'display_order': 4,
            },
        ]

        for member_data in team_data:
            member, created = TeamMember.objects.get_or_create(
                email=member_data['email'],
                defaults=member_data
            )
            if created:
                self.stdout.write(f'Created team member: {member.name}')

        # Create Projects
        projects_data = [
            {
                'title': 'Corporate Network Overhaul',
                'slug': 'corporate-network-overhaul',
                'description': 'Complete network infrastructure upgrade for a 500-employee financial services company including new switches, routers, security appliances, and wireless systems.',
                'short_description': 'Complete network infrastructure upgrade for a 500-employee financial services company.',
                'client_name': 'SecureFinance Corp',
                'project_type': 'Networking • Security',
                'technologies_used': 'Cisco Catalyst switches, Fortinet firewalls, Ubiquiti wireless, structured cabling',
                'project_value': 125000.00,
                'start_date': timezone.now().date() - timedelta(days=120),
                'completion_date': timezone.now().date() - timedelta(days=30),
                'is_featured': True,
            },
            {
                'title': 'Luxury Home Cinema',
                'slug': 'luxury-home-cinema',
                'description': 'Premium 12-seat home theater with 4K projection, Dolby Atmos surround sound, and complete smart home integration.',
                'short_description': 'Premium 12-seat home theater with 4K projection and Dolby Atmos surround sound.',
                'client_name': 'Private Residence',
                'project_type': 'Home Cinema • Automation',
                'technologies_used': 'Sony 4K projector, KEF speakers, Control4 automation, acoustic treatments',
                'project_value': 85000.00,
                'start_date': timezone.now().date() - timedelta(days=90),
                'completion_date': timezone.now().date() - timedelta(days=15),
                'is_featured': True,
            },
            {
                'title': 'Enterprise Security System',
                'slug': 'enterprise-security-system',
                'description': 'Multi-layered cybersecurity implementation for healthcare organization with 1000+ users including endpoint protection and compliance monitoring.',
                'short_description': 'Multi-layered cybersecurity implementation for healthcare organization with 1000+ users.',
                'client_name': 'HealthCare Plus',
                'project_type': 'Cyber Security • Monitoring',
                'technologies_used': 'CrowdStrike endpoint protection, Splunk SIEM, network segmentation, compliance tools',
                'project_value': 95000.00,
                'start_date': timezone.now().date() - timedelta(days=180),
                'completion_date': timezone.now().date() - timedelta(days=45),
                'is_featured': True,
            },
        ]

        for project_data in projects_data:
            project, created = Project.objects.get_or_create(
                slug=project_data['slug'],
                defaults=project_data
            )
            if created:
                self.stdout.write(f'Created project: {project.title}')

        # Create Testimonials
        testimonials_data = [
            {
                'client_name': 'John Davis',
                'client_position': 'CEO, TechCorp',
                'testimonial_text': 'Exceptional service and technical expertise. They transformed our office network infrastructure and provided seamless smart automation solutions.',
                'rating': 5,
                'client_initials': 'JD',
                'is_featured': True,
                'approved': True,
            },
            {
                'client_name': 'Sarah Miller',
                'client_position': 'Homeowner',
                'testimonial_text': 'Outstanding home cinema installation. The audio-visual quality is incredible and the smart automation works flawlessly.',
                'rating': 5,
                'client_initials': 'SM',
                'is_featured': True,
                'approved': True,
            },
            {
                'client_name': 'Michael Rodriguez',
                'client_position': 'IT Director, SecureFinance',
                'testimonial_text': 'Professional cybersecurity implementation that gave us peace of mind. Their ongoing support is fantastic.',
                'rating': 5,
                'client_initials': 'MR',
                'is_featured': True,
                'approved': True,
            },
            {
                'client_name': 'Emily Chen',
                'client_position': 'Operations Manager, TechStart',
                'testimonial_text': 'The network upgrade was completed on time and within budget. Our productivity has increased significantly.',
                'rating': 5,
                'client_initials': 'EC',
                'is_featured': False,
                'approved': True,
            },
        ]

        for testimonial_data in testimonials_data:
            testimonial, created = Testimonial.objects.get_or_create(
                client_name=testimonial_data['client_name'],
                defaults=testimonial_data
            )
            if created:
                self.stdout.write(f'Created testimonial from: {testimonial.client_name}')

        # Create FAQs
        faqs_data = [
            {
                'question': 'What types of projects do you handle?',
                'answer': 'We specialize in networking infrastructure, cybersecurity implementations, home cinema installations, and smart automation systems for both residential and commercial clients.',
                'category': 'general',
                'display_order': 1,
            },
            {
                'question': 'How long does a typical installation take?',
                'answer': 'Project timelines vary based on scope and complexity. Simple installations may take 1-2 days, while comprehensive enterprise solutions can take several weeks. We provide detailed timelines during consultation.',
                'category': 'general',
                'display_order': 2,
            },
            {
                'question': 'Do you provide ongoing support?',
                'answer': 'Yes, we offer 24/7 monitoring and support services. All installations come with comprehensive warranties, and we provide regular maintenance to ensure optimal performance.',
                'category': 'support',
                'display_order': 3,
            },
            {
                'question': 'What is your service area?',
                'answer': 'We primarily serve London, UK and surrounding areas. For larger enterprise projects, we can extend our services to other regions. Contact us to discuss your specific location requirements.',
                'category': 'general',
                'display_order': 4,
            },
        ]

        for faq_data in faqs_data:
            faq, created = FAQ.objects.get_or_create(
                question=faq_data['question'],
                defaults=faq_data
            )
            if created:
                self.stdout.write(f'Created FAQ: {faq.question[:50]}...')

        # Create Maintenance Packages
        packages_data = [
            {
                'name': 'Basic Maintenance',
                'package_type': 'basic',
                'description': 'Essential maintenance for small businesses and home users.',
                'features': '''• Quarterly system health checks
• Remote monitoring and alerts
• Software updates and patches
• Email support during business hours
• Basic network optimization''',
                'price_monthly': 99.00,
                'price_yearly': 999.00,
                'is_featured': False,
            },
            {
                'name': 'Standard Maintenance',
                'package_type': 'standard',
                'description': 'Comprehensive maintenance for growing businesses.',
                'features': '''• Monthly system health checks
• 24/7 remote monitoring and alerts
• Software updates and patches
• Phone and email support
• Network optimization and reporting
• Quarterly on-site visits
• Priority response for issues''',
                'price_monthly': 199.00,
                'price_yearly': 1999.00,
                'is_featured': True,
            },
            {
                'name': 'Premium Maintenance',
                'package_type': 'premium',
                'description': 'Premium maintenance for established businesses.',
                'features': '''• Bi-weekly system health checks
• 24/7 monitoring with instant alerts
• Proactive software and security updates
• Priority phone, email, and chat support
• Advanced network optimization
• Monthly on-site visits
• Emergency on-site response
• Detailed reporting and analytics''',
                'price_monthly': 399.00,
                'price_yearly': 3999.00,
                'is_featured': True,
            },
            {
                'name': 'Enterprise Maintenance',
                'package_type': 'enterprise',
                'description': 'Full-service maintenance for large organizations.',
                'features': '''• Weekly system health checks
• 24/7 dedicated monitoring team
• Real-time security and performance updates
• Dedicated account manager
• Custom network optimization
• Weekly on-site visits
• 2-hour emergency response guarantee
• Comprehensive reporting and compliance
• Staff training and consultation''',
                'price_monthly': 799.00,
                'price_yearly': 7999.00,
                'is_featured': False,
            },
        ]

        for package_data in packages_data:
            package, created = MaintenancePackage.objects.get_or_create(
                name=package_data['name'],
                defaults=package_data
            )
            if created:
                self.stdout.write(f'Created maintenance package: {package.name}')

        # Create sample contact inquiries
        inquiries_data = [
            {
                'first_name': 'Alice',
                'last_name': 'Johnson',
                'email': 'alice.johnson@example.com',
                'phone': '+44 20 1234 5678',
                'project_type': 'networking',
                'message': 'We need to upgrade our office network to support 50 employees. Looking for a complete solution with WiFi and security.',
                'status': 'new',
                'priority': 'medium',
            },
            {
                'first_name': 'Robert',
                'last_name': 'Smith',
                'email': 'robert.smith@example.com',
                'phone': '+44 20 9876 5432',
                'project_type': 'home_cinema',
                'message': 'Interested in a home cinema installation for our new house. Looking for a 10-person theater with the best audio-visual experience.',
                'status': 'in_progress',
                'priority': 'high',
            },
        ]

        for inquiry_data in inquiries_data:
            inquiry, created = ContactInquiry.objects.get_or_create(
                email=inquiry_data['email'],
                defaults=inquiry_data
            )
            if created:
                self.stdout.write(f'Created contact inquiry from: {inquiry.first_name} {inquiry.last_name}')

        self.stdout.write(self.style.SUCCESS('Sample data populated successfully!'))
        self.stdout.write(self.style.SUCCESS(f'Created:'))
        self.stdout.write(f'  - {Service.objects.count()} services')
        self.stdout.write(f'  - {TeamMember.objects.count()} team members')
        self.stdout.write(f'  - {Project.objects.count()} projects')
        self.stdout.write(f'  - {Testimonial.objects.count()} testimonials')
        self.stdout.write(f'  - {FAQ.objects.count()} FAQs')
        self.stdout.write(f'  - {MaintenancePackage.objects.count()} maintenance packages')
        self.stdout.write(f'  - {ContactInquiry.objects.count()} contact inquiries')