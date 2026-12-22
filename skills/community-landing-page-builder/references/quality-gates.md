# Lightweight Quality Gates

For new `reader_guide_version: 1` builds, [reader-guide-quality.md](reader-guide-quality.md) is the current PDF and full thank-you contract. Build the researched image-led guide, derive the confirmation from the actual main page, inspect all PDF pages and both confirmation states, repair findings and refresh evidence. The legacy catalogue procedure below remains applicable only to its older format. Do not accept an image-free generic PDF or an unrelated success box as a final new build.

Use these gates after the page is implemented and after every material source change. The goal is a good, conversion-capable page, not maximum ceremony.

## 1. Static gate

Run from the skill directory:

```bash
python3 /path/to/project/scripts/build_guide.py /path/to/project
python3 scripts/scan_surfaces.py /path/to/project --report /path/to/project/build/surface-scan.json
python3 scripts/validate_page.py /path/to/project --source-site https://business.example --report /path/to/project/build/static-review.json
```

Run the guide build only when selected; a valid explicit owner exclusion uses the existing catalogue omission evidence. When selected, the guide build is first because the static and browser gates must inspect the final served PDF, thank-you preview and download fallback, not a placeholder. `build/guide-build.json` proves generation/render/delivery consistency; the separate catalogue review proves actual page-by-page visual judgment.

The first command blocks prohibited dash characters/entities and unresolved template markers across customer-facing surfaces. The second checks local assets, links, headings, viewport settings, image classification and alt behavior, basic form relationships, primary destinations, and common privacy/tracking failures. Supply the actual main business URL with `--source-site`; repeat for any additional official domains. It also blocks links back to those sites and requires a linked local PDF with a PDF signature. A researched omission uses `--omit-brochure-reason "specific source-supported rationale recorded in the strategy brief"`; this is an auditable exception, not automatic evidence that omission is justified.

In the existing browser review, confirm the visitor can actually download and open the PDF, and inspect redirects or scripted navigation for main-site exits. Render and review all PDF pages and links. The static file/signature check cannot prove a usable document, useful content, visible delivery or valid omission rationale.

Report paths are relative to the shell's working directory, not the project argument; absolute paths also work. Link the actual generated files in the handoff.

Static checks do not prove claim truth, visual quality, or real conversion delivery. Review those separately.

## 2. Browser gate

Serve the project over local HTTP. Test at least:

- 320 x 700 narrow phone;
- 390 x 844 mobile;
- 768 x 1024 tablet;
- 1024 x 800 laptop;
- 1280 x 600 short-height laptop;
- 1440 x 900 desktop.

The 320 x 700 capture is a first-screen spot check, and the browser gate rejects evidence without it. Check readable continuation and useful image scale, not only horizontal overflow; this does not require another full interaction matrix or report. Mark the primary hero image, video or background-media container with `data-primary-media`; do not misuse image truth roles to remove it from QA. Planned hero media must remain visibly painted at 320, mobile, tablet, laptop and desktop widths. Do not meet a fold target by hiding primary imagery, action-destination explanations, offer qualifiers or necessary disclosures. Resize or reorder media, shorten supporting copy, and redistribute spacing while preserving the information needed to decide or act. Inspect that content at the smallest breakpoint, not just its presence in the HTML.

Use `scripts/measure_page.mjs` when Playwright is available:

```bash
node scripts/measure_page.mjs http://127.0.0.1:4173/ \
  --project-root /path/to/project \
  --out /path/to/project/build/browser-review.json
```

You may instead use an available browser automation tool, but preserve the same viewports and checks. Capture full-page screenshots plus open form/modal and thank-you or success states where applicable.

The helper reads `<project>/build/brand.json` automatically, or an explicit `--brand-report <path>`. Check its heading/body comparison against the source samples; a measured mismatch cannot be described as unchanged brand typography. Resolve it or document the permitted exception from the design reference.

The same browser pass tabs through an open modal and checks the focused control against the pixels on top of it. Do not replace this with `.fill()`, direct focus or test-driven scrolling, which can hide sticky-footer obstruction. Review inline forms and later form steps the same way when they exist.

