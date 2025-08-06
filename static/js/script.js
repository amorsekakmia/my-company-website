// Function to update particles color based on theme
// This function re-initializes particles.js to apply theme-specific colors and opacities.
// Destroying and re-creating the instance ensures changes are applied cleanly.
function updateParticlesColor(theme) {
    const particlesConfig = {
        "particles": {
            "number": { "value": 60, "density": { "enable": true, "value_area": 800 } },
            "color": { "value": "#d16563" }, /* Always use accent color as per user request */
            "shape": { "type": "circle" },
            "opacity": { "value": 0.3, "random": true },
            "size": { "value": 2, "random": true },
            "line_linked": { "enable": true, "distance": 150, "color": "#d16563", "opacity": 0.2, "width": 1 }, /* Always use accent color */
            "move": { "enable": true, "speed": 1, "direction": "none", "random": false, "straight": false, "out_mode": "out" }
        },
        "interactivity": { 
            "detect_on": "canvas", 
            "events": { 
                "onhover": { "enable": true, "mode": "grab" }, 
                "onclick": { "enable": false } 
            },
            "modes": {
                "grab": { "distance": 140, "line_linked": { "opacity": 0.4 } }
            }
        },
        "retina_detect": true
    };

    // Destroy existing particles instance if it exists to prevent multiple instances running
    if (window.particlesJS && window.pJSDom && window.pJSDom[0]) {
        window.pJSDom[0].pJS.fn.vendors.destroypJS();
        window.pJSDom = []; // Clear the reference
    }
    particlesJS("particles-js", particlesConfig);
}

// Stripe Payment Functionality
// This section handles Stripe payment integration. For production, ensure API keys are securely managed
// (e.g., environment variables) and not hardcoded.
const stripe = Stripe('pk_test_51Rso7lC9W9bNbFJZDDcaOxiwrktqWP7ud9mPC5AvBXQKVLmtLJupd1xEQARBAEYMh2LWGAjOvj2KIHPrc4yc3CyS00qxM9ZRz1'); // Your actual Stripe publishable key
let elements;
let paymentElement;

// Initializes the Stripe Payment Element
async function initializePayment() {
    const response = await fetch('/payments/create-payment-intent/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            // CSRF token is crucial for Django forms and security
            'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]')?.value || '',
        },
        body: JSON.stringify({
            amount: 50000, // $500.00 in cents
            service_type: 'consultation'
        })
    });

    const { client_secret } = await response.json();
    
    elements = stripe.elements({
        clientSecret: client_secret,
        appearance: {
            theme: 'night',
            variables: {
                colorPrimary: '#d16563',
                colorBackground: '#1e293b',
                colorText: '#f8fafc',
                borderRadius: '8px',
            }
        }
    });

    paymentElement = elements.create('payment');
    paymentElement.mount('#payment-element');
}

// Handles the submission of the payment form
async function handleSubmit() {
    const { error } = await stripe.confirmPayment({
        elements,
        confirmParams: {
            return_url: window.location.origin + '/payments/payment-success/',
        },
    });

    if (error) {
        const messageContainer = document.querySelector('#payment-messages');
        messageContainer.textContent = error.message;
        messageContainer.className = 'mt-4 text-center text-red-400';
    }
}

