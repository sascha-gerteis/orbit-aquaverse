# Aquaverse park reconstruction 8.5

## Replacement scope

The 8.4 schematic primitive scene is superseded by a new Blender mesh. The main complex includes hollow enclosed/open flumes, alternating panels and seams, access stair treads, rails, platforms, cross-bracing, support bases, two red ride pods and a ribbed dome. Jumanji uses green flume paths traced from an overhead photograph and a yellow halfpipe. Hotel Transylvania is an open water-play scaffold with nine slide routes, buckets, bridges and an octopus entry, rather than a castle. The entrance uses a steep bamboo A-frame. Pools, river edges, FlowRider surfaces, stage, nine golf greens, kart circuit, canopies, cabanas, furniture, planting and guest facilities are modelled.

The model is an original visual reconstruction from public photographs and a park illustration. Positions, dimensions, unobserved geometry, ride interiors and newer facility placements remain approximate. Landscaping placement includes inferred details. This is not a photogrammetric scan or as-built model. Do not use it for engineering, evacuation planning, inspection verification or operational release. No ride status is represented by model colours.

## Files and rendering

- ORBIT_Aquaverse_Park_8.5.blend: editable, packed-texture Blender master.
- ORBIT_Aquaverse_Park_8.5.glb: physical-material portable mesh, compressed with Draco; photographic material textures use WebP.
- park85-meta.json: named areas and camera presets.
- renders: camera renders from the same Blender master. Standard Open Image Denoise processing reduces sampling noise; no image-generation model creates these views.
- The WebGL viewer uses the GLB. A clearly labelled rendered-view fallback supports browsers without WebGL. The fallback offers saved cameras, a twelve-angle turntable and image zoom; arbitrary geometry orbit and layers require WebGL.

## Reference basis

- Operator attraction directory: https://columbiapicturesaquaverse.com/en/
- Operator Jumanji page and overhead photograph: https://www.aquaversepark.com/attractions/jumanji-zone
- Tourism Authority of Thailand attraction image: https://www.tourismthailand.org/Entertainment/columbia-pictures-aquaverse
- Hotel Transylvania and ride-complex photographs: https://www.baypherehotel.com/th/promotions-stay-play-fun-th
- Wave pool and screen reference: https://www.myguidepattaya.com/experiences/pattaya-columbia-pictures-aquaverse-ticket-activities
- Bamboo entrance photograph: https://www.thaipost.net/news-update/247379/
- Operator park illustration: media/park-map-reference.webp (older branding). Current attraction identities are reconciled with the current operator directory.

Reference photographs belong to their respective owners. The stage’s screen surfaces use the corresponding screen content from the wave-pool reference photograph.

## Material and code credits

Poly Haven CC0 photographic materials: Concrete Floor 01, Palm Tree Bark and Aerial Grass Rock, https://polyhaven.com. Three.js and its loaders are MIT licensed; see models/vendor/LICENSE.three.txt. Draco is Apache 2.0; see models/vendor/LICENSE.draco.txt. Open Image Denoise is used as an offline rendering tool, not bundled in the site. glTF Transform is used for standard mesh compression.
