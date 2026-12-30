# Reference Pack — Metallic Chrome & Glossy Sticker Typography (`y2k-chrome`)

## Aesthetic Baseline
- High-impact retro-futuristic metallic chrome typography paired with a crisp framed cutout or centerpiece graphic on apparel and gift carriers (`4:5` apparel canvas or proportional carrier ratios).
- Multi-colorway editions alternate a vivid signature hue against polished liquid silver, pearl white, and deep matte black while keeping identical geometry and layer tree structure across color variants.

## Winning Insights & Anti-Patterns
- **Alternating Tone Rhythm:** Mixing polished neutral silver, deep matte jet black, and one vivid colorway accent across adjacent glyph or element segments prevents flat monochrome heaviness while remaining readable at `200px`.
- **Per-Character Live Text vs. Group Borders:** When alternating fills require separate Live Text layers per character (`L_01..L_N` or `CHAR_01..CHAR_N`, single-character sample bodies), place the heavy outer sticker border stack (dark inner stroke + vivid colorway mid-stroke + deep edge lip + subtle drop shadow) at the **parent Group level** so the outer contour wraps the entire word seamlessly as a single cohesive silhouette. This layout integrates directly with automated per-character text distribution (`Spec 074 FR-186`).
- **Avoid Gradient Overlay Washout:** Never apply a full-opacity or high-blend `Gradient Overlay` (`GrFl`) over deep matte black or vivid solid accent layers when constructing chrome contrasts — keep `GrFl` strictly on designated metallic silver/pearl elements to preserve saturated dark/accent contrast.
- **Anti-patterns:** Never flatten editable wordmark text into raster layers; avoid thin multi-pixel chrome bevels that turn muddy on dark cotton DTG prints or `200px` search thumbnails; keep surrounding sparkle/star accents secondary to the primary centerpiece frame and wordmark.
