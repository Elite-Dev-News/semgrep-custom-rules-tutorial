# Semgrep tutorial: write custom rules that catch real bugs

Companion repo for the Elite Dev News video: https://youtu.be/IUitZEcvL2k

`shortlinks` is a tiny Flask 3 link shortener with the kind of bugs a beginner really
writes: a SQL query built with an f-string, an HTTP call with no timeout, an admin page
with no login check, an unsafe `yaml.load`, and a stray `print()`. The `rules/` folder
holds five custom Semgrep rules that find them, each with a test file, and a GitHub
Actions workflow that runs them in CI with Semgrep Community Edition (no account).

The app in `app/` ships **with the bugs on purpose**, so you can see every rule fire.
`fixes.patch` is the fixed version from the end of the video.

## Quickstart

Needs Python 3.10 or newer.

```bash
# run Semgrep without installing it (uv)
uvx semgrep@1.190.0 --test --metrics off rules/
uvx semgrep@1.190.0 scan --config rules/ --metrics off

# or install it with pip
python3 -m venv .venv && . .venv/bin/activate
pip install semgrep==1.190.0
semgrep --test --metrics off rules/
semgrep scan --config rules/ --metrics off
```

Expected: `5/5: ✓ All tests passed`, `2/2: ✓ All fix tests passed`, then 6 findings in
`app/`. One of them is `/admin/login`, which has to stay public: the fixed version
silences it with `# nosemgrep: flask-route-missing-login`. One more bug, in
`app/queries.py`, is **not** found: the request value reaches the SQL string in another
file, and Semgrep CE only follows data inside one function.

Run the app (sqlite file `shortlinks.db` is created at startup):

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
ADMIN_PASSWORD=pick-one flask --app app run --port 5030   # admin login is off if unset

# in another terminal: the SQL injection from the video
curl -s -G localhost:5030/search --data-urlencode 'q=python'
curl -s -G localhost:5030/search --data-urlencode "q=' OR '1'='1"
```

Fix everything and watch CI go green:

```bash
git apply fixes.patch
semgrep scan --config rules/ --metrics off --error   # exit code 0
```

## Useful commands

| What | Command |
|---|---|
| Test every rule against its `# ruleid:` / `# ok:` lines | `semgrep --test --metrics off rules/` |
| Check rule files for schema and pattern errors | `semgrep --validate --config rules/ --metrics off` |
| Scan, exit 1 if anything is found (for CI) | `semgrep scan --config rules/ --metrics off --error` |
| Preview autofixes without writing | `semgrep scan --config rules/ --metrics off --autofix --dryrun` |
| Apply autofixes (commit first) | `semgrep scan --config rules/ --metrics off --autofix` |
| Only findings that are new since a commit | `semgrep scan --config rules/ --metrics off --baseline-commit HEAD~1` |
| Show how tainted data reaches the sink | `semgrep scan --config rules/flask-sqli-taint.yaml --metrics off --dataflow-traces` |
| Count findings per rule | `semgrep scan --config rules/ --metrics off --quiet --json \| jq -r '.results[].check_id' \| sort \| uniq -c` |

`--config auto` (the registry) needs metrics on: with `--metrics off` it stops with
`Cannot create auto config when metrics are off`. Local rule files send no metrics.

## The rules

| Rule file | Catches | Technique |
|---|---|---|
| `rules/requests-without-timeout.yaml` | `requests.get(url)` with no `timeout=` | `pattern` + `pattern-not` + `metavariable-regex`, autofix with `$...ARGS` |
| `rules/flask-route-missing-login.yaml` | `/admin` routes without `@login_required` | `pattern-inside` / `pattern-not-inside` on decorators, `metavariable-regex` on the path |
| `rules/flask-sqli-taint.yaml` | request data flowing into `execute()` | `mode: taint` with sources, sinks and sanitizers (`int()`, `float()`) |
| `rules/unsafe-yaml-or-shell.yaml` | `yaml.load` with an unsafe Loader, `shell=True`, `os.system` | `pattern-either` + `pattern-not` |
| `rules/no-print.yaml` | `print()` instead of the module logger | `pattern`, autofix to `logger.info(...)` |

Each `rules/<name>.yaml` has a `rules/<name>.py` test file; `.fixed.py` files hold the
expected autofix output. `# todoruleid:` marks known gaps that do not fail the tests:
taint through a helper in another file, `session.get()` on a `requests.Session`, and a
`@login_required` placed above the route decorator.

`.semgrepignore` excludes `rules/`, because the test files contain the bugs on purpose.
A `.semgrepignore` replaces Semgrep's built-in ignore list, so it also lists `.venv/`.

## CI

`.github/workflows/semgrep.yml` runs the `semgrep/semgrep:1.190.0` container, tests the
rules, then scans with `--error`. On pull requests it passes `--baseline-commit` with the
base branch commit, so only new findings fail the check. The SARIF upload to GitHub code
scanning is optional: free on public repos, private repos need GitHub Code Security.

Because `app/` keeps its bugs, the push scan on `main` fails until you apply
`fixes.patch`. That is the point of the demo.

## Video chapters

| Chapter | Files |
|---|---|
| [0:00 Cold open: the SQL injection](https://youtu.be/IUitZEcvL2k) | `app/links.py` (`/search`), `fixes.patch` |
| [1:15 First scan (registry rules)](https://youtu.be/IUitZEcvL2k?t=75) | `rules/` (none yet: registry only) |
| [2:35 Your first rule, pattern-not, autofix](https://youtu.be/IUitZEcvL2k?t=155) | `rules/requests-without-timeout.yaml`, `rules/requests-without-timeout.py` |
| [5:16 pattern-inside: missing login, bans](https://youtu.be/IUitZEcvL2k?t=316) | `rules/flask-route-missing-login.yaml`, `app/admin.py`, `rules/unsafe-yaml-or-shell.yaml`, `rules/no-print.yaml` |
| [7:38 Taint mode: SQL injection](https://youtu.be/IUitZEcvL2k?t=458) | `rules/flask-sqli-taint.yaml`, `app/queries.py` |
| [10:17 Test, validate, CI, baseline](https://youtu.be/IUitZEcvL2k?t=617) | `rules/*.py`, `rules/*.fixed.py`, `.github/workflows/semgrep.yml`, `.semgrepignore` |

## Versions

Semgrep CE 1.190.0, Flask 3.1.3, requests 2.34.2, PyYAML 6.0.5, tested on Python 3.15.

## Licence

The code and rules in this repo are MIT licensed (see `LICENSE`). We wrote every rule
here ourselves; none is copied from the semgrep-rules registry, whose Semgrep Rules
License restricts redistribution. Semgrep Community Edition itself is LGPL-2.1.
