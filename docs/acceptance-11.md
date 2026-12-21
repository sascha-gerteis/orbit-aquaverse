# ORBIT Aquaverse 11 — acceptance evidence

**Recorded:** 21 December 2026, Asia/Bangkok.  
This section records checks actually completed for the shared work engine, role migration and dashboard integration. Finance-specific and final packaged-browser checks are recorded separately below or in their dedicated verification report.

## Scope checked

The source seed contains **18 departments**, **49 operational registers** and **126 fictional profiles**. The guide catalog contains **26 topics**. The 49 register keys documented in `release-11.md` were checked against the registry plus the synthesized daily-close register.

## Shared-work and migration regressions

Run from the repository root with a Node.js version that supports the repository's retained Node 22+ test environment:

```sh
node --test tests/workflow11.test.mjs tests/assets11.test.mjs tests/recurrence11.test.mjs tests/migration11.test.mjs tests/assignment-location11.test.mjs
```

**Result: 22 tests passed, 0 failed.**

| File | Cases | Verified behavior |
|---|---:|---|
| `workflow11.test.mjs` | 10 | Assignment → help/reply → submission → return/resubmission → acceptance → reflection; scoped employee visibility; retry idempotency; required checks and reviewer qualification; stale revisions; overnight shift dates; draft reflection; carry-forward history; restricted incidents; source imports; retained API identity/origin/conflict checks |
| `assets11.test.mjs` | 1 | Asset edits preserve safety holds and registration history |
| `recurrence11.test.mjs` | 1 | Recurring work uses assigned future shifts and repeated confirmation does not duplicate work |
| `migration11.test.mjs` | 4 | All 18 departments have current shifts and assigned work; repeat migration does not duplicate records; drafts belong to their author; canonical Engineering permissions work; qualified safety review preserves asset status; newly added employees and edited departments update after initial migration |
| `assignment-location11.test.mjs` | 6 | Source-prefilled and user-edited locations survive employee changes; untouched automatic defaults follow the new employee; a blank field may receive a default; explicitly editing back to the old default remains an explicit value; shift selection follows the same preservation rule |

The assignment-location regression executes the actual assignment builder and input/change handlers using a small DOM fixture. Its source case uses **Guest facilities · lockers** and selects Chai, whose shift default is **Pump plant**. The issue location remains unchanged.

The workflow API case exercises the **retained backend scaffold**. Its passing result does not establish that the current version 11 static UI is deployed against that backend. Other shared-work cases import the current `work/model.mjs`.

Migration fixtures use process-local browser-storage substitutes. They do not change the public preview's saved records or write test employees into the source registry.

## Render and integration checks

```sh
node tests/render11-smoke.mjs
node tests/experience11-audit.mjs
node --check work/app.js
node --check work/experience11.mjs
```

**Result: passed.**

- Today and Schedule rendered for every department in English and Thai: **36 department/language combinations**. Output was checked for missing values and invalid numbers; local guide links and rejection of unsupported URL schemes were checked.
- The integration audit rendered all **five management sections**, all **18 department workspaces** and all **49 registers**, including a record-detail view for each populated register.
- Targeted assertions covered Finance employee routing, preservation of a quotation's existing owner, the supported draft-save command, reported-issue visibility, linked safety checklists, negative operating-result chart bounds, return navigation and page-help topic IDs.
- Management department pages were checked for removal of staff Tools controls. The Google channel summary uses search clicks/impressions. The manager profile uses **Park leadership**.

These are source-level render and event checks. They do not substitute for visual inspection or end-to-end testing in every browser.

## Browser observations completed by the Team integration pass

The managed desktop preview was inspected in a separate browser tab. The following were observed working:

