# v1.0.0 release acceptance checklist

## Verified evidence
- [x] 20 bilingual HTML pages: local link, fragment, ID, alt, sitemap, canonical, hreflang and basic JSON-LD checks passed ([CI](https://github.com/cavusogluercument/cavusogluercument/actions/runs/50621103005)).
- [x] 40 Chromium desktop/mobile screenshots generated and published to the dedicated branch ([CI](https://github.com/cavusogluercument/cavusogluercument/actions/runs/50621102957)).
- [x] Local Lighthouse medians for both landing pages: performance 100, accessibility 100, best practices 100, SEO 92; three runs each ([CI](https://github.com/cavusogluercument/cavusogluercument/actions/runs/50621102946)).
- [x] Bilingual README previews and audit documentation added.

## Before stable release
- [ ] Inspect actual desktop/mobile captures for clipping, missing images and layout issues.
- [x] Verify deployed GitHub Pages HTML URLs: all 20 returned HTTP 200 and valid HTML in live smoke test 50625819444.
- [ ] Manually inspect language navigation, theme switch and GitHub API-dependent widgets in a real browser.
- [x] Pass automated Playwright desktop/mobile regression checks for all 20 pages (titles, body content, JavaScript errors and horizontal overflow); run 50626359931 passed all 20 pages after fixing 4px overflow on both landing pages.
- [x] Review Lighthouse SEO audit details: robots-txt was the only scored failure in run 50621524584.
- [x] Diagnose Lighthouse robots-txt audit: run 50622066878 reports a CSP violation while Lighthouse attempts its special robots resource fetch.
- [ ] Verify production robots policy at the origin root. This GitHub Pages project is hosted under /cavusogluercument/; repository robots.txt is not the same as https://cavusogluercument.github.io/robots.txt.
- [ ] Decide whether to use a custom domain or a user/organization Pages site if a project-specific origin-root robots policy is required.
- [x] Verify latest main branch CI results: portfolio checks, Lighthouse audit and screenshot capture all succeeded for commit bf196d750ba374713f94cfd9364f6b9bcefcb666 (runs 50625267120, 50625267147, 50625267293).
- [ ] Re-run CI after README score updates.
- [x] Add automated GitHub Release workflow for v*.*.* tags; it verifies the tagged commit is on main and publishes generated release notes.
- [ ] Create v1.0.0 tag and GitHub Release after final manual acceptance.

## Reproduce
Run `python3 scripts/check_site.py` from the repository root.
Run Lighthouse audit and Portfolio screenshots from GitHub Actions using workflow_dispatch.
Review the artifacts and the persistent portfolio-screenshots branch.

## Scope
Local CI results do not establish production uptime, search indexing or complete accessibility compliance. Portfolio screenshots are not screenshots of the underlying applications. No stable release is claimed until the tag and release exist.
