# Connected backend source

This is the server-backed ORBIT implementation. It is separate from the browser-only GitHub Pages preview.

Run with Node.js 22 or newer: `ORBIT_LOCAL_DEMO=1 node server.mjs` for fictional local development only. Open /management and /team on that one server. Records and evidence persist in .local/. Do not expose the demo identity switch publicly. For real access, place the server behind a trusted authentication proxy which strips inbound identity headers and supplies its authenticated stable user ID.

The Worker adapter supports D1 records and R2 evidence. Configure a hosting manifest for your own environment before using scripts/build.mjs. No credentials, private records or project IDs are included.

Tests: `node --test tests/*.test.mjs`. The two frontends share one API and database when deployed with this backend. GitHub Pages cannot run Node or Worker server code.
