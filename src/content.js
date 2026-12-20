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
        lede: 'A family evening app that writes, checks, and illustrates each day for that household.',
        body: 'Parents needed a short evening ritual they would actually repeat, without generic copy or shaky facts. I built an app that writes each day’s session, researches facts from real sources, and adds a night story plus a letter from each kid’s animal guide. Families get something that feels like theirs, and I host it live.',
        stack: ['React', 'FastAPI', 'Claude', 'OpenAI', 'Stripe'],
        image: {
            src: '/work/family-aha/05-guide-letter.webp',
            alt: "A letter from Sam's guide, Forest, titled The One Who Owns It, with a challenge for the week.",
            width: 800,
            height: 767,
        },
        href: 'https://familyaha.com',
        linkLabel: 'familyaha.com',
        visual: 'Live family app',
    },
    {
        id: 'observatory',
        title: 'Novapaxx / Observatory',
        lede: 'AI that watches a cluster and stays quiet until a person is needed.',
        body: 'A cluster throws off more alerts than anyone should watch, and a page for every blip trains people to ignore them. I built a watcher that groups those signals, handles the safe fixes, and waits when a change should not run on its own. You hear about it when a situation needs a person.',
        stack: ['Kubernetes', 'FastAPI', 'TypeSafe', 'Discord'],
        visual: 'Quiet operations',
    },
    {
        id: 'hosting',
        title: 'Hosting platform',
        lede: 'Apps ship from a template onto a cluster I run.',
        body: 'Small teams should not have to babysit servers after launch. I built a hosting setup that takes an app from a template to a live deployment, then keeps it running. Family AHA runs there, and so does the rest of what I host.',
        stack: ['Kubernetes', 'GitOps', 'Hosting'],
        visual: 'Hosted and watched',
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