Distinguish focus reaching an outside page control from a native browser-chrome transition. If `activeElement` is the body while `document.hasFocus()` is false, verify the next Tab returns inside the dialog and that outside controls still cannot receive focus before reporting an escape. Do not add a custom trap merely to prevent access to the browser's own controls.

In the existing first-screen captures, check the displayed enquiry number's actual computed font size after breakpoint overrides: at least 14px, visible and readable near the top. The helper measures displayed telephone digits, including the 320px spot capture; custom browser checks must preserve that assertion. Presence and clickability do not establish readable size. A source with no public enquiry number remains a documented exception, not an invented number.

Block on:

- horizontal overflow, missing images, serious console or network errors;
- primary form action not visible or unobscured at 1280 x 600;
- the hero hiding all following content below the first viewport on mobile, tablet or desktop;
- planned hero media present in the DOM but hidden at any reviewed breakpoint;
- consent, chat, or fixed UI covering the H1, primary CTA, form action, legal links, or final content;
- a content-bearing image cropped with `cover` or missing labels;
- copy physically overlapping an information-bearing image;
- modal focus escaping, focused controls covered by sticky UI, missing focus restoration, or inaccessible validation;
- dead primary, phone, privacy, booking, or download destinations;
- footer controls visually merged or too small to operate.

## Review/testimonial provenance gate

Every complete business build must create `research/reviews/review-manifest.json` with researched or evidence-backed unavailable/not-applicable state. Validate it even when no testimonial is published. Missing evidence never disables the requirement. See remediation-contracts.md.

Before copy acceptance run:

```bash
python3 scripts/validate_reviews.py /path/to/project --stage research
```

After testimonial rendering and before final acceptance, write `build/rendered-testimonials.json` from the actual rendered records and run:

```bash
python3 scripts/validate_reviews.py /path/to/project --stage rendered
```

Block on an identity-mismatched source, stale review intelligence/selection, a research-only review rendered as proof, quote changes that are not verbatim shortenings, mismatched reviewer names/ratings/dates, generated or swapped reviewer avatars, publication-state violations, or missing required source attribution/access. If reviews are genuinely unavailable, the validator may return `not_applicable`; use another proof type rather than inventing testimonial completeness.

During the existing visual review, inspect every rendered testimonial at mobile and desktop sizes. Confirm the face belongs to the quoted reviewer when an avatar is used, attribution remains readable, names are not misleadingly truncated, and the testimonial is adjacent to the claim it is meant to substantiate. A technically valid testimonial can still fail visual/proof acceptance when its placement implies a stronger claim than the review actually supports.

## 3. Visual gate

Open and inspect every required screenshot at its actual size. Do not infer approval from a file existing or a broad boolean. Full-page evidence must contain rendered pixels for every visible section. When CSS uses `content-visibility:auto`, require the browser artifact's visited and held-visible counts to match before review, then inspect the page from top to bottom. A blank intrinsic-size placeholder, a matching file hash, or measurements without section pixels cannot pass the visual gate.

First-screen claims must match viewport geometry and a viewport-sized capture, not a scaled full-page image. A few pixels of the next background are not readable continuation. Check actual trust-strip text at 13px or larger after breakpoint overrides. If the browser helper cannot identify the hero's following section, check it directly instead of claiming it passed.

Inspect the existing narrow first-screen capture both before and after a privacy choice. A passing phone-size check does not clear an offscreen CTA, absent useful image or consent obstruction. For photo-backed text, inspect the actual background under every line of supporting copy and qualifiers at each width; a palette contrast result does not test a changing photographic background. Do not treat a loaded logo or image as proof its visible pixels are recognizable.

A readable, substantive trust strip after the hero counts as that continuation; another editorial heading need not also fit. Do not compress the product into a tiny image strip to satisfy extra fold targets.

For each viewport, record specific observations for:

- brand fidelity and logo visibility;
- source-color provenance, applied color proportions, and audience fit;
- hero balance, subject visibility, and CTA priority;
- typography, contrast, wrapping, density, and visual age;
- section rhythm and repeated layouts;
- image crop, role, and proof integrity;
- consent, sticky, modal, and footer behavior;
- clipping, overlap, duplicate facts, unfinished text, dead space and thin success states;
- final conversion and thank-you state.

