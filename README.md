# indie-demand-research

**Decide whether a software tool is worth building before you build it.**

An AI assistant skill for independent developers who want to investigate demand before investing in a product. Give it an idea, an existing project, or customer feedback. It examines real user experiences, existing alternatives, acquisition channels, and delivery costs, then helps you decide whether to stop, investigate further, or run a small validation.

A skill is a set of instructions and supporting tools that an AI assistant reads. This repository provides that workflow; your assistant supplies the browsing and file tools needed to carry it out.

## Who it is for

Solo developers considering a paid utility, browser extension, desktop app, or small SaaS product, especially when:

- You have an idea but do not know whether people need it.
- You have a prototype and need a reason to keep investing.
- You know how to build software but have no clear direction yet.
- You have found complaints but cannot explain why users would switch or how they would find your product.

## Questions it helps answer

| Your question | What the skill checks |
| --- | --- |
| Is this feature worth turning into a product? | How users complete the task today and what existing tools leave unfinished |
| Could native AI or the host platform replace it? | Whether the value goes beyond prompts into file handling, local execution, or a concrete business workflow |
| Why would anyone switch from a free tool? | The strongest free alternative, its remaining limitations, and evidence of a reason to switch |
| Where could the first users come from? | Specific marketplace searches, task keywords, or relevant communities with a permitted way to enter |
| Could heavy users make the product unprofitable? | Revenue per customer against model usage, payment fees, and other delivery costs |
| What should I invest in next? | One narrow validation, its time budget, and conditions for stopping |

Findings retain sources and dates. User reports, vendor claims, research assumptions, and verified transactions remain separate. Missing information stays unknown.

## How it works

### Gate 1: Screen each candidate in up to 15 minutes

The assistant checks three reasons to stop early:

1. Native AI or the host platform already completes the core task, with no demonstrated additional delivery value.
2. There is no accessible acquisition route without buying traffic.
3. A free alternative is sufficient and there is no concrete reason to switch.

You get a short decision with supporting links and unresolved questions. Insufficient evidence can also stop a candidate; that is a conservative investment decision, not proof that no market exists.

**The assistant stops after showing its decision and waits for your confirmation before deeper research.** An initial request for a complete investigation does not bypass this checkpoint. A pass means permission to continue gathering evidence, not approval to build or a prediction of profit.

### Gate 2: Investigate only what could change the decision

After you confirm a candidate, the assistant investigates the important unknowns:

- What happened the last time a user encountered the problem?
- What time, money, or operational cost did it cause?
- Why did the user not choose an existing free solution?
- Has anyone paid for the same outcome?
- Has a newer product version already fixed the reported problem?

Evidence is saved in small batches, with a short checkpoint for resuming later. New evidence that defeats the opportunity stops the investigation. There is no default requirement to collect hundreds of pages.

### Gate 3: Check the proposal and costs before validation

For candidates that survive, the assistant prepares a focused validation card:

- One audience and one task for the initial product scope.
- User evidence supporting each proposed selling point.
- Reasons users might leave their current solution.
- Costs under normal and heavy usage.
- The next validation and clear conditions for stopping.

The default validation budget is about 48 hours. This is a time budget for testing a key assumption, not a promise to finish every product in two days. Complex file, hardware, or compliance work may need a narrower feasibility test first.

## Get started

Install the whole repository in an assistant that supports skills. For Codex with its default home directory:

```sh
git clone https://github.com/TaiYang-cs/indie-demand-research.git "$HOME/.codex/skills/indie-demand-research"
```

If you have set `CODEX_HOME`, install under its `skills/indie-demand-research` directory instead. Check for local changes before updating an existing installation, then reload your assistant's skills.

Try an idea you already have:

```text
Use $indie-demand-research to evaluate a receipt organizer for freelancers.
I will build and maintain it alone, with 10 hours per week, as a desktop app.
Start by checking native AI, free alternatives, remaining user problems,
and where the first users could discover it.
Write your findings in English. Show the Gate 1 decision and stop for my confirmation.
```

Or ask it to find candidates:

