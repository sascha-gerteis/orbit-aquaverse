# Aquaverse park reconstruction 8.6

## What changed

This revision retains the detailed material and geometry treatment of 8.5 and replaces its schematic site arrangement with an aerial-traced plan. The developed footprint is irregular, including the western kart/relaxation wing. The main wave-pool and Hotel Transylvania waterlines, southern river corridor, curved Bamboo Food Pavilion, eastern guest buildings, frontage canopy and attraction footprints follow visible image coordinates. The former oversized rectangular arrangement, misplaced bumper-car pavilion, plain grid of golf holes and unsupported vertical-loop geometry are removed.

The model includes 18 selectable areas and 70 mapped features. Contents opens a searchable inventory of the major footprints, slide routes, golf holes, buildings and landmarks. Each inventory item identifies its reference basis. Repeated deck furniture, planting, small supports and water-play parts are additional geometry, not individually surveyed inventory records.

## Reference coordinates and dates

The plan was traced against an ordinary public Esri World Imagery export covering longitude 100.911–100.918 and latitude 12.782–12.789, at 2048 by 2048 pixels. Model coordinates retain the source pixel locations in park86-meta.json and park86-inventory.json. The local transform uses pixel origin (825,1080), a nominal 0.371 metres per pixel, and north upwards. This preserves relative positions; it is not a survey control network.

The service metadata at the site identifies Vantor Vivid Advanced/WV03 imagery acquired **23 March 2025**, with source resolution **0.31 m** and stated geolocation accuracy **8.47 m**. The newer operator attraction illustration is used to reconcile the Gran Turismo branding and Frozen Empire bumper-car district. Neither the image acquisition date nor the illustration establishes the exact park configuration in December 2026.

Public imagery service: https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer

Metadata query: https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/4/query?geometry=100.914%2C12.7854&geometryType=esriGeometryPoint&inSR=4326&outFields=*&returnGeometry=false&f=pjson

Newer illustrated map: https://deeparrival.com/wp-content/uploads/2026/10/da-gold-1027895-map-20261008.webp

## What remains approximate

Visible pool and developed-site outlines, major building footprints and ride corridors are traced. Heights, vertical flume profiles, covered river sections, canopy construction, individual trees, small furniture, character sculpture details, hidden plant and post-image changes remain reconstructed. Some facility functions are reconciled with the newer map; individual shop tenancy and service-room interiors are not verified. The illustrated map exaggerates characters and ride sizes and is not used as a measured plan.

This is not a photogrammetric scan or an as-built model. It cannot establish that every small object in the real park is represented. It is unsuitable for engineering, evacuation design, inspection verification or operational release. Model colours do not show current availability.

## Files and rendering

- ORBIT_Aquaverse_Park_8.6.blend: editable Blender master with packed material images.
- ORBIT_Aquaverse_Park_8.6.glb: textured portable mesh with Draco geometry compression and WebP images.
- build-park86.py and fix-materials86.py: geometry source and portable colour-factor correction.
- park86-meta.json: 18 areas, source coordinates, feature inventory and nine saved cameras.
- renders86: nine saved cameras, a wide view and twelve turntable frames rendered from this same master. Intel Open Image Denoise reduces sampling noise; no generative image model creates the views.

Real-time orbit, picking and layers use WebGL. Browsers without WebGL show labelled saved camera views, a twelve-angle turntable and image zoom. That fallback does not provide arbitrary free-camera movement or editable layers.

## Photographic detail and material references

Operator directory and attraction descriptions: https://columbiapicturesaquaverse.com/en/

Jumanji overhead photograph: https://www.aquaversepark.com/attractions/jumanji-zone

Tourism Authority attraction photograph: https://www.tourismthailand.org/Entertainment/columbia-pictures-aquaverse

Hotel Transylvania and slide photographs: https://www.baypherehotel.com/th/promotions-stay-play-fun-th

Attraction photographs: https://www.gotopattaya.com/en/venues/columbia-pictures-aquaverse

Wave-pool stage photograph: https://www.myguidepattaya.com/experiences/pattaya-columbia-pictures-aquaverse-ticket-activities

Bamboo entrance photograph: https://www.thaipost.net/news-update/247379/

Reference photographs remain owned by their respective owners. Source satellite imagery is used as a tracing reference and is not embedded as a model texture or redistributed in this repository. Stage screen artwork uses the corresponding screen content from the wave-pool reference photograph.

Poly Haven CC0 materials: Concrete Floor 01, Palm Tree Bark and Aerial Grass Rock, https://polyhaven.com. Three.js and loaders are MIT licensed; Draco is Apache 2.0. Licences are retained in models/vendor.
