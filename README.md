# ORBIT Aquaverse 8.6

[Management](https://sascha-gerteis.github.io/orbit-aquaverse/management.html) · [Employee dashboard](https://sascha-gerteis.github.io/orbit-aquaverse/team.html) · [Park explorer](https://sascha-gerteis.github.io/orbit-aquaverse/park.html)

The original Aquaverse operational dashboard is retained: 34 registers, 120 fictional employee profiles, department dashboards, charts, editable records, organisation chart and 12 dated published report links. Daily work includes goals, learning, checklists, help, work submission, manager review, shift reflections and weekly history.

## Park model

The accepted detailed rendering style is retained. The site arrangement is rebuilt against a dated top-down aerial: irregular footprint, western kart/spa wing, traced lagoon and play-pool waterlines, curved food pavilion, southern river corridor, eastern guest facilities and connected frontage canopy. The explorer opens on the whole park and includes 18 areas, 70 mapped features, nine saved camera views and a searchable Contents panel. Editable Blender and portable GLB files are included.

The aerial source is dated 23 March 2025; the newer attraction illustration reconciles later labels and additions. Heights, hidden details and later changes remain approximate. See docs/park-model-notes.md for source metadata and limits. The WebGL path uses real geometry. Browsers without WebGL use clearly labelled camera renders and a twelve-angle turntable from that same scene.

## Public demonstration

No login is required. All operational employee, HR and financial records are fictional. Work records are saved in IndexedDB and shared between both views on the same browser/origin. Original registers retain localStorage edits; linked assignments use a stable source reference. Refresh preserves saved work. Different devices do not synchronise through GitHub Pages. The connected-source directory retains the authenticated backend implementation; production deployment and source connections remain configuration/integration work. Published digital reports retain their original reporting periods. No live camera, private AI, payroll or finance connection is claimed.

## Files and local use

Serve this directory over HTTP (for example python -m http.server 8000), then open management.html or team.html. The browser viewer and its dependencies are self-contained. The original planning document is intentionally excluded from the public repository.

## Safety

Task submission, manager acceptance and reflection are separate records. A reflection does not qualify an employee, clock them out, complete unfinished tasks or accept work. Task acceptance never reopens a ride, releases a pool or changes an asset safety hold.

## Rebuilding the park assets

The packed .blend file opens directly in Blender. The models/build-park86.py source recreates geometry and exports a master. models/render-park86.py renders the saved cameras from that master; install ImageMagick and official Open Image Denoise, with OIDN_DENOISE pointing to its executable. Use glTF Transform optimize with Draco compression and WebP textures for the browser GLB; preserve mesh extras and instances. Run models/fix-materials86.py after export to retain the Blender node colour multipliers. Run models/fix-materials86.py after export to retain the Blender node colour multipliers.

Public downloads: [Repository source ZIP](https://github.com/sascha-gerteis/orbit-aquaverse/archive/refs/heads/main.zip) · [Blender master](download.html?file=blender). The Blender download joins GitHub-hosted parts in your browser. Full dashboard ZIPs supplied with this release include the original model file directly.
