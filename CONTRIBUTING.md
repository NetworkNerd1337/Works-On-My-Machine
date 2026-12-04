# Contributing

This is a learning lab, not a product. Contributions that make the
labs clearer, the drills more honest, or the failure modes more
real are welcome. Contributions that add features for their own
sake are not — the stack stays small on purpose.

## How to contribute

1. Fork the repo and clone your fork.
2. Run `bash tools/check-env.sh` and get 10/10 before you change
   anything.
3. Make your change, then run the checks CI runs:
   - `python3 -m pytest tests/ -v`
   - `docker compose config -q`
   - `bash -n` and ShellCheck on any shell script you touched.
4. Open a pull request with a short description of what the
   learner does differently now, and why.

## Rules for changes

- **Labs stay functional.** A lab that only describes something
  instead of making the learner do it is a draft, not a lab.
- **Beginner/intermediate, $0, laptop only.** No cloud account,
  no paid service, no domain name required.
- **Pin versions.** Every image tag and every Python package is
  pinned to a version verified live. If you bump one, say where
  you verified it.
- **CI must stay honest.** A drill that cannot fail is not a
  drill. If you change a drill, keep the negative check — the
  part that proves the failure mode is real.
- **No placeholders.** No unfinished markers, no filler text, no "coming soon".
- **The wiki is generated from `docs/wiki/`.** Never edit wiki
  pages in the GitHub wiki editor — the next publish overwrites
  them. Edit the files in this repo instead.
