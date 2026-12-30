#!/usr/bin/env python3
"""Cryptographic POD Style Roulette with Density Scale & WCAG Contrast Gate.

Adapted for Amazon POD ideation (shirts & non-shirt gift carriers) from:
  smixs/visual-skills (image/scripts/style-roulette.py)
  Author: Serge Shima | License: CC-BY-4.0 (attribution required)

Why this script exists:
  LLMs suffer mode collapse during creative ideation, falling back on repetitive
  templates or mismatched ornament density. This CLI uses OS cryptographic
  randomness (`secrets.SystemRandom`) to draw NON-DUPLICATE combinations across
  5 axes calibrated by physical scale and visual density (`light | balanced | rich`):
    1. Craft & Physical Material (real print/engraving physics)
    2. Structural Layout Grammar (balanced across light/balanced/rich density)
    3. Real-World Artifact / Aesthetic Reference (Bisociation seed)
    4. WCAG-Verified POD Surface Palette (ink >= 7.0:1, muted/accent >= 4.5:1)
    5. Mode-Specific Anti-Cliché & Scale-Proportionate Guardrails

Zero external dependencies (Python 3 stdlib only).
"""

from __future__ import annotations

import argparse
import json
import secrets
import string
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

RNG = secrets.SystemRandom()
ALPHANUM = string.ascii_letters + string.digits

# ---------------------------------------------------------------------------
# Carrier specs
# ---------------------------------------------------------------------------

CARRIER_SPECS: dict[str, dict[str, str]] = {
    "shirt": {
        "aspect_ratio": "4:5",
        "physical_notes": "DTG print on cotton tee; keep outer edges clean of floating haze; subject 35%-55% center mass.",
    },
    "wallet-card": {
        "aspect_ratio": "1.6:1 (3.35x2.1 in horizontal)",
        "physical_notes": "Laser-etched anodized metal wallet insert; single-ink etch or UV print; prioritize tactile horizontal balance.",
    },
    "plaque": {
        "aspect_ratio": "4:5 or 1:1",
        "physical_notes": "Acrylic, walnut wood, or slate keepsake plaque; material edge/grain anchors the composition.",
    },
    "ornament": {
        "aspect_ratio": "1:1",
        "physical_notes": "Ceramic, wood, or brushed metal ornament; compact bold silhouette readable at 200px thumbnail.",
    },
    "mug": {
        "aspect_ratio": "1:1 mockup / horizontal wrap",
        "physical_notes": "Sublimation ceramic wrap; strong horizontal rhythm and high contrast at arm's length.",
    },
    "car-visor": {
        "aspect_ratio": "1:1 or 4:5 (~3.5-4.5 in mounted on car sun visor)",
        "physical_notes": "Clear beveled cast acrylic or 2-layer 3D laser-cut hardwood clip; keep silhouette organic & crisp, subject 42%-56% focal share, zero third-party platform trademark logos.",
    },
    "keychain": {
        "aspect_ratio": "2:3 or 1:1 die-cut (~2x3 in pocket acrylic)",
        "physical_notes": "Laser-cut cast acrylic pocket charm (~3mm thick) with top eyelet tab & split keyring; favor light visual density so faces and 1-2 short captions stay effortless at 200px thumbnail.",
    },
}

# ---------------------------------------------------------------------------
# Axis 1: Craft & Physical Material pools (by mode)
# ---------------------------------------------------------------------------

