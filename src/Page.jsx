import { lazy, Suspense, useEffect, useId, useRef, useState } from 'react';
import { motion } from 'motion/react';

import { BookLink } from '@/components/BookLink';
import { ProjectCard } from '@/components/ProjectCard';
import { usePrefersReducedMotion } from '@/hooks/usePrefersReducedMotion';
import { Button } from '@/components/ui/button';
import {
    Card,
    CardContent,
    CardDescription,
    CardHeader,
    CardTitle,
} from '@/components/ui/card';
import { capabilities, email, offers, profiles, projects } from '@/content';

const Chat = lazy(() =>
    import('@/components/Chat').then((mod) => ({ default: mod.Chat })),
);
const LifeField = lazy(() =>
    import('@/LifeField').then((mod) => ({ default: mod.LifeField })),
);

const NAV = [
    ['#chat', 'Ask'],
    ['#work', 'Work'],
    ['#about', 'About'],
    ['#services', 'Services'],
    ['#contact', 'Contact'],
];

function ChatFallback() {
    return (
        <div
            className="min-h-[28rem] rounded-[8px] border border-border bg-card"
            aria-busy="true"
        >
            <span className="sr-only">Loading chat…</span>
        </div>
    );
}

const wrap = 'mx-auto w-full max-w-[1120px] px-5 sm:px-8 lg:px-12';
const textLink =
    'inline-flex min-h-11 items-center text-bone underline underline-offset-[3px] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brass';
const navLink =
    'inline-flex min-h-11 min-w-11 items-center justify-center text-[15px] text-bone focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brass fine-hover:hover:text-brass';

function SiteHeader() {
    const [open, setOpen] = useState(false);
    const menuId = useId();
    const buttonRef = useRef(null);
    const panelRef = useRef(null);

    useEffect(() => {
        if (!open) {
            return undefined;
        }

        function onKey(event) {
            if (event.key === 'Escape') {
                setOpen(false);
                buttonRef.current?.focus();
            }
        }

        function onPointer(event) {
            const target = event.target;
            if (
                panelRef.current?.contains(target) ||
                buttonRef.current?.contains(target)
            ) {
                return;
            }
            setOpen(false);
        }

        document.addEventListener('keydown', onKey);
        document.addEventListener('pointerdown', onPointer);
        return () => {
            document.removeEventListener('keydown', onKey);
            document.removeEventListener('pointerdown', onPointer);
        };
    }, [open]);

    return (
        <header className="sticky top-0 z-20 border-b border-line bg-ground">
            <div className={`${wrap} relative flex h-[60px] items-center gap-3`}>
                <a
                    href="#top"
                    className="inline-flex min-h-11 shrink-0 items-center text-[15px] font-semibold text-bone focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brass"
                >
                    Shaun Offenbacher
                </a>
                <nav
                    aria-label="Sections"
                    className="absolute left-1/2 hidden -translate-x-1/2 items-center gap-1 md:flex"
                >
                    {NAV.map(([href, label]) => (
                        <a key={href} href={href} className={navLink}>
                            {label}
                        </a>
                    ))}
                </nav>
                <div className="ml-auto flex items-center gap-2">
                    <button
                        ref={buttonRef}
                        type="button"
                        className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-[6px] px-3 text-[15px] font-semibold text-bone focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brass md:hidden"
                        aria-expanded={open}
                        aria-controls={menuId}
                        onClick={() => setOpen((value) => !value)}
                    >
                        {open ? 'Close' : 'Menu'}
                    </button>
                    <BookLink className="inline-flex min-h-11 items-center text-[15px] font-semibold text-bone underline-offset-[4px] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brass fine-hover:hover:underline" />
                </div>
            </div>
            {open ? (
                <nav
                    ref={panelRef}
                    id={menuId}
                    aria-label="Sections"
                    className="border-t border-line bg-ground px-5 py-2 md:hidden"
                >
                    <ul className="m-0 flex list-none flex-col p-0">
                        {NAV.map(([href, label]) => (
                            <li key={href}>
                                <a
                                    href={href}
                                    className={`${navLink} w-full justify-start`}
                                    onClick={() => setOpen(false)}
                                >
                                    {label}
                                </a>
                            </li>
                        ))}
                    </ul>
                </nav>
            ) : null}
        </header>
    );
}