// Event listeners are set up after the DOM is fully loaded for reliability
document.addEventListener('DOMContentLoaded', function() {
    // Cache DOM elements for better performance
    const payButton = document.getElementById('pay-consultation');
    const paymentContainer = document.getElementById('payment-form-container');
    const submitButton = document.getElementById('submit-payment');
    const cancelButton = document.getElementById('cancel-payment');

    if (payButton) {
        payButton.addEventListener('click', async function() {
            paymentContainer.classList.remove('hidden');
            this.disabled = true;
            this.textContent = 'Initializing Payment...';
            
            await initializePayment();
            
            this.textContent = 'Payment Initialized';
            this.classList.add('opacity-50');
        });
    }

    if (submitButton) {
        submitButton.addEventListener('click', async function(e) {
            e.preventDefault(); // Prevent default form submission
            
            const buttonText = document.getElementById('button-text');
            const spinner = document.getElementById('spinner');
            
            if (buttonText) buttonText.classList.add('hidden');
            if (spinner) spinner.classList.remove('hidden');
            this.disabled = true;

            await handleSubmit();
            
            if (buttonText) buttonText.classList.remove('hidden');
            if (spinner) spinner.classList.add('hidden');
            this.disabled = false;
        });
    }

    if (cancelButton) {
        cancelButton.addEventListener('click', function() {
            paymentContainer.classList.add('hidden');
            const payButton = document.getElementById('pay-consultation');
            if (payButton) {
                payButton.disabled = false;
                payButton.textContent = 'Pay for Consultation - $500';
                payButton.classList.remove('opacity-50');
            }
        });
    }
});

// User dropdown functionality
function toggleDropdown() {
    const dropdown = document.getElementById('dropdownMenu');
    if (dropdown) dropdown.classList.toggle('hidden');
}

// Close dropdown when clicking outside. Uses event delegation for efficiency.
document.addEventListener('click', function(event) {
    const userDropdown = document.getElementById('userDropdown');
    const dropdownMenu = document.getElementById('dropdownMenu');
    
    if (userDropdown && dropdownMenu && !userDropdown.contains(event.target)) {
        dropdownMenu.classList.add('hidden');
    }
});

// Prevent dropdown from closing when clicking inside it
document.addEventListener('DOMContentLoaded', function() {
    const dropdownMenu = document.getElementById('dropdownMenu');
    if (dropdownMenu) {
        dropdownMenu.addEventListener('click', function(event) {
            event.stopPropagation();
        });
    }
});

// Accessibility: Keyboard navigation for dropdowns
document.addEventListener('keydown', function(e) {
    // Open dropdown with Enter or Space
    const dropdownTrigger = document.querySelector('[aria-controls="dropdownMenu"]');
    if ((e.key === 'Enter' || e.key === ' ') && document.activeElement === dropdownTrigger) {
        e.preventDefault();
        toggleDropdown();
    }
    // Close dropdown with Escape
    const dropdownMenu = document.getElementById('dropdownMenu');
    if (e.key === 'Escape') {
        if (dropdownMenu && !dropdownMenu.classList.contains('hidden')) {
            dropdownMenu.classList.add('hidden');
            if (dropdownTrigger) dropdownTrigger.focus();
        }
    }
});

// Theme Toggle Logic
// Caching DOM elements for repeated access
const themeToggleBtn = document.getElementById('theme-toggle');
const htmlElement = document.documentElement;
const moonIcon = document.getElementById('moon-icon');
const sunIcon = document.getElementById('sun-icon');

// Check for saved theme in localStorage on page load
const currentTheme = localStorage.getItem('theme');
if (currentTheme === 'light') {
    htmlElement.classList.remove('dark');
    htmlElement.classList.add('light');
    if (moonIcon) moonIcon.classList.add('hidden');
    if (sunIcon) sunIcon.classList.remove('hidden');
} else {
    htmlElement.classList.remove('light');
    htmlElement.classList.add('dark');
    if (moonIcon) moonIcon.classList.remove('hidden');
    if (sunIcon) sunIcon.classList.add('hidden');
}

// Initial particles setup based on current theme
updateParticlesColor(currentTheme || 'dark'); // Default to dark if no theme is saved

themeToggleBtn.addEventListener('click', () => {
    if (htmlElement.classList.contains('dark')) {
        htmlElement.classList.remove('dark');
        htmlElement.classList.add('light');
        localStorage.setItem('theme', 'light');
        if (moonIcon) moonIcon.classList.add('hidden');
        if (sunIcon) sunIcon.classList.remove('hidden');
        updateParticlesColor('light');
    } else {
        htmlElement.classList.remove('light');
        htmlElement.classList.add('dark');
        localStorage.setItem('theme', 'dark');
        if (moonIcon) moonIcon.classList.remove('hidden');
        if (sunIcon) sunIcon.classList.add('hidden');
        updateParticlesColor('dark');
    }
});

