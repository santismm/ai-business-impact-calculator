# Security Policy

## Scope

This repository is an **offline calculator** for estimating the business impact
of AI initiatives. It ships no credentials, makes no network calls, and runs
entirely on the Python standard library. The interactive GitHub Pages demo is a
single static HTML file with no backend and no data collection.

## Reporting a vulnerability

If you find a security issue (for example in the build configuration, a
dependency, or the static web demo), please **do not open a public issue**.

Use GitHub's [private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability)
(the **Security -> Report a vulnerability** tab on this repo). I aim to
acknowledge reports within 5 business days.

## Notes for adopters

- All inputs are numeric assumptions you control; nothing is uploaded anywhere.
- The web calculator computes everything in your browser -- no values leave the page.
- Never commit a real `.env`; use `.env.example` as the template.
