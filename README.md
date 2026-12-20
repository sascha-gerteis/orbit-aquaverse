# ORBIT Aquaverse 8.5

[Management](https://sascha-gerteis.github.io/orbit-aquaverse/management.html) · [Employee dashboard](https://sascha-gerteis.github.io/orbit-aquaverse/team.html) · [Park explorer](https://sascha-gerteis.github.io/orbit-aquaverse/park.html)

The original Aquaverse operational dashboard is retained: 34 registers, 120 fictional employee profiles, department dashboards, charts, editable records, organisation chart and 12 dated published report links. Daily work includes goals, learning, checklists, help, work submission, manager review, shift reflections and weekly history.

## Park model

The 8.4 primitive-layout scene is replaced with a photo-based 3D reconstruction. Includes hollow flumes and moulded seams, steel frames and stairs, the bamboo entrance, Transylvania water-play structures, Jumanji flumes and halfpipe, pool and river edges, the three-screen stage, detailed palms, planting, furniture and amenities. The portable GLB has physical materials and compressed geometry. An editable Blender master is included. See docs/park-model-notes.md for references and accuracy limits.

WebGL browsers load real geometry with orbit, zoom, picking, layers, saved cameras and a tour. Browsers without WebGL show clearly labelled rendered views and a twelve-angle turntable made from the same model. They do not run a fake low-detail software substitute. Dimensions and unobserved details remain approximate; this is not an as-built survey or an operational safety model.

## Public demonstration

No login is required. All operational employee, HR and financial records are fictional. Work records are saved in IndexedDB and shared between both views on the same browser/origin. Original registers retain localStorage edits; linked assignments use a stable source reference. Refresh preserves saved work. Different devices do not synchronise through GitHub Pages. The connected-source directory retains the authenticated backend implementation; production deployment and source connections remain configuration/integration work. Published digital reports retain their original reporting periods. No live camera, private AI, payroll or finance connection is claimed.

## Files and local use

Serve this directory over HTTP (for example python -m http.server 8000), then open management.html or team.html. The browser viewer and its dependencies are self-contained. The original planning document is intentionally excluded from the public repository.

## Safety

Task submission, manager acceptance and reflection are separate records. A reflection does not qualify an employee, clock them out, complete unfinished tasks or accept work. Task acceptance never reopens a ride, releases a pool or changes an asset safety hold.

## Rebuilding the park assets

The packed .blend file opens directly in Blender. The models/build-park85.py source recreates geometry and exports a master. models/render-park85.py renders the saved cameras from that master; install ImageMagick and official Open Image Denoise, with OIDN_DENOISE pointing to its executable. Use glTF Transform optimize with Draco compression and WebP textures for the browser GLB; preserve mesh extras and instances. Run models/fix-materials85.py after export to retain the Blender node colour multipliers. Run models/fix-materials85.py after export to retain the Blender node colour multipliers.

Public downloads: [Repository source ZIP](https://github.com/sascha-gerteis/orbit-aquaverse/archive/refs/heads/main.zip) · [Blender master](download.html?file=blender). The Blender download joins GitHub-hosted parts in your browser. Full dashboard ZIPs supplied with this release include the original model file directly.
