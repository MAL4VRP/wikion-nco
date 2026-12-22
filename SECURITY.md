# Security

Wikion · NCO is maintained by a small group of people. Reports are read, and we answer as soon as we can.

## Reporting a vulnerability

Please report it privately, not in a public issue: open the **Security** tab of this repository and choose **Report a
vulnerability**. Say what you found and how to reproduce it. Please do not include personal information.

If that button is missing, open a public issue that says only "I have a security report", with no details, and a private
channel will be arranged.

If a report is confirmed, it is fixed on `main`, and you are credited unless you prefer not. Please allow a reasonable
time for a fix before publishing details.

## Supported versions

Fixes go to `main` and into the next release; earlier releases are not changed. Releases are the tags of this repository; the version is in
[`CITATION.cff`](CITATION.cff).

## What is in scope

- The site, built from `frontend/` and published to GitHub Pages.
- The tools in `tools/`, `nco/tools/` and `frontend/tools/`, and the GitHub Actions workflows in `.github/workflows/`,
  including how they treat pull requests from forks.
- The code in `content/code/`, which you run on your own computer.
- The packages the project depends on (`pyproject.toml`, `uv.lock`, `frontend/site/package-lock.json`). GitHub's
  Dependabot watches them and security fixes are made as pull requests.

## What is not

- A wrong statement about a paper, a wrong number or a broken link: open an issue.
- A copyright or attribution concern: see [`RIGHTS.md`](RIGHTS.md#reporting-a-problem).
- A problem in the code a paper's authors published (not our reimplementation in `content/code/`), or in a dependency that has no fix yet: report it to its authors. We will update to a
  fixed version when there is one.