// Language Toggle Logic
// Caching DOM elements for repeated access
const langToggleBtn = document.getElementById('lang-toggle');
const currentLangText = document.getElementById('current-lang-text');

// Centralized translation data for easy management and updates
const translations = {
    en: {
        services: "Services",
        networking: "Networking",
        cyber_security: "Cyber Security",
        home_cinema: "Home Cinema",
        smart_automation: "Smart Automation",
        annual_maintenance: "Annual Maintenance",
        products: "Products",
        projects: "Projects",
        contact_us: "Contact Us",
        login: "Login",
        signup: "Sign Up",
        copyright: "&copy; 2025 Charm Technology. All Rights Reserved.",
        services_footer: "Services",
        projects_footer: "Projects",
        contact_footer: "Contact",
        hero_headline: "Engineering Your Digital World",
        hero_description: "From robust networking and impenetrable security to immersive home entertainment, we provide bespoke technology solutions that power your life and business.",
        get_free_quote: "Get a Free Quote",
        our_core_services: "Our Core Services",
        networking_title: "Networking",
        networking_description: "High-speed, reliable network infrastructure.",
        cyber_security_title: "Cyber Security",
        cyber_security_description: "Protecting your digital assets with cutting-edge protocols.",
        home_cinema_title: "Home Cinema",
        home_cinema_description: "Bespoke audio-visual solutions for cinematic experiences.",
        annual_maintenance_title: "Annual Maintenance",
        annual_maintenance_description: "Comprehensive yearly service packages to keep your systems running perfectly.",
        companies_we_work_with: "Companies We Work With",
        companies_description: "Trusted by leading organizations and businesses across various industries",
        our_track_record: "Our Track Record",
        years_experience_value: "15+",
        years_experience_label: "Years Experience",
        projects_completed_value: "500+",
        projects_completed_label: "Projects Completed",
        client_satisfaction_value: "98%",
        client_satisfaction_label: "Client Satisfaction",
        support_available_value: "24/7",
        support_available_label: "Support Available",
        what_clients_say: "What Our Clients Say",
        testimonials_description: "Hear from satisfied customers who trust us with their technology infrastructure",
        testimonial_john_davis_quote: "\"Exceptional service and technical expertise. They transformed our office network infrastructure and provided seamless smart automation solutions.\"",
        testimonial_john_davis_name: "John Davis",
        testimonial_john_davis_role: "CEO, TechCorp",
        testimonial_sarah_miller_quote: "\"Outstanding home cinema installation. The audio-visual quality is incredible and the smart automation works flawlessly.\"",
        testimonial_sarah_miller_name: "Sarah Miller",
        testimonial_sarah_miller_role: "Homeowner",
        testimonial_michael_rodriguez_quote: "\"Professional cybersecurity implementation that gave us peace of mind. Their ongoing support is fantastic.\"",
        testimonial_michael_rodriguez_name: "Michael Rodriguez",
        testimonial_michael_rodriguez_role: "IT Director, SecureFinance",
        meet_our_experts: "Meet Our Experts",
        experts_description: "Our certified professionals bring decades of combined experience in technology solutions",
        michael_johnson_name: "Michael Johnson",
        michael_johnson_role: "Senior Network Engineer",
        michael_johnson_description: "15+ years in enterprise networking and infrastructure design.",
        sarah_evans_name: "Sarah Evans",
        sarah_evans_role: "Cybersecurity Specialist",
        sarah_evans_description: "Expert in threat detection and enterprise security solutions.",
        david_wilson_name: "David Wilson",
        david_wilson_role: "AV Systems Designer",
        david_wilson_description: "Specialist in home cinema and commercial audio-visual systems.",
        lisa_thompson_name: "Lisa Thompson",
        lisa_thompson_role: "Smart Home Automation Lead",
        lisa_thompson_description: "Pioneer in intelligent building systems and IoT integration.",
        recent_projects: "Recent Projects",
        recent_projects_description: "Showcasing our latest technology implementations and successful installations",
        project_corporate_network_title: "Corporate Network Overhaul",
        project_corporate_network_description: "Complete network infrastructure upgrade for a 500-employee financial services company.",
        project_corporate_network_tags: "Networking • Security",
        view_details: "View Details",
        project_home_cinema_title: "Luxury Home Cinema",
        project_home_cinema_description: "Premium 12-seat home theater with 4K projection and Dolby Atmos surround sound.",
        project_home_cinema_tags: "Home Cinema • Automation",
        view_details_2: "View Details",
        project_enterprise_security_title: "Enterprise Security System",
        project_enterprise_security_description: "Multi-layered cybersecurity implementation for healthcare organization with 1000+ users.",
        project_enterprise_security_tags: "Cyber Security • Monitoring",
        view_details_3: "View Details",
        faq_title: "Frequently Asked Questions",
        faq_description: "Get answers to common questions about our services and processes",
        faq_q1: "What types of projects do you handle?",
        faq_a1: "We specialize in networking infrastructure, cybersecurity implementations, home cinema installations, and smart automation systems for both residential and commercial clients.",
        faq_q2: "How long does a typical installation take?",
        faq_a2: "Project timelines vary based on scope and complexity. Simple installations may take 1-2 days, while comprehensive enterprise solutions can take several weeks. We provide detailed timelines during consultation.",
        faq_q3: "Do you provide ongoing support?",
        faq_a3: "Yes, we offer 24/7 monitoring and support services. All installations come with comprehensive warranties, and we provide regular maintenance to ensure optimal performance.",
        faq_q4: "What is your service area?",
        faq_a4: "We primarily serve London, UK and surrounding areas. For larger enterprise projects, we can extend our services to other regions. Contact us to discuss your specific location requirements.",
        get_started_today: "Get Started Today",
        contact_description: "Ready to transform your technology infrastructure? Contact us for a free consultation and quote.",
        first_name_label: "First Name",
        last_name_label: "Last Name",
        email_label: "Email",
        phone_label: "Phone",
        project_type_label: "Project Type",
        select_service_option: "Select a service",
        networking_option: "Networking",
        cyber_security_option: "Cyber Security",
        home_cinema_option: "Home Cinema",
        smart_automation_option: "Smart Automation",
        multiple_services_option: "Multiple Services",
        message_label: "Message",
        message_placeholder: "Tell us about your project requirements...",
        send_message_button: "Send Message",
        contact_information_title: "Contact Information",
        phone_contact_label: "Phone",
        phone_contact_value: "+1 (555) 123-4567",
        email_contact_label: "Email",
        email_contact_value: "contact@yourcompany.com",
        location_contact_label: "Location",
        location_contact_value: "London, UK & Surrounding Areas",
        business_hours_title: "Business Hours",
        monday_friday: "Monday - Friday",
        monday_friday_hours: "9:00 AM - 6:00 PM",
        saturday: "Saturday",
        saturday_hours: "10:00 AM - 4:00 PM",
        sunday: "Sunday",
        sunday_hours: "Emergency Support Only",
        search: "Search",
        close_menu: "Close Menu",
        live_chat: "Live Chat",
        notifications_title: "Notifications",
        notification_1: "New system update available!",
        notification_2: "Your network scan completed successfully.",
        notification_3: "You have a new message from support.",
        close_button: "Close",
        live_chat_title: "Live Chat Support",
        chat_placeholder: "Type your message...",
        send_button: "Send",
        close_chat: "Close Chat"
    },
    ar: {
        services: "الخدمات",
        networking: "الشبكات",
        cyber_security: "الأمن السيبراني",
        home_cinema: "السينما المنزلية",
        smart_automation: "التشغيل الآلي الذكي",
        annual_maintenance: "الصيانة السنوية",
        products: "المنتجات",
        projects: "المشاريع",
        contact_us: "اتصل بنا",
        login: "تسجيل الدخول",
        signup: "التسجيل",
        copyright: "&copy; 2025 تشارم تكنولوجي. جميع الحقوق محفوظة.",
        services_footer: "الخدمات",
        projects_footer: "المشاريع",
        contact_footer: "اتصال",
        hero_headline: "هندسة عالمك الرقمي",
        hero_description: "من الشبكات القوية والأمن المنيع إلى الترفيه المنزلي الغامر، نقدم حلولًا تقنية مخصصة تدعم حياتك وعملك.",
        get_free_quote: "احصل على عرض سعر مجاني",
        our_core_services: "خدماتنا الأساسية",
        networking_title: "الشبكات",
        networking_description: "بنية تحتية للشبكات عالية السرعة وموثوقة.",
        cyber_security_title: "الأمن السيبراني",
        cyber_security_description: "حماية أصولك الرقمية بأحدث البروتوكولات.",
        home_cinema_title: "السينما المنزلية",
        home_cinema_description: "حلول صوتية ومرئية مخصصة لتجارب سينمائية.",
        annual_maintenance: "الصيانة السنوية",
        annual_maintenance_description: "باقات خدمة سنوية شاملة للحفاظ على أنظمتك تعمل بشكل مثالي.",
        companies_we_work_with: "الشركات التي نعمل معها",
        companies_description: "موثوقون من قبل المنظمات والشركات الرائدة في مختلف الصناعات",
        our_track_record: "سجلنا الحافل",
        years_experience_value: "+15",
        years_experience_label: "سنوات الخبرة",
        projects_completed_value: "+500",
        projects_completed_label: "المشاريع المنجزة",
        client_satisfaction_value: "%98",
        client_satisfaction_label: "رضا العملاء",
        support_available_value: "24/7",
        support_available_label: "الدعم متاح",
        what_clients_say: "ماذا يقول عملاؤنا",
        testimonials_description: "استمع إلى آراء العملاء الراضين الذين يثقون بنا في بنيتهم التحتية التقنية",
        testimonial_john_davis_quote: "خدمة وخبرة فنية استثنائية. لقد قاموا بتحويل البنية التحتية لشبكة مكتبنا وقدموا حلول أتمتة ذكية سلسة.",
        testimonial_john_davis_name: "جون ديفيس",
        testimonial_john_davis_role: "الرئيس التنفيذي، تيك كورب",
        testimonial_sarah_miller_quote: "تركيب سينما منزلية رائع. جودة الصوت والصورة لا تصدق والأتمتة الذكية تعمل بسلاسة.",
        testimonial_sarah_miller_name: "سارة ميلر",
        testimonial_sarah_miller_role: "صاحبة منزل",
        testimonial_michael_rodriguez_quote: "تطبيق احترافي للأمن السيبراني منحنا راحة البال. دعمهم المستمر رائع.",
        testimonial_michael_rodriguez_name: "مايكل رودريغيز",
        testimonial_michael_rodriguez_role: "مدير تكنولوجيا المعلومات، سكيور فاينانس",
        meet_our_experts: "قابل خبرائنا",
        experts_description: "يقدم خبراؤنا المعتمدون عقودًا من الخبرة المشتركة في حلول التكنولوجيا",
        michael_johnson_name: "مايكل جونسون",
        michael_johnson_role: "مهندس شبكات أول",
        michael_johnson_description: "أكثر من 15 عامًا في شبكات المؤسسات وتصميم البنية التحتية.",
        sarah_evans_name: "سارة إيفانز",
        sarah_evans_role: "أخصائية أمن سيبراني",
        sarah_evans_description: "خبيرة في الكشف عن التهديدات وحلول أمن المؤسسات.",
        david_wilson_name: "ديفيد ويلسون",
        david_wilson_role: "مصمم أنظمة سمعية بصرية",
        david_wilson_description: "متخصص في أنظمة السينما المنزلية والأنظمة السمعية البصرية التجارية.",
        lisa_thompson_name: "ليزا طومسون",
        lisa_thompson_role: "رئيسة قسم أتمتة المنازل الذكية",
        lisa_thompson_description: "رائدة في أنظمة المباني الذكية وتكامل إنترنت الأشياء.",
        recent_projects: "المشاريع الأخيرة",
        recent_projects_description: "عرض أحدث تطبيقاتنا التقنية وتركيباتنا الناجحة",
        project_corporate_network_title: "تجديد شبكة الشركات",
        project_corporate_network_description: "ترقية شاملة للبنية التحتية للشبكة لشركة خدمات مالية تضم 500 موظف.",
        project_corporate_network_tags: "الشبكات • الأمن",
        view_details: "عرض التفاصيل",
        project_home_cinema_title: "سينما منزلية فاخرة",
        project_home_cinema_description: "مسرح منزلي فاخر يتسع لـ 12 مقعدًا مع عرض بدقة 4K وصوت محيطي Dolby Atmos.",
        project_home_cinema_tags: "السينما المنزلية • الأتمتة",
        view_details_2: "عرض التفاصيل",
        project_enterprise_security_title: "نظام أمن المؤسسات",
        project_enterprise_security_description: "تطبيق أمن سيبراني متعدد الطبقات لمؤسسة رعاية صحية تضم أكثر من 1000 مستخدم.",
        project_enterprise_security_tags: "الأمن السيبراني • المراقبة",
        view_details_3: "عرض التفاصيل",
        faq_title: "الأسئلة المتكررة",
        faq_description: "احصل على إجابات للأسئلة الشائعة حول خدماتنا وعملياتنا",
        faq_q1: "ما أنواع المشاريع التي تتعاملون معها؟",
        faq_a1: "نحن متخصصون في البنية التحتية للشبكات، وتطبيقات الأمن السيبراني، وتركيبات السينما المنزلية، وأنظمة التشغيل الآلي الذكية لكل من العملاء السكنيين والتجاريين.",
        faq_q2: "كم يستغرق التركيب النموذجي؟",
        faq_a2: "تختلف الجداول الزمنية للمشاريع بناءً على النطاق والتعقيد. قد تستغرق التركيبات البسيطة من يوم إلى يومين، بينما قد تستغرق حلول المؤسسات الشاملة عدة أسابيع. نقدم جداول زمنية مفصلة أثناء الاستشارة.",
        faq_q3: "هل تقدمون دعمًا مستمرًا؟",
        faq_a3: "نعم، نقدم خدمات مراقبة ودعم على مدار الساعة طوال أيام الأسبوع. تأتي جميع التركيبات بضمانات شاملة، ونقدم صيانة دورية لضمان الأداء الأمثل.",
        faq_q4: "ما هي منطقة خدمتكم؟",
        faq_a4: "نحن نخدم بشكل أساسي لندن، المملكة المتحدة والمناطق المحيطة بها. بالنسبة لمشاريع المؤسسات الكبيرة، يمكننا توسيع خدماتنا إلى مناطق أخرى. اتصل بنا لمناقشة متطلبات موقعك المحددة.",
        get_started_today: "ابدأ اليوم",
        contact_description: "Ready to transform your technology infrastructure? Contact us for a free consultation and quote.",
        first_name_label: "First Name",
        last_name_label: "Last Name",
        email_label: "Email",
        phone_label: "Phone",
        project_type_label: "Project Type",
        select_service_option: "Select a service",
        networking_option: "Networking",
        cyber_security_option: "Cyber Security",
        home_cinema_option: "Home Cinema",
        smart_automation_option: "Smart Automation",
        multiple_services_option: "Multiple Services",
        message_label: "Message",
        message_placeholder: "Tell us about your project requirements...",
        send_message_button: "Send Message",
        contact_information_title: "Contact Information",
        phone_contact_label: "Phone",
        phone_contact_value: "+1 (555) 123-4567",
        email_contact_label: "Email",
        email_contact_value: "contact@yourcompany.com",
        location_contact_label: "Location",
        location_contact_value: "London, UK & Surrounding Areas",
        business_hours_title: "Business Hours",
        monday_friday: "Monday - Friday",
        monday_friday_hours: "9:00 AM - 6:00 PM",
        saturday: "Saturday",
        saturday_hours: "10:00 AM - 4:00 PM",
        sunday: "Sunday",
        sunday_hours: "Emergency Support Only",
        search: "Search",
        close_menu: "Close Menu",
        live_chat: "Live Chat",
        notifications_title: "Notifications",
        notification_1: "New system update available!",
        notification_2: "Your network scan completed successfully.",
        notification_3: "You have a new message from support.",
        close_button: "Close",
        live_chat_title: "Live Chat Support",
        chat_placeholder: "Type your message...",
        send_button: "Send",
        close_chat: "Close Chat"
    }
};

