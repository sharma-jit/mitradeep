"""Mitradeep Technologies website. Run with: python app.py"""
import json
import os
import re
import secrets
import sqlite3
import time
from collections import OrderedDict, deque
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, quote, urlparse

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.trustedhost import TrustedHostMiddleware

ROOT = Path(__file__).resolve().parent
DB = Path(os.environ.get('MITRADEEP_DB', os.environ.get('QRODEEP_DB', ROOT / 'data' / 'enquiries.db')))
DB.parent.mkdir(parents=True, exist_ok=True)
SECURE = (
    os.environ.get('MITRADEEP_HTTPS') == '1'
    or os.environ.get('QRODEEP_HTTPS') == '1'
    or os.environ.get('RENDER') == 'true'
)
_raw_hosts = os.environ.get('MITRADEEP_ALLOWED_HOSTS', '127.0.0.1,localhost,testserver')
ALLOWED_HOSTS = [h.strip() for h in _raw_hosts.split(',') if h.strip()]
_render_host = os.environ.get('RENDER_EXTERNAL_HOSTNAME', '').strip()
if _render_host and _render_host not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(_render_host)

CONTACT_PHONE = '+91 88904 27707'
CONTACT_PHONE_URI = '+918890427707'
CONTACT_EMAIL = 'Sales@mitradeep.com'
WHATSAPP_NUMBER = '918890427707'
WHATSAPP_URL = (
    f"https://wa.me/{WHATSAPP_NUMBER}?text="
    + quote('Hi Mitradeep Technologies, I would like to enquire about your IT services and software solutions.')
)

def db_connect():
    conn = sqlite3.connect(DB, timeout=5.0)
    conn.execute('PRAGMA busy_timeout=5000')
    conn.execute('PRAGMA foreign_keys=ON')
    return conn

with closing(db_connect()) as conn, conn:
    conn.execute('PRAGMA journal_mode=WAL')
    conn.execute('''CREATE TABLE IF NOT EXISTS Contacts (
        Id INTEGER PRIMARY KEY AUTOINCREMENT, Name TEXT NOT NULL,
        Email TEXT NOT NULL, Company TEXT, Service TEXT NOT NULL,
        Message TEXT NOT NULL, CreatedUtc TEXT NOT NULL)''')

STATS = [
    ('12+', 'Ready software modules', 'White-label & customizable'),
    ('8', 'Core IT & cloud services', 'Web, apps, cloud & enterprise'),
    ('6-Step', 'Agile delivery process', 'From discovery to launch'),
    ('24/7', 'Support & maintenance', 'Dedicated technical help'),
]

TECH_STACK = [
    'Python & FastAPI',
    'React & Next.js',
    'Android & iOS',
    'AWS · Azure · GCP',
    'Salesforce',
    'ServiceNow',
    'AI & Automation',
    'Payment & Utility APIs',
]

SERVICES = [
    {
        'num': '01',
        'icon': 'globe',
        'color': 'blue',
        'title': 'Web Development',
        'desc': 'Dynamic business websites, corporate portals, and fast e-commerce stores engineered for mobile speed and conversion.',
        'bullets': ['Responsive custom UI', 'SEO-friendly architecture', 'Admin CMS & integrations'],
    },
    {
        'num': '02',
        'icon': 'smartphone',
        'color': 'cyan',
        'title': 'Mobile App Development',
        'desc': 'Native and cross-platform Android & iOS applications with smooth UX, secure APIs, and push notifications.',
        'bullets': ['Android & iOS builds', 'Real-time sync & wallets', 'Play Store & App Store ready'],
    },
    {
        'num': '03',
        'icon': 'layers',
        'color': 'indigo',
        'title': 'Custom Software & SaaS',
        'desc': 'Tailor-made ERP, CRM, billing, inventory, and multi-tenant SaaS products built around your exact workflows.',
        'bullets': ['Role-based access control', 'Subscription & billing ready', 'Automated reporting'],
    },
    {
        'num': '04',
        'icon': 'cpu',
        'color': 'violet',
        'title': 'AI & Automation Solutions',
        'desc': 'Smart assistants, knowledge-base chatbots, automated pipelines, and analytics that reduce manual effort.',
        'bullets': ['AI support copilots', 'Workflow & API automation', 'Smart insights & alerts'],
    },
    {
        'num': '05',
        'icon': 'cloud',
        'color': 'sky',
        'title': 'Cloud-Based Solutions',
        'desc': 'Secure cloud architecture, migration, hosting, DevOps pipelines, backups, and high-availability infrastructure on AWS, Azure & GCP.',
        'bullets': ['Cloud migration & setup', 'Auto-scaling & monitoring', 'Managed backups & security'],
    },
    {
        'num': '06',
        'icon': 'workflow',
        'color': 'teal',
        'title': 'Salesforce & ServiceNow',
        'desc': 'Enterprise CRM, CPQ, ITSM, HRSD, workflow automation, custom integrations, and ongoing administration for Salesforce & ServiceNow.',
        'bullets': ['Salesforce CRM & CPQ', 'ServiceNow ITSM & Flows', 'API & ERP integrations'],
    },
    {
        'num': '07',
        'icon': 'palette',
        'color': 'emerald',
        'title': 'UI/UX Design',
        'desc': 'Clean wireframes, interactive prototypes, and modern design systems tailored for usability and brand clarity.',
        'bullets': ['User research & flows', 'Interactive prototypes', 'Design systems & handoff'],
    },
    {
        'num': '08',
        'icon': 'trending',
        'color': 'amber',
        'title': 'Digital Marketing & SEO',
        'desc': 'Search engine optimization, local SEO, Google Ads, and social media campaigns that bring qualified leads.',
        'bullets': ['On-page & local SEO', 'Performance ad campaigns', 'Analytics & conversion tracking'],
    },
]