CRAFT_MEDIA: dict[str, list[str]] = {
    "vintage": [
        "French Art Deco stepped geometric engraving inspired by A.M. Cassandre travel posters",
        "1960s Penguin Paperback Chic restraint with calm matte color-blocking and razor-clean serif hierarchy",
        "Blue Note Records dramatic two-tone sleeve photography with bold offset typography",
        "1970s airline luggage-tag and perforated boarding-stub utilitarian print craft",
        "Japanese vintage apothecary and matchbox label compartmented woodblock aesthetic",
        "19th-century botanical herbarium archival specimen mount with subtle pinned paper depth",
        "Letterpress woodblock broadside ink bite with organic slight uneven ink transfer",
        "1920s Dadaist hand-torn photomontage with crisp layered paper-cut overlaps",
        "Riveted brass mechanical workshop nameplate with deeply recessed industrial stamping",
        "Copperplate architectural hairline etching paired with stark open negative space",
        "Mid-century atomic enamel badge with satin recessed color wells and chamfered rims",
        "Archival leather-bound pocket ledger aesthetic with crisp ink passport-entry stamping",
    ],
    "heirloom": [
        "Brushed anodized aluminum laser-etched keepsake with satin directional micro-grain",
        "Sculpted antique brass watchmaker dial engraving with radial sunray finish",
        "Hand-debossed thick cotton letterpress stationery with natural deckle edge fibers",
        "Smoked walnut marquetry and recessed fine line inlay craft",
        "Museum archival silver-gelatin darkroom print with rich velvet blacks and subtle border fade",
        "Carved wax-seal medallion and blind-embossed crest aesthetic (minimal, restrained)",
        "Heavyweight cast pewter heirloom tag with softly worn satin chamfered edges",
        "Intaglio banknote-inspired micro-line shading focused purely on portrait depth",
    ],
    "bootleg": [
        "1990s plastisol screenprint with micro-crackle ink wear confined cleanly inside the silhouette",
        "Authentic faded halftone dot separation with warm analog overprint trap lines",
        "Airbrush-meets-risograph duotone portrait shading with tight punchy highlights",
        "Vintage concert tour merch distressed metallic-chrome bevel lettering with heavy ink contour",
        "Cut-and-paste photocopied zine collage with stark threshold grain and sharp masking",
        "Washed heavy-cotton DTG vintage band-poster grain with restrained spot-amber glow",
        "Retro motorsport paddock patch and embroidered twill texture aesthetic",
        "Classic pulp-magazine painted highlight rim blending into deep matte ink shadow",
    ],
    "memorial": [
        "Soft silver-gelatin fine-art portrait blending seamlessly into matte archival shadow",
        "Carved alabaster and brushed matte gold leaf sculptural relief aesthetic",
        "Botanical cyanotype / pressed-flower herbarium impression with delicate translucent stems",
        "Stained-glass leadlight warm sunbeam refraction stylized cleanly for cotton DTG print",
        "Restrained graphite-and-charcoal heirloom portrait sketch fading softly into clean ground",
        "Layered translucent rice-paper collage with calm warm backlight glow",
        "Quiet engraved stone monument serif minimalism with single delicate laurel stem",
        "Matte velvet-toned gouache dusk sky paired with clean high-contrast portrait cutout",
    ],
    "contemporary": [
        "Bold flat geometric pop-vector color-blocking anchored by one tactile focal photo cutout",
        "Swiss neo-grotesque modernist grid with sharp scale contrast and generous optical air",
        "Teenage Engineering neo-industrial utility aesthetic with hairline ticks and one orange signal",
        "Apple-grade matte satin studio minimalism with clean beveled micro-depth",
        "Risograph two-spot modern editorial print with crisp geometric overlap masks",
        "Clean matte-ceramic and brushed-titanium architectural layering",
        "High-contrast editorial fashion-zine collage pairing bold display type with raw candid photo",
        "Contemporary DTC challenger brand packaging pop with punchy flat badges and clear hierarchy",
    ],
}

WALLET_CARD_METAL_MEDIA: list[str] = [
    "Machined matte-anodized brushed aluminum with recessed satin laser-etched silver-ivory graphics",
    "Hand-patinated dark gunmetal steel card with crisp hairline technical drafting marks",
    "Brushed champagne-brass pocket talisman with deeply bitten matte charcoal engraving",
    "Satin stainless EDC plate inspired by precision camera-optics barrels and serial plates",
    "Anodized slate-black metal paired with warm Kodak Portra 400 UV-printed tactile photo cutouts",
    "Bead-blasted matte titanium finish with zero-glare recessed typography and chamfered corner wear",
]

CAR_VISOR_MEDIA: list[str] = [
    "2-layer 3D laser-cut rich American walnut and raised birch calligraphic inlay with crisp charred bevel edges",
    "Clear beveled cast acrylic visor plaque with smoked-glass translucent music player dock and crisp white silkscreen UI",
    "Handcrafted natural birch plywood visor keepsake with deeply recessed dark-walnut laser engraving and organic relief",
    "Warm honey-oak dashboard marquetry crest with dark espresso inlay contours and satin brushed steel top visor clip",
    "Crystal-clear transparent acrylic pocket-single plaque revealing warm tan car sun visor texture through generous air",
]

