# ORBIT Aquaverse 11

A waterpark-specific ORBIT experience: one website, a management demo and an employee demo. Management follows park results, people, decisions and financial planning. Employees start with their shift, assigned work and relevant department tools.

## The three entry points

| Open | Published address | File in this package |
|---|---|---|
| Website — the complete product introduction | [ORBIT Aquaverse](https://sascha-gerteis.github.io/orbit-aquaverse/) | `index.html` |
| Management — the whole park and its people | [Management demo](https://sascha-gerteis.github.io/orbit-aquaverse/management.html) | `management.html` |
| Team — an employee's working day | [Employee demo](https://sascha-gerteis.github.io/orbit-aquaverse/team.html) | `team.html` |

The website also links to the [guides](https://sascha-gerteis.github.io/orbit-aquaverse/guide.html), [product and pilot scope](https://sascha-gerteis.github.io/orbit-aquaverse/guide11/product.html), and [park explorer](https://sascha-gerteis.github.io/orbit-aquaverse/park.html). Published addresses show the version currently deployed there. Opening the local package does not update any hosted site.

## Review locally without publishing

You can inspect this package as often as needed without using a Netlify deployment or account update.

1. Extract the entire ZIP into one folder. Keep the files and subfolders together.
2. Start `Preview_Windows.bat` on Windows, or `Preview_Mac_Linux.command` on macOS/Linux.
3. Open **http://127.0.0.1:8000/** in your browser. The website links to both demos and all supporting pages.
4. Leave the preview window open while reviewing. Press **Ctrl+C** in that window to stop it.

The launchers use an installed Python 3.8 or newer and serve only on this computer's loopback address. They do not install software, upload files or publish a site. No account is needed for the demo. Double-clicking `index.html` directly is not sufficient for its module scripts, data files and park viewer; use the local HTTP preview.

### If a launcher does not open

Open a terminal in the extracted folder and run:

**Windows, with the Python launcher installed:**

```bat
py -3 -m http.server 8000 --bind 127.0.0.1 --directory .
```

**macOS or Linux:**

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory .
```

If Python is missing, install Python 3 from [python.org](https://www.python.org/downloads/), then reopen the terminal and use the command above. On Linux, an existing distribution-provided Python 3 is also suitable. If port 8000 is already in use, stop the other preview or use `8001` in the command and browser address. On macOS/Linux, `bash Preview_Mac_Linux.command` is another way to run the included launcher.

## A useful first review

1. Start on the website to see how the two views fit together.
2. In Management, open **Team** and select a person. Check their role, reporting line, shift and assigned work.
3. Open **Business → Sales & Partnerships** for leads, quotations and visit planning. Open **Finance** for actuals, budgets, the 12-month forecast and 13-week cash plan.
4. In Team, use **Preview role** to choose a fictional employee. Their **Today**, **My Tools**, **Schedule** and **My Team** views follow that role.
5. Open a task, ask for help or submit a result. Switch to Management to review the same saved work. A shift update records achievements and learning separately from task acceptance.
6. Use the **?** button for page-specific help. The guide center contains 26 topics with reading steps and user-controlled visual walkthroughs. **Watch video** appears when a recorded guide is included for that topic.

## What is included

- **18 proposed departments**, **49 operational registers** and **126 fictional profiles**.
- Separate management and employee navigation, department records, employee responsibilities, linked work, help, submissions, review, learning and shift updates.
- Waterpark financial planning based on attendance, admission yield, visitor spending and operating costs.
- The inherited detailed Aquaverse park model, saved views, source references and existing model downloads. Release 11 does not rebuild its geometry.
- Local fonts, portraits, application assets, guides and documentation.

Park Services covers public areas, guest facilities, changing facilities and grounds. Hotel room and hotel housekeeping workflows are not part of this adaptation. **Hotel Transylvania** remains an Aquaverse attraction name in the retained model.

## How demo data behaves

The operational records and people are fictional. Supported changes persist in the **same browser at the same site address**. Both demos share that browser-local work. A different device, browser, profile, hostname or port has a separate copy. Private browsing or clearing site data can remove saved changes.

The public demo has no employee authentication, shared multi-device database, live ticketing/POS, bank, accounting, payroll, camera or private-AI connection. Preview role is a demonstration selector. Ask ORBIT summarizes supported saved records; it is not a connected language model. Dated published source reports remain separate from the fictional operating figures.

`connected-source/` preserves an earlier backend scaffold for engineering reference. It is not deployed by these static pages and is not already integrated with the current version 11 UI. See its [README](connected-source/README.md) before treating it as a starting point for implementation.

Task acceptance does not reopen an attraction, release a pool, remove an asset hold, verify a qualification or clock an employee out. Operational authorization remains a separate process.

## Further reading

- [Release 11 scope and handover](docs/release-11.md)
- [Product and pilot guide](docs/aquaverse11-guide.md)
- [Park reconstruction sources and limitations](docs/park-model-notes.md)
- [Park model references](https://sascha-gerteis.github.io/orbit-aquaverse/references.html)
- [Repository source ZIP](https://github.com/sascha-gerteis/orbit-aquaverse/archive/refs/heads/main.zip)

For developers: the static entry pages are at the package root; the shared work engine and dashboard modules are in `work/`; guides are in `guide11/`; operational registry data is in `restoration/`; park assets and reconstruction scripts are in `models/`. The launchers serve this root folder directly. The optional preview build script only copies files into `dist/`; it does not publish them.
