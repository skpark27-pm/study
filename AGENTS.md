# Study Monorepo Textbook & Research Guidelines

This repository (`study.askpapa.net`) houses deep-dive, textbook-grade technical and AI PM study portals (`/kcna`, `/aigp`, `/saa`, etc.).

## Research-First Textbook Authoring Workflow

1. **Proactively use the `deep-research` skill** (`.agents/skills/deep-research/SKILL.md`) whenever creating a new study track, expanding a domain textbook, updating regulatory/certification outlines, or authoring scenario-based CBT banks:
   - Decompose the subject into 3–5 non-overlapping research angles (e.g., official primary specs/laws, latest exam Body of Knowledge/curriculum changes, production architecture & failure modes, real-world AI PM/engineering trade-offs).
   - Prioritize **primary sources** (official vendor docs, CNCF/IAPP/NIST/ISO/AWS/GCP documentation, official statutes) over secondary summaries.
   - Include clickable inline references/links to official primary documentation in each textbook guide.
2. **Depth Over Rote Memorization**:
   - Structure every portal as a genuine practitioner textbook first (mental models, architectural trade-offs, production patterns, pitfalls/anti-patterns), with certification mapping and deduplicated scenario CBT layered cleanly on top.
3. **Visual Architecture First**:
   - Accompany major conceptual chapters with crisp, bilingual (Korean + English) architectural SVG illustrations inside `<figure class="textbook-figure">` with lightbox zoom support.
4. **Zero-Build Static Monorepo**:
   - Every track under `<repo>/<track>/` must remain 100% static-hostable on Cloudflare Pages Free Plan (`study.askpapa.net/<track>/`) with relative paths (`./assets/images/...`, `./cbt-app/...`).