Also compare the complete page with the reference hierarchy in `design-direction.md`. Blue Mountain is a structural benchmark, not a style target. Clean Slate is a minimum execution-quality benchmark, not a template to copy. Block a technically sound page when the full composition still reads as a legacy sales brochure, an enlarged logo palette, or an audience-inappropriate design. Fix the underlying type, palette proportions, spacing, imagery treatment, or repeated motifs and then recapture every affected viewport.

While inspecting each image, compare its alt text and caption with the actual visible subject and setting, not only its filename or source-page topic.

In this same review, apply `reference-fidelity.md` to the final copy and existing strategy coverage table. Block unanswered material buyer questions, unexplained removal of relevant evidence, or generic sentences counted as complete answers. Inspect phone discoverability near the top as well as the footer and explain any named contact as a first-time visitor would need. Technical or visual polish cannot compensate for an incomplete conversion argument.

Review each used image with asset-specific evidence. For an overlaid hero, name its protected subject detail and inspect that detail at each width, not just whether the whole building or person is recognizable. A mobile-only repair does not clear desktop. Review every modal step and validation state that exists, including the exact visitor wording in success and failure. Keep research framing and future setup explanations out of that wording. If a brochure exists, review every rendered page using the catalogue workflow.

Crop warnings name the actual asset and placement. Resolve each one separately; a reviewed hero does not clear unrelated service-image warnings. An explicit image ratio that disagrees with its rendered box indicates a sizing conflict to fix, not proof that the declared ratio took effect.

Check the actual image box after loading, including `contain` previews: width plus an HTML source-height attribute can create excessive blank space despite an `aspect-ratio` declaration. Preserve intrinsic dimensions for layout stability, but use responsive `height: auto` or a deliberately sized wrapper as appropriate. At the 320px modal spot check, compare the full close-button target with eyebrow/title text, not only its icon or focused state. Keep a verified public number near the top even when a controlled demo must disable real calling; label that demo exception rather than burying contact information.

Before treating an image-load failure as a page defect, scroll the named placement into view and wait for that image to decode within a bounded interval. Check its response and pixels. Report a confirmed broken asset separately from a capture-timing failure; do not repair a valid page to satisfy a premature screenshot. Include tablet overlays and every repeated image placement in the existing pixel review, and inspect both compact success and long form states.

### Category fit and media strategy (contract 4, and every local trade)

Under contract 4, `funnel.json` must record `business.archetype` (`local_trade`, `professional_service`, `retail` or `other`), from research or the owner's `business_type` answer; the local-trade photo rules below depend on it.

A technically clean page can still read as the wrong kind of business, such as a SaaS product instead of a plumber. `build/visual-review.json` must answer that in `category_fit`, judged on the actual page for this buyer:

```json
"category_fit": {
  "category": "residential plumbing",
  "target_buyer": "Lancaster homeowners with a repair or a quote to arrange",
  "reads_as_category_without_brand": true,
  "reasoning": "Hide the logo and name: job photos, a trade palette and plain service language still say local plumber, not software.",
  "media_strategy": "Two real job photos carry the hero and services; one realistic illustration supports the process.",
  "first_party_proof": "used"
}
```

`first_party_proof` must agree with the image plan's proof ledger (`used` when a candidate is used, otherwise `none_available`), and every candidate must be resolved first. A `false` answer blocks acceptance: change the direction, not the answer. For a `local_trade` whose design uses none of the business's own photos, a self-review also needs the owner's explicit visual sign-off, `owner_visual_signoff: {"message_id": "...", "statement": "<their words>"}`, or an independent review.

## 4. Conversion gate

Test the selected real action, not a substitute.

On form-led pages, activate every distinct enquiry/quote CTA placement. Each must open the same dialog without a page-section jump or URL-fragment change; closing restores the opener and original page position. An inline form does not exempt these checks. Test at least header/hero, middle and final entry points when present within the existing conversion pass. Shared inline/modal access must retain the same entered, pending and confirmed state without duplicate requests. A `data-open-modal` attribute alone does not prove this behavior.

Before testing behavior, compare the final action with the source conversion contract. Block the build when a supplied source form, booking, quote, purchase, or download journey was replaced merely because credentials or production access were unavailable. Confirm that the offer, delivery promise, consent, and next step remain materially faithful or that a source-supported change is documented.