PRODUCTS = [
    {
        'category': 'Fintech',
        'icon': 'zap',
        'title': 'Mobile & DTH Recharge Software',
        'desc': 'B2B, B2C, and white-label multi-recharge portal with distributor/retailer hierarchy, commissions, and live operator APIs.',
        'tags': ['Admin + Agent Panel', 'Wallet Ledger', 'API Ready'],
    },
    {
        'category': 'Fintech',
        'icon': 'shield',
        'title': 'Nidhi Company Software',
        'desc': 'Complete member management, share allocation, savings accounts, FD/RD schemes, and compliance-ready reporting.',
        'tags': ['Member KYC', 'FD / RD Schemes', 'Auto Accounting'],
    },
    {
        'category': 'Fintech',
        'icon': 'landmark',
        'title': 'NBFC & Lending Software',
        'desc': 'Digital core platform for Non-Banking Financial Companies covering borrower onboarding, ledgers, and collections.',
        'tags': ['Core Ledger', 'Borrower Portal', 'Audit Logs'],
    },
    {
        'category': 'Fintech',
        'icon': 'wallet',
        'title': 'Loan Management System',
        'desc': 'Configure loan products, manage disbursals, track EMI schedules, overdue penalties, and agent-wise recovery reports.',
        'tags': ['EMI Scheduler', 'Disbursal Flow', 'Risk Reports'],
    },
    {
        'category': 'Fintech',
        'icon': 'code',
        'title': 'API Reseller & AePS Portal',
        'desc': 'White-label API distribution hub for bill payments, money transfer, utility services, and developer webhook keys.',
        'tags': ['API Docs & Keys', 'Slab Commissions', 'Live Logs'],
    },
    {
        'category': 'Business',
        'icon': 'users',
        'title': 'MLM Software Plans',
        'desc': 'Customizable binary, matrix, unilevel, and generation plan engines with genealogy trees, e-wallets, and automated payouts.',
        'tags': ['Genealogy Tree', 'Auto Payouts', 'Multi-Plan'],
    },
    {
        'category': 'Business',
        'icon': 'cart',
        'title': 'E-Commerce & Shopping Portal',
        'desc': 'Scalable online store with catalogue filters, vendor panels, coupon engine, order tracking, and payment gateway setup.',
        'tags': ['Multi-Vendor', 'Payment Gateway', 'Inventory Sync'],
    },
    {
        'category': 'Business',
        'icon': 'compass',
        'title': 'Travel, Hotel & Cab Booking',
        'desc': 'End-to-end reservation engine supporting holiday packages, hotel inventory, cab dispatch, and instant e-invoices.',
        'tags': ['Live Booking', 'Driver / Partner App', 'E-Invoices'],
    },
    {
        'category': 'Business',
        'icon': 'receipt',
        'title': 'Gas Billing & GST POS Software',
        'desc': 'Fast billing, cylinder/stock tracking, customer delivery routes, and GST-ready tax invoices with thermal print support.',
        'tags': ['GST Invoices', 'Stock & Routes', 'POS Ready'],
    },
    {
        'category': 'Enterprise',
        'icon': 'graduation',
        'title': 'School & Education Management',
        'desc': 'Unified platform for online admissions, attendance, fee receipts, exams, transport, hostel records, and parent alerts.',
        'tags': ['Fee Management', 'Parent Portal', 'Exam Results'],
    },
    {
        'category': 'Enterprise',
        'icon': 'building',
        'title': 'Real Estate CRM & Portal',
        'desc': 'Lead pipelines, site visit scheduling, property listings, broker commission tracking, and automated follow-up reminders.',
        'tags': ['Lead Pipeline', 'Property Listings', 'Broker Panel'],
    },
    {
        'category': 'Enterprise',
        'icon': 'award',
        'title': 'NGO & QR Verification Platform',
        'desc': 'Donor management, automated receipts, member ID cards, certificates, and QR-based instant verification for trusts.',
        'tags': ['QR Verification', 'Donation Receipts', 'Member Portal'],
    },
]

PRODUCT_CATEGORIES = [
    ('All', len(PRODUCTS)),
    ('Fintech', sum(1 for p in PRODUCTS if p['category'] == 'Fintech')),
    ('Business', sum(1 for p in PRODUCTS if p['category'] == 'Business')),
    ('Enterprise', sum(1 for p in PRODUCTS if p['category'] == 'Enterprise')),
]

