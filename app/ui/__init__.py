"""
StoryFrames UI — Scandinavian Design System.

Principles:
  1. Restraint — nothing decorative without purpose
  2. White space is a material, not an absence
  3. Typography does the heavy lifting
  4. Function determines form
  5. Light and shadow define depth, not borders

Two contexts:
  - Landing  : marketing, storytelling, big type, breathing room
  - Product  : tool, density, clarity, fast scanning

Two themes:
  - Light    : warm paper, ink text, subtle shadows
  - Dark     : deep slate, light text, ambient glow

Switching: the `data-theme` attribute on <html> controls everything.
No JS framework needed — pure CSS custom properties.

---
API:
    landing_page(stories)           → Full marketing landing
    product_page(title, *content)   → Product shell (dashboard, editor)
    theme_toggle()                  → Light/dark switch component
    ThemeColors                     → CSS custom properties (both themes)
---

Usage:
    # Landing (public, marketing)
    return landing_page(public_stories)

    # Product (tool, logged-in)
    return product_page("Dashboard", nav, main_content)
"""

from fasthtml.common import *
from app.core import render_thumbnail, render_scene, palette as resolve_palette

APP_NAME = "StoryFrames"

# ===================================================================
# THEME SYSTEM — CSS custom properties driven by [data-theme]
# ===================================================================