KEYCHAIN_ACRYLIC_MEDIA: list[str] = [
    "Crystal-clear 3mm laser-cut cast acrylic with polished refractive edge, silver split keyring, and flat UV white underbase",
    "Matte satin jet-black cast acrylic pocket charm with high-contrast ivory UV-printed typography and clean rounded tab",
    "Opaque satin warm-white cast acrylic rectangular charm paired with crisp charcoal UV ink and honest grounded daylight shadow",
    "Minimalist contour die-cut clear acrylic silhouette charm featuring an uncluttered bottom caption margin and thin protective border",
    "Instant-film style pocket acrylic keepsake balancing a dominant upper portrait window with airy two-tier lower typography",
]

# ---------------------------------------------------------------------------
# Axis 2: Structural Layout Grammar (breaks rigid rectangular boxes)
# ---------------------------------------------------------------------------

LAYOUT_GRAMMARS: list[str] = [
    "Asymmetric 65/35 editorial bleed — dominant subject bleeds off one edge while clean type anchors the opposite margin",
    "Overlapping tilted instant prints (2-3 snapshots rotated -6° to +5°) pinned by subtle etched corner tape marks",
    "Zero-border vignette dissolve — portrait edges feather organically straight into the raw surface grain with no box",
    "Sculpted single arched heirloom medallion rising off-center with breathing negative space flanking the sides",
    "Unequal archival specimen compartments (one tall hero cell + two stacked micro cells separated by single hairlines)",
    "Perforated two-zone ticket stub — left 70% visual memory field divided from a crisp vertical/side metadata stub",
    "Negative-space typographic cutout — bold oversized headline shapes actively intersect or mask behind the hero subject",
    "Monumental typographic pillar on one third paired with a clean unboxed portrait cutout occupying the remaining two thirds",
    "Diagonal focal ribbon / horizon rule slicing across the field, letting foreground elements step cleanly across the break",
    "Open Swiss micro-index field — 40% intentional empty surface with crisp coordinate ticks anchoring a compact hero cluster",
    "Full-height side-by-side diptych split at an intentional 58/42 ratio with a single accent divider line",
    "Stepped layered polaroid-and-stub collage creating tangible physical Z-depth instead of flat symmetry",
]

# ---------------------------------------------------------------------------
# Axis 3: Real-World Artifact Collision (Bisociation seed)
# ---------------------------------------------------------------------------

ARTIFACT_COLLISIONS: dict[str, list[str]] = {
    "vintage": [
        "1958 cross-country train ticket stub",
        "Vintage Leica camera film-back memo slot",
        "Well-traveled leather passport stamped page",
        "Brass mechanic locker / toolbox ID nameplate",
        "Mid-century jazz vinyl LP inner sleeve",
        "Pocket field-journal taped keepsake photo",
        "Antique brass compass lid interior engraving",
        "Classic American diner jukebox title strip",
        "Vintage national park trail permit badge",
        "1960s airmail postcard cancellation corner",
    ],
    "heirloom": [
        "Grandfather's engraved pocket-watch inside cover",
        "Custom guitar headstock truss-rod serial plate",
        "Hand-numbered museum archive dossier card",
        "Classic fountain-pen brass gift box lid plate",
        "Tailor's bespoke woven suit inside-pocket label",
        "Vintage marine sextant brass calibration plaque",
        "Heirloom leather wallet blind-debossed monogram",
        "Family recipe index card saved for 30 years",
    ],
    "bootleg": [
        "1994 arena concert tour backstage laminate pass",
        "Faded VHS rental sleeve spine and cover sticker",
        "Vintage championship locker-room pennant banner",
        "90s disposable-camera contact sheet printout",
        "Classic skate-shop die-cut bumper decal sheet",
        "Thrift-store tour tee faded neck-tag graphic",
        "Wrestling PPV pay-per-view promo flyer",
        "Analog boombox cassette J-card insert",
    ],
    "memorial": [
        "Pressed flower tucked inside a favorite book",
        "Sunlit porch window silhouette at golden hour",
        "Handwritten margin note kept folded in a wallet",
        "Ceramic lantern casting quiet warm glow at dusk",
        "Antique oval pocket locket opened in soft light",
        "Vintage botanical letterpress bookmark",
        "Quiet lighthouse beam over calm dark water",
        "Heirloom quilt patchwork memory anchor",
    ],
    "contemporary": [
        "Minimalist boarding-pass mobile wallet card",
        "Designer vinyl art-toy collector blister card",
        "Modern exhibition gallery wall placard",
        "Modular synthesizer anodized control faceplate",
        "Independent coffee roaster small-batch bag label",
        "Contemporary vinyl sleeve obi strip band",
        "Precision titanium outdoor luggage tag",
        "Editorial magazine double-page opener spread",
    ],
}