function updateContent(lang) {
    // Iterates over all elements with 'data-key' attribute to update their content based on selected language.
    // This is an efficient way to handle multiple text updates.
    document.querySelectorAll('[data-key]').forEach(element => {
        const key = element.getAttribute('data-key');
        if (translations[lang] && translations[lang][key]) {
            element.innerHTML = translations[lang][key];
        }
    });
}

// Initialize language based on localStorage or default to English
let currentLang = localStorage.getItem('lang') || 'en';
document.documentElement.setAttribute('lang', currentLang);
document.documentElement.setAttribute('dir', currentLang === 'ar' ? 'rtl' : 'ltr');
if (currentLangText) currentLangText.textContent = currentLang.toUpperCase(); // Ensure element exists before accessing
updateContent(currentLang);

langToggleBtn.addEventListener('click', () => {
    currentLang = currentLang === 'en' ? 'ar' : 'en';
    localStorage.setItem('lang', currentLang);
    document.documentElement.setAttribute('lang', currentLang);
    document.documentElement.setAttribute('dir', currentLang === 'ar' ? 'rtl' : 'ltr');
    if (currentLangText) currentLangText.textContent = currentLang.toUpperCase(); // Ensure element exists before accessing
    updateContent(currentLang);
});

// Mobile Menu Logic
const mobileMenuToggle = document.getElementById('mobile-menu-toggle');
const mobileMenuOverlay = document.getElementById('mobile-menu-overlay');
const hamburgerIcon = document.getElementById('hamburger-icon');
const closeIcon = document.getElementById('close-icon');

