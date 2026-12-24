<p>
<picture>
<source media="(max-width: 600px)" srcset="./assets/hero-mobile.svg">
<img src="./assets/hero.svg" width="100%" alt="arcaenux, a software engineer in Ghana working on backend systems, developer tools and applied AI. Open to internships, collaborations and open source.">
</picture>
</p>

I like the layer underneath: how the request travels, where the algorithm bends, why the abstraction leaks. I build things to understand them, then rebuild them because I understood them wrong the first time.

## Selected work

<p align="center">
<a href="https://github.com/arcaenux/dace/releases/latest"><img src="./assets/card-dace.svg" width="415" alt="Dace: read, highlight and write in one offline desktop app. Download."></a>
<a href="https://course-rundown.vercel.app"><img src="./assets/card-course-rundown.svg" width="415" alt="Course Rundown: interactive computer science courses. Open the site."></a>
<a href="https://frontend-beta-seven-d8mahnzmd2.vercel.app"><img src="./assets/card-serendipity.svg" width="415" alt="Serendipity: finds real papers and links ideas across fields. Open the site."></a>
<a href="https://mindstep-eight.vercel.app"><img src="./assets/card-mindstep.svg" width="415" alt="MINDSTEP: free mental health literacy for Ghana. Open the site."></a>
</p>

<p align="center"><sub>Source: <a href="https://github.com/arcaenux/dace">dace</a> · <a href="https://github.com/arcaenux/course-rundown">course-rundown</a> · <a href="https://github.com/arcaenux/serendipity">serendipity</a> · <a href="https://github.com/arcaenux/mindstep">mindstep</a> · also <a href="https://github.com/arcaenux/invogen">invogen</a>, <a href="https://github.com/arcaenux/RepoClue">RepoClue</a> and <a href="https://github.com/arcaenux/SaveDat">SaveDat</a></sub></p>

## Lately

<!-- log:start -->
- 22 Dec, **dace**: [Released v0.3.0](https://github.com/arcaenux/dace/releases/tag/v0.3.0)
- 21 Dec, **dace**: [Semantic links](https://github.com/arcaenux/dace/pull/23)
- 20 Dec, **serendipity**: [Capture complete SSE investigation traces](https://github.com/arcaenux/serendipity/commit/e50ded1f79ae6d3c6934e789d39a574d82f46e3a)
- 20 Dec, **serendipity**: [Preserve Sentry context across SSE streaming](https://github.com/arcaenux/serendipity/commit/c2d87e33af53bd91f2fbe3f9db187aed39ba5539)
- 17 Dec, **course-rundown**: [Match the fx-991EX keypad and allow slower playback](https://github.com/arcaenux/course-rundown/pull/4)
<!-- log:end -->

## Learned the hard way

- **Know which file the server actually reads.** My package was in `requirements.txt`. Vercel was reading `pyproject.toml`. [Fix](https://github.com/arcaenux/serendipity/commit/abb1b711c31e4d91c67ae598d4166b422837d0b2)
- **A streamed response can outlive the handler that started it.** My traces lost their context until I rewrote the middleware. [Fix](https://github.com/arcaenux/serendipity/commit/c2d87e33af53bd91f2fbe3f9db187aed39ba5539)
- **"Payment successful" in the browser proves nothing.** An invoice is only paid when Paystack's signed webhook says so. [Invogen](https://github.com/arcaenux/invogen)

---

<p align="center"><b>Building something interesting?</b> <a href="https://github.com/arcaenux/arcaenux/issues/new">Open an issue</a> and tell me about it.</p>
