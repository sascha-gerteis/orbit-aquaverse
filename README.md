# ORBIT Aquaverse 8.7

[Management](https://sascha-gerteis.github.io/orbit-aquaverse/management.html?v=8.7) · [Employee dashboard](https://sascha-gerteis.github.io/orbit-aquaverse/team.html?v=8.7) · [Park explorer](https://sascha-gerteis.github.io/orbit-aquaverse/park.html?v=8.7)

The original Aquaverse operational dashboard is retained: 34 registers, 120 fictional employee profiles, department dashboards, charts, editable records, organisation chart and 12 dated published report links. Daily work includes goals, learning, checklists, help, work submission, manager review, shift reflections and weekly history.

## Park model

The park model adds photograph-coordinate slide traces, three Ghost Trap pods, the full racing corridor, linked launch platforms, Viper's open bowl, a revised dome, detailed Transylvania play equipment and gateway, Surf's Up buildings, cabanas, dining furniture and smaller guest-area fittings. Eleven saved views and a twelve-angle turntable are generated from the same editable geometry. [Compare the photographs and model](https://sascha-gerteis.github.io/orbit-aquaverse/references.html).

The footprint uses a dated aerial and the details use photographs of different dates. Heights, occluded connections and some small details remain reconstructed. The inventory count is not a completeness certification. See [source and accuracy notes](docs/park-model-notes.md). No exact/as-built replica or live operating-state map is claimed.

## Public demonstration

No login is required. All operational employee, HR and financial records are fictional. Work records are saved in IndexedDB and shared between both views on the same browser/origin. Original registers retain localStorage edits; linked assignments use a stable source reference. Refresh preserves saved work. Different devices do not synchronise through GitHub Pages. The connected-source directory retains the authenticated backend implementation; production deployment and source connections remain configuration/integration work. Published digital reports retain their original reporting periods. No live camera, private AI, payroll or finance connection is claimed.

## Files and local use

Serve this directory over HTTP (for example python -m http.server 8000), then open management.html or team.html. The browser viewer and its dependencies are self-contained. The original planning document is intentionally excluded from the public repository.

## Safety

Task submission, manager acceptance and reflection are separate records. A reflection does not qualify an employee, clock them out, complete unfinished tasks or accept work. Task acceptance never reopens a ride, releases a pool or changes an asset safety hold.

## Rebuilding the park assets

The packed .blend file opens directly in Blender. The models/build-park87.py source recreates geometry and exports a master. models/render-park87.py renders the saved cameras from that master; install ImageMagick and official Open Image Denoise, with OIDN_DENOISE pointing to its executable. Use glTF Transform optimize with Draco compression and WebP textures for the browser GLB; preserve mesh extras and instances. Run models/fix-materials86.py after export to retain the Blender node colour multipliers. Run models/fix-materials86.py after export to retain the Blender node colour multipliers.

Public downloads: [Repository source ZIP](https://github.com/sascha-gerteis/orbit-aquaverse/archive/refs/heads/main.zip) · [Blender master](download.html?file=blender). The Blender download joins GitHub-hosted parts in your browser. The repository includes both dashboard entry points, the viewer, editable geometry source, backend source and model download parts.

A reproducible model export uses:

```sh
blender -b -t 8 --python models/build-park87.py
npx @gltf-transform/cli optimize models/ORBIT_Aquaverse_Park_8.7_uncompressed.glb models/ORBIT_Aquaverse_Park_8.7.glb --compress draco --texture-compress webp --texture-size 1024 --simplify false --flatten false --join false --instance true --palette false
python3 models/fix-materials87.py models/ORBIT_Aquaverse_Park_8.7.glb
# Set OIDN_DENOISE to the official oidnDenoise executable before rendering.
blender -b -t 8 --python models/render-park87.py
python3 models/package-download87.py
```