function openMobileMenu() {
    mobileMenuOverlay.classList.remove('hidden');
    mobileMenuOverlay.classList.add('open');
    hamburgerIcon.classList.add('hidden');
    closeIcon.classList.remove('hidden');
    document.body.style.overflow = 'hidden'; // Prevent scrolling on body
}

function closeMobileMenu() {
    mobileMenuOverlay.classList.remove('open');
    mobileMenuOverlay.classList.add('hidden');
    hamburgerIcon.classList.remove('hidden');
    closeIcon.classList.add('hidden');
    document.body.style.overflow = ''; // Restore scrolling on body
}

if (mobileMenuToggle) {
    mobileMenuToggle.addEventListener('click', () => {
        if (mobileMenuOverlay.classList.contains('open')) {
            closeMobileMenu();
        } else {
            openMobileMenu();
        }
    });
}

// Close mobile menu when clicking outside it (or on a link inside it)
document.addEventListener('click', function(event) {
    if (mobileMenuOverlay && mobileMenuOverlay.classList.contains('open') &&
        !mobileMenuOverlay.contains(event.target) && !mobileMenuToggle.contains(event.target)) {
        closeMobileMenu();
    }
});

// Close mobile menu on Escape key
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && mobileMenuOverlay && mobileMenuOverlay.classList.contains('open')) {
        closeMobileMenu();
    }
});

