# lucassantanna.ca

A personal notebook built with Hugo and a custom theme. The Pages workflow builds
pull requests. Only an update to main can deploy the site.

## Run locally

Use the Hugo version pinned in `.github/workflows/pages.yml`, currently 0.169.0.

```sh
hugo server -D          # include local drafts
hugo --gc --minify      # production build in public/
```

Use a clean destination when checking production output after a draft preview.
Hugo can leave files from a previous invocation in an existing destination.

## Publish a piece

Start directly at the permanent path. These commands create drafts with optional
writing prompts. Any piece can also start as an ordinary Markdown file.

```sh
hugo new content --kind note writing/one-observation.md
hugo new content --kind investigation writing/a-question.md
hugo new content --kind case-study work/a-decision.md
```

Use the note template for an essay as well. Remove the prompt before publication.
Set the publication date and clear the draft flag when ready. A complete article
can be this short.

```markdown
---
title: "The next thing I measured"
date: 2026-12-21
---

The first run raised a question about how much time the service spent waiting.
```

Hugo orders the homepage, Writing archive and writing feed by publication date.
A correction keeps the original date. Explain a material correction beside the
result. Publish a new investigation when a later experiment answers a new question.
Link related reading directly from the relevant paragraph or the end of the piece.

The default excerpt is the opening paragraph. Supply `summary` to override it.
An optional `description` supplies the article standfirst and search description.
Tags are optional. Hugo generates a title-specific social preview image at build
time, including for a minimal article.

## Work and homepage selection

New cases go under `content/work/`. Add `area: leadership` for a leadership case.
The default area is platform engineering. Existing leadership URLs still work.
Optional case fields include `problem`, `role`, `scale`, `outcome` and `stack`.
New dated cases join Writing and RSS. The existing undated cases stay in Work.

The newest piece leads unless `content/_index.md` selects a dated publication.
Remove the optional `feature` line to restore the automatic lead. Recent writing
excludes the feature. Choose up to two cases for the permanent Work links.

```yaml
feature: /writing/owning-what-ai-writes
selectedWork:
  - /work/kubernetes-platform-architecture
  - /leadership/support-engineering-rotation
```

About contains personal background. Update roles, dates and education in
`content/resume.md`. The writing feed is `/writing/index.xml`. The existing root
feed also includes dated cases and writing.

## Feature visuals

Leave out `visual` for a text-only feature. To show the same figure in the article,
put `{{< visual >}}` where the reader needs it. The homepage and article read the
same values, description and attribution.

For a photograph or diagram, use a Hugo leaf bundle such as
`content/writing/a-question/index.md`. Put the image beside the Markdown file.
Converting `a-question.md` to this layout preserves its published URL.

```yaml
visual:
  kind: photo
  src: ring.jpg
  alt: "Steps leading to the blue corner of the ring"
  caption: "Gleason’s Gym. [Carlos Pacheco](https://commons.wikimedia.org/wiki/File:Boxing_ring_at_Gleason%27s_Gym.jpg), [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)."
```

Use `kind: diagram` with a bundle SVG or raster image. Describe its relationships
in the alt text and article. Choose colours that work on both themes or provide
a solid background within the image.

For a bar chart, store values alongside the article. Use a positive maximum and
values between zero and that maximum. The compact version can omit detail rows.

```yaml
visual:
  kind: chart
  title: Redis throughput
  subtitle: gVisor as a share of runc
  max: 100
  unit: "%"
  anchor: what-changed-with-pipelining
  rows:
    - {label: "Pipeline depth 1 · GET", value: 30.7}
    - {label: "Pipeline depth 16 · GET", value: 57.4}
  caption: "The article tables give the absolute throughput."
```

### Architecture diagrams in the reading column

Existing diagrams use the `architecture` shortcode, a drawing in
`assets/diagrams/`, a mobile grouping and a plain-language description after
the separator. Readers can open the full-size drawing or its text description.
The existing `stack` and `bars` shortcodes remain available for inline figures.

#### Authoring an SVG

The drawing is hand-placed. There is no layout engine, so coordinates, label positions
and collisions are yours to get right. Both existing diagrams use a viewBox of roughly
920x600 to 980x620 and scale to 100% width, which at the prose column's 672px renders
10px type at about 7px.

| Class | Goes on | Does |
|---|---|---|
| `anode` | the `<g>` wrapping one component | Focusable: pair it with `tabindex="0"`, `role="img"` and an `aria-label` naming the component's connections |
| `an__focus-ring` | a `<rect>`, first child of `anode` | Invisible until `:focus-visible`, then a dashed accent outline |
| `an`, `an__box`, `an__label`, `an__sub` | the inner `<g>` and its parts | The drawn box, its name, and a one-line qualifier under it |
| `an--orchestration`, `an--security`, `an--foundation` | the inner `an` group | Tier accents: accent border, accent fill, dashed and receding |
| `ag__box`, `ag__label` | a group `<g>`, not focusable | A labelled region. Nesting one group box inside another means deployment containment |
| `ab__box`, `ab__label` | a boundary `<g>` | Trust boundary: accent, dashed, heavier than a group |
| `ac`, plus `ac--control`, `ac--data` or `ac--security` | a `<path>` | Acts on (solid), reads state from (dashed), policy decision (accent dotted) |
| `ac__verb` | a `<text>` | The label sitting on a connector |
| `al__label` | a `<text>` | Legend text. Each diagram draws its own legend covering only the styles it uses |

Four rules that are not obvious from reading one diagram:

1. A connector has to be a direct child of the `anode` it leaves. The highlight rules
   are `.anode:hover > .ac` and `.anode:focus-visible > .ac`, which is how a keyboard
   user gets the emphasis a mouse gets, with no script. Nest a connector deeper and it
   stops lighting up; park it at the top level and it never lights up at all.
2. Keep presentation attributes out of the markup. Every colour and width resolves to a
   token in `diagram-system.css`, so the theme toggle restyles the drawing. A
   `fill="#1f2328"` in the SVG survives the toggle and is wrong in one of the two themes.
3. Arrow markers are shared. `#arrow` and `#arrow-accent` come from
   `layouts/_partials/svg-defs.html`, emitted once per document. A diagram that defines
   its own `<marker id="arrow">` duplicates the id as soon as a page carries two
   diagrams.
4. A group box is a deployment boundary. If a component runs on the cluster, draw it
   inside the cluster box, even when it spends its time talking to things outside. The
   in-cluster controllers in `kubernetes-platform.svg` are the worked example.

When a connector points at another connector instead of at a node, the component it
leaves is a gate on that edge. Kyverno is drawn that way: Argo CD applies to the API
server, which calls the admission webhook and refuses the request itself on a deny, so
nothing routes through Kyverno.

Articles go in `content/writing/`. The section, its nav entry and the home page's Writing
block all appear only once at least one article is published. There is no flag to set:
the templates check whether the section has pages, which is what keeps an empty Writing
link out of the navigation today.

Anything with `draft: true` stays out of the production build.

**A draft still creates its section.** A single `draft: true` file in `content/writing/`
makes Hugo build an empty `/writing/` index and list it in the sitemap. Articles that are
not ready live in `drafts/` at the repo root, which Hugo never reads. See
[`drafts/README.md`](drafts/README.md).
