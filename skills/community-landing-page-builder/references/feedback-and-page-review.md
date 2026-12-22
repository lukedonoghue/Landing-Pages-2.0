# Feedback, per-page acceptance and targeted changes (2.1)

Read when reviewing a page family, applying a transcript or annotated feedback,
or making edits to an existing reviewed build. Use the current project and
canonical copy; do not scatter competing versions across new site folders.

## Establish exactly what is being reviewed

Record the current source, canonical copy, route list, selected conversion and
preview/deployment URL. Distinguish a hub from stand-alone offer landing pages.
Specify navigation separately for the header/menu, body, footer, legal pages,
thank-you page and guide. "Keep the menu for now" does not authorize adding
cross-offer links inside the body. Check redirects and script-generated exits.
Legal/consent links remain usable; inspected policy text must fit the actual
business identity, collection, destination and processing. Do not copy an old
policy's unrelated exits or treat legacy text as a current compliance certificate.

For supplied feedback, retain stable checkpoint IDs and source anchors. Split
compound comments into independently testable requirements, with a concrete
acceptance test and applicable pages. Mark superseded requirements rather than
quietly discarding or implementing both old and new directions.

## Reconcile every checkpoint by page

Use `build/feedback-review.json` when the assignment includes a material feedback
list. It records requested changes, not a second release gate. Each checkpoint
has one disposition for each applicable page:

- `fixed`: corrected behavior was observed on the current source;
- `open`: missing, partial or failed behavior remains;
- `input_dependent`: exact missing fact/asset/access and next owner action;
- `optional`: a specifically reasoned enhancement, not required for this brief;
- `superseded`: a cited newer decision replaces the request;
- `withdrawn`: the reported defect was disproved, with evidence;
- `retained`: the current treatment is deliberately kept, with reasons.

Do not label a partial fix `fixed`. An unsupported alt-text complaint can be
withdrawn after actual inspection; changing correct text only to satisfy a critic
adds risk. Keep genuine short lists when they scan well. Explain why a proposed
rewrite, rigid headline formula or structural redesign would improve the buyer's
decision before applying it. Report checkpoint totals and page-decision totals
separately, with mutually exclusive dispositions. Never add overlapping groups
to manufacture an impressive completion count.

The optional read-only helper checks coverage, counts and current evidence:

```sh
python3 scripts/feedback_audit.py PROJECT --ledger build/feedback-review.json \
  --out build/feedback-audit.json
```

Its report is not a conversion score or final acceptance. The ledger schema and
a minimal synthetic example are in the helper's `--help`; evidence paths must be
project-relative and hash-bound. `fixed` items cite both source identity and
observed evidence. Unresolved input remains unresolved even when all rows have
a disposition. Continue to use `release_acceptance.py` for release class.

## Keep the review lanes independent

The copy/CRO critic checks the argument, benefit, proof, objections, fit and next
step. The campaign reviewer checks message match and excluded intent. The visual
reviewer inspects actual pixels, density, hierarchy, responsive behavior and flow.
A reward-critic style pass challenges specific findings and their evidence; it
does not automatically accept another agent's suggestions or certify all lanes.

Use separate native contexts where the task asks for independence and the host
supports it. Record actual reviewer provenance, source identity and scope;
otherwise label an isolated second pass as self-review. Do not call the builder
an independent expert. Give a forward tester a realistic task and raw inputs
without feeding it the desired answer. Review its actual work, not just a pass
boolean. Follow orchestration's bounded retry/escalation rule. No finite review
can establish "100% best on the market", guaranteed conversion improvement or
that no future improvement is possible. State the checks performed and limits.

## Inspect each route as a landing page

Read every route from the perspective of its own ad visitor, without assuming
they saw the hub or another service. Check headline/supporting copy, service fit,
offer, proof relevance, process, FAQ answers, primary action, optional callback,
footer, privacy and result states. A shared component pass does not establish
that each page's specific claim, image, review and qualification is correct.

Inspect actual desktop/tablet/phone pixels and short-height states. Include 320,
360 and 390 widths where those reveal wrapping, a tablet breakpoint, and desktop;
use the maintained full browser matrix for complete acceptance. Scroll through
lazy content and expand FAQs. Check the DOM and rendered text together before
claiming an alt-text, missing-section or clipping defect.

Pay particular attention to:

- hero density: offer and next action get breathing room; supporting proof does
  not become a pile of buttons, badges and repeated portraits;
- CTA helper placement: when it explains two buttons together, align it with
  their combined group, including after wrapping; do not shrink it to force a
  desktop line count on a phone;
- factual hierarchy: office locations and firm-wide attributes must not imply
  that one office owns one attribute and another owns a different attribute;
- equal facts and icons: use genuine peer treatment when appropriate, keep text
  readable, and stack on small screens rather than squeezing columns;
- people and imagery: avoid an identical attorney photo in adjacent sections,
  implausible generated lighting/anatomy/blur and crops that cut essential subjects;
- content rhythm: distinguish dense adjacent sections through spacing,
  hierarchy or restrained surfaces; do not fill every useful whitespace with a
  picture or decorate a weak argument;
- language and comparisons: a comparison must name what is compared and its
  basis; use questions/answers when that is what the content actually provides;
- footer, legal, dialog and sticky UI: coherent line breaks, explicit gaps,
  visible focus, no overlays covering content or controls, and no unintended exits.

Project preferences such as icon choice, two-line locations, no decorative
middle dots or specific colors belong in that project's design contract. Apply
them across relevant HTML, CSS pseudo-content, captions and exported views.
Do not convert them into universal laws about design quality. Preserve ordinary
punctuation, numbers and URLs. A retained wordmark may itself contain separators;
changing an image mark is a separate design decision.

## Proof, illustrations and pending media

Keep each genuine quote, name, rating, source and permitted portrait together.
An owner-authorized concept still must not fabricate evidence. Prefer an empty
portrait/video slot or explicitly illustrative, unassigned concept over a
photorealistic face attached to a real reviewer. See the existing review/image
provenance rules. Labels must remain close and unambiguous; duplicated gallery
disclaimers are not a substitute for correct individual attribution.

Use a noninteractive, visibly labeled placeholder only when the user requests
the review concept. Reserve the intended media geometry and a replacement
trigger. Do not present a fake play button, fake recording or fictional result.
Before production, replace the pending item with authorized media or remove it
and inspect the resulting spacing. A preview placeholder is not a gate waiver.

## Apply small changes without losing approved work

1. Preserve the current affected source and feedback before editing.
2. Update the canonical text first when wording changes; reuse accepted context
   and review only affected claims plus actual dependencies. Preserve genuine quotes.
3. Give one writer ownership of the shared component. Apply all requested items,
   including every row of a selected six-item region, rather than only its lower half.
4. Rebuild every affected route/export. Verify requested behavior and preserve
   unrelated sections, navigation, calls/callback and disclosures. Compare source
   or DOM after removing the intended addition when that is useful.
5. Stop writers, bind current source, capture and independently inspect the
   affected views. Resolve actual failures and rerun relevant checks. Do not
   rehash an old judgment and call it a fresh review.
6. Update only the authorized preview or production target. An already uploaded
   identical version needs verification and its links, not a duplicate deployment.
   Follow destination authorization and unknown-outcome reconciliation rules.

Keep the current source and current deployment pointer easy to find. Report all
affected page URLs, honoring the user's requested format (full visible URLs when
asked). Use a verified public preview or a self-contained HTML file the host can
open; do not repeatedly send an unavailable localhost URL. Honor browser security
denials rather than routing around them. Preserve the distinction between an
uploaded review preview, connected custom domain and verified conversion journey.