// Notification Bell Logic
const notificationToggle = document.getElementById('notification-toggle');
const notificationModal = document.getElementById('notification-modal');
const closeNotificationModal = document.getElementById('close-notification-modal');
const notificationCount = document.getElementById('notification-count');

if (notificationToggle) {
    notificationToggle.addEventListener('click', () => {
        if (notificationModal) {
            notificationModal.classList.toggle('open');
            if (notificationModal.classList.contains('open')) {
                // Optionally clear notification count when opened
                if (notificationCount) notificationCount.classList.add('hidden');
            }
        }
    });
}

if (closeNotificationModal) {
    closeNotificationModal.addEventListener('click', () => {
        if (notificationModal) {
            notificationModal.classList.remove('open');
        }
    });
}

// Close notification modal when clicking outside
document.addEventListener('click', function(event) {
    if (notificationModal && notificationModal.classList.contains('open') &&
        !notificationModal.contains(event.target) && !notificationToggle.contains(event.target)) {
        notificationModal.classList.remove('open');
    }
});

// Close notification modal on Escape key
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && notificationModal && notificationModal.classList.contains('open')) {
        notificationModal.classList.remove('open');
    }
});

// Floating Live Chat Button and Modal Logic
const floatingChatButton = document.getElementById('floating-chat-button');
const liveChatModal = document.getElementById('live-chat-modal');
const closeLiveChatModal = document.getElementById('close-live-chat-modal');
const chatInput = document.getElementById('chat-input');
const chatSendButton = document.getElementById('chat-send-button');
const chatMessagesContainer = document.getElementById('chat-messages');

