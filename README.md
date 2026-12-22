<img src="./assets/header.svg" width="100%" alt="A diff. Removed: I know how this works. Added: I build it to find out. Then I rebuild it, because I understood it wrong the first time.">

I'm arcaenux, a software engineer in Ghana. I like the layer underneath: how the request travels, where the algorithm bends, why the abstraction leaks. Most of what I make is backend systems, developer tools and applied AI, and a lot of it is about how people learn.

## What I'm building

### [Dace](https://github.com/arcaenux/dace)

A desktop app for people who read deeply and write about what they read. Highlight a paper, write beside it, link the ideas, and see how they connect. Your library stays on your computer, with no account and no telemetry. [Download it](https://github.com/arcaenux/dace/releases/latest) for Windows or Linux.

<picture>
<source media="(prefers-color-scheme: dark)" srcset="./assets/dace-dark.webp">
<img src="./assets/dace-light.webp" width="100%" alt="Dace's notes view with sample notes: a list of linked notes beside a clean writing page.">
</picture>

&nbsp;

### [Course Rundown](https://course-rundown.vercel.app)

<picture>
<source media="(prefers-color-scheme: dark)" srcset="./assets/course-rundown-dark.webp">
<img src="./assets/course-rundown-light.webp" width="400" align="right" alt="Course Rundown's study dashboard.">
</picture>

Computer science courses you can poke at: live simulators, timed exams, past questions, and answers that stay hidden until you ask.

It has a working model of the fx-991EX calculator that walks you through matrix problems key by key. My first keypad didn't match the real one, so I rebuilt it.

[Open it](https://course-rundown.vercel.app) or [read the code](https://github.com/arcaenux/course-rundown).

<br clear="both"><br>

### [Serendipity](https://frontend-beta-seven-d8mahnzmd2.vercel.app)

<img src="./assets/serendipity.webp" width="400" align="right" alt="A Serendipity report, with hypotheses beside the papers they came from.">

Ask it a question. It finds real papers, proposes connections across fields, then hands them to a second model whose job is to argue back.

If the AI fails, you still keep the papers.

[Open it](https://frontend-beta-seven-d8mahnzmd2.vercel.app) or [read the code](https://github.com/arcaenux/serendipity).

<br clear="both"><br>

### [MINDSTEP](https://mindstep-eight.vercel.app)

<img src="./assets/mindstep.webp" width="400" align="right" alt="MINDSTEP's practice conversations.">

Free mental health literacy for Ghana. Short topic cards, a checked support directory, and conversations you can rehearse before you need them.

As the app puts it: knowledge doesn't answer the phone at 11pm. Practice does.

[Open it](https://mindstep-eight.vercel.app) or [read the code](https://github.com/arcaenux/mindstep).

<br clear="both"><br>

## Learned the hard way

- **Know which file the server actually reads.** Serendipity ran fine on my machine and crashed on Vercel. The missing package was in `requirements.txt`, but Vercel was reading `pyproject.toml`. [The fix](https://github.com/arcaenux/serendipity/commit/abb1b711c31e4d91c67ae598d4166b422837d0b2)
- **A streamed response can outlive the handler that started it.** My traces kept losing their context until I [rewrote the middleware](https://github.com/arcaenux/serendipity/commit/c2d87e33af53bd91f2fbe3f9db187aed39ba5539).
- **"Payment successful" in the browser proves nothing.** In [Invogen](https://github.com/arcaenux/invogen), an invoice is only paid when Paystack's signed webhook says so.

## Lately

<!-- log:start -->
- 22 Dec, **dace**: [Released v0.3.0](https://github.com/arcaenux/dace/releases/tag/v0.3.0)
- 21 Dec, **dace**: [Semantic links](https://github.com/arcaenux/dace/pull/23)
- 20 Dec, **serendipity**: [Capture complete SSE investigation traces](https://github.com/arcaenux/serendipity/commit/e50ded1f79ae6d3c6934e789d39a574d82f46e3a)
- 20 Dec, **serendipity**: [Preserve Sentry context across SSE streaming](https://github.com/arcaenux/serendipity/commit/c2d87e33af53bd91f2fbe3f9db187aed39ba5539)
- 17 Dec, **course-rundown**: [Match the fx-991EX keypad and allow slower playback](https://github.com/arcaenux/course-rundown/pull/4)
<!-- log:end -->

## Say hello

I'm open to internships, collaborations and open-source work. [Open an issue](https://github.com/arcaenux/arcaenux/issues/new) and tell me what you're building.

I mostly write TypeScript and Python, with Rust where Dace needs it. Smaller things on the bench: [RepoClue](https://github.com/arcaenux/RepoClue), for judging a repo before you clone it, and [SaveDat](https://github.com/arcaenux/SaveDat), for finding files that have no second copy.

<sub>Make it work. Make it clear. Make it fast. In that order.</sub>