- Form: required errors, invalid values, keyboard flow, pending state, success confirmation, failure and retry, duplicate prevention, and real configured destination contract.
- Booking: actual destination, date or next-step clarity, and return path.
- Phone or email: actual `tel:` or `mailto:` destination and visible fallback.
- Download: real file, correct type, readable content, and honest delivery wording.

Read the rendered pending, failure and success messages during these same tests, not only their visibility booleans. Apply the build contract's plain visitor wording to every state; descriptions of receivers, adapters or test journeys belong in the owner handoff. After confirmation, remove stale form invitations and repeated notices, retaining the result, honest delivery status and useful next action. No extra capture round or fixed success-panel height is needed.

Use synthetic local data. A direct thank-you visit, refresh, rejected action, or denied consent must not create a conversion. The initial form must not display failure, interrupted-submission or unknown-result copy. Capture that wording only after exercising its actual failure or uncertain state, then prove retry behavior. Do not submit a production lead without explicit permission.

Exercise outcomes, not proxies: include whitespace-only required text and malformed contact input; inspect failure visibility at the real submit position before any test-driven focus or scroll. Then restore the local test adapter, retry the same filled form, and observe success with values preserved. To verify duplicate prevention, hold the first local request open, dispatch a second submit event, and assert exactly one receiver/adapter invocation. Clicking an already disabled button is not that test. Keep simulation results explicitly separate from backend delivery evidence.

After an invalid submission, correct one field and verify that both its inline error and its entry in the summary disappear while the other errors remain. Then correct the rest. Merely hiding the summary after every error is cleared does not test consistency during correction.

Within that same form test, keyboard-activate an error-summary link, including a grouped field when present, and verify focus reaches its usable control. Include obvious alphabetic phone junk. Hold a synthetic request, close/reopen the form and attempt to edit; resolve the old response and verify it cannot confirm unsubmitted changes. After success, reopen and confirm the completed state is retained or a deliberate new-enquiry reset is required. Exercise the configured request deadline with a controllable test clock or short test-only timeout; an unresolved response needs recoverable uncertainty, not permanent `Sending...` or an automatic duplicate request. These are assertions in the existing conversion test, not separate review rounds.

For validation and success, confirm that the focused target is actually visible after layout and scrolling settle. Include an ordinary-motion check, not only reduced-motion captures. A transient off-screen position during smooth scrolling is not a persistent defect; focus that finishes off-screen is.

In the existing validation test, include one empty submission from the scrolled submit position at 1440 x 900 as well as mobile. Inspect the settled label, focus outline and field error or focused summary, not only the input's bounding box. A prior CTA jump must not be required for correct error framing.

In the same empty-submit test at mobile and 1280 x 600, inspect the settled dialog title and close control as well as the invalid field. The full close target must remain visible, unobscured and clickable without scrolling back. Exercise it from that error state and verify focus/page-position restoration. A passing initial-modal screenshot does not clear validation-state scrolling.

For source forms, confirm that no public production endpoint was reused without authorization, success waits for a confirmed selected destination, and raw contact data is absent from analytics and data-layer events.

## 5. Accessibility and performance gate

Run an automated accessibility scan when available, then manually test keyboard order, visible focus, modal containment, zoom, labels, errors, reduced motion, and contrast. Automated tools do not replace these checks.

Include existing navigation and FAQ disclosures in that keyboard pass. After Escape closes a mobile menu from one of its links, focus must return to the visible menu toggle; inspect expanded FAQ text for clipping or overlap.

Run the mobile Lighthouse audit before delivery with `scripts/performance-audit.mjs` (`npm run qa:performance`, three runs by default); `quickstart.py verify --mode handoff` runs it with the actual `--server-command`. Handoff and local final need at least three retained raw runs and that server command; a single run is only a preview diagnostic. Target:

- Performance at least 90;
- LCP at most 2.5 seconds;
- CLS at most 0.1;
- TBT at most 200 milliseconds.

Repeat failing or marginal measurements after fixes. Do not delete needed proof or content merely to improve a score.

An absent executable or failed `require.resolve` means not installed, not unavailable. Attempt a run-local installation before skipping. Use a supported Node runtime and keep dependencies/cache outside published assets. For example, from the run workspace (a diagnostic only: its single `build/lighthouse.json` is not performance-gate evidence):

