# ORBIT Aquaverse

Public dashboard previews with fictional data, accessible without signing in:

- [Management](https://sascha-gerteis.github.io/orbit-aquaverse/management.html)
- [Employees](https://sascha-gerteis.github.io/orbit-aquaverse/team.html)

## Public preview behaviour

GitHub Pages serves the dashboard interface. Demo changes and evidence are stored in IndexedDB in the visitor's own browser, shared by both dashboard views on that browser and origin. They persist after refresh. Different devices and browsers have separate sample records. No live company records or external connections are exposed. Browser role selection is a demo control and is not an authentication system.

The public preview does not provide a multi-user backend. The original server-backed application is retained in connected-source/, including API authorisation, shared persistence, evidence, tests and deployment adapters. Deploy that once behind an identity gateway for a real connected installation.

The UI includes tasks, weekly goals, practical learning, help, submission, accept/return, shift reflections, weekly summaries, schedules and asset-linked work. Task submission, review and reflection stay separate. Safety holds and certifications are never changed by a reflection or acceptance. Thai and English are supported.

## Source archives

- [Main dashboard and connected source](downloads/ORBIT_Aquaverse_Main_Dashboard_GitHub.zip)
- [Employee preview source](downloads/ORBIT_Aquaverse_Team_Subsystem_GitHub.zip)

No company planning documents, local data, API credentials, runtime secrets or ChatGPT project identifiers are included in this public repository.

The existing Project Nayuki QR library is reused with its original MIT notice in app.js.
