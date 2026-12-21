# Retained backend scaffold

This directory preserves the previous server-backed ORBIT scaffold for engineering reference. It is **not deployed** by the public Aquaverse 11 release, and the current version 11 static website and dashboard entry points do not call this backend. Their supported changes are saved in the same browser and origin.

Running this scaffold starts its retained frontend/API implementation. It does not automatically connect the current version 11 UI, all current operational registers or the current employee directory to shared server storage. Adapting those interfaces and domain records, configuring identity and permissions, reconciling source data and integrating live systems remain explicit implementation work. No live connections or multi-device operation are supplied merely by including this directory in the package.

## Local development of the retained scaffold

Run with Node.js 22 or newer: `ORBIT_LOCAL_DEMO=1 node server.mjs` for fictional local development only. Open /management and /team on that one server. Records and evidence persist in .local/. Do not expose the demo identity switch publicly. For real access, place the server behind a trusted authentication proxy which strips inbound identity headers and supplies its authenticated stable user ID.

The Worker adapter supports D1 records and R2 evidence. Configure a hosting manifest for your own environment before using scripts/build.mjs. No credentials, private records or project IDs are included. These retained adapters are not an active service behind the static demonstration.

Tests: `node --test tests/*.test.mjs`. The retained frontends share one API and database when deployed with this backend. GitHub Pages cannot run Node or Worker server code. The root [README](../README.md) describes how to preview the current version 11 package without starting this scaffold or publishing anything.
