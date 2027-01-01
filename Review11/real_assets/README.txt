Nikolskoe Flight11 – CC0 real assets pack
Source: Poly Haven (https://polyhaven.com) public CC0 asset library.
Source URLs and exact SHA-256 are in sources.json.
Prepared source-derived geometry, not procedural stand-ins:
grass_medium_02 GrassA/B (714/1215 triangles), shrub_04 ShrubA/B (2048/2965), weed_plant_02 WeedA/B (1235/1349). Original geometry centered on ground and reduced where needed; per-asset Blender roundtrip PASS recorded in plant_manifest.json.
Meshes export in meters, unit conversion into UE centimeters must be verified with bounds. UV0 preserved. One material slot each. Plants share 1k AlbedoAlpha.png, NormalDX.png, Roughness.png per source. Set foliage material masked, two-sided; color sRGB, normal as TC_NORMALMAP, roughness linear, cull per distance, no collision. Use near-ground instances and performance budget; shrubs are individual small branch models, not giant whole bushes.
Photo surfaces: Brick (worn_brick_wall), Ribs (corrugated_iron), Lime (plaster_brick_01), Lawn (sparse_grass), Asphalt (road_damaged), Gravel (gravel_road). 1k actual base color, DX normal and roughness. TintDetail neutral brightness normalized from real luminance to suit previous generator tint; adjust physically appropriate UV tiling after visual checks. Source real-world tile dimensions unavailable in API info, do not claim exact mapping. Actual Google street images are reference only and not included.
Only candidate Flight11 or subsequent copy. Never touch original Flight10 or vehicle assets.
Licence CC0 1.0: https://polyhaven.com/license ; all original attribution retained in sources.json.