PLATFORMS = [
    {
        'tag': 'NGO / SAAS CONCEPT',
        'title': 'Mitradeep TrustCloud',
        'desc': 'End-to-end platform for NGOs, trusts, and foundations with donation receipts, member ID cards, and public QR verification.',
        'outcome': 'Streamlined donor trust & transparent recordkeeping.',
        'theme': 'blue',
        'metrics': [('Active Members', '1,240'), ('QR Verified', '99.8%'), ('Receipts Auto', 'Instant')],
    },
    {
        'tag': 'CLOUD / ENTERPRISE CONCEPT',
        'title': 'Mitradeep CloudOps & CRM',
        'desc': 'Unified enterprise blueprint connecting Salesforce CRM, ServiceNow ITSM workflows, and monitored cloud infrastructure.',
        'outcome': 'Faster ticket resolution & connected operations.',
        'theme': 'cyan',
        'metrics': [('SLA Target', '99.9%'), ('Workflows', 'Automated'), ('Stack', 'SF + SN + Cloud')],
    },
    {
        'tag': 'PROPTECH / CRM CONCEPT',
        'title': 'Mitradeep EstateCRM',
        'desc': 'Dedicated real estate CRM unifying incoming leads, site visits, inventory plots, follow-ups, and broker payouts.',
        'outcome': 'Clearer pipelines and faster booking closures.',
        'theme': 'indigo',
        'metrics': [('Lead Funnel', 'Live'), ('Site Visits', 'Tracked'), ('Auto Alerts', 'WhatsApp/SMS')],
    },
    {
        'tag': 'FINTECH / LEDGER CONCEPT',
        'title': 'Mitradeep FinCore',
        'desc': 'Modular backend combining double-entry wallets, slab-based commissions, recharge routing, and real-time reconciliation.',
        'outcome': 'Reliable transactions with clear audit trails.',
        'theme': 'emerald',
        'metrics': [('Wallet Ledger', '2-Entry'), ('API Routing', 'Multi'), ('Audit Logs', '100%')],
    },
]

WHY_US = [
    ('shield', 'Hardened Security Practices', 'Strict CSP, CSRF tokens, same-origin checks, rate limiting, parameterized SQL, honeypot spam checks, and encrypted HTTPS readiness.'),
    ('zap', 'Faster Time to Market', 'Start from battle-tested modular foundations or white-label products to launch in weeks instead of months.'),
    ('sliders', '100% Customizable Modules', 'Every workflow, brand color, commission rule, report, and user role adapts precisely to your business model.'),
    ('cloud', 'Cloud & Enterprise Ready', 'Architectures tailored for AWS, Azure, GCP, Salesforce, and ServiceNow with clean APIs and resilient backups.'),
    ('headphones', 'Dedicated Post-Launch Support', 'Direct assistance for updates, bug fixes, server care, and team onboarding via WhatsApp, phone, or email.'),
    ('target', 'Transparent Delivery & Pricing', 'Clear milestones, realistic timelines, and honest scoping with no surprise scope changes along the way.'),
]

PROCESS = [
    ('01', 'Requirement Analysis', 'Understand your business goals, user roles, workflows, compliance needs, and target audience.'),
    ('02', 'Strategy & Architecture', 'Define the tech stack, cloud layout, database schema, wireframes, and milestone schedule.'),
    ('03', 'Development & Customization', 'Agile sprints covering frontend, backend APIs, Salesforce/ServiceNow, payment integrations, and branding.'),
    ('04', 'Testing & Security QA', 'Verify responsiveness, load performance, security headers, access control, edge cases, and real-user flows.'),
    ('05', 'Deployment & Training', 'Go live smoothly on cloud servers or app stores with complete admin walkthroughs and docs.'),
    ('06', 'Post-Launch Support', 'Continuous monitoring, backups, performance tuning, feature enhancements, and technical help.'),
]

INDUSTRIES = [
    ('landmark', 'Fintech & Finance', 'Recharge portals, Nidhi/NBFC, loans, wallets & API hubs.'),
    ('cart', 'Retail & E-Commerce', 'Multi-vendor stores, GST POS, inventory & checkout flows.'),
    ('graduation', 'Education & EdTech', 'School ERP, admissions, fees, LMS & parent apps.'),
    ('building', 'Real Estate & Builders', 'Property portals, lead CRMs, visits & broker panels.'),
    ('compass', 'Travel & Logistics', 'Booking engines, cab dispatch, routes & fleet tracking.'),
    ('award', 'NGOs & Foundations', 'Donation portals, certificates & QR-verified memberships.'),
]

