# Aquaverse reconstruction 8.7 — sources and scope

8.7 revises the visible slide geometry and guest-area detail. It retains the management and employee applications and their existing sample records and shared same-browser work flow. It does not deploy the authenticated backend or connect live operational systems.

## Geometry changed

- Photo-coordinate traces replace the short generic white/blue slide, yellow hairpins, green Jumanji routes and Slimer route. The red/black coaster now has three individually modelled pods and the long northern corridor.
- The six mat-racing lanes span the observed corridor from the connected central launch decks to the northern runout. Separate guessed northern launch towers are removed.
- The water dome is a low shell with external lattice, rim and exit trough; Viper has an open bowl and exit.
- Transylvania has differentiated towers, bridges, coloured panels, tipping buckets, nine chutes, play arches/cannons/pails, a larger octopus gateway, sign, dog and character plinths. Fine sculpture likenesses remain simplified.
- Surf's Up has full sheet geometry, retaining walls, screen pavilion, raised bamboo galleries and counters, plus its own saved camera.
- Cabana rows use frame, curtain, sofa, table and lounger geometry checked against close photographs. Dining terrace tables/counters, access ladders, queue rails, path bands, parking, locker frontage and the onsen courtyard are expanded.
- Random pool rings are removed. Major palms in the slide sector use explicit photo-coordinate observations. Shrub and leaf texture remain procedural within planting beds.
- The joined kart surface is narrower, with a separate edge and closer tire barrier. Earlier duplicate simplified cabana roofs are removed.

The Contents inventory states a basis for each mapped item. Its count includes reconstructed small fittings and is not evidence that every physical object is present.

## Source plan and registration

The developed footprint uses the saved 2048×2048 public World Imagery overview, bbox 100.911–100.918 / 12.782–12.789. Source metadata identifies Esri/Vantor Vivid Advanced WV03 imagery dated 23 March 2025, 0.31 m source pixels, stated geolocation accuracy 8.47 m. Local trace origin is (825,1080), nominal scale 0.371 m/px, north upwards. These values are not survey control.

