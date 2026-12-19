# Lab 9 Report

## Task 6 - GitHub Actions vs Jenkins

| Criterion | GitHub Actions | Jenkins |
|---|---|---|
| Setup effort | One YAML file; no server to install | Install Docker, Jenkins, plugins and maintain the server |
| Where it runs | GitHub-hosted virtual machines | Jenkins server or agents |
| Pipeline file | `.github/workflows/ci.yml` | `Jenkinsfile` |
| Secrets | `GITHUB_TOKEN` plus repository secrets | Jenkins Credentials store |
| Triggers from GitHub | Push, pull request, schedule, manual | Webhooks or SCM polling |
| Cost | Free public repository usage; private minutes included | Free software; server and maintenance cost |
| Best for | GitHub projects needing fast setup | Controlled/private environments and custom hardware |

## Task C - AI evaluation

| Bug | Failed test(s) | Offline explanation / root cause | Correct? | Fix worked? |
|---|---|---|---|---|
| 1: GPA rounded to one decimal | `test_gpa_rounds_to_two_decimals` | Reported actual `3.3` vs expected `3.33`; the reduced precision caused the failure. | Yes | Yes; restored two-decimal rounding and the regression test passed. |
| 2: B grade point changed from 3.0 to 2.0 | `test_gpa_uses_b_grade_points` | Reported actual `2.0` vs expected `3.0`; GPA used the wrong B points. | Yes | Yes; restored B to 3.0 and the focused test passed. |
| 3: empty average returned 0.0 | `test_average_empty_list` | Reported that `ValueError` was not raised for an empty list. | Yes | Yes; restored the exception and the suite passed. |

All three offline explanations pointed to the relevant failed assertion. For the first two, the output showed expected and actual numeric values; the third explicitly said the expected `ValueError` was not raised. I checked each cause against the implementation instead of treating the explanation as proof, and each fix passed its focused regression test. These runs used the offline fallback because no `AI_TOKEN` was configured; they do not evaluate an LLM's accuracy. Before trusting live AI output, I would compare multiple runs with source and test evidence and have a human review proposed changes.

## Task D - Blocking AI review

- Pull request: https://github.com/mhassanashraf812/ai-ci-lab/pull/1
- First PR Actions run: https://github.com/mhassanashraf812/ai-ci-lab/actions/runs/50496813028
- `build-test` passed; `ai-review` failed on the HIGH `eval()` finding as intended.
- The workflow posted the offline review as a PR comment even though the review check failed.
- The added offline `pickle.loads` rule was verified by `tests/test_ai_review.py`; it reports `[HIGH] app/example.py:1` for the unsafe diff and reports no finding for a benign diff.
- The final PR version replaces `eval()` with restricted arithmetic parsing and includes tests for accepted arithmetic and rejected code input.
- Current local verification: Ruff passes; 28 tests pass; application coverage is 100%.
- Final PR checks passed: https://github.com/mhassanashraf812/ai-ci-lab/actions/runs/50497289631
- Merged after review as commit `307191e11dff7d8e88e92c8a04877bc193a9fc6c`; the push-to-main workflow also passed: https://github.com/mhassanashraf812/ai-ci-lab/actions/runs/50497416636

## Task E - Recommendation

For a five-person student startup, use GitHub Actions unless the team needs private infrastructure or systems outside GitHub. It is quicker to set up, provides hosted runners, and keeps pipeline configuration with the repository.
