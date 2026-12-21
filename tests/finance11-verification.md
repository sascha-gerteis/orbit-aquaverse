# ORBIT Aquaverse 11 — Finance verification

Checked 21 December 2026. These checks cover the illustrative finance module, not live financial records or a production accounting installation.

## Commands and results

From the repository root:

```sh
node --check work/finance11.mjs
node --test tests/finance11.test.mjs
```

- JavaScript syntax check: passed, exit 0.
- Test runner: **24 tests, 24 passed, 0 failed, 0 skipped**, exit 0.
- Latest bounded run completed after the integration fixes described below.

## What the tests establish

- Actuals use the same daily sample operating records as management; closed days retain their recorded fixed costs.
- Revenue, cost and attendance mismatches are detected per day, including errors that cancel in aggregate.
- The current source produces 12 forecast months from January through December 2027.
- Paid and complimentary attendance remain distinct. Complimentary visits do not create admission revenue.
- Weekly closure, additional closure dates and monthly attendance profiles affect the correct periods.
- Fully closed months have no modeled visitor/event revenue while fixed costs continue.
- Lower/base/higher scenarios remain separate from independently saved budgets.
- Cash covers exactly 91 days and 13 continuous weeks.
- Zero and long settlement lags preserve collections, payments, receivables and payables correctly.
- Capital plans affect cash on enabled dates within the window, without changing operating profit.
- Integer-cent allocation preserves complete monthly amounts and the cash/receivable/payable balance equations.
- Invalid assumptions are rejected; CSV fields are quoted and formula-like text is made inert.
- Saves read the latest finance state, preserve other planning fields and report storage failure without changing the prior plan.
- All six views render without invalid values or hotel formulas.
- Default numeric form values satisfy their rendered minimum, maximum and increment constraints; the real 3.51% complimentary-share default is accepted.
- Inline assumption drafts survive shell refresh/navigation and affect the saved forecast only after submission.
- Finance updates from another tab refresh visible finance views while leaving an open editor or modal undisturbed.
- The selected Finance view is remembered per browser tab, accepts only the six known view IDs and remains usable when session storage is unavailable.

## Source consistency review

Source: `work/daily-operations11.json`, **45 sample calendar days**, 6 November–20 December 2026. All zero-admission weekly closure dates in this source fall on Wednesday, consistent with the initial planning-calendar assumption. That assumption remains editable and is not presented as a published park schedule.

The management overview and Finance default actuals both use the last 30 calendar days. Their values agree:

| Metric | Management source calculation | Finance actuals |
|---|---:|---:|
| Revenue | THB 22,313,903 | THB 22,313,903 |
| Operating costs | THB 8,352,150 | THB 8,352,150 |
| Visits | 23,126 | 23,126 |
| F&B revenue | THB 4,347,664 | THB 4,347,664 |
| Retail revenue | THB 1,502,358 | THB 1,502,358 |
| Event service revenue | THB 427,000 | THB 427,000 |

The derived admission yield, complimentary share and daily cost components come from those same sample closes. No additional commission deduction or attributed marketing revenue is applied.

The legacy department-budget register is labeled as historical sample targets. It is separate from the new January–December 2027 budget. Opening cash, receivables and payables are explicit editable planning assumptions; the module does not silently substitute invoice-register totals.

## Integration review

`createExperience` passes the required daily-data, modal, rendering and toast helpers. The shell delegates finance actions, changes and submits to the agreed API. All action and form names are prefixed `finance-`; the independent storage key is `orbit-aquaverse-finance-v11`.

The inline assumptions editor now keeps its unsaved values when the shared-work shell renders again. The cross-tab listener updates visible finance views only when no finance editor/modal is open. The selected view is remembered in session storage under `orbit-aquaverse-finance-view-v11`; it stores only one validated view ID, so a page reload can reopen the same Finance subtab without sharing navigation between tabs.

## Browser interaction checks

Checked in the managed preview using the real management dashboard, with fictional browser-local planning data:

| Check | Observed result |
|---|---|
| Lower/base/higher scenario buttons | Annual sample revenue recalculated to THB 219.35m / 284.71m / 323.41m. |
| Exclude capital payments | Exact closing cash rose from THB 51,316,641 to THB 51,656,641, matching THB 340,000 of scheduled capital payments. |
| Extend collection delay from 14 to 21 days | Closing cash became THB 50,498,013; uncollected revenue increased. |
| Reload and reopen cash timing | The saved 21-day collection delay remained visible. |
| Restore the baseline | Collection delay returned to 14 days, capital payments were included, and closing cash returned to THB 51,316,641. |
| Change paid-attendance assumption from 4% to 8% | Save succeeded with the default 3.51% complimentary share. The forecast changed to THB 295.47m. |
| Reload and reopen assumptions | The saved 8% paid-attendance change remained visible. |
| Reset base assumptions | The original 4% assumption and THB 284.71m annual forecast returned. |
| Download the forecast CSV | The browser produced 12 rows, January–December 2027, scenario `base`, 288,558 visits and THB 284,705,502.27 total revenue, matching the model and rounded UI. |
| Desktop layout | Finance rendered with no page-level horizontal overflow at the reviewed desktop viewport. Charts and detailed tables use their own scroll containers. |

Browser review found that the 3.51% complimentary-share default conflicted with the field's 0.1% native HTML increment. The field now accepts 0.01% increments, with regression coverage for the rendered numeric defaults. The rebuilt preview passed the live save/refresh check above.

## Actual screenshot evidence

The following files were captured from the managed preview, visually inspected, and saved without image alterations under `/workspace/shared/aquaverse11/`:

- `ORBIT_Aquaverse_11_Financial_Planning.jpg`
- `ORBIT_Aquaverse_11_Cash_Planning.jpg`
- `ORBIT_Aquaverse_11_Finance_Assumptions.jpg`

All three are readable 1348 × 926 JPEG files. The final captured views use the restored base assumptions, 14-day collection lag and included capital payments. The parent release process manages their Library copies.

## Limits

This record covers source/contract checks, the 24 automated tests and the specific browser interactions listed above. Physical-device checks are not claimed here. Values are fictional. The forecast uses the available daily baseline and editable calendar/profile inputs, without inferring annual seasonality from the short source period. Staff payments are simplified as paid when incurred. Tax, interest, debt service and depreciation are outside this operating model.