# ---------------------------------------------------------------------------
# Axis 4: WCAG-Verified POD Surface Palettes
# Gate: contrast(ground, ink) >= 7.0 | muted >= 4.5 | accent >= 4.5
# ---------------------------------------------------------------------------

POD_PALETTES: list[dict[str, str]] = [
    # dark-tee (4:5 DTG on black / charcoal / dark heather)
    {
        "surface_key": "dark-tee",
        "name": "Matte Black DTG, Warm Ivory Ink & Burnished Gold + Terracotta",
        "ground": "#0F0F12", "surface": "#1B1B20", "ink": "#F5F2EA", "muted": "#ABA69B", "accent": "#E0B463", "aux": "#E07A47",
    },
    {
        "surface_key": "dark-tee",
        "name": "Washed Charcoal Tee, Bone White & Signal Amber + Slate Sky",
        "ground": "#17181C", "surface": "#25272E", "ink": "#F2F0E8", "muted": "#A3A7B2", "accent": "#F2A93B", "aux": "#6EC1E4",
    },
    {
        "surface_key": "dark-tee",
        "name": "Deep Forest-Black Tee, Cream Parchment & Warm Brass + Sage",
        "ground": "#101715", "surface": "#1B2622", "ink": "#F3EFE4", "muted": "#9EACA5", "accent": "#D8B36A", "aux": "#7BC4A4",
    },
    # light-tee (4:5 DTG on white / natural / cream / sand)
    {
        "surface_key": "light-tee",
        "name": "Natural Cream Cotton, Espresso Black & Oxblood Crimson + Pine",
        "ground": "#F5F0E6", "surface": "#E9E1D2", "ink": "#181512", "muted": "#595046", "accent": "#8F1D24", "aux": "#1D4A38",
    },
    {
        "surface_key": "light-tee",
        "name": "Pure Studio White, Jet Charcoal & Deep Navy + Rust",
        "ground": "#FFFFFF", "surface": "#F0F2F5", "ink": "#14161A", "muted": "#525866", "accent": "#15326B", "aux": "#A63A1F",
    },
    {
        "surface_key": "light-tee",
        "name": "Warm Alabaster Paper, Carbon Ink & Deep Cobalt + Burnt Sienna",
        "ground": "#F7F5F0", "surface": "#EAE5DC", "ink": "#16161A", "muted": "#585550", "accent": "#0E3FA9", "aux": "#9E3B1B",
    },
    # black-metal (anodized black aluminum wallet card)
    {
        "surface_key": "black-metal",
        "name": "Anodized Black Aluminum, Laser Silver-Ivory & Satin Brass Etch",
        "ground": "#161719", "surface": "#23252A", "ink": "#ECE8DF", "muted": "#A6A39B", "accent": "#D9B66C", "aux": "#B8C4D4",
    },
    {
        "surface_key": "black-metal",
        "name": "Matte Obsidian Steel, Crisp Chalk Etch & Copper Highlight",
        "ground": "#121316", "surface": "#1F2127", "ink": "#F1F0EC", "muted": "#A2A6AF", "accent": "#E09A6C", "aux": "#8FB8C9",
    },
    # silver-metal (brushed silver / stainless steel wallet card)
    {
        "surface_key": "silver-metal",
        "name": "Brushed Silver Stainless, Deep Graphite Etch & Midnight Navy",
        "ground": "#E3E6EA", "surface": "#CFD4DC", "ink": "#14171C", "muted": "#4A505C", "accent": "#19355E", "aux": "#7A2B1F",
    },
    {
        "surface_key": "silver-metal",
        "name": "Bead-Blasted Satin Titanium, Pure Carbon Etch & Deep Burgundy",
        "ground": "#DCE0E5", "surface": "#C7CDD6", "ink": "#121417", "muted": "#464C56", "accent": "#7C1E2B", "aux": "#1F4B3E",
    },
    # gold-metal (brushed brass / champagne gold wallet card)
    {
        "surface_key": "gold-metal",
        "name": "Brushed Antique Brass, Deep Espresso Etch & Oxblood Ink",
        "ground": "#E2C98E", "surface": "#D2B572", "ink": "#19130B", "muted": "#453723", "accent": "#6E1818", "aux": "#18362B",
    },
    {
        "surface_key": "gold-metal",
        "name": "Champagne Gold Aluminum, Matte Obsidian Etch & Dark Forest",
        "ground": "#E6D5A9", "surface": "#D7C28D", "ink": "#15120C", "muted": "#463D2B", "accent": "#1A3D2F", "aux": "#5C2218",
    },
    # wood-visor (2-layer laser-cut walnut / birch / oak car visor clips & plaques)
    {
        "surface_key": "walnut-wood",
        "name": "Rich Stained Walnut Slab, Raised Pale Birch Inlay & Champagne Brass",
        "ground": "#3D2110", "surface": "#5A331A", "ink": "#F6EAD5", "muted": "#D6BEA0", "accent": "#E8C478", "aux": "#A6C4B5",
    },
    {
        "surface_key": "birch-wood",
        "name": "Natural Pale Birch Plywood, Recessed Dark Walnut Laser Burn & Oxblood",
        "ground": "#EAD0AE", "surface": "#DBC09C", "ink": "#2A1408", "muted": "#59351E", "accent": "#7A1C1C", "aux": "#1F4435",
    },
]