TESTIMONIALS = [
    {
        'quote': 'Having ready-made fintech modules with custom branding helped us move from planning to live operations far faster than building from scratch.',
        'author': 'Operations Head',
        'role': 'Fintech & Utility Services (Illustrative)',
        'initials': 'OH',
    },
    {
        'quote': 'Connecting our Salesforce workflows with clean cloud hosting and a mobile-friendly admin panel simplified daily tracking across teams.',
        'author': 'IT Delivery Lead',
        'role': 'Enterprise Operations (Illustrative)',
        'initials': 'IT',
    },
    {
        'quote': 'From discovery to team training, the workflow felt structured and dependable—and ongoing support keeps everything running smoothly.',
        'author': 'Managing Trustee',
        'role': 'Education & Trust Sector (Illustrative)',
        'initials': 'MT',
    },
]

FAQS = [
    ('What types of services does Mitradeep Technologies provide?', 'We provide Web Development, Mobile App Development, Custom Software & SaaS, AI & Automation Solutions, Cloud-Based Solutions (AWS/Azure/GCP), Salesforce & ServiceNow implementation, UI/UX Design, Digital Marketing & SEO, plus 12+ ready-to-launch white-label software products.'),
    ('Do you support Salesforce and ServiceNow implementations?', 'Yes. We handle Salesforce CRM/CPQ customization, ServiceNow ITSM & workflow automation, third-party API/ERP integrations, data migration, and ongoing administration support.'),
    ('What is included in your Cloud-Based Solutions?', 'We design, migrate, and manage cloud workloads on AWS, Azure, and Google Cloud—covering auto-scaling, CI/CD deployment, monitoring, automated backups, secrets handling, and security hardening.'),
    ('How long does a website or custom software project take?', 'Standard dynamic websites and pre-built white-label modules can typically be configured and launched within days to a couple of weeks. Custom SaaS, cloud, Salesforce/ServiceNow, or mobile app projects usually take 2 to 8+ weeks depending on scope.'),
    ('Are your ready-to-launch software products customizable & white-label?', 'Yes. Every ready-made solution—from recharge and loan management to school ERP, real estate CRM, and e-commerce—launches under your own domain, logo, theme, workflows, and APIs.'),
    ('How is this website and enquiry data secured?', 'We enforce strict Content-Security-Policy headers, CSRF token checks, same-origin validation, per-IP rate limiting, parameterized SQLite queries, input sanitization, honeypot spam filtering, and XSS-safe rendering. On Render, HTTPS/HSTS and trusted host checks are enabled automatically.'),
]

OPTIONS = (
    [s['title'] for s in SERVICES]
    + ['Ready-Made Software Product']
    + [p['title'] for p in PRODUCTS]
    + ['Other']
)
FIELDS = ('name', 'email', 'company', 'service', 'message')
CSRF_RE = re.compile(r'^[A-Za-z0-9_-]{43}$')
EMAIL_RE = re.compile(r'^[A-Za-z0-9.!#$%&\'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$')
CTRL_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')


class RateLimiter:
    """Thread-safe bounded sliding-window per-IP limiter."""

    def __init__(self, max_hits: int, window_seconds: int, max_ips: int = 10000):
        self.max_hits = max_hits
        self.window = window_seconds
        self.max_ips = max_ips
        self._limits = OrderedDict()
        self._lock = Lock()

    def allow(self, ip: str) -> bool:
        now = time.monotonic()
        with self._lock:
            while self._limits and now - next(iter(self._limits.values()))[-1] >= self.window:
                self._limits.popitem(last=False)
            if ip not in self._limits and len(self._limits) >= self.max_ips:
                return False
            q = self._limits.setdefault(ip, deque())
            while q and now - q[0] >= self.window:
                q.popleft()
            if len(q) >= self.max_hits:
                return False
            q.append(now)
            self._limits.move_to_end(ip)
            return True


contact_limiter = RateLimiter(max_hits=5, window_seconds=600)
chat_limiter = RateLimiter(max_hits=25, window_seconds=300)


def clean_text(value: str, multiline: bool = False) -> str:
    text = CTRL_RE.sub('', value or '')
    if not multiline:
        text = text.replace('\r', ' ').replace('\n', ' ')
    return text.strip()


def same_origin(request: Request) -> bool:
    """Validate Origin/Referer matches request Host when either header is present."""
    host = request.headers.get('host', '').lower()
    if not host:
        return False
    origin = request.headers.get('origin')
    if origin:
        parsed = urlparse(origin)
        return parsed.scheme in ('http', 'https') and parsed.netloc.lower() == host
    referer = request.headers.get('referer')
    if referer:
        parsed = urlparse(referer)
        return parsed.scheme in ('http', 'https') and parsed.netloc.lower() == host
    return True


def valid_csrf(request: Request, submitted: str) -> bool:
    token = request.cookies.get('mitradeep_csrf', '')
    return bool(
        CSRF_RE.fullmatch(token)
        and CSRF_RE.fullmatch(submitted or '')
        and secrets.compare_digest(token, submitted)
    )


def client_ip(request: Request) -> str:
    return request.client.host if request.client else 'unknown'


