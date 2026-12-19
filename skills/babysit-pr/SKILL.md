---
name: babysit-pr
description: Monitor a pull request or merge request through review and CI. Use when the user asks to monitor, watch, or babysit a PR or MR.
---

# Babysit PR

Works with GitHub PRs (`gh`) and GitLab MRs (`glab`, honoring `GITLAB_HOST` for self-hosted hosts and nested subgroups). The p3 mode playbook lives at `../p3-mode/playbooks/babysit.md`.

## Waiting

Never write your own polling or `sleep` loop. Use one watcher per PR/MR:

- **In T3 Code:** Handle current checks and comments first, then call `watch_pull_request` and end your turn. Call `unwatch_pull_request` before handing off, blocking, or asking the user a question. `list_thread_pull_requests` returns the thread's stack bottom to top.
- **Outside T3 Code:** Run `scripts/pr-wait <pr|mr> [--repo owner/name|group/sub/project] [--forge auto|github|gitlab] [--host HOST] [--until ready|green|any-change]` from this skill's folder when it is on disk. Through Executor run `dir=$(skill-fetch babysit-pr) && "$dir/scripts/pr-wait" ...`. It takes a GitHub PR number or URL or a GitLab MR number or `https://<host>/<group>/<project>/-/merge_requests/<iid>` URL, honors `GITLAB_HOST`, writes one event per stdout line, and exits 0 = ready or merged, 1 = needs action, 2 = bad input or duplicate watcher.

If a wake needs no action, end your turn silently (never post "still waiting"). If watching fails on GitHub rate limits, check `gh api rate_limit --jq .resources.graphql` and use REST endpoints (`gh api repos/<owner>/<repo>/pulls/<n>` and `.../commits/<sha>/check-runs`) when GraphQL is low. On GitLab, `glab api` reads the MR, its head pipeline and jobs, unresolved discussions, `detailed_merge_status`, and conflicts.

## Reviews and CI

- Act only on checks and comments newer than the latest push. Verify every bot finding against the code before changing anything, and separate real breaks from CI flakes.
- Read `.macroscope/check-run-agents/*.md` if the repo has it before replying to Macroscope findings.
- CodeRabbit is advisory: fix real bugs it catches, but never wait for it or hold a merge on it.
- Never post unasked PR/MR comments. When the user authorized a reply or thread resolution, check the text for secrets and credentials first, write plain direct text with no emoji (`../unslop/SKILL.md`), and resolve the thread. Dismiss false positives or low-value asks with a written reason.
- Keep the PR/MR small: prove each fix, keep a permanent test only if it clears the repo's testing bar, and prefer deleting or narrowing code. If review fixes start growing the PR/MR meaningfully, stop immediately and check with the user.

## Base branch and merge

- Run `git fetch` and check the base branch before calling the PR/MR ready or merging (`watch_pull_request` alerts on conflicts, not `BEHIND`). Rebase if `BEHIND`, `DIRTY`, needs rebase, or if new base commits touch this PR/MR's files.
- If another PR/MR makes this one obsolete, unwatch, report it, and ask before closing unless closure was authorized.
- Merge only if explicitly requested; otherwise unwatch and report that the PR/MR is ready.