```bash
npm install --prefix qa-tools --cache qa-tools/npm-cache --no-audit --no-fund lighthouse
node qa-tools/node_modules/lighthouse/cli/index.js <local-url> --chrome-flags="--headless=new" --output=json --output-path=<project>/build/lighthouse.json
```

Use `CHROME_PATH` for an installed browser when discovery needs it. Check package engine requirements against the actual Node runtime, using a compatible version when necessary. Record the audit version and actual install/run failure if execution, package access or browser startup is blocked. Do not ask the owner for an API key or defer an available local audit until publication. See the [official CLI guidance](https://github.com/GoogleChrome/lighthouse#using-the-node-cli).

Unthrottled local PerformanceObserver timings are diagnostics, not a Lighthouse score, mobile loading budget pass, or equivalent TBT measurement. Inspect the failing LCP element and delay breakdown before choosing a fix; do not assume another image compression pass fixes render delay.

## 6. Fresh acceptance gate

After all fixes, review the final outputs from the beginning without relying on earlier pass labels. Check once whether a fresh-context reviewer is available in the current tools. If available, give it only the skill and final page artifacts, not the builder's QA conclusions, and ask for one critical visual review. Verify findings against the current pixels or behavior before changing code; reject stale or unsupported findings. Fix confirmed issues and recapture affected states. A second independent review is needed only after substantial redesign, not for every small correction. This is a short review of the existing build, not another build or research run.

If no independent reviewer is available, reopen the raw viewport captures and full-page sections at readable size, concentrating on subject/CTA collisions and adjacent text before writing acceptance prose. State that this was self-review; a second paragraph by the same builder is not independent evidence. Do not install an external service or require an account to obtain a reviewer.

Use the existing visual acceptance report, not a second report. Its compact provenance must name `independent` or `self_review`, reviewer identity/task, builder identity/task, and the exact reviewed source fingerprint. Independent mode requires a different reviewer task. Record findings and retests in that same artifact; every finding marked fixed needs a passing retest tied to current evidence.

The acceptance report must include:

- exact files and URLs reviewed;
- viewport and state coverage;
- specific findings tied to screenshots or pages;
- design provenance and the visual-age checkpoint;
- conversion parity against the source conversion contract;
- typography provenance: verified guide, official site, applied choice, and substitutions;
- fixes made and retested;
- unresolved limits;
- final result: `blocked`, `local final`, `publish-ready`, or `live and verified`.

Keep product acceptance separate from technical test results: explicitly state reference/buyer-question coverage, all form-entry CTA behavior, and verified phone/contact clarity. Do not declare the page accepted on assertion counts, Lighthouse scores or collision-free screenshots alone. A failed required interaction is not an N/A variant just because the builder chose not to implement it.

In that same acceptance pass, read the rendered hero and headline sequence against the chosen advantage and copy master. Confirm that the benefit, concrete reason to choose, supporting proof and service process survived design. A generic slogan, service list or a hidden why-choose argument is an editorial finding even when all technical checks pass. Use the existing copy review for evidence; do not add a separate scoring round or infer conversion performance from editorial approval.

A selected optional module can be incomplete without blocking the base page only when it is clearly excluded from the delivered claim. Never call the whole result complete while presenting that module as working.

Block typography acceptance when the applied heading or body stack differs from the supplied production page without a documented permitted reason and a close visual match.

## Page-family feedback and scoped repairs (2.1)

Use [feedback-and-page-review.md](feedback-and-page-review.md) when feedback spans
multiple routes. Maintain an explicit route inventory and independently test
each offer's copy/proof/fit/flow. Separate campaign alignment from copy/CRO and
visual checks. The optional `feedback_audit.py` verifies declared checkpoint
coverage, non-overlapping counts and source/evidence freshness; it cannot
substitute for actual editorial or pixel review and never grants release status.

Small changes retain accepted context and rerun affected checks, exports and
shared components. Do not repeat expensive full-suite measurements without a
new change/failure justifying them. Before reporting a fixed overlap, inspect
the actual reported browser/width when available, nearby breakpoints, dialogs,
sticky UI and full content after fonts/images load. A static overflow check is
not an aesthetic or flow assessment. Missing required input remains unresolved.
