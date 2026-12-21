# ORBIT Aquaverse 11 — release scope and handover

**Release:** 11.0  
**Documentation date:** 21 December 2026, Asia/Bangkok  
**Product form:** a static, browser-local demonstration with a website and two interactive dashboards.

## Entry points

| Experience | Local path | Existing published path |
|---|---|---|
| Website | `index.html` | https://sascha-gerteis.github.io/orbit-aquaverse/ |
| Management | `management.html` | https://sascha-gerteis.github.io/orbit-aquaverse/management.html |
| Team | `team.html` | https://sascha-gerteis.github.io/orbit-aquaverse/team.html |
| Guide center | `guide.html` | https://sascha-gerteis.github.io/orbit-aquaverse/guide.html |
| Product and pilot guide | `guide11/product.html` | https://sascha-gerteis.github.io/orbit-aquaverse/guide11/product.html |
| Park explorer | `park.html` | https://sascha-gerteis.github.io/orbit-aquaverse/park.html |

These are stable project addresses. They show whichever release has been published. The included local preview can be reviewed independently of a deployment, including when a hosting account has limited update allowances.

## What changed in this release

The website, management view and employee view now share the Hospitality design language adapted to a waterpark: deep green, cream, pale lime, local portrait imagery, readable cards, clear actions and restrained motion. Reduced-motion preferences are respected.

Management navigation is **Overview / Park / Team / Business / Reports**. The owner sees performance, readiness, responsibilities, departmental records, work needing review and financial planning. Management department pages do not expose the employee Tools workspace.

Employee navigation is **Today / My Tools / Schedule / My Team**. Today brings together the shift, goal, priority work, learning and end-of-shift update. Department records and working tools follow the selected employee. Finance staff can use planning inside My Tools. The mobile layout provides bottom navigation.

The adaptation uses admissions, attractions, lifeguard posts, public facilities, water checks, queues, group visits and visitor spending. There are no hotel-room, occupancy or hotel-housekeeping workflows. Public-area cleaning belongs to Park Services. The retained **Hotel Transylvania** attraction name does not represent a lodging department.

## Exact demonstration scope

The release seed contains **18 proposed departments**, **49 distinct operational registers** and **126 fictional profiles**. Profiles include the six retained workflow personas alongside the original 120 directory examples. Names, portraits, roles, reporting lines, salaries, operating results and forecasts are illustrative; they are not a verified Aquaverse personnel or financial dataset. Adding records changes the local counts.

### Departments

| Department | Main working context |
|---|---|
| Management | Park results, decisions, people and priorities |
| Park Operations | Attractions, opening readiness and queues |
| Lifeguards & Water Safety | Posts, coverage, briefings and approved checks |
| Admissions & Ticketing | Entries, channels, groups and ticket exceptions |
| Guest Services | Guest cases, lockers, cabanas, feedback and lost property |
| Engineering & Maintenance | Equipment, repairs, preventive work and parts |
| Water Quality & Utilities | Reading records, review and resource use |
| Park Services | Public-area care, changing facilities, grounds and supplies |
| Security | Patrols, reports, camera references and handover |
| Food & Beverage | Outlet activity, menus, preparation and stock |
| Retail & Photography | Products, sales, visitor orders and replenishment |
| Sales & Partnerships | Leads, quotations, partners and group visits |
| Marketing | Channel results, campaigns, content and creative drafts |
| Events & Entertainment | Bookings, event preparation and run sheets |
| HR & Training | People, attendance, leave, recruitment and learning |
| Finance | Actuals, invoices, budgets, forecasts and cash planning |
| Purchasing & Inventory | Stock, suppliers, requests and receiving |
| IT & Systems | Systems, access references and support work |

### The 49 registers

The groups below count each register once. A register can appear in more than one relevant department.

| Group | Count | Register keys |
|---|---:|---|
| People | 6 | `employees`, `attendance`, `payroll`, `leave`, `recruitment`, `training` |
| Finance and daily close | 4 | `ledger`, `invoices`, `budgets`, `daily` |
| Sales, events and marketing | 8 | `leads`, `quotations`, `bookings`, `events`, `runsheets`, `campaigns`, `contentplan`, `social` |
| Admissions and commerce | 4 | `tickets`, `visitors`, `vouchers`, `ecommerce` |
| Park operations | 8 | `attractions`, `ridechecks`, `queues`, `waterquality`, `lifeguards`, `cleaning`, `patrols`, `incidents` |
| Guest experience | 4 | `service`, `inbox`, `surveys`, `lostproperty` |
| Engineering and utilities | 3 | `equipment`, `maintenance`, `utilities` |
| Stock, suppliers and outlets | 6 | `inventory`, `suppliers`, `purchases`, `pos`, `menus`, `products` |
| Governance and systems | 6 | `documents`, `compliance`, `access`, `systems`, `support`, `cameras` |

Some registers are intentionally read-only in the demonstration. Closed daily figures, ledger values and utility series preserve a consistent reporting basis. Tasks, submissions, reviews, help requests, shifts and newly reported issues also exist in the shared daily-work engine; they are not additional items in the 49-register count. New issue reports appear separately from the example incident register and use the work engine's visibility rules.

