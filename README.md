# ORBIT Aquaverse 8.4 — restored original dashboard

[Management](https://sascha-gerteis.github.io/orbit-aquaverse/management.html) · [Employee view](https://sascha-gerteis.github.io/orbit-aquaverse/team.html) · [Park explorer](https://sascha-gerteis.github.io/orbit-aquaverse/park.html)

Original Aquaverse navy/blue interface and all 34 operational registers are retained. Includes 120 fictional employee profiles, organisation chart, 12 dated published report links, original department dashboards, camera/incident demonstration, connected daily work, help, submissions/review, reflection, weekly history and a whole-park interactive 3D reconstruction.

## Public demo storage

No login is needed. All employee, HR, financial and operational records are fictional. Both views share work records through IndexedDB on the same browser/origin. Original registers use localStorage and source-linked assignments refer to the same task ID. Refresh preserves records. Separate devices do not synchronise. Public persona selection is a demonstration, not authentication. No production camera, HR, payroll, finance or AI connection is claimed. Reports are external published sources and keep their original reporting periods.

The connected-source directory retains the server-backed implementation and deployment instructions. A real shared deployment requires an authenticated backend and configured connections. Do not enter confidential data in this public demo.

## Model

15 selectable areas and 1,660 scene elements. See docs/park-model-notes.md for scope, references and limits. Geometry is approximate and newer facilities are inferred. Includes GLB and Blender assets.

## Run locally

Serve this directory over HTTP, for example python -m http.server 8000, and open management.html or team.html. No build or CDN is needed for the park viewer.

## Safety

Task submission, manager acceptance and daily reflection are separate records. A reflection does not certify competence, end a shift, accept work or complete unfinished tasks. Task acceptance does not reopen rides or release pools. Required sign-off remains a separate qualified process.
