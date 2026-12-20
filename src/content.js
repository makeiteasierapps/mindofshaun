/** Every "Book a call" control uses this Zoho Calendar booking page. */
export const BOOKING_URL =
    'https://calendar.zoho.com/zc/view/slot-booking/0801123c9bb09de875eb7b8f61644dfc000020310e582af6ee9f62577a4582a3dfb614cb5fc7d62d911772a26e0e34f2aa3fa28ff39c2bc7484069552542ce8e';

export const email = 'shaun@novapaxx.com';

export const profiles = [
    {
        label: 'GitHub',
        href: 'https://github.com/makeiteasierapps',
    },
    {
        label: 'LinkedIn',
        href: 'https://www.linkedin.com/in/shaun-o-940b591b5/',
    },
    {
        label: 'X (@makeiteasier_)',
        href: 'https://x.com/makeiteasier_',
    },
];

export const projects = [
    {
        id: 'family-aha',
        title: 'Family AHA',
        lede: 'A consumer AI web app that writes personalized family stories.',
        body: 'Parents get stories made for their household, with multi-model AI generation, synced voice narration, and image generation. Families sign in with their own accounts and pay through Stripe. I built it and host it live.',
        stack: ['React', 'FastAPI', 'Claude', 'Voice', 'Stripe'],
        href: 'https://familyaha.com',
        linkLabel: 'familyaha.com',
    },
    {
        id: 'ai-workflow-studio',
        title: 'AI Workflow Studio',
        lede: 'An internal AI control center and test bench, built inside Family AHA.',
        body: 'Production AI stays reliable when someone can see and steer it. The studio groups prompts by workflow, lets me test overrides, tracks cost, and puts safety guardrails on paid actions so live generation stays controllable.',
        stack: ['React', 'FastAPI', 'Prompts', 'Cost tracking', 'Guardrails'],
    },
    {
        id: 'novapaxx',
        title: 'Novapaxx',
        lede: 'A managed hosting platform with an Observatory control plane.',
        body: 'Apps deploy automatically, secrets stay encrypted, and backups run on a schedule with disaster recovery ready. Observatory watches operations with AI and stays quiet until a person is needed. This is what backs Managed Hosting & Support.',
        stack: ['Kubernetes', 'GitOps', 'Backups', 'TypeSafe', 'Hosting'],
    },
];

export const capabilities = [
    {
        label: 'Customer-facing AI assistant',
        prompt: 'Help me scope a customer-facing AI assistant for my business',
    },
    {
        label: 'Internal workflow automation',
        prompt: 'Help me scope an internal workflow automation tool for my business',
    },
    {
        label: 'Document & data extraction dashboard',
        prompt: 'Help me scope a document and data extraction dashboard for my business',
    },
    {
        label: 'Voice or vision AI prototype',
        prompt: 'Help me scope a voice or vision AI prototype for my business',
    },
    {
        label: 'Custom web app + managed hosting',
        prompt: 'Help me scope a custom web app with managed hosting for my business',
    },
];

export const offers = [
    {
        name: 'Architecture & Scope Sprint',
        price: '$500 (flat)',
        description:
            'A 60-minute call plus a written technical plan, milestones, and a fixed build quote. Credited toward the build if we move forward.',
    },
    {
        name: 'Focused Build (Prototype / V1)',
        price: '$4,500 (3 weeks)',
        description:
            'One scoped, working AI app or workflow deployed live, with clean code and handoff.',
    },
    {
        name: 'Full MVP',
        price: 'Starting at $12,000',
        description:
            'Larger multi-feature products, scoped after the architecture sprint.',
    },
    {
        name: 'Managed Hosting & Support',
        price: 'Starting at $500/mo',
        description:
            'Ongoing hosting, monitoring, backups, updates, and light fixes so you never have to manage infrastructure.',
    },
];