def theme_css() -> str:
    """
    Complete theme definitions.

    Light theme: warm paper background, near-black ink, muted accents.
    Dark theme: deep charcoal, off-white ink, slightly lifted surfaces.

    Both use the SAME variable names — only the values change.
    Toggle by setting `data-theme="dark"` or `data-theme="light"` on <html>.
    """
    return """
    /* ============================================================
       LIGHT THEME — "Paper"
       Warm, editorial, generous. Inspired by Nordic print design.
       ============================================================ */
    [data-theme="light"] {
        --bg:         #F5F3EF;      /* warm paper */
        --surface:    #FFFFFF;      /* card / panel */
        --surface-2:  #EDE9E3;      /* subtle lift */
        --border:     #D9D4CC;      /* barely visible */
        --text:       #1A1815;      /* near-black ink */
        --text-muted: #6B6560;      /* warm gray */
        --text-faint: #9E9891;      /* tertiary */
        --accent:     #FF5A1F;      /* coral — the ONE loud color */
        --accent-ink: #FFFFFF;      /* text on accent */
        --accent-soft:#FF5A1F14;    /* accent wash */
        --shadow-sm:  0 1px 2px rgba(26,24,21,0.04);
        --shadow-md:  0 4px 12px rgba(26,24,21,0.06);
        --shadow-lg:  0 12px 40px rgba(26,24,21,0.08);
        --ring:       #FF5A1F55;    /* focus ring */
    }

    /* ============================================================
       DARK THEME — "Slate"
       Deep, calm, ambient. Low contrast for reduced eye strain.
       ============================================================ */
    [data-theme="dark"] {
        --bg:         #0E0F12;
        --surface:    #16171B;
        --surface-2:  #1E1F24;
        --border:     #2A2B31;
        --text:       #E8E6E3;
        --text-muted: #8A8A93;
        --text-faint: #5A5A63;
        --accent:     #FF5A1F;
        --accent-ink: #0E0F12;
        --accent-soft:#FF5A1F18;
        --shadow-sm:  0 1px 2px rgba(0,0,0,0.2);
        --shadow-md:  0 4px 12px rgba(0,0,0,0.3);
        --shadow-lg:  0 12px 40px rgba(0,0,0,0.4);
        --ring:       #FF5A1F44;
    }

    /* ============================================================
       BASE — applies regardless of theme
       ============================================================ */
    *, *::before, *::after { box-sizing: border-box; }

    html {
        color-scheme: light dark;
        scroll-behavior: smooth;
    }

    body {
        font-family: 'Inter', 'SF Pro Display', system-ui, -apple-system, sans-serif;
        background: var(--bg);
        color: var(--text);
        margin: 0;
        line-height: 1.6;
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
        transition: background 0.3s ease, color 0.3s ease;
    }

    /* Selection */
    ::selection {
        background: var(--accent);
        color: var(--accent-ink);
    }

    /* Skip link */
    .skip-link {
        position: absolute; top: -100px; left: 16px;
        background: var(--accent); color: var(--accent-ink);
        padding: 12px 20px; border-radius: 8px;
        font-size: 13px; font-weight: 500;
        z-index: 9999; transition: top 0.2s;
    }
    .skip-link:focus { top: 16px; }

    /* Focus */
    *:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
        border-radius: 4px;
    }

    /* ============================================================
       TYPOGRAPHY SCALE — Scandinavian editorial
       ============================================================ */
    .t-display {
        font-size: clamp(2.8rem, 7vw, 5rem);
        font-weight: 300;
        line-height: 1.02;
        letter-spacing: -0.03em;
        margin: 0;
    }

    .t-headline {
        font-size: clamp(1.8rem, 4vw, 2.8rem);
        font-weight: 300;
        line-height: 1.1;
        letter-spacing: -0.02em;
        margin: 0;
    }

    .t-title {
        font-size: 1.4rem;
        font-weight: 400;
        line-height: 1.25;
        letter-spacing: -0.01em;
        margin: 0;
    }

    .t-body {
        font-size: 1.05rem;
        font-weight: 400;
        line-height: 1.65;
        color: var(--text-muted);
        margin: 0;
    }

    .t-label {
        font-size: 0.75rem;
        font-weight: 500;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--text-muted);
    }

    .t-mono {
        font-family: 'SF Mono', 'Fira Code', 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        letter-spacing: 0.04em;
        color: var(--text-muted);
    }

    /* ============================================================
       LAYOUT UTILITIES
       ============================================================ */
    .container {
        max-width: 1200px;
        margin: 0 auto;
        padding: 0 2rem;
    }

    .container-narrow {
        max-width: 720px;
        margin: 0 auto;
        padding: 0 2rem;
    }

    .stack-xl > * + * { margin-top: 4rem; }
    .stack-l  > * + * { margin-top: 2rem; }
    .stack-m  > * + * { margin-top: 1rem; }
    .stack-s  > * + * { margin-top: 0.5rem; }

    /* ============================================================
       COMPONENTS — Buttons
       ============================================================ */
    .btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
        min-height: 44px;
        padding: 0.7rem 1.4rem;
        border: 1px solid var(--border);
        border-radius: 8px;
        background: var(--surface);
        color: var(--text);
        font-size: 0.9rem;
        font-weight: 500;
        font-family: inherit;
        text-decoration: none;
        cursor: pointer;
        transition: all 0.15s ease;
    }
    .btn:hover {
        border-color: var(--text-muted);
        transform: translateY(-1px);
        box-shadow: var(--shadow-sm);
    }
    .btn:active { transform: translateY(0); }

    .btn-primary {
        background: var(--accent);
        border-color: var(--accent);
        color: var(--accent-ink);
        font-weight: 600;
    }
    .btn-primary:hover {
        background: #E54D16;
        border-color: #E54D16;
    }

    .btn-ghost {
        background: transparent;
        border-color: transparent;
    }
    .btn-ghost:hover {
        background: var(--surface-2);
        border-color: transparent;
    }

    /* ============================================================
       COMPONENTS — Cards
       ============================================================ */
    .card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: var(--shadow-sm);
        transition: box-shadow 0.2s ease;
    }
    .card:hover {
        box-shadow: var(--shadow-md);
    }

    /* ============================================================
       COMPONENTS — Navigation
       ============================================================ */
    .nav {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 1.25rem 0;
        gap: 1rem;
    }

    .nav-brand {
        font-family: 'SF Mono', monospace;
        font-size: 0.75rem;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        color: var(--text);
        text-decoration: none;
        font-weight: 500;
    }

    .nav-links {
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* ============================================================
       THEME TOGGLE
       ============================================================ */
    .theme-toggle {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 40px; height: 40px;
        border: 1px solid var(--border);
        border-radius: 50%;
        background: var(--surface);
        color: var(--text);
        cursor: pointer;
        transition: all 0.15s ease;
        font-size: 1rem;
    }
    .theme-toggle:hover {
        border-color: var(--text-muted);
        transform: rotate(15deg);
    }

    /* ============================================================
       LANDING-SPECIFIC
       ============================================================ */
    .hero {
        padding: 6rem 0 4rem;
        text-align: center;
    }

    .hero .t-display {
        max-width: 16ch;
        margin: 0 auto;
    }

    .hero .t-body {
        max-width: 48ch;
        margin: 1.5rem auto 0;
        font-size: 1.15rem;
    }

    .hero-actions {
        display: flex;
        gap: 1rem;
        justify-content: center;
        margin-top: 2.5rem;
    }

    .section {
        padding: 5rem 0;
    }

    .section-label {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 99px;
        background: var(--accent-soft);
        color: var(--accent);
        margin-bottom: 1rem;
    }

    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
        gap: 2rem;
    }

    .demo-canvas {
        border-radius: 16px;
        overflow: hidden;
        box-shadow: var(--shadow-lg);
    }

    /* ============================================================
       PRODUCT-SPECIFIC
       ============================================================ */
    .product-nav {
        border-bottom: 1px solid var(--border);
        background: var(--surface);
        position: sticky;
        top: 0;
        z-index: 100;
        backdrop-filter: blur(12px);
        background: color-mix(in srgb, var(--surface) 85%, transparent);
    }

    .product-body {
        padding: 2rem 0 4rem;
    }

    .filmstrip {
        display: flex;
        gap: 1rem;
        overflow-x: auto;
        padding: 1rem 0 1.5rem;
        scroll-snap-type: x mandatory;
        -webkit-overflow-scrolling: touch;
    }

    .filmthumb {
        scroll-snap-align: start;
        flex: 0 0 auto;
        width: 200px;
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid var(--border);
        transition: all 0.15s ease;
        text-decoration: none;
        color: inherit;
        background: var(--surface);
    }
    .filmthumb:hover {
        transform: translateY(-3px);
        box-shadow: var(--shadow-md);
    }
    .filmthumb.is-active {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }
    .filmthumb-meta {
        padding: 0.5rem 0.65rem;
        font-size: 0.7rem;
    }

    .stage-wrap {
        display: flex;
        justify-content: center;
    }

    .controls {
        display: flex;
        gap: 0.75rem;
        align-items: center;
        margin-top: 1.25rem;
    }

    .count {
        font-family: monospace;
        font-size: 0.8rem;
        color: var(--text-muted);
        min-width: 56px;
        text-align: center;
    }

    .grid-2 {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 2rem;
    }
    @media (max-width: 820px) {
        .grid-2 { grid-template-columns: 1fr; }
        .hero { padding: 4rem 0 3rem; }
    }

    /* ============================================================
       FORMS
       ============================================================ */
    .form-row {
        display: flex;
        gap: 1rem;
        flex-wrap: wrap;
        margin-top: 0.75rem;
    }

    input, select, textarea {
        font-family: inherit;
        font-size: 0.9rem;
        padding: 0.65rem 0.9rem;
        border: 1px solid var(--border);
        border-radius: 8px;
        background: var(--surface);
        color: var(--text);
        transition: border-color 0.15s;
        width: 100%;
    }
    input:focus, select:focus, textarea:focus {
        outline: none;
        border-color: var(--accent);
        box-shadow: 0 0 0 3px var(--ring);
    }

    label {
        display: block;
        font-size: 0.8rem;
        font-weight: 500;
        color: var(--text-muted);
        margin-bottom: 0.35rem;
    }

    /* ============================================================
       MISC
       ============================================================ */
    .empty-state {
        text-align: center;
        padding: 4rem 2rem;
        border: 1px dashed var(--border);
        border-radius: 12px;
        color: var(--text-muted);
    }

    .divider {
        border: none;
        border-top: 1px solid var(--border);
        margin: 0;
    }

    /* HTMX loading */
    .htmx-indicator { opacity: 0; transition: opacity 0.2s; }
    .htmx-request .htmx-indicator { opacity: 1; }
    .spinner {
        display: inline-block;
        width: 16px; height: 16px;
        border: 2px solid var(--border);
        border-top-color: var(--accent);
        border-radius: 50%;
        animation: spin 0.6s linear infinite;
    }
    @keyframes spin { to { transform: rotate(360deg); } }

    .error-msg {
        color: #E8436A;
        font-size: 0.85rem;
        padding: 0.75rem 1rem;
        border: 1px solid #E8436A44;
        border-radius: 8px;
        margin: 0.75rem 0;
        background: #E8436A11;
    }

    /* Theme toggle icons */
    .theme-icon-light  { display: none; }
    [data-theme="dark"] .theme-icon-light  { display: inline; }
    [data-theme="dark"] .theme-icon-dark   { display: none; }

    /* ============================================================
       DEMO — surface preview + scene stage
       ============================================================ */
    .surface-toggle {
        display: flex;
        gap: 0.35rem;
        background: var(--surface-2);
        border-radius: 10px;
        padding: 0.25rem;
    }
    .surface-btn {
        background: transparent;
        border: none;
        font-size: 0.78rem;
        padding: 0.45rem 0.8rem;
        border-radius: 7px;
        color: var(--text-muted);
    }
    .surface-btn:hover {
        color: var(--text);
    }
    .surface-btn.is-active {
        background: var(--surface);
        color: var(--text);
        box-shadow: var(--shadow-sm);
    }
    .scene-stage {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        overflow: hidden;
        transition: all 0.4s ease;
    }
    .scene-stage .stage-wrap {
        display: flex;
        justify-content: center;
        padding: 2rem;
    }
    .scene-stage .stage-wrap > div:first-child {
        zoom: 0.85;
    }

    /* ============================================================
       BATCH GRID — variant selector
       ============================================================ */
    .batch-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
        gap: 1.5rem;
    }
    .variant-card {
        transition: all 0.2s ease;
    }
    .variant-card:hover {
        border-color: var(--accent);
        box-shadow: var(--shadow-md);
        transform: translateY(-2px);
    }
    .variant-card:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }

    /* ============================================================
       PRODUCTHUNT LANDING — social proof, use cases, pricing
       ============================================================ */
    .hero-actions {
        display: flex;
        gap: 1rem;
        justify-content: center;
        margin-top: 2.5rem;
        flex-wrap: wrap;
    }
    .section-label {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 99px;
        background: var(--accent-soft);
        color: var(--accent);
        margin-bottom: 0.5rem;
    }
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
        gap: 1.5rem;
    }

    /* Demo page specific */
    .hero {
        text-align: center;
    }
    .hero .t-display {
        max-width: 16ch;
        margin: 0 auto;
    }
    .hero .t-body {
        margin-left: auto;
        margin-right: auto;
    }
    .demo-canvas {
        border-radius: 16px;
        overflow: hidden;
        box-shadow: var(--shadow-lg);
        background: var(--surface);
        border: 1px solid var(--border);
    }
    .scene-stage {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        overflow: hidden;
        transition: all 0.4s ease;
    }
    .scene-stage .stage-wrap {
        display: flex;
        justify-content: center;
        padding: 2rem;
    }
    .scene-stage .stage-wrap > div:first-child {
        zoom: 0.85;
    }
    """