- [Imagery service](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)
- [Source metadata query](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/4/query?geometry=100.914%2C12.7854&geometryType=esriGeometryPoint&inSR=4326&outFields=*&returnGeometry=false&f=pjson)
- [Newer operator illustration mirror](https://deeparrival.com/wp-content/uploads/2026/10/da-gold-1027895-map-20261008.webp)

The 1820×1024 slide aerial is a separate perspective photograph, not a measured top-down plan. Eight manually identified image/height controls were used for an affine visual registration to the site trace. The fit residual is 13.2 overview pixels; this is a fit diagnostic, not an accuracy guarantee. Height estimates and camera parallax still affect relative positions. `models/slide-photo-registration87.json` retains the controls and matrix; `photoPixels` in the inventory retain the visible route observations. Covered route sections remain inferred.

## Photographs consulted

1. [Operator attraction directory](https://columbiapicturesaquaverse.com/attractions) and [Ghostbusters description](https://columbiapicturesaquaverse.com/en/ghostbusters-zone). Search-indexed operator material confirms the named rides, three Ghost Trap pods and nine Transylvania slides; direct legacy image fetches returned HTTP 403. No inaccessible image was claimed as visually inspected.
2. [Overhead slide photograph, The People](https://www.thepeople.co/read/event/50485), [full image](https://image.thepeople.co/uploads/images/contents/w1024/2022/10/zp538NfK0OSqIyL957Nn.webp). Visually inspected for routes, pods, supports, bowl, dome, palms and adjacent guest areas.
3. Saved `media/aerial-reference.jpeg` and `media/jumanji-overhead-reference.jpg`, retained from 8.6. Visually inspected for height relationships, supports, ramp and runouts. Earlier reference attribution: [operator Jumanji page](https://www.aquaversepark.com/attractions/jumanji-zone), [TAT](https://www.tourismthailand.org/Entertainment/columbia-pictures-aquaverse).
4. [Transylvania front photograph](https://ik.imagekit.io/travalot/development/resources/attachments/2025/8/8/08cb9da0-8cb0-11f0-acd8-d54ecb95dbed.jpg), published on [Travalot](https://www.travalot.com/top-places/columbia-pictures-aquaverse-pattaya). Inspected for pink spiral, towers, buckets, gateway and sculptures.
5. [Surf's Up front photograph](https://files.nowre.com/articles/2022/10/surf_s-up2-2048x1366-1.jpg). Inspected for sheet shape, gallery, bamboo roofs, divider, screen and registration. [Operator-hosted Surf's Up photograph](https://cdn.prod.website-files.com/67b92e0358e8d466967bdcbd/67b92e509142d5944654da0e_surf%27s%20up4.jpg), linked by the [operator shop](https://www.aquaversepark.com/shop), was downloaded and inspected as a close rider/wall detail.
6. [Cabana close photograph](https://images.myguide-cdn.com/pattaya/companies/pattaya-columbia-pictures-aquaverse-cabana-experiences/large/pattaya-columbia-pictures-aquaverse-cabana-experiences-6304954.jpg), [publisher page](https://www.myguidepattaya.com/experiences/pattaya-columbia-pictures-aquaverse-cabana-experiences). Inspected for blue/white frames, curtains, loungers, sofas and deck.
7. [Orange/white pool-side cabana photograph](https://media-cdn.tripadvisor.com/media/attractions-splice-spp-720x480/10/6f/d4/90.jpg). Inspected for canopy/furniture type.
8. Existing `media/wave-pool-reference.jpg` and `media/park-map-reference.webp` for stage screens, facility groups and themed landmark relationships. The illustrated map exaggerates size and retains older branding; it is not used as a dimensioned plan.

External photographs are linked on `references.html` and remain with their publishers. New downloaded reference photographs and satellite pixels are not redistributed as model textures. Stage artwork and earlier reference media retained from 8.6 remain attributed to their existing sources.

## Video search results and access

- [Official operator film](https://www.youtube.com/watch?v=KpeKxwo_-L4), Columbia Pictures Aquaverse Thailand channel; operator and title verified in search metadata.
- [One Shot FPV — Columbia Pictures Aquaverse](https://www.youtube.com/watch?v=ZtdBeIlk3ME), [White Gallery producer portfolio](https://www.whitegalleryth.com/oneshot-fpv); title, link and duration verified on the producer page.

Downloads returned HTTP 403. The browser could open the FPV page but playback remained black/buffering. No video sequence was successfully inspected or used to invent new geometry. Video links are provided for human review.

## What this does not establish

This remains a reconstruction from public photographs and aerial imagery of differing dates. It is not photogrammetry, a survey, an as-built model, a current operating-status map, or proof that every visible/hidden small object is modelled. Heights, occluded connections, individual planting, some fitting locations, interior locker arrangement, small character likenesses and later park changes are approximate. It is unsuitable for engineering, evacuation calculations, inspection verification or operational release. Source names and model colours do not indicate availability.

## Rebuild and render

`build-park87.py` creates the packed Blender master and uncompressed GLB. `kart-surfaces87.json` supplies the triangulated joined track. The final browser GLB uses Draco and WebP, with no geometry simplification, mesh joining or hierarchy flattening; repeated foliage is GPU-instanced and its layer/picking tags are restored. `fix-materials87.py` restores the exported photographic material colour factors.

`render-park87.py` uses Blender Cycles and the official RenderKit Open Image Denoise executable (`OIDN_DENOISE`). Saved cameras, hero, reference projection and twelve turntable frames all come from the same master. No image-generation model creates the model views. WebGL browsers use the actual GLB; unsupported browsers show labelled renders with turntable and zoom, not arbitrary free-camera 3D.

Poly Haven CC0 photographic material textures, Three.js MIT and Draco Apache 2.0 licences are retained from 8.6. The Blender master is split into browser-joinable download parts on GitHub; the GLB is a direct file.

### Last photographic landmark check

The newly retrieved [operator Jumanji poster](https://cdn.prod.website-files.com/67bec6314b9ddcacca9c0cb9%2F6881fa5e278a4ba36bf8aa64_Jumanji-poster-00001.jpg) confirms the green flume/bowl/ramp relationship. The [exit close photograph](https://blooloop.com/media-library/columbia-pictures-aquaverse-jumanji.jpg?coordinates=83%2C0%2C83%2C0&height=1500&id=56462032&width=2000) makes the snake scales/fangs and hippo eyes/tusks visible; both runout sculptures are now modelled. The [frontal entry photograph](https://ak-d.tripcdn.com/images/1mi5p2234acwijtwg175B.jpg?proc=source%2Ftrip) supplies the low-eave A-frame, triangular sign, red approach and paired gold/character displays. These are reconstructed sculptural shapes and sign geometry, not exact scans or a claim that every temporary display is current. An additional [Tourism Authority aerial](https://api.tourismthailand.org/upload/live/business_content_main_image_desktop/27624/bd3cfffd8c815b4c9ce0a49d06bf4338.jpeg) was downloaded and inspected to cross-check the slide structure; it matches the earlier saved oblique reference.