function Hero({ onMatch, prefill }) {
    const reduce = usePrefersReducedMotion();

    return (
        <section
            id="top"
            aria-labelledby="hero-title"
            className="relative overflow-hidden"
        >
            <div
                className="pointer-events-none absolute inset-0 opacity-30 [mask-image:linear-gradient(to_bottom,black_0%,black_62%,transparent_100%)]"
                aria-hidden="true"
            >
                <Suspense fallback={null}>
                    <LifeField />
                </Suspense>
            </div>
            <div
                className={`${wrap} relative grid items-start gap-10 py-10 md:py-16 lg:grid-cols-[minmax(0,1fr)_minmax(20rem,28rem)] lg:gap-12`}
            >
                <motion.div
                    initial={reduce ? false : { opacity: 0, y: 12 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{
                        duration: reduce ? 0 : 0.6,
                        ease: [0.22, 1, 0.36, 1],
                    }}
                >
                    <h1 id="hero-title">
                        I build full-stack AI web apps and custom internal tools.
                    </h1>
                    <p className="max-w-[42ch] text-[17px] text-parchment">
                        For small businesses and founders. Built and hosted end to
                        end. I’m Shaun, in Salt Lake City.
                    </p>
                    <div className="mt-8 flex flex-col gap-3 sm:flex-row sm:items-center sm:gap-4">
                        <Button asChild className="w-full sm:w-auto">
                            <a href="#chat">Ask the AI</a>
                        </Button>
                        <Button asChild variant="outline" className="w-full sm:w-auto">
                            <BookLink />
                        </Button>
                    </div>
                </motion.div>
                <div id="chat" className="min-w-0 scroll-mt-20">
                    <Suspense fallback={<ChatFallback />}>
                        <Chat onMatch={onMatch} prefill={prefill} />
                    </Suspense>
                </div>
            </div>
        </section>
    );
}

function WhatWeCanBuild({ onPick }) {
    return (
        <section
            id="build"
            aria-labelledby="build-title"
            className="border-t border-line py-12 md:py-16"
        >
            <div className={wrap}>
                <h2 id="build-title">What we can build</h2>
                <p className="max-w-[40em]">
                    Pick a starting point. The chat opens with a scoping prompt you
                    can edit, then send when you are ready.
                </p>
                <ul className="m-0 flex list-none flex-wrap gap-3 p-0">
                    {capabilities.map((item) => (
                        <li key={item.label}>
                            <Button
                                type="button"
                                variant="outline"
                                className="h-auto min-h-11 whitespace-normal px-4 py-2 text-left"
                                onClick={() => onPick(item.prompt)}
                            >
                                {item.label}
                            </Button>
                        </li>
                    ))}
                </ul>
            </div>
        </section>
    );
}

function Projects({ match }) {
    const matched = projects.find((project) => project.id === match?.id);
    return (
        <section
            id="work"
            aria-labelledby="work-title"
            className="border-t border-line py-16 md:py-24"
        >
            <div className={wrap}>
                <h2 id="work-title">Projects</h2>
                <span className="sr-only" aria-live="polite">
                    {matched ? `Closest example: ${matched.title}.` : ''}
                </span>
                <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
                    {projects.map((project) => (
                        <ProjectCard
                            key={project.id}
                            project={project}
                            matched={project.id === match?.id}
                            probability={project.id === match?.id ? match.probability : null}
                        />
                    ))}
                </div>
            </div>
        </section>
    );
}

function About() {
    return (
        <section
            id="about"
            aria-labelledby="about-title"
            className="border-t border-line py-16 md:py-20"
        >
            <div className={wrap}>
                <h2 id="about-title">About</h2>
                <p className="max-w-[40em]">
                    I’m Shaun Offenbacher. I’m 43 and based in Salt Lake City. I
                    spend as much time outdoors as I can—snowboarding in the
                    winter and rock climbing when it’s warm.
                </p>
                <p className="max-w-[40em]">
                    I came back to tech through a coding boot camp right as the
                    AI wave took off. Early on I dove into C++ at the hardware
                    level for an open-source AI wearable project. Now I build
                    tools that reduce stress and free up time for the things
                    people actually love.
                </p>
                <p className="max-w-[40em]">
                    Want the longer story?{' '}
                    <a href="#chat" className={textLink}>
                        Ask the AI
                    </a>
                    .
                </p>
            </div>
        </section>
    );
}

function Services() {
    return (
        <section
            id="services"
            aria-labelledby="services-title"
            className="border-t border-line py-16 md:py-24"
        >
            <div className={wrap}>
                <h2 id="services-title">Services & pricing</h2>
                <p className="max-w-[40em]">
                    Scope and timeline are confirmed in the Architecture & Scope
                    Sprint.
                </p>
                <div className="grid gap-6 md:grid-cols-2">
                    {offers.map((offer) => (
                        <Card key={offer.name} className="h-full">
                            <CardHeader>
                                <CardTitle>
                                    <h3 className="m-0">{offer.name}</h3>
                                </CardTitle>
                                <CardDescription className="text-[17px] tabular-nums text-bone">
                                    {offer.price}
                                </CardDescription>
                            </CardHeader>
                            <CardContent>
                                <p className="mb-0">{offer.description}</p>
                            </CardContent>
                        </Card>
                    ))}
                </div>
                <Button asChild className="mt-8 w-full sm:w-auto">
                    <BookLink />
                </Button>
            </div>
        </section>
    );
}

function Contact() {
    return (
        <section
            id="contact"
            aria-labelledby="contact-title"
            className="border-t border-line bg-panel py-20 md:py-28"
        >
            <div className={wrap}>
                <h2
                    id="contact-title"
                    className="text-[clamp(2.2rem,5vw,3.5rem)] leading-[1.05]"
                >
                    Tell me what you want shipped
                </h2>
                <Button asChild className="mt-8 w-full sm:w-auto">
                    <BookLink />
                </Button>
                <ul className="mt-8 flex list-none flex-wrap gap-x-6 p-0">
                    <li>
                        <a href={`mailto:${email}`} className={textLink}>
                            {email}
                        </a>
                    </li>
                    {profiles.map((profile) => (
                        <li key={profile.href}>
                            <a
                                href={profile.href}
                                target="_blank"
                                rel="noopener noreferrer"
                                className={textLink}
                            >
                                {profile.label}
                                <span className="sr-only"> (opens in a new tab)</span>
                            </a>
                        </li>
                    ))}
                </ul>
            </div>
        </section>
    );
}

export function Page() {
    const [match, setMatch] = useState(null);
    const [prefill, setPrefill] = useState(null);
    const reduce = usePrefersReducedMotion();

    function onCapability(prompt) {
        setPrefill({ text: prompt, nonce: Date.now() });
        document.getElementById('chat')?.scrollIntoView({
            behavior: reduce ? 'auto' : 'smooth',
            block: 'start',
        });
    }

    return (
        <>
            <a
                href="#content"
                className="absolute left-4 top-3 z-30 inline-flex min-h-11 -translate-y-[140%] items-center rounded-[6px] bg-brass px-3 text-[15px] font-semibold text-ground focus:translate-y-0 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bone"
            >
                Skip to content
            </a>
            <SiteHeader />
            <main id="content">
                <Hero onMatch={setMatch} prefill={prefill} />
                <WhatWeCanBuild onPick={onCapability} />
                <Projects match={match} />
                <About />
                <Services />
                <Contact />
            </main>
            <footer className="border-t border-line">
                <div className={`${wrap} py-6`}>
                    <p className="m-0 max-w-none text-sm text-quiet">
                        Shaun Offenbacher, Salt Lake City
                    </p>
                </div>
            </footer>
        </>
    );
}