# ---------------------------------------------------------------------------
# Density-calibrated airy pools (used when --density light or auto on compact items)
# ---------------------------------------------------------------------------

LIGHT_CRAFT_MEDIA: list[str] = [
    "Clean instant-print photo paper aesthetic with soft natural drop depth on an uncluttered raw surface",
    "Quiet matte cotton/metal minimalism anchored by classic vintage typewriter or fine transitional serif type",
    "Restrained single-hairline editorial engraving with generous empty negative space",
    "Delicate fine-line monoline botanical or symbolic sprig used as a single quiet accent",
    "Soft archival silver-gelatin or warm natural film portrait paired with unembellished raw surface texture",
    "Crisp Swiss-inspired quiet keepsake typography with whisper-thin micro-divider ticks",
]

LIGHT_LAYOUT_GRAMMARS: list[str] = [
    "Clean centered instant-print / Polaroid frame surrounded by wide serene negative space (zero outer border)",
    "Asymmetric side-by-side layout — single focal photo on one side, generous open surface with calm typography opposite",
    "Zero-border vignette dissolve — portrait edges feather organically straight into the raw surface grain",
    "Borderless twin-photo clean spacing — two uncluttered prints with generous air and simple grounded text below",
    "Minimal open field with four delicate hair-thin corner mount ticks only (all four sides left open)",
    "Single whisper-thin perimeter hairline inset with generous breathing margin and one quiet focal divider",
]

LIGHT_ARTIFACTS: list[str] = [
    "Classic Polaroid instant snapshot kept inside a wallet or journal",
    "Minimalist linen-bound photo album mount page",
    "Short personal note typed on a vintage mechanical typewriter",
    "Quiet modern gallery print label with generous white/metal air",
    "Simple pressed botanical stem tucked beside a candid photograph",
    "Clean archival monograph title page",
]

DENSITY_GUIDANCE: dict[str, str] = {
    "light": "Prioritize wide breathing space (~45%-60% clean surface) and at most 1 subtle structural/decorative accent so the subject shines effortlessly at 200px.",
    "balanced": "Pair clear focal breathing room with one cohesive craft motif scaled cleanly to the physical product size.",
    "rich": "Allow fuller layered graphic craft and tactile material detail while strictly preserving subject dominance and 200px legibility.",
}

COMPACT_CARRIERS = {"wallet-card", "ornament", "car-visor", "keychain"}

# ---------------------------------------------------------------------------
# Axis 5: Mode-specific anti-cliché guardrails (product-agnostic)
# ---------------------------------------------------------------------------

