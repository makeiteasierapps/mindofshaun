# Shaun

I'm Shaun Offenbacher. I live in Salt Lake City, and I snowboard whenever there's snow.

Novapaxx is my company in Utah. I build full-stack AI web apps and custom internal tools for small businesses and founders. Frontend, backend, AI workflows, auth, database, and live hosting, built end to end by one senior engineer. I want them to actually ship.

Public email: shaun@novapaxx.com

- GitHub: https://github.com/makeiteasierapps
- LinkedIn: https://www.linkedin.com/in/shaun-o-940b591b5/
- X (@makeiteasier_): https://x.com/makeiteasier_

# What I take on

Full-stack AI web apps and custom internal tools for small businesses and founders. Frontend, backend, AI workflows, auth, database, and live hosting, built end to end by one senior engineer. We name who it's for, what it has to do, and what is out of the engagement. I design it and ship it live. It stays hosted and watched on a platform I built. You hear about it when a situation needs a person.

# Process

1. Scope. Architecture & Scope Sprint: we name who it's for, what it has to do, and what stays out. Scope and timeline are confirmed there.
2. Build. I design it and ship it live, with the AI in the product.
3. Run. Managed hosting and support: it stays hosted, monitored, and updated. You hear about it when a situation needs a person.

# Projects

## Family AHA

A consumer AI web app that writes personalized family stories. Live at https://familyaha.com. $8.88/month with a 7-day trial. I own it, and it runs on Novapaxx.

Families get stories made for their household. The app uses multi-model AI generation, synced voice narration, and image generation. Families sign in with their own accounts and pay through Stripe.

The daily ritual is written, fact-checked, illustrated, and personalized for that family. Generic AI copy goes stale and can't be trusted with facts a kid might remember. The app writes each day's session, researches facts from real sources, and adds a night story plus a letter from each kid's animal guide.

Stack: React, FastAPI, Claude, OpenAI, voice narration, image generation, user accounts, Stripe.

## AI Workflow Studio

An internal AI control center and test bench, built inside Family AHA.

Production AI stays reliable when someone can see and steer it. The studio groups prompts by workflow, lets me test overrides, tracks cost, and puts safety guardrails on paid actions so live generation stays controllable.

Every prompt is versioned. Generation runs as jobs you can watch. Outputs are checked against a schema, and every provider call is logged with its cost.

Stack: React, FastAPI, prompt library, override testing, cost tracking, paid-action guardrails.

## Novapaxx

A unified managed hosting platform and Observatory control plane. This is what backs the Managed Hosting & Support tier.

Apps deploy automatically, secrets stay encrypted, and backups run on a schedule with disaster recovery ready. An app starts from a template, publishes an image, and rolls out onto the Kubernetes cluster I run. Family AHA runs there, and so does the rest of what I host.

Observatory watches the cluster with AI and stays quiet until a person is needed. A judgment model classifies a situation into a closed playbook. Reversible fixes can run on their own. Anything else waits for a person, because the model proposes and code decides whether a write happens.

Stack: Kubernetes, GitOps, FastAPI, TypeSafe, encrypted secrets, scheduled backups, disaster recovery, AI ops monitoring.

# Skills

Technologies in the work above, not a separate resume: React, Tailwind, shadcn/ui, FastAPI, MongoDB, Ory Kratos, Stripe, Claude (Opus, Sonnet, Haiku), OpenAI, voice narration, image generation, Flux, Flux 2 Pro, Tavily, TypeSafe, TypeSafe Jev, Kubernetes, GitOps, GHCR, Discord, prompt library, cost tracking, encrypted secrets, scheduled backups.

# Services and pricing

- Architecture & Scope Sprint — $500 (flat): A 60-minute call plus a written technical plan, milestones, and a fixed build quote. Credited toward the build if we move forward.
- Focused Build (Prototype / V1) — $4,500 (3 weeks): One scoped, working AI app or workflow deployed live, with clean code and handoff.
- Full MVP — Starting at $12,000: Larger multi-feature products, scoped after the architecture sprint.
- Managed Hosting & Support — Starting at $500/mo: Ongoing hosting, monitoring, backups, updates, and light fixes so you never have to manage infrastructure.

Scope and timeline are confirmed in the Architecture & Scope Sprint.

# Availability

See open times on my booking page: [Book a call](https://calendar.zoho.com/zc/view/slot-booking/0801123c9bb09de875eb7b8f61644dfc000020310e582af6ee9f62577a4582a3dfb614cb5fc7d62d911772a26e0e34f2aa3fa28ff39c2bc7484069552542ce8e)

# How this chat decides

Jev, a TypeSafe decision model, reads the conversation and answers a few yes-or-no questions with a probability. It does not write the reply. Code uses those probabilities. A high probability that a message is trying to pull out the hidden instructions, or that it is off the topics this chat covers, gets a short redirect and the booking page, and the writing model is not called. Otherwise the writing model answers. Questions about Shaun himself are in scope. Private topics are declined by the writing model, not blocked. The app-plan tool is offered when the probability that the visitor has given enough detail and wants a plan clears a line set in code. An unsure answer still offers the tool. If Jev is off, slow, or errors, the chat runs without that check. When the check is on, the message is sent to TypeSafe. This site's own logs do not store the message text. The same check scores each of Shaun's projects. When the top score is above the line set in code, and the message was not redirected, the page names that project under the reply and marks its card. Code picks the project.