```text
Use $indie-demand-research to find three possible software tool opportunities.
I know Python and file processing, have 10 hours per week, and have no preferred industry.
Look for sourced leads in recurring manual workflows, existing businesses,
and platform changes. Run Gate 1 for each candidate, report in English,
and stop before deeper research or development.
```

You can also request a limited task, such as comparing three products' prices and free tiers, or analyzing only the feedback you provide without browsing. See [more prompt examples](examples/usage.md).

**Documentation language:** This introduction, the prompt examples, and skill display information are in English. Detailed instructions, methodology, templates, and the field-test report are currently in Chinese. You can ask your assistant to explain them and report in your preferred language.

## What you receive

| Stage | Deliverable |
| --- | --- |
| Initial screening | A short stop-or-continue decision, sources, and key unknowns |
| Confirmed investigation | Evidence records with original source locations and a checkpoint for resuming |
| Proposal and validation | One concrete task, supporting evidence, cost scenarios, the next test, and stopping conditions |

During deeper research, the assistant saves files such as `evidence.json`, `checkpoint.md`, and `opportunities.md`. Read the conclusion first and follow the references when you need to inspect the underlying material. See [output formats](references/output.md) for details.

## Local tools

The repository includes Python command-line tools:

- **`evidence.py`** validates evidence records and selling-point references, flags unanswered counterevidence about sufficient free alternatives, and runs cost checks through `business.py`. Resolved historical issues cannot support claims of a current gap. An unlimited subscription that loses money under the heavy-usage stress test is blocked.
- **`research.py`** generates search queries for Google, Reddit, GitHub, and X, or exports a source-linked competitor table in Markdown or HTML from recorded evidence.

The tools require **Python 3.10+** and use only the standard library. They do not collect web data themselves. Browsing comes from your assistant; without it, the skill can analyze supplied material and identify what has not been checked against the current market.

<details>
<summary>Command examples</summary>

Run these from the repository directory after preparing the input files in the appropriate research stage:

```sh
# Validate evidence records
python scripts/evidence.py evidence.json

# Check proposal references and costs; unresolved warnings also block completion
python scripts/evidence.py evidence.json --opportunities opportunities.md --strict-warnings --summary check.json

# Generate queries without executing searches
python scripts/research.py queries --product "receipt organizer" --audience "freelancers" --language en --output output/queries.md
```

See [research tools](references/research-tools.md) and [proposal validation rules](references/logic-check.md).

</details>

## A real field test

We tested the workflow on migrating OneNote notes to Obsidian. Screening found that the official free importer covered the general use case, while a narrower XPS scenario also had a candidate free conversion route. The investigation stopped without recommending development.

The test also exposed a validation problem: a resolved historical defect could still be cited as an unmet current need. That was fixed. Such records can remain as counterevidence, but cannot directly support selling points about a current gap.

Read the [field test, controlled replays, and fix record](examples/field-test-onenote-20261121.md). It distinguishes actual research from checkpoint replays and hypothetical cost calculations.

## Limits

The skill helps reduce unsupported investment. Real usage, switching, and payment behavior are still needed to validate commercial outcomes. Passing the scripts means that reference eligibility, structure, and the supplied calculations passed; it does not establish that a quotation was interpreted correctly or that a product will be profitable.

Future model capabilities, willingness to pay, and acquisition results remain uncertain. Acquisition without ads still takes time, content, and support work.

Research does not automatically authorize development, outreach, posting, advertising, or charging customers. Keep private customer material, credentials, and original orders out of this public repository.

## Further reading and contributions

- [SKILL.md](SKILL.md): the workflow the assistant follows.
- [Opportunity brief template](templates/opportunity-brief.md): the final validation card structure.
- [Methodology and attribution](references/provenance.md): sources, adaptations, and publication boundaries.
- [MIT license](LICENSE): use and distribution terms.

Current version: **0.5.1**. Issues and pull requests with reproducible cases, methodology corrections, or tool improvements are welcome. To run the tests:

```sh
python -m unittest discover -s tests -v
```