def answer_query(raw_query: str) -> dict:
    """Self-contained Mitradeep AI Agent answering English & Hinglish queries safely."""
    q = raw_query.lower()

    def has_any(*words):
        for w in words:
            if len(w) <= 3 and ' ' not in w:
                if re.search(rf'\b{re.escape(w)}\b', q):
                    return True
            elif w in q:
                return True
        return False

    if has_any('salesforce', 'servicenow', 'service now', 'itsm', 'cpq', 'hrsd', 'crm integration'):
        return {
            'reply': (
                'We provide end-to-end Salesforce & ServiceNow services: '
                'Salesforce CRM/CPQ customization, ServiceNow ITSM & HRSD workflows, '
                'automated flows, API/ERP integrations, data migration, and ongoing admin support. '
                'Want a consultation or demo?'
            ),
            'service': 'Salesforce & ServiceNow',
            'suggestions': ['Cloud-Based Solutions', 'Project Timeline', 'Book a Demo'],
            'whatsapp': True,
        }

    if has_any('cloud', 'aws', 'azure', 'gcp', 'google cloud', 'devops', 'hosting', 'migration', 'server', 'docker'):
        return {
            'reply': (
                'Our Cloud-Based Solutions cover AWS, Azure & Google Cloud architecture, '
                'cloud migration, CI/CD DevOps pipelines, auto-scaling, monitoring, '
                'managed backups, secrets handling, and security hardening. '
                'Share your workload details and we will suggest the right setup.'
            ),
            'service': 'Cloud-Based Solutions',
            'suggestions': ['Salesforce & ServiceNow', 'Security Details', 'Get a Quote'],
            'whatsapp': True,
        }

    if has_any('whatsapp', 'phone', 'call', 'number', 'email', 'contact', 'reach', 'baat', 'sampark'):
        return {
            'reply': (
                f'You can reach Mitradeep Technologies directly:\n'
                f'• Phone / WhatsApp: {CONTACT_PHONE}\n'
                f'• Email: {CONTACT_EMAIL}\n'
                'Click the WhatsApp button below to start an instant chat, or submit the enquiry form!'
            ),
            'suggestions': ['Book a Demo', 'All Services', 'Ready-Made Software'],
            'whatsapp': True,
        }

    if has_any('price', 'pricing', 'cost', 'rate', 'budget', 'quote', 'estimate', 'charges', 'kitna', 'paisa', 'fee'):
        return {
            'reply': (
                'Pricing depends on scope (ready-made white-label vs. custom build), modules, and integrations. '
                'Ready-to-launch products are faster and more budget-friendly, while custom SaaS/cloud/Salesforce builds '
                'are quoted after a quick discovery call. Send your requirement in the Enquiry Form for a free estimate!'
            ),
            'service': 'Custom Software & SaaS',
            'suggestions': ['Project Timeline', 'Ready-Made Software', 'Chat on WhatsApp'],
            'whatsapp': True,
        }

    if has_any('recharge', 'nidhi', 'nbfc', 'loan', 'aeps', 'api reseller', 'mlm', 'fintech', 'emi'):
        return {
            'reply': (
                'We offer ready-to-launch white-label Fintech & Business software:\n'
                '• Mobile & DTH Recharge Software\n'
                '• Nidhi Company & NBFC Software\n'
                '• Loan Management System (EMI & recovery)\n'
                '• API Reseller & AePS Portal\n'
                '• MLM Software Plans (Binary/Matrix/Unilevel)\n'
                'All launch under your own brand & domain!'
            ),
            'service': 'Ready-Made Software Product',
            'suggestions': ['Request Product Demo', 'White-Label Options', 'Chat on WhatsApp'],
            'whatsapp': True,
        }

    if has_any('school', 'education', 'college', 'real estate', 'property', 'ngo', 'trust', 'travel', 'hotel', 'cab', 'gas', 'gst', 'pos', 'ecommerce', 'e-commerce', 'shopping'):
        return {
            'reply': (
                'We have customizable Business & Enterprise platforms including:\n'
                '• School & Education Management ERP\n'
                '• Real Estate CRM & Property Portal\n'
                '• NGO & QR Verification Platform\n'
                '• E-Commerce & Multi-Vendor Portal\n'
                '• Travel/Hotel/Cab Booking & Gas/GST POS\n'
                'Click "Request Product Demo" below to prefill the form.'
            ),
            'service': 'Ready-Made Software Product',
            'suggestions': ['Pricing & Quote', 'Project Timeline', 'Chat on WhatsApp'],
            'whatsapp': True,
        }

    if has_any('security', 'secure', 'hack', 'safe', 'csrf', 'sql', 'xss', 'ssl', 'https', 'protect', 'suraksha'):
        return {
            'reply': (
                'Security is built into every layer: strict Content-Security-Policy (CSP), '
                'CSRF token + same-origin validation, per-IP rate limiting, parameterized SQLite queries '
                '(no SQL injection), input sanitization, honeypot bot trap, XSS-safe rendering, '
                'and HTTPS/HSTS readiness for production.'
            ),
            'suggestions': ['Cloud-Based Solutions', 'All Services', 'Contact Team'],
            'whatsapp': False,
        }

    if has_any('ai', 'bot', 'agent', 'chatbot', 'automation', 'copilot'):
        return {
            'reply': (
                'Our AI & Automation Solutions include custom AI support copilots, '
                'knowledge-base chatbots, automated workflows, smart alerts, and API-driven pipelines '
                'that reduce manual team effort.'
            ),
            'service': 'AI & Automation Solutions',
            'suggestions': ['Cloud-Based Solutions', 'Web Development', 'Get a Quote'],
            'whatsapp': True,
        }

    if has_any('website', 'web development', 'web', 'site', 'app', 'mobile', 'android', 'ios', 'flutter', 'ui', 'ux', 'seo', 'marketing', 'ads'):
        return {
            'reply': (
                'We build fast, mobile-first Websites, Android & iOS Mobile Apps, clean UI/UX designs, '
                'and run Digital Marketing & SEO campaigns (local SEO, Google Ads, social growth). '
                'Tell us what you are planning and we will share the best approach!'
            ),
            'service': 'Web Development',
            'suggestions': ['Project Timeline', 'Pricing & Quote', 'Chat on WhatsApp'],
            'whatsapp': True,
        }

    if has_any('time', 'timeline', 'days', 'week', 'long', 'duration', 'delivery', 'launch', 'kab tak', 'kitne din'):
        return {
            'reply': (
                'Typical timelines:\n'
                '• Ready-made white-label modules / standard websites: days to ~2 weeks\n'
                '• Custom SaaS, Mobile Apps, Cloud & Salesforce/ServiceNow: 2 to 8+ weeks\n'
                'We follow a 6-step agile process with clear milestones.'
            ),
            'suggestions': ['6-Step Process', 'Pricing & Quote', 'Book a Demo'],
            'whatsapp': False,
        }

    if has_any('process', 'step', 'how you work', 'workflow', 'kaise kaam'):
        return {
            'reply': (
                'Our 6-step agile process:\n'
                '1. Requirement Analysis  2. Strategy & Architecture\n'
                '3. Development & Customization  4. Testing & Security QA\n'
                '5. Deployment & Training  6. Post-Launch Support'
            ),
            'suggestions': ['Project Timeline', 'All Services', 'Get a Quote'],
            'whatsapp': False,
        }

    if has_any('white label', 'white-label', 'whitelabel', 'custom', 'brand', 'logo', 'domain', 'support', 'maintenance'):
        return {
            'reply': (
                'Yes! All ready-to-launch products are 100% white-label and customizable under your own '
                'brand, domain, theme, and workflows—backed by ongoing post-launch support via WhatsApp, '
                'phone, and email.'
            ),
            'service': 'Ready-Made Software Product',
            'suggestions': ['Ready-Made Software', 'Pricing & Quote', 'Chat on WhatsApp'],
            'whatsapp': True,
        }

    if has_any('service', 'offer', 'kya kya', 'what do you do', 'menu', 'list', 'demo'):
        return {
            'reply': (
                'Mitradeep Technologies offers 8 core IT services:\n'
                '1. Web Development  2. Mobile App Development\n'
                '3. Custom Software & SaaS  4. AI & Automation\n'
                '5. Cloud-Based Solutions  6. Salesforce & ServiceNow\n'
                '7. UI/UX Design  8. Digital Marketing & SEO\n'
                'Plus 12+ ready-to-launch white-label software products!'
            ),
            'suggestions': ['Salesforce & ServiceNow', 'Cloud-Based Solutions', 'Ready-Made Software'],
            'whatsapp': True,
        }

    if has_any('hi', 'hello', 'hey', 'namaste', 'hii', 'hlw', 'good morning', 'good evening', 'good afternoon'):
        return {
            'reply': (
                'Hello! I am the Mitradeep AI Assistant. Ask me anything about our IT services '
                '(including Cloud-Based Solutions & Salesforce/ServiceNow), ready-made software, '
                'pricing, security, timelines, or demos!'
            ),
            'suggestions': ['All Services', 'Salesforce & ServiceNow', 'Cloud-Based Solutions', 'Ready-Made Software'],
            'whatsapp': False,
        }

    if has_any('thank', 'thanks', 'shukriya', 'dhanyawad', 'bye', 'ok', 'okay', 'great', 'awesome'):
        return {
            'reply': (
                'You are welcome! Feel free to ask more questions, submit the Enquiry Form below, '
                f'or reach us anytime on WhatsApp ({CONTACT_PHONE}).'
            ),
            'suggestions': ['All Services', 'Contact Details', 'Chat on WhatsApp'],
            'whatsapp': True,
        }

    return {
        'reply': (
            'I can help you with Mitradeep’s 8 IT services (Web, Apps, Custom SaaS, AI, '
            'Cloud-Based Solutions, Salesforce & ServiceNow, UI/UX, SEO), 12+ white-label '
            'products, pricing, security, and delivery timelines. '
            'For custom requirements, please submit the Enquiry Form or chat on WhatsApp!'
        ),
        'suggestions': ['All Services', 'Cloud-Based Solutions', 'Salesforce & ServiceNow', 'Contact Details'],
        'whatsapp': True,
    }


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS)
app.mount('/static', StaticFiles(directory=ROOT / 'static'), name='static')
templates = Jinja2Templates(directory=ROOT / 'templates')