| View or action | Observed result |
|---|---|
| Team Today | Daily goal, progress, task cards, shift information and local portrait images rendered in the shared visual style |
| Page help | The employee-day guide opened with its reading steps and correct full-guide link |
| Escape from help | The dialog closed and the workspace remained usable |
| Schedule | Shift time, location, supervisor and expandable assigned-work summary appeared |
| Preview role | Selecting a Finance accountant changed the employee context |
| Finance employee My Tools | Finance planning loaded within the employee navigation; the 12-month forecast opened with monthly values |
| Return to default employee | Mali's Today view was restored |

No task or incident records were changed during this browser pass. This pass preceded the final location-preservation source patch; that patch is covered by the six focused regressions above. Final browser confirmation of the rebuilt package, mobile layouts, guide media and Finance save/reload behavior belongs to the final release review and should be recorded by the reviewers who perform it.

## Local preview launcher checks

```sh
bash -n Preview_Mac_Linux.command
```

**Result: Bash syntax passed.** The Mac/Linux launcher is executable. The Windows batch file has CRLF line endings. Both launchers were inspected for loopback-only binding, installed-Python detection and missing-Python instructions. No launcher was executed and no local server was started by this documentation check. A native Windows execution test is not claimed.

## Final release review

The combined command `node --test tests/*.test.mjs` passed **46 tests, with zero failures**. This includes the 22 workflow/location/migration cases above and 24 Finance cases. The Finance cases cover reconciled actuals, monthly revenue/cost components, closure days, complimentary admissions, independent budgets, scenarios, the 91-day cash window, payment lags, capex, validation, safe exports and persistence. See `tests/finance11-verification.md` for the detailed Finance observations.

### Browser flows observed by the release owner

- An employee reported the fictional issue **Locker 18 handle needs inspection** at **Guest facilities · lockers**. It appeared in Management's reported issues. Management assigned a follow-up to Chai, and Chai's Today view displayed that same task with its deadline and location. During this check an assignee-change location overwrite was identified and patched. After the final rebuild, the issue assignment form was reopened and Chai selected again; **Guest facilities · lockers** remained unchanged. The verification form was canceled without creating a duplicate task. The focused regression cases above also cover the patch.
- A Sales department link retained **Records** after browser reload, through its `department` and `view` query parameters. Finance subviews restore within the current browser tab.
- Management Overview, the employee directory and Team Today were visually inspected. The resulting unaltered desktop screenshots show the actual rendered pages, local portraits and populated records.
- The Management and Team layouts were inspected in the managed preview at narrow frame widths of **390 and 320 CSS pixels**. The inspected pages had no horizontal page overflow. Team's mobile bottom navigation was visible and usable. This check does not claim coverage of every device/browser combination.
- The Finance reviewer exercised forecast scenarios, assumptions, save/reload/reset, cash timing, capital inputs and CSV export in the browser, then restored the default assumptions. Its tested views and evidence are recorded in the Finance verification report.

The demo's shared changes were verified only within the same browser and origin. No production database or external connector was used.


### Packaged page and embedded-media checks

- All **110 local file/asset references** across the website, dashboard entry pages, guide center, product guide and legacy entry redirects resolve. The dashboard skip links target `#content`, which is inserted by the application and was observed in the browser.
- The Park page’s **? → Watch guide** loaded its local MP4 with native controls, 24-second duration, no media error and ready state 4. Clicking Play advanced the displayed video time. Closing the guide returned to the management interface.
- `git diff --check` passed before release packaging.

### Complete guide-media review

The final catalog has **26 guide topics, 107 reading steps and 63 actual-screen visual steps**. All 26 local H.264 MP4 files and their English VTT tracks resolve. The films are 16–32 seconds, use on-screen explanations without narration, and total 4,993,528 bytes. Encoded-media and source records are included in `guide11/videos/verified-media.json` and `guide11/media-sources.json`.

The guide reviewer observed Finance playback, pause and seeking to 13.65 seconds, and used the visual-step selector to open cash planning. The website, help center and product guide were inspected at mobile frame widths; their measured content width and scroll width agreed. Final website, two-demo, guide-player and mobile screenshots were captured from the built pages.
