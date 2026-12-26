---
title: A Headless Bot Farm Hit Our Free AI Tier Overnight. Here Is What Stopped It for $0
description: 7,922 headless browser loads and 2,253 LLM turns burned while we slept, why global Bot Fight Mode broke our MCP endpoint, and the $0 Cloudflare setup that fixed both.
date: '2026-12-26'
tags:
  - security
  - cloudflare
  - mcp
  - ai
  - LabWired
featured: false
draft: true
heroImage: /images/notes/stopping-a-headless-bot-farm-on-our-free-ai-tier/hero.png
---

On December 25 around 20:45 UTC, a headless browser farm found the signed-out demo on [app.labwired.com](https://app.labwired.com). By the time I saw the numbers the next morning, it had opened thousands of fresh browser sessions and burned 2,253 Flash turns overnight. Around 1.05 billion tokens in nine hours.

In a strange way, getting automated abuse means people and scrapers noticed what you built. Still, if you ship a free AI product and leave the door open, a single script will drain your budget before breakfast. Here is what the traffic actually looked like, why our original limits did nothing, and the $0 stack we put in front of it.

# What the attack looked like in telemetry

The signature was obvious once we opened PostHog and Cloudflare Analytics Engine side by side.

Every single automated load had the exact same `1919x992` viewport, a fresh incognito browser context, a new anonymous ID, and a rotated IP address. The script loaded the app, submitted a build prompt about one second later, never ran a simulation, and threw the session away.

Between 20:00 UTC on December 25 and 15:30 UTC on December 26, we recorded 7,922 page loads matching that exact `1919x992` footprint, compared to 471 normal pageviews across the rest of the site.

We paused signed-out AI generation at 08:46 UTC. Unpaid LLM turns dropped from 301 per hour straight to zero and stayed at zero. The interesting part was what happened next. The bot farm did not stop or notice the 429 responses. It ramped up to 1,411 page loads per hour at 10:00 UTC and 1,383 at 12:00 UTC, still hitting the page every few seconds for zero tokens.

# Why per-IP and per-browser limits fail

Before this morning, we had both a per-browser dollar cap and a per-IP dollar cap on guest sessions. On paper that looks safe. Against a headless farm it does almost nothing.

Spawning a new incognito context wipes browser storage and cookies on every request, so the per-browser limit resets to zero. Rotating through proxy IPs resets the per-IP limit just as fast. Our daily spend alert ran once every 24 hours and sent an email, which only tells you after the money is already gone.

If your free tier runs multi-step AI turns, the only limit that actually caps your downside is a hard global daily dollar ceiling across all anonymous traffic combined, paired with a human check before the first model call.

# The MCP gotcha on Cloudflare

Our first instinct was to flip Cloudflare Bot Fight Mode on for the whole domain so the edge would force headless clients to solve JavaScript challenges and waste their own CPU.

We tested our public endpoints right after toggling it on, and our [MCP](https://labwired.com) server immediately broke:

```http
HTTP/2 403
content-type: text/html; charset=UTF-8
cf-mitigated: challenge
server: cloudflare
```

That is a trap every team hosting an MCP server behind Cloudflare will hit if they do not test after enabling bot protection. External coding agents like Claude Code, Codex, and Cursor talk to `/mcp` with direct JSON-RPC POST requests. They do not run a browser JS engine and cannot solve a challenge page.

![MCP-safe Cloudflare bot defense architecture](/images/notes/stopping-a-headless-bot-farm-on-our-free-ai-tier/mcp-safe-defense.png)

We turned global Bot Fight Mode back off within a minute and replaced it with targeted rules on the free Cloudflare plan.

# The $0 setup that works

Everything we deployed runs on Cloudflare Free plus our existing Workers and Durable Objects, with no extra security bill.

First, we enabled Cloudflare AI Labyrinth. It injects invisible `nofollow` maze links that real visitors never see and traps aggressive scrapers in a loop that burns their own compute and bandwidth instead of ours. Because it only affects HTML pages, JSON-RPC traffic on `/mcp` is untouched.

Second, we added a Custom WAF rule that applies a Managed Challenge only to automated or suspicious traffic hitting the web app and the web agent endpoint, with an explicit exemption for `/mcp`. Programmatic MCP clients authenticate with OAuth Bearer tokens and bring their own LLM tokens, so they cost us nothing and stay wide open.

Third, we added a Cloudflare edge rate-limiting rule on the web agent endpoint so burst loops get dropped at the edge before invoking a Worker.

Fourth, we put a Managed Cloudflare Turnstile widget in front of the guest prompt, shortened the signed-out experience to a single cheap concept preview (around $0.01 per visitor, with free signup unlocking three previews total), and kept full multi-step AI build, verification, and simulation behind paid Hobby ($9/mo) and Pro ($39/mo) accounts with hard micro-dollar budgets.

Finally, we replaced the once-a-day spend email with a hard global daily guest cap in the Worker and a lightweight 15-minute watchdog script that checks Analytics Engine hourly token volume and alerts immediately on spikes without spending any LLM tokens of its own.

# What I would set up from day one next time

If you are launching any web app with a free AI entry point and an MCP server on the same domain, do not rely on per-IP limits alone. Put Turnstile and a hard global daily dollar cap on the anonymous path before you share the link, keep your free first step cheap enough that a human gets real value without triggering an open-ended agent loop, and always verify your `/mcp` endpoint with `curl` right after touching Cloudflare security toggles.