@app.middleware('http')
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    csp = (
        "default-src 'self'; script-src 'self'; style-src 'self'; "
        "img-src 'self' data:; font-src 'self'; connect-src 'self'; "
        "object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    )
    if SECURE:
        csp += '; upgrade-insecure-requests'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['Content-Security-Policy'] = csp
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=(), payment=(), usb=()'
    response.headers['Cross-Origin-Opener-Policy'] = 'same-origin'
    response.headers['Cross-Origin-Resource-Policy'] = 'same-origin'
    response.headers['X-Permitted-Cross-Domain-Policies'] = 'none'
    response.headers['Server'] = 'Mitradeep'
    return response


@app.exception_handler(Exception)
async def safe_exception_handler(request: Request, exc: Exception):
    if request.url.path.startswith('/api/') or request.headers.get('accept') == 'application/json':
        return JSONResponse(
            {'ok': False, 'errors': ['An unexpected error occurred. Please try again later.']},
            status_code=500,
            headers={'Cache-Control': 'no-store'},
        )
    return HTMLResponse(
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Error — Mitradeep</title></head>'
        '<body><h1>Something went wrong</h1><p>Please try again shortly.</p><a href="/">Return home</a></body></html>',
        status_code=500,
        headers={'Cache-Control': 'no-store'},
    )


def page(request: Request, errors=(), values=None, status=200, success=False, ref_id=None):
    if request.method == 'POST' and request.headers.get('accept') == 'application/json':
        return JSONResponse(
            {'ok': False, 'errors': list(errors)},
            status_code=status,
            headers={'Cache-Control': 'no-store'},
        )
    token = request.cookies.get('mitradeep_csrf', '')
    if not CSRF_RE.fullmatch(token):
        token = secrets.token_urlsafe(32)
    response = templates.TemplateResponse(
        request=request,
        name='index.html',
        context=dict(
            stats=STATS,
            tech_stack=TECH_STACK,
            services=SERVICES,
            products=PRODUCTS,
            product_categories=PRODUCT_CATEGORIES,
            platforms=PLATFORMS,
            why_us=WHY_US,
            process=PROCESS,
            industries=INDUSTRIES,
            testimonials=TESTIMONIALS,
            faqs=FAQS,
            options=OPTIONS,
            csrf=token,
            whatsapp_url=WHATSAPP_URL,
            contact_phone=CONTACT_PHONE,
            contact_phone_uri=CONTACT_PHONE_URI,
            contact_email=CONTACT_EMAIL,
            values=values or dict.fromkeys(FIELDS, ''),
            errors=errors,
            success=success,
            ref_id=ref_id,
            year=datetime.now(timezone.utc).year,
        ),
        status_code=status,
    )
    response.set_cookie('mitradeep_csrf', token, httponly=True, secure=SECURE, samesite='strict', path='/')
    response.headers['Cache-Control'] = 'no-store'
    return response


@app.get('/healthz')
@app.get('/ok')
def healthz():
    return JSONResponse({'status': 'ok', 'service': 'mitradeep'}, headers={'Cache-Control': 'no-store'})


# Short, clean URL redirects
_SHORT_SECTIONS = {
    'services': '/#services',
    'products': '/#products',
    'cloud': '/#services',
    'salesforce': '/#services',
    'servicenow': '/#services',
    'ai': '/#services',
    'platforms': '/#platforms',
    'process': '/#process',
    'about': '/#about',
    'faq': '/#faq',
    'contact': '/#contact',
    'quote': '/#contact',
}


@app.get('/wa')
@app.get('/whatsapp')
def whatsapp_redirect():
    return RedirectResponse(WHATSAPP_URL, status_code=302)


@app.get('/{slug}')
def short_route(slug: str):
    target = _SHORT_SECTIONS.get(slug.lower())
    if target:
        return RedirectResponse(target, status_code=302)
    return HTMLResponse('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Not Found — Mitradeep</title></head><body><h1>404 — Page not found</h1><p><a href="/">Go to Mitradeep home</a></p></body></html>', status_code=404)


@app.get('/', response_class=HTMLResponse)
def home(request: Request):
    sent_ref = request.cookies.get('mitradeep_sent', '')
    is_success = bool(re.fullmatch(r'1|\d{1,10}', sent_ref))
    ref_id = sent_ref if sent_ref.isdigit() else None
    response = page(request, success=is_success, ref_id=ref_id)
    response.delete_cookie('mitradeep_sent', secure=SECURE, httponly=True, samesite='strict', path='/')
    return response


@app.post('/contact')
async def contact(request: Request):
    if not same_origin(request):
        return page(request, ['Cross-origin request rejected.'], status=403)
    if not contact_limiter.allow(client_ip(request)):
        response = page(request, ['Too many attempts. Please try again in 10 minutes.'], status=429)
        response.headers['Retry-After'] = '600'
        return response
    if request.headers.get('content-type', '').split(';')[0].strip().lower() != 'application/x-www-form-urlencoded':
        return page(request, ['Unsupported form format.'], status=415)

    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > 16384:
            return page(request, ['Your enquiry is too large.'], status=413)
        body.extend(chunk)
    try:
        form = parse_qs(body.decode('utf-8'), keep_blank_values=True, max_num_fields=20, errors='strict')
    except (UnicodeError, ValueError):
        return page(request, ['Invalid form data.'], status=400)

    if not valid_csrf(request, form.get('csrf', [''])[0]):
        return page(request, ['Security token invalid. Please refresh and try again.'], status=403)

    # Honeypot bot trap: silently discard automated spam submissions
    if form.get('website', [''])[0].strip():
        if request.headers.get('accept') == 'application/json':
            return JSONResponse({'ok': True, 'message': 'Your enquiry has been received.'}, headers={'Cache-Control': 'no-store'})
        return RedirectResponse('/#contact', status_code=303)

    v = {
        'name': clean_text(form.get('name', [''])[0]),
        'email': clean_text(form.get('email', [''])[0]).lower(),
        'company': clean_text(form.get('company', [''])[0]),
        'service': clean_text(form.get('service', [''])[0]),
        'message': clean_text(form.get('message', [''])[0], multiline=True),
    }

    errors = []
    if not 1 <= len(v['name']) <= 100:
        errors.append('Enter a name of up to 100 characters.')
    if len(v['email']) > 254 or not EMAIL_RE.fullmatch(v['email']):
        errors.append('Enter a valid email address.')
    if len(v['company']) > 120:
        errors.append('Company name is too long.')
    if v['service'] not in OPTIONS:
        errors.append('Select a valid service or software option.')
    if not 10 <= len(v['message']) <= 2000:
        errors.append('Message must contain 10 to 2000 characters.')
    if errors:
        return page(request, errors, v, 422)

    try:
        with closing(db_connect()) as conn, conn:
            cur = conn.execute(
                'INSERT INTO Contacts (Name, Email, Company, Service, Message, CreatedUtc) VALUES (?, ?, ?, ?, ?, ?)',
                (*[v[k] for k in FIELDS], datetime.now(timezone.utc).isoformat()),
            )
            row_id = cur.lastrowid
    except sqlite3.Error:
        return page(request, ['Unable to save your enquiry right now. Please try again later.'], v, 503)

    msg = f'Your enquiry has been saved (Ref #{row_id}).'
    if request.headers.get('accept') == 'application/json':
        return JSONResponse({'ok': True, 'id': row_id, 'message': msg}, headers={'Cache-Control': 'no-store'})

    response = RedirectResponse('/#contact', status_code=303)
    response.set_cookie('mitradeep_sent', str(row_id), max_age=60, httponly=True, secure=SECURE, samesite='strict', path='/')
    return response


@app.post('/api/chat')
async def ai_chat(request: Request):
    if not same_origin(request):
        return JSONResponse({'ok': False, 'error': 'Cross-origin request rejected.'}, status_code=403, headers={'Cache-Control': 'no-store'})
    if not chat_limiter.allow(client_ip(request)):
        return JSONResponse({'ok': False, 'error': 'Too many messages. Please wait a few minutes.'}, status_code=429, headers={'Cache-Control': 'no-store', 'Retry-After': '300'})
    if request.headers.get('content-type', '').split(';')[0].strip().lower() != 'application/json':
        return JSONResponse({'ok': False, 'error': 'Unsupported format.'}, status_code=415, headers={'Cache-Control': 'no-store'})

    if not valid_csrf(request, request.headers.get('x-csrf-token', '')):
        return JSONResponse({'ok': False, 'error': 'Security token invalid. Please refresh the page.'}, status_code=403, headers={'Cache-Control': 'no-store'})

    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > 4096:
            return JSONResponse({'ok': False, 'error': 'Message is too large.'}, status_code=413, headers={'Cache-Control': 'no-store'})
        body.extend(chunk)

    try:
        payload = json.loads(body.decode('utf-8'))
    except (UnicodeError, json.JSONDecodeError):
        return JSONResponse({'ok': False, 'error': 'Invalid message payload.'}, status_code=400, headers={'Cache-Control': 'no-store'})

    if not isinstance(payload, dict) or not isinstance(payload.get('message'), str):
        return JSONResponse({'ok': False, 'error': 'Please enter a valid message.'}, status_code=422, headers={'Cache-Control': 'no-store'})

    message = clean_text(payload['message'])
    if not 1 <= len(message) <= 400:
        return JSONResponse({'ok': False, 'error': 'Message must be 1 to 400 characters.'}, status_code=422, headers={'Cache-Control': 'no-store'})

    result = answer_query(message)
    return JSONResponse({'ok': True, **result}, headers={'Cache-Control': 'no-store'})


if __name__ == '__main__':
    import uvicorn
    port = int(os.environ.get('PORT', '8000'))
    host = '0.0.0.0' if os.environ.get('RENDER') == 'true' else '127.0.0.1'
    uvicorn.run(app, host=host, port=port, server_header=False)