ANTI_CLICHE_BANS: dict[str, list[str]] = {
    "vintage": [
        "Never stack multiple competing decorative border systems on the same face",
        "Keep ornament density strictly proportional to physical product size and 200px legibility",
        "Avoid flat uniform yellowing/sepia filters that muddy natural skin tones",
        "Avoid invented dates, serial codes, or brand marks not requested in the brief",
    ],
    "heirloom": [
        "No fake shiny 3D metallic WordArt bevel gradients",
        "Never let framing ornaments crowd or shrink the focal subject/portrait",
        "Avoid ultra-thin low-contrast script fonts that vanish at 200px thumbnail size",
        "Avoid generic template symmetry that feels like an automated certificate",
    ],
    "bootleg": [
        "No muddy floating smoke/haze leaking out to canvas borders (ruins DTG edges)",
        "No illegible overloaded chrome text with conflicting neon outlines",
        "No tiny buried portraits squeezed under oversized background effects",
        "No glossy plastic AI skin beautification",
    ],
    "memorial": [
        "No grim horror-poster darkness or overly sterile cold blues",
        "No oversized framing elements swallowing the portrait below 35% focal area",
        "No cramped dates touching adjacent artwork elements",
        "No cliché stacked borders or cheesy glowing clip-art halos",
    ],
    "contemporary": [
        "No artificial distressed dust pasted over clean modern photography",
        "No heavy blurred UI drop-shadows floating over flat boxes",
        "No conflicting rainbow gradients or decorative clutter",
        "No generic flyer layout lacking a single clear 2-second focal hook",
    ],
}

ALL_MODES = ["vintage", "heirloom", "bootleg", "memorial", "contemporary"]
ALL_SURFACES = ["dark-tee", "light-tee", "black-metal", "silver-metal", "gold-metal", "walnut-wood", "birch-wood"]
ALL_DENSITIES = ["auto", "light", "balanced", "rich"]


# ---------------------------------------------------------------------------
# WCAG math
# ---------------------------------------------------------------------------