## Daily work and review

A manager can assign an outcome with an employee, deadline, location and **Done means**. An assignment can retain its originating operational-record reference. Employees can start work, complete required checks, ask for help and submit a result or evidence. The reviewer accepts the submission or returns it with feedback. These events remain separate from the employee's end-of-shift reflection.

Required linked inspections carry an approved-procedure/evidence/reviewer checklist. Applicable water-safety work retains its qualification gate. Task acceptance never changes an attraction's operational release or an asset's safety hold. A reflection does not complete unfinished work, verify qualifications or record clock-out.

The directory supports employee search, department filtering, reporting lines, shift context, assignments and progress. Public role selection is an exploration feature, not a login or a production permission boundary. The underlying task engine keeps employee work scoped to the employee and authorized management views. Restricted issue details remain within the reporter and park-manager scope.

## Finance

Overview and Finance use the same fictional daily operating closes. The current closed sample series runs **6 November–20 December 2026**; the operational snapshot is **21 December 2026**. Financial values use THB.

Finance includes actuals, independent monthly budgets, a **12-month forecast**, a **13-week cash plan**, lower/base/higher attendance scenarios, editable assumptions, month detail and CSV exports. Inputs connect attendance, admission yield, ancillary spending, events and operating costs. Cash timing and capital plans are separate from operating profit. Complimentary attendance, fixed costs on closed days and revenue attribution are treated explicitly. Changing a scenario does not overwrite the budget targets.

The plan is illustrative and does not establish annual seasonality from the short sample history. Tax, depreciation, interest and debt service are outside the operating model. These are planning tools, not a connected ledger, bank account or payment system.

## Guides and recorded media

The catalog contains **26 guide topics**: eight general page/workflow guides and 18 department guides. Topics provide reading steps and user-controlled visual walkthroughs. Page help opens the relevant topic; users can pause, advance or return to a step.

Recorded guide media is connected through `guide11/media-manifest.mjs`. That manifest identifies the playable recordings included in a package. The **Watch video** control appears only when a recording exists for the topic. Recorded guides use on-screen explanations and standard playback controls; they are separate from the interactive dashboards. The catalog count is a guide-topic count, not a claim that an absent video file exists.

## Retained park model

The inherited detailed Aquaverse reconstruction, geometry, model files, saved views, renders, reference material and download workflow are retained. Release 11 changes the product and operating experience; it does not rebuild the park geometry or claim improved geometric accuracy.

The reconstruction remains approximate. It is not a survey, an as-built engineering model or a live operating-status map. Model colors do not indicate attraction availability. Consult [the retained source and accuracy notes](park-model-notes.md) and `references.html` for its evidence and limitations.

## Storage, connections and retained backend

The static demo uses browser-local storage: daily work and attachments use IndexedDB; operational edits and planning settings use localStorage. Both views share supported changes only within the same browser profile and origin. A localhost preview, GitHub Pages and Netlify are different origins. A different device or browser does not receive those changes. Clearing site data can remove them.

There is no live ticketing, POS, CRM, accounting, payroll, bank, meter, camera or private-AI connection. Ask ORBIT is a supported-record summary demonstration. Draft tools do not send messages, publish content, place supplier orders or execute payments. Existing published-report links retain their original source periods and are separate from the fictional demo series.

`connected-source/` retains the **previous backend scaffold**, including its earlier frontends, API and storage adapters. It is not deployed by this release, and the current version 11 static UI does not automatically use it. Production authentication, shared storage, domain integration, source reconciliation and live connections remain implementation work. See [the backend README](../connected-source/README.md).

## Local review and packaging

Keep the root pages and their asset folders together. Run the appropriate included launcher, then open `http://127.0.0.1:8000/`. Both launchers require an installed Python 3.8 or newer and bind to `127.0.0.1` only. Stop the preview with Ctrl+C. The [root README](../README.md) includes manual commands and missing-Python instructions.

Local review does not publish the package, call a Netlify deploy or consume a hosting update. The optional `scripts/build-preview.py` copies the source into `dist/` for a static preview; publication is a separate action. Changing ports creates a different browser-storage origin.

For release review, confirm the website links, both dashboards, role selection, linked task submission/review, issue visibility, record saves, guide media, financial assumptions and mobile navigation against the packaged build. Runtime/browser checks and model-engine regressions complement one another; this release scope is not a production deployment certification.

### Retained model build references

Rebuilding the model is optional and is unrelated to running either dashboard. The existing workflow uses Blender, glTF Transform, ImageMagick and official Open Image Denoise. The detailed notes remain in [park-model-notes.md](park-model-notes.md).

```sh
blender -b -t 8 --python models/build-park87.py
npx @gltf-transform/cli optimize models/ORBIT_Aquaverse_Park_8.7_uncompressed.glb models/ORBIT_Aquaverse_Park_8.7.glb --compress draco --texture-compress webp --texture-size 1024 --simplify false --flatten false --join false --instance true --palette false
python3 models/fix-materials87.py models/ORBIT_Aquaverse_Park_8.7.glb
# Set OIDN_DENOISE to the official oidnDenoise executable before rendering.
blender -b -t 8 --python models/render-park87.py
python3 models/package-download87.py
```
