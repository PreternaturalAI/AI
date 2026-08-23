---
layout: default
---

# Contributing to Open Source Guides

Thanks for checking out the Open Source Guides! We're excited to hear and learn from you. Your experiences will benefit others who read and use these guides.

We've put together the following guidelines to help you figure out where you can best be helpful.

## Table of Contents

0. [Types of contributions we're looking for](#types-of-contributions-were-looking-for)
0. [Ground rules & expectations](#ground-rules--expectations)
0. [How to contribute](#how-to-contribute)
0. [Style guide](#style-guide)
0. [Setting up your environment](#setting-up-your-environment)
0. [Community](#community)

## Types of contributions we're looking for

There are many ways you can directly contribute to the guides (in descending order of need):

* Fix editorial inconsistencies or inaccuracies
* [Translate guides into other languages](docs/translations.md)

Interested in contributing to this Open Source Guide? Read on!

## Ground rules & expectations

Before we get started, here are a few things we expect from you (and that you should expect from others):

* Be kind and thoughtful in your conversations around this project. We all come from different backgrounds and projects, which means we likely have different perspectives on "how open source is done." Try to listen to others rather than convince them that your way is correct.
* Open Source Guides are released with a [Contributor Code of Conduct](./CODE_OF_CONDUCT.md). By participating in this project, you agree to abide by its terms.
* Please ensure that your contribution passes all tests if you open a pull request. If there are test failures, you will need to address them before we can merge your contribution.
* When adding content, please consider if it is widely valuable. Please don't add references or links to things you or your employer have created, as others will do so if they appreciate it.

## How to contribute

If you'd like to contribute, start by searching through the [pull requests](https://github.com/github/opensource.guide/pulls) to see whether someone else has raised a similar idea or question.

If you don't see your idea listed, and you think it fits into the goals of this guide, open a pull request.

## 💡 Quick Tip for Beginners

1. Always create a new branch for your changes.
2. Write clear commit messages.
3. Test your changes locally before submitting a PR.
4. Follow the style guide.
5. Be patient during reviews.

## Style guide

If you're writing content, see the [style guide](./docs/styleguide.md) to help your prose match the rest of the guides.

## Setting up your environment

This site is powered by [Jekyll](https://jekyllrb.com/). Running it on your local machine requires a working [Ruby](https://www.ruby-lang.org/en/) installation with [Bundler](https://bundler.io/) along with [npm](https://docs.npmjs.com/downloading-and-installing-node-js-and-npm).

Once you have that set up:

1. Grant execution permissions to the scripts:

```bash
chmod +x script/bootstrap
chmod +x script/server
```

2. Execute the scripts:

```bash
./script/bootstrap
./script/server
```

…and open <http://localhost:4000> in your web browser.

## Repository Research Plan

When working in this repository, start by identifying the layer and capability you are changing before touching code.

1. Map the affected API surface:
   - `Sources/CoreMI`
   - `Sources/LargeLanguageModels`
   - `Sources/AI`
   - the specific provider target under `Sources/`
2. Inventory shared abstractions and extension points involved in the change:
   - request handling
   - model identifiers
   - chat/completions
   - embeddings
   - audio, file, structured output, and tool-calling support
3. Compare provider parity for that capability to avoid introducing one-off patterns.
4. Audit the relevant tests under `Tests/` by capability as well as by provider.
5. Update docs when package products, imports, architecture, or behavior change.
6. Run `swift test` for code changes and record any notable validation steps in the pull request.

## Agent / Workflow Roles

Use focused ownership when splitting work across contributors or automation:

- **Architecture**: owns module boundaries, `Package.swift`, and `docs/ARCHITECTURE.md`.
- **Core abstractions**: owns `CoreMI` and `LargeLanguageModels` protocols, shared request/response behavior, and compatibility across providers.
- **Provider**: owns one provider target at a time and aligns provider-specific APIs with shared abstractions.
- **Test**: expands coverage in `Tests/`, adds reusable fixtures/helpers, and verifies `swift test`.
- **Docs**: keeps `README.md`, `CONTRIBUTING.md`, `docs/ARCHITECTURE.md`, and `CHANGELOG.md` aligned with code changes.
- **Release / governance**: checks change scope, public API impact, dependency layering, and pull request hygiene.

Recommended workflow:

1. Scope work to one layer or one provider.
2. Review architecture or shared abstraction impact first.
3. Implement the provider or core change.
4. Update tests for behavior changes.
5. Update docs for API, product, or architecture changes.
6. Run `swift test`.
7. Review for consistency with neighboring providers before merging.

## Repository Research Plan

When working in this repository, start by identifying the layer and capability you are changing before touching code.

1. Map the affected API surface:
   - `Sources/CoreMI`
   - `Sources/LargeLanguageModels`
   - `Sources/AI`
   - the specific provider target under `Sources/`
2. Inventory shared abstractions and extension points involved in the change:
   - request handling
   - model identifiers
   - chat/completions
   - embeddings
   - audio, file, structured output, and tool-calling support
3. Compare provider parity for that capability to avoid introducing one-off patterns.
4. Audit the relevant tests under `Tests/` by capability as well as by provider.
5. Update docs when package products, imports, architecture, or behavior change.
6. Run `swift test` for code changes and record any notable validation steps in the pull request.

## Agent / Workflow Roles

Use focused ownership when splitting work across contributors or automation:

- **Architecture**: owns module boundaries, `Package.swift`, and `docs/ARCHITECTURE.md`.
- **Core abstractions**: owns `CoreMI` and `LargeLanguageModels` protocols, shared request/response behavior, and compatibility across providers.
- **Provider**: owns one provider target at a time and aligns provider-specific APIs with shared abstractions.
- **Test**: expands coverage in `Tests/`, adds reusable fixtures/helpers, and verifies `swift test`.
- **Docs**: keeps `README.md`, `CONTRIBUTING.md`, `docs/ARCHITECTURE.md`, and `CHANGELOG.md` aligned with code changes.
- **Release / governance**: checks change scope, public API impact, dependency layering, and pull request hygiene.

Recommended workflow:

1. Scope work to one layer or one provider.
2. Review architecture or shared abstraction impact first.
3. Implement the provider or core change.
4. Update tests for behavior changes.
5. Update docs for API, product, or architecture changes.
6. Run `swift test`.
7. Review for consistency with neighboring providers before merging.

## Reporting Issues

Discussions about the Open Source Guides take place on this repository's [Pull Requests](https://github.com/github/opensource.guide/pulls) section. Anybody is welcome to join these conversations.

Wherever possible, do not take these conversations to private channels, including contacting the maintainers directly. Keeping communication public means everybody can benefit and learn from the conversation.