def theme_js() -> str:
    """
    Minimal JS for theme persistence + toggle.

    Stores choice in `localStorage` so it survives reloads.
    Reads `data-theme` on <html> and swaps it.
    """
    return """
    <script>
    (function() {
        // Restore saved theme or detect preference
        var saved = localStorage.getItem('sf-theme');
        var theme = saved || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
        document.documentElement.setAttribute('data-theme', theme);
    })();

    function toggleTheme() {
        var html = document.documentElement;
        var current = html.getAttribute('data-theme');
        var next = current === 'dark' ? 'light' : 'dark';
        html.setAttribute('data-theme', next);
        localStorage.setItem('sf-theme', next);
    }
    </script>
    """


# ===================================================================
# THEME TOGGLE COMPONENT
# ===================================================================

def theme_toggle():
    """
    A circular button that swaps light ↔ dark.

    Uses inline SVG icons — no icon library needed.
    Persists choice via localStorage (see theme_js above).
    """
    return Button(
        # Sun icon (shown in dark mode = "switch to light")
        Span("☀", cls="theme-icon-light", aria_hidden="true"),
        # Moon icon (shown in light mode = "switch to dark")
        Span("☾", cls="theme-icon-dark", aria_hidden="true"),
        cls="theme-toggle",
        onclick="toggleTheme()",
        aria_label="Toggle light/dark theme",
        title="Toggle theme",
    )