def _rel_lum(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected 6-digit hex color, got {hex_color!r}")
    rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_ratio(c1: str, c2: str) -> float:
    l1, l2 = _rel_lum(c1), _rel_lum(c2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def verify_palettes() -> None:
    for p in POD_PALETTES:
        c_ink = contrast_ratio(p["ground"], p["ink"])
        c_mut = contrast_ratio(p["ground"], p["muted"])
        c_acc = contrast_ratio(p["ground"], p["accent"])
        if c_ink < 7.0 or c_mut < 4.5 or c_acc < 4.5:
            raise ValueError(
                f"Palette '{p['name']}' ({p['surface_key']}) failed WCAG gate: "
                f"ink={c_ink:.2f} (need >=7.0), muted={c_mut:.2f} (need >=4.5), accent={c_acc:.2f} (need >=4.5)"
            )


def make_entropy_key(length: int = 64) -> str:
    return "".join(RNG.choice(ALPHANUM) for _ in range(length))


def load_custom_styles(path: Path) -> list[str]:
    raw = path.read_text(encoding="utf-8").strip()
    if raw.startswith("["):
        items = [str(x).strip() for x in json.loads(raw) if str(x).strip()]
    else:
        items = [
            line.strip().lstrip("-*0123456789.) ").strip()
            for line in raw.splitlines()
            if line.strip()
        ]
    if len(items) < 3:
        raise ValueError(f"Custom style file {path} must contain at least 3 styles (found {len(items)}).")
    return items


def _pick_non_duplicate(pool: list[str], used: set[str]) -> str:
    available = [x for x in pool if x not in used]
    if not available:
        available = pool
    choice = RNG.choice(available)
    used.add(choice)
    return choice


def _target_surfaces(carrier: str, surface: str) -> list[str]:
    if surface != "auto":
        return [surface]
    if carrier == "wallet-card":
        return ["black-metal", "silver-metal", "gold-metal"]
    if carrier == "car-visor":
        return ["walnut-wood", "birch-wood", "dark-tee"]
    if carrier == "keychain":
        return ["light-tee", "dark-tee", "silver-metal"]
    return ["dark-tee", "light-tee"]


def _resolve_density_seq(carrier: str, density: str) -> list[str]:
    if density != "auto":
        return [density]
    if carrier == "car-visor":
        return ["balanced", "light", "balanced"]
    if carrier == "keychain":
        return ["light", "light", "balanced"]
    if carrier in COMPACT_CARRIERS:
        return ["light", "light", "balanced"]
    return ["light", "balanced", "rich"]


def _build_craft_pool(mode: str, carrier: str, density: str) -> list[str]:
    if density == "light":
        pool = list(LIGHT_CRAFT_MEDIA)
        if carrier == "car-visor":
            pool.extend(CAR_VISOR_MEDIA)
        elif carrier == "keychain":
            pool.extend(KEYCHAIN_ACRYLIC_MEDIA)
        return pool
    pool = list(CRAFT_MEDIA[mode])
    if carrier == "wallet-card":
        pool.extend(WALLET_CARD_METAL_MEDIA)
    elif carrier == "car-visor":
        pool.extend(CAR_VISOR_MEDIA)
    elif carrier == "keychain":
        pool.extend(KEYCHAIN_ACRYLIC_MEDIA)
    if density == "balanced":
        pool.extend(LIGHT_CRAFT_MEDIA)
    return pool


def _build_layout_pool(density: str) -> list[str]:
    if density == "light":
        return list(LIGHT_LAYOUT_GRAMMARS)
    if density == "balanced":
        return list(LIGHT_LAYOUT_GRAMMARS) + list(LAYOUT_GRAMMARS)
    return list(LAYOUT_GRAMMARS)


def _build_artifact_pool(mode: str, density: str) -> list[str]:
    if density == "light":
        return list(LIGHT_ARTIFACTS)
    if density == "balanced":
        return list(LIGHT_ARTIFACTS) + list(ARTIFACT_COLLISIONS[mode])
    return list(ARTIFACT_COLLISIONS[mode])


def roll_batch(
    carrier: str,
    mode: str,
    surface: str,
    count: int,
    density: str = "auto",
    custom_pool: list[str] | None = None,
) -> list[dict[str, Any]]:
    spec = CARRIER_SPECS[carrier]
    if custom_pool:
        rolls: list[dict[str, Any]] = []
        for idx in range(1, count + 1):
            picks = RNG.sample(custom_pool, 3)
            rolls.append({
                "roll_index": idx,
                "mode": "from-file",
                "carrier": carrier,
                "density": density,
                "aspect_ratio": spec["aspect_ratio"],
                "entropy_key": make_entropy_key(64),
                "axes": {
                    "axis_1_style_pole": picks[0],
                    "axis_2_style_pole": picks[1],
                    "axis_3_style_pole": picks[2],
                },
                "style_dna_seed": {
                    "core_look": f"Fuse ({picks[0]}) + ({picks[1]}) on a {carrier} ({spec['aspect_ratio']}).",
                    "material_language": f"Anchored in physical craft cues from: {picks[0]} and {picks[2]}.",
                    "structural_rule": "Match visual density strictly to physical product scale; decoration serves the focal subject.",
                    "color_direction": "Derive 4-6 measured hex tokens with >= 7:1 primary text contrast.",
                },
                "anti_cliche_bans": ANTI_CLICHE_BANS["contemporary"],
            })
        return rolls

    used_media: set[str] = set()
    used_layouts: set[str] = set()
    used_artifacts: set[str] = set()
    used_palettes: set[str] = set()

    surface_order = _target_surfaces(carrier, surface)
    mode_seq = ALL_MODES if mode == "mixed" else [mode]
    density_seq = _resolve_density_seq(carrier, density)

    # Shuffle mode order for mixed runs so sibling concepts diverge naturally
    if mode == "mixed":
        shuffled_modes = list(mode_seq)
        RNG.shuffle(shuffled_modes)
    else:
        shuffled_modes = mode_seq

    rolls = []
    for idx in range(count):
        m = shuffled_modes[idx % len(shuffled_modes)]
        surf_key = surface_order[idx % len(surface_order)]
        d = density_seq[idx % len(density_seq)]

        media = _pick_non_duplicate(_build_craft_pool(m, carrier, d), used_media)
        layout = _pick_non_duplicate(_build_layout_pool(d), used_layouts)
        artifact = _pick_non_duplicate(_build_artifact_pool(m, d), used_artifacts)

        pal_candidates = [p for p in POD_PALETTES if p["surface_key"] == surf_key]
        avail_pals = [p for p in pal_candidates if p["name"] not in used_palettes]
        pal = RNG.choice(avail_pals if avail_pals else pal_candidates)
        used_palettes.add(pal["name"])

        c_ink = round(contrast_ratio(pal["ground"], pal["ink"]), 2)
        c_mut = round(contrast_ratio(pal["ground"], pal["muted"]), 2)
        c_acc = round(contrast_ratio(pal["ground"], pal["accent"]), 2)

        bans = ANTI_CLICHE_BANS[m]

        rolls.append({
            "roll_index": idx + 1,
            "mode": m,
            "carrier": carrier,
            "density": d,
            "density_guidance": DENSITY_GUIDANCE[d],
            "aspect_ratio": spec["aspect_ratio"],
            "physical_notes": spec["physical_notes"],
            "surface_key": surf_key,
            "entropy_key": make_entropy_key(64),
            "axes": {
                "axis_1_craft_material": media,
                "axis_2_structural_layout": layout,
                "axis_3_artifact_collision": artifact,
                "axis_4_wcag_palette": (
                    f"{pal['name']} — ground {pal['ground']}, ink {pal['ink']} [{c_ink}:1], "
                    f"muted {pal['muted']} [{c_mut}:1], accent {pal['accent']} [{c_acc}:1], aux {pal['aux']}"
                ),
            },
            "palette_tokens": {
                **pal,
                "ink_contrast": c_ink,
                "muted_contrast": c_mut,
                "accent_contrast": c_acc,
            },
            "style_dna_seed": {
                "core_look": f"A tactile {carrier} ({spec['aspect_ratio']}) inspired by '{artifact}' at {d} visual density.",
                "material_language": f"{media}. Grounded physical surface with honest finish.",
                "structural_rule": f"Use '{layout}'. {DENSITY_GUIDANCE[d]}",
                "color_direction": (
                    f"Ground {pal['ground']}, primary ink {pal['ink']} ({c_ink}:1), "
                    f"secondary {pal['muted']} ({c_mut}:1), focal accent {pal['accent']} ({c_acc}:1), aux {pal['aux']}."
                ),
            },
            "anti_cliche_bans": bans,
        })
    return rolls


def format_human(rolls: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    for r in rolls:
        lines.append(
            f"=== POD STYLE ROULETTE #{r['roll_index']} "
            f"[carrier={r['carrier']} | mode={r['mode']} | density={r.get('density', 'auto')} | surface={r.get('surface_key', 'custom')}] ==="
        )
        lines.append(f"Aspect: {r['aspect_ratio']} | Entropy: {r['entropy_key'][:24]}...")
        for k, v in r["axes"].items():
            lines.append(f"  - {k.replace('_', ' ').upper()}: {v}")
        dna = r["style_dna_seed"]
        lines.append("  Style DNA Seed (4 lines):")
        lines.append(f"    1. Core look:         {dna['core_look']}")
        lines.append(f"    2. Material language: {dna['material_language']}")
        lines.append(f"    3. Structural rule:   {dna['structural_rule']}")
        lines.append(f"    4. Color direction:   {dna['color_direction']}")
        lines.append("  Anti-Cliché Guardrails (Avoid):")
        for b in r["anti_cliche_bans"]:
            lines.append(f"    x {b}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    verify_palettes()
    parser = argparse.ArgumentParser(
        description="Cryptographic POD Style Roulette with density scale & WCAG contrast gate (zero external dependencies)."
    )
    parser.add_argument(
        "--carrier",
        choices=sorted(CARRIER_SPECS.keys()),
        default="shirt",
        help="Target POD product carrier (default: shirt).",
    )
    parser.add_argument(
        "--mode",
        choices=["mixed"] + ALL_MODES,
        default="mixed",
        help="Creative direction pool (default: mixed across all 5 modes).",
    )
    parser.add_argument(
        "--density",
        choices=ALL_DENSITIES,
        default="auto",
        help="Visual density scale: auto (adapts by carrier size), light, balanced, or rich (default: auto).",
    )
    parser.add_argument(
        "--surface",
        choices=["auto"] + ALL_SURFACES,
        default="auto",
        help="POD print surface for WCAG-verified palette selection (default: auto).",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=4,
        help="Number of non-duplicate concept seeds to draw (1..12, default: 4).",
    )
    parser.add_argument(
        "--from-file",
        type=Path,
        metavar="PATH",
        help="Draw 3 unique poles cryptographically from a custom JSON array or line-delimited style file.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON.",
    )
    args = parser.parse_args()

    if args.count < 1 or args.count > 12:
        print("ERROR: --count must be between 1 and 12.", file=sys.stderr)
        return 2

    custom_pool: list[str] | None = None
    if args.from_file:
        if not args.from_file.is_file():
            print(f"ERROR: File not found: {args.from_file}", file=sys.stderr)
            return 2
        try:
            custom_pool = load_custom_styles(args.from_file)
        except Exception as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

    rolls = roll_batch(
        carrier=args.carrier,
        mode=args.mode,
        surface=args.surface,
        count=args.count,
        density=args.density,
        custom_pool=custom_pool,
    )
    if args.json:
        payload = rolls[0] if args.count == 1 else rolls
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        sys.stdout.write(format_human(rolls))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
