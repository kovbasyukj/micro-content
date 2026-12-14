# Micro content engine: media pipeline

This repo hosts public media for @trymicro.io so Blotato can fetch it, plus the templates the content agents render with.

- `YYYY-MM-DD-slug/ig/01.jpg ...` and `/tt/` hold carousel slides per platform.
- `YYYY-MM-DD-slug/reel.mp4` holds a faceless reel.
- `inbox/` is where Jonathan drops raw founder clips (`inbox/<queue-id>.mp4`). The Creator agent picks them up.
- `engine/templates/carousel.html` is the house carousel template (dark background, purple accents, Inter and JetBrains Mono).
- `engine/render_carousel.py SPEC.json OUT_DIR` renders slides (`"format": "post"` for 1080x1350, `"reel"` for 1080x1920 frames).
- `engine/render_reel.py FRAMES_DIR VO.mp3 OUT.mp4 [durations.json]` makes a reel with push-ins and cross-fades.
- `engine/examples/` holds an example spec.

Public URL pattern for Blotato `mediaUrls`:
`https://raw.githubusercontent.com/kovbasyukj/micro-content/main/<folder>/<ig|tt>/01.jpg`

Drafts, strategy and metrics never go in this repo: they live in the private Content Queue and Playbook.
Fonts: Inter and JetBrains Mono, SIL Open Font License (see engine/fonts).