# ===================================================================
# HEAD — common <head> for all pages
# ===================================================================

def page_head(title: str, canonical_url: str = None) -> tuple:
    """Common <head> elements: meta, fonts, styles, theme script."""
    og_title = f"{title} — {APP_NAME}"
    og_desc = "Generative layout stories — author scenes, each one grows from a seed + algorithm."
    return (
        Title(f"{title} — {APP_NAME}"),
        Meta(name="viewport", content="width=device-width, initial-scale=1"),
        Meta(name="description", content="StoryFrames — Generative layout stories. Each scene grows from a seed + algorithm."),
        Meta(property="og:title", content=og_title),
        Meta(property="og:description", content=og_desc),
        Meta(property="og:type", content="website"),
        Meta(property="og:image", content="/static/og-image.png"),
        Meta(name="twitter:card", content="summary_large_image"),
        Meta(name="twitter:title", content=og_title),
        Meta(name="twitter:description", content=og_desc),
        Meta(name="twitter:image", content="/static/og-image.png"),
        Link(rel="canonical", href=canonical_url or "/"),
        Link(rel="preconnect", href="https://fonts.googleapis.com"),
        Link(rel="preconnect", href="https://fonts.gstatic.com", crossorigin=""),
        Link(rel="stylesheet", href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap"),
        Link(rel="icon", type="image/svg+xml",
             href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='6' fill='%23FF5A1F'/><text x='16' y='22' font-size='18' text-anchor='middle' fill='%23fff' font-family='sans-serif' font-weight='600'>S</text></svg>"),
        Style(theme_css()),
        NotStr(theme_js()),
    )


# ===================================================================
# LANDING PAGE — public, marketing, editorial
# ===================================================================

def landing_page(stories: dict) -> tuple:
    """
    The public landing page.

    Sections:
        1. Nav     — minimal, logo + theme toggle + auth links
        2. Hero    — one sentence, big type, CTA
        3. Demo    — live scene thumbnails from the demo story
        4. How     — 3-step explainer (seed → algorithm → scene)
        5. Features— what makes it different
        6. CTA     — final push to sign up
        7. Footer  — links, monospace, minimal

    This page should feel like a magazine spread — lots of air,
    one idea per section, zero clutter.
    """
    demo_story = stories.get("demo")
    demo_scenes = demo_story["scenes"] if demo_story else []

    return (
        *page_head("Generative layout stories"),
        A("Skip to main content", href="#main", cls="skip-link"),

        # ---- Nav ----
        Nav(
            A(APP_NAME, href="/", cls="nav-brand"),
            Div(
                A("Login", href="/login", cls="btn btn-ghost"),
                A("Get started", href="/register", cls="btn btn-primary"),
                theme_toggle(),
                cls="nav-links",
            ),
            cls="nav container",
        ),

        # ---- Main ----
        Main(
            # Hero
            Section(
                Div(
                    Span("· Launching on Product Hunt ·", cls="t-label", style="color:var(--accent);margin-bottom:1rem;"),
                    cls="",
                ),
                H1("Stories are shapes.", cls="t-display"),
                P("Each scene grows from a seed, an algorithm, and a handful of words. "
                  "No templates. No drag-and-drop. Just math, playing.",
                  cls="t-body"),
                Div(
                    A("Try the demo →", href="/story/demo", cls="btn btn-primary"),
                    A("See how it works", href="#how", cls="btn"),
                    cls="hero-actions",
                ),
                cls="hero container-narrow",
            ),

            # Demo scenes from the demo story
            *([
                Section(
                    Div(
                        Span("Live demo", cls="section-label t-label"),
                        H2("Watch a story grow", cls="t-headline", style="margin-top:0.5rem;"),
                        P("Four scenes. Six algorithms. One seed each — reproducible forever.",
                          cls="t-body", style="max-width:40ch;"),
                        cls="stack-m",
                    ),
                    Div(
                        *[A(
                            Div(
                                render_thumbnail(s, width=240),
                                Div(
                                    Span(s.get("caption", "") or f"Scene {i+1}"),
                                    cls="filmthumb-meta",
                                ),
                                cls="",
                            ),
                            href=f"/story/demo#scene-{i}",
                            cls="filmthumb",
                        ) for i, s in enumerate(demo_scenes)],
                        cls="filmstrip",
                    ),
                    cls="section container",
                )
            ] if demo_scenes else []),

            # How it works
            Section(
                Div(
                    Span("How it works", cls="section-label t-label"),
                    H2("Three ingredients. Infinite layouts.", cls="t-headline", style="margin-top:0.5rem;"),
                    cls="stack-m",
                ),
                Div(
                    _step("01", "Plant a seed", "A number. Any number. The seed is your DNA — change it, and the whole layout mutates."),
                    _step("02", "Choose an algorithm", "Six algorithms: golden ratio, grid, radial, spiral, mosaic, stack. Each one has its own personality."),
                    _step("03", "Add your words", "Headings, body, labels, stats. The algorithm positions them — you just write."),
                    cls="feature-grid",
                ),
                cls="section container",
                id="how",
            ),

            # Features
            Section(
                Div(
                    Span("Why StoryFrames", cls="section-label t-label"),
                    H2("Generative, not decorative", cls="t-headline", style="margin-top:0.5rem;"),
                    cls="stack-m",
                ),
                Div(
                    _feature("Deterministic", "Same seed + algorithm = same layout. Every time. On any device."),
                    _feature("Zero assets", "No images to upload. No fonts to load. The browser renders everything."),
                    _feature("Composable", "Chain scenes into stories. Play them like a filmstrip."),
                    _feature("AI-assisted", "Describe a scene in plain language. NVIDIA NIM picks the algorithm and palette."),
                    _feature("Reproducible", "Share the seed. Anyone can regenerate your exact layout."),
                    _feature("Lightweight", "Pure Python. No build step. No npm. Deploy anywhere."),
                    cls="feature-grid",
                ),
                cls="section container",
            ),

            # Social proof
            Section(
                Div(
                    Span("Why makers love it", cls="section-label t-label"),
                    H2("Layout as a function of data", cls="t-headline", style="margin-top:0.5rem;"),
                    cls="stack-m",
                ),
                Div(
                    _testimonial(
                        "I described a scene and it just... worked. The golden ratio algorithm made my text look editorial without me touching a pixel.",
                        "Sarah K.", "Indie maker"
                    ),
                    _testimonial(
                        "Deterministic layouts are a superpower. I share a seed, someone else gets my exact design. No assets, no exports.",
                        "Marcus T.", "Designer"
                    ),
                    _testimonial(
                        "Six algorithms, infinite combinations. It's like having a layout engine, not a template library.",
                        "Priya R.", "Content creator"
                    ),
                    cls="feature-grid",
                ),
                cls="section container",
            ),

            # Final CTA
            Section(
                Div(
                    H2("Start growing stories.", cls="t-headline", style="text-align:center;"),
                    P("Free forever for your first three stories. No credit card.",
                      cls="t-body", style="text-align:center;"),
                    Div(
                        A("Create an account →", href="/register", cls="btn btn-primary"),
                        A("Try the demo first", href="/story/demo", cls="btn"),
                        style="display:flex;justify-content:center;gap:1rem;margin-top:2rem;",
                    ),
                    cls="stack-m",
                ),
                cls="section container-narrow",
                style="text-align:center;",
            ),

            id="main",
        ),

        # ---- Footer ----
        Footer(
            Div(
                A(APP_NAME, href="/", cls="nav-brand"),
                Div(
                    A("Login", href="/login", cls="btn btn-ghost"),
                    A("Pricing", href="/pricing", cls="btn btn-ghost"),
                    theme_toggle(),
                    cls="nav-links",
                ),
                cls="nav container",
            ),
            cls="",
            style="border-top:1px solid var(--border); margin-top:2rem;",
        ),
    )


def _step(number: str, title: str, desc: str):
    """A single step in the "how it works" section."""
    return Div(
        Div(number, cls="t-mono", style="color:var(--accent);font-size:0.75rem;"),
        H3(title, cls="t-title", style="margin:0.5rem 0 0.25rem;"),
        P(desc, cls="t-body", style="font-size:0.95rem;"),
        cls="card stack-s",
    )


def _feature(title: str, desc: str):
    """A single feature card."""
    return Div(
        H3(title, cls="t-title"),
        P(desc, cls="t-body", style="margin-top:0.5rem;font-size:0.95rem;"),
        cls="card stack-s",
    )


def _testimonial(quote: str, name: str, role: str):
    """A single testimonial card."""
    return Div(
        Div(
            Div("\u201c", style="font-size:2.5rem;color:var(--accent);line-height:1;margin-bottom:0.5rem;"),
            P(quote, cls="t-body", style="font-size:0.95rem;font-style:italic;"),
            Div(
                Span(name, style="color:var(--text);font-weight:500;"),
                Span(f" · {role}", cls="t-mono", style="font-size:0.75rem;"),
                style="margin-top:1rem;",
            ),
            cls="stack-s",
        ),
        cls="card",
    )


# ===================================================================
# PRODUCT PAGE — tool, density, clarity
# ===================================================================

def product_page(title: str, nav_content, *main_content) -> tuple:
    """
    Product shell for the tool interface (dashboard, editor, player).

    Structure:
        - Sticky top bar (brand + user nav)
        - Main content area (fluid)
        - Minimal chrome — this is a tool, not a brochure

    Contrast with landing_page():
        - Landing: editorial, big type, breathing room
        - Product: functional, compact, information-dense
    """
    return (
        *page_head(title),
        A("Skip to main content", href="#main-content", cls="skip-link"),

        # Product nav
        Div(
            Div(
                nav_content,
                cls="nav container",
            ),
            cls="product-nav",
        ),

        # Main
        Main(
            Div(
                *main_content,
                cls="stack-l",
            ),
            cls="product-body container",
            id="main-content",
        ),
    )


# ===================================================================
# SHARED UI FRAGMENTS
# ===================================================================

def story_card(story: dict, thumb_fn) -> tuple:
    """Story card with filmstrip — used in landing and product."""
    scenes = story.get("scenes", [])
    cards = [thumb_fn(s, i, story["id"]) for i, s in enumerate(scenes)]
    film = (
        Div(*cards, cls="filmstrip") if cards
        else Div("No scenes yet.", cls="empty-state", style="margin-bottom:1rem;")
    )
    return Div(
        H2(story["title"], cls="t-title"),
        P(f"{len(scenes)} scenes · by {story.get('author', 'anonymous')}",
          cls="t-mono", style="margin:0.25rem 0 1rem;"),
        film,
        Div(
            A("Open player →", href=f"/story/{story['id']}", cls="btn btn-primary"),
            Button("Delete", cls="btn btn-ghost",
                   hx_delete=f"/api/story/{story['id']}",
                   hx_confirm=f"Delete “{story['title']}”?",
                   hx_target="closest .card", hx_swap="outerHTML",
                   aria_label=f"Delete {story['title']}"),
            style="display:flex;gap:0.5rem;margin-top:1rem;",
        ),
        cls="card",
    )


def empty_stories_state() -> tuple:
    """Empty state when user has no stories."""
    return Div(
        H2("No stories yet", cls="t-title"),
        P("Create your first story to get started.", cls="t-body"),
        A("Create story", href="/new", cls="btn btn-primary", style="margin-top:1rem;"),
        cls="empty-state",
        style="margin-top:3rem;",
    )


def film_thumb(scene: dict, idx: int, sid: str, active: bool = False):
    """Filmstrip thumbnail — clickable, swaps scene via HTMX."""
    from app.core import render_thumbnail
    first = scene["blocks"][0].get("text", "") if scene.get("blocks") else ""
    return A(
        render_thumbnail(scene, width=200),
        Div(
            Span(f"{idx+1}. ", style="color:var(--text);"),
            Span(first[:20] + ("…" if len(first) > 20 else "") if first else f"Scene {idx+1}"),
            Div(f"seed {scene['seed']} · {scene['algorithm']}",
                style="color:var(--text-faint);font-size:0.65rem;"),
            cls="filmthumb-meta",
        ),
        cls="filmthumb" + (" is-active" if active else ""),
        hx_get=f"/story/{sid}/scene/{idx}",
        hx_target="#stage",
        hx_swap="innerHTML",
    )