function openLiveChat() {
    if (liveChatModal) {
        liveChatModal.classList.remove('hidden');
        liveChatModal.classList.add('open');
        document.body.style.overflow = 'hidden'; // Prevent scrolling on body
    }
}

function closeLiveChat() {
    if (liveChatModal) {
        liveChatModal.classList.remove('open');
        liveChatModal.classList.add('hidden');
        document.body.style.overflow = ''; // Restore scrolling on body
    }
}

if (floatingChatButton) {
    floatingChatButton.addEventListener('click', openLiveChat);
}

if (closeLiveChatModal) {
    closeLiveChatModal.addEventListener('click', closeLiveChat);
}

// Close live chat modal when clicking outside
document.addEventListener('click', function(event) {
    if (liveChatModal && liveChatModal.classList.contains('open') &&
        !liveChatModal.contains(event.target) && !floatingChatButton.contains(event.target)) {
        closeLiveChat();
    }
});

// Close live chat modal on Escape key
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && liveChatModal && liveChatModal.classList.contains('open')) {
        closeLiveChat();
    }
});

// Simple chat message sending (for demonstration)
if (chatSendButton && chatInput && chatMessagesContainer) {
    chatSendButton.addEventListener('click', () => {
        const message = chatInput.value.trim();
        if (message) {
            const newMessage = document.createElement('p');
            // Add a class to distinguish user messages
            newMessage.classList.add('chat-message-user');
            newMessage.textContent = message;
            chatMessagesContainer.appendChild(newMessage);
            chatInput.value = '';
            chatMessagesContainer.scrollTop = chatMessagesContainer.scrollHeight; // Scroll to bottom
        }
    });

    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            chatSendButton.click();
        }
    });
}

// Search Toggle Logic (Placeholder for future search functionality)
const searchToggleBtn = document.getElementById('search-toggle');
if (searchToggleBtn) {
    searchToggleBtn.addEventListener('click', () => {
        // This is where you would implement search bar visibility or a search modal
        console.log('Search button clicked!');
        // Example: showNotification('Search functionality coming soon!', 'info');
    });
}
