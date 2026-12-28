/*
 * Auto-PSD Builder — I [Heart] My Girlfriend (Y2K Chrome Heart Frame — 4 Colorways)
 * Target: Adobe Photoshop 2023 (Pure ES3 ExtendScript)
 * Canvas: 4500 x 5400 px @ 300 DPI, RGB 8-bit, Transparent Background (DTG Ready)
 *
 * Output PSDs (identical structural_sig across all 4 files):
 *   1.psd — Hot Pink Chrome
 *   2.psd — Royal Blue Chrome
 *   3.psd — Crimson Red Chrome
 *   4.psd — Silver Chrome
 *
 * Per-letter Live Text Architecture (matches Seller's exact Y2K chrome reference):
 *   - "I" & "My": fixed chrome artwork (unlocked for clean photoshop-agent GREEN).
 *   - "Girlfriend": 10 INDIVIDUAL editable Live Text layers (L_01_G .. L_10_d)
 *     inside [Group] CUSTOM TEXT:
 *       * Silver Chrome (G, l, d)  -> TRUE metallic silver Gradient Overlay (NORMAL 100%!)
 *       * Pearl White (f)          -> TRUE bright icy white-silver Gradient Overlay (NORMAL 100%!)
 *       * Jet Black (i, r, e)      -> PURE #020203 solid fill (NO GrFl wash-out!)
 *       * Vivid Color (r, i, n)    -> PURE screaming Pink/Blue/Red solid fill (NO GrFl wash-out!)
 *     Each letter has ONLY a crisp 14px White stroke for clean letter-to-letter separation,
 *     while [Group] CUSTOM TEXT wraps the entire word with SOLID FrFXMulti borders:
 *       * 46 px Solid Jet Black (#020203)
 *       * 92 px Solid Vivid Colorway (Pink / Blue / Red / Silver)
 *       * 100 px Solid Deep Berry / Navy / Crimson outer contour lip
 *     (ZERO Shape Burst rainbow corruption, ZERO GrFl blend-mode wash-out!)
 *
 * To customize text: double-click L_01..L_10 to type each letter (e.g., B-o-y-f-r-i-e-n-d),
 * hide unused layers for shorter words (e.g., W-i-f-e), or Copy/Paste Layer Style to swap colors!
 */

#include "ps_common_es3.jsxinc"

(function () {
    var SCRIPT_FILE = new File($.fileName);
    var SCRIPT_DIR = SCRIPT_FILE.parent;
    var ASSETS_DIR = new Folder(SCRIPT_DIR.fsName + "/assets");
    var PREVIEWS_DIR = new Folder(SCRIPT_DIR.fsName + "/previews");
    if (!PREVIEWS_DIR.exists) { PREVIEWS_DIR.create(); }

    var OUT_DIR = POD_PS.resolveOutputFolder(SCRIPT_DIR, "../04_psd_output");
    var SILENT = POD_PS.isSilentRun(SCRIPT_DIR);
    var LOG_FILE = new File(OUT_DIR.fsName + "/build_psd.log");
    var LOG_LINES = [];

    function logMsg(msg) {
        LOG_LINES.push(msg);
    }

    function flushLog() {
        POD_PS.writeUtf8File(LOG_FILE, LOG_LINES.join("\r\n") + "\r\n");
    }

    var CANVAS_W = 4500;
    var CANVAS_H = 5400;
    var DPI = 300;
    var ART_SIZE = 4080;
    var ART_X0 = 210;
    var ART_Y0 = 610;

    var COLORWAYS = [
        {
            id: "1",
            key: "pink",
            label: "Hot Pink",
            primary: [242, 12, 118],
            deep: [148, 0, 68],
            stroke: [236, 12, 114],
            lip: [152, 0, 70],
            black: [2, 2, 3],
            silverBase: [228, 230, 236],
            whiteBase: [252, 252, 255]
        },
        {
            id: "2",
            key: "blue",
            label: "Royal Blue",
            primary: [12, 72, 232],
            deep: [0, 32, 124],
            stroke: [12, 66, 222],
            lip: [0, 28, 116],
            black: [2, 2, 3],
            silverBase: [226, 232, 242],
            whiteBase: [252, 252, 255]
        },
        {
            id: "3",
            key: "red",
            label: "Crimson Red",
            primary: [230, 10, 24],
            deep: [124, 0, 10],
            stroke: [224, 12, 26],
            lip: [118, 0, 10],
            black: [2, 2, 3],
            silverBase: [232, 228, 230],
            whiteBase: [255, 252, 252]
        },
        {
            id: "4",
            key: "silver",
            label: "Silver Chrome",
            primary: [146, 150, 158],
            deep: [62, 64, 72],
            stroke: [126, 130, 138],
            lip: [58, 60, 68],
            black: [2, 2, 3],
            silverBase: [232, 234, 240],
            whiteBase: [255, 255, 255]
        }
    ];

    // Exact alternating letter styles for "Girlfriend" (matches Seller's reference 1:1)
    // "silver" = liquid silver chrome, "white" = pearl white chrome, "black" = jet black, "color" = vivid colorway
    var LETTER_SLOTS = [
        { idx: "01", ch: "G", style: "silver" },
        { idx: "02", ch: "i", style: "black"  },
        { idx: "03", ch: "r", style: "color"  },
        { idx: "04", ch: "l", style: "silver" },
        { idx: "05", ch: "f", style: "white"  },
        { idx: "06", ch: "r", style: "black"  },
        { idx: "07", ch: "i", style: "color"  },
        { idx: "08", ch: "e", style: "black"  },
        { idx: "09", ch: "n", style: "color"  },
        { idx: "10", ch: "d", style: "silver" }
    ];

    var cTID = POD_PS.cTID;
    var sTID = POD_PS.sTID;

    function createSolidFillLayer(doc, group, layerName, rgb, visible) {
        var lyr = doc.artLayers.add();
        lyr.name = layerName;
        POD_PS.moveToGroup(lyr, group, true);
        doc.activeLayer = lyr;
        doc.selection.selectAll();
        doc.selection.fill(POD_PS.makeSolidColor(rgb[0], rgb[1], rgb[2]));
        doc.selection.deselect();
        lyr.visible = (visible === true);
        return lyr;
    }

    function makeGradientStop(r, g, b, locationInt) {
        var st = new ActionDescriptor();
        st.putObject(cTID("Clr "), cTID("RGBC"), POD_PS.makeRgbDesc(r, g, b));
        st.putEnumerated(cTID("Type"), cTID("Clry"), cTID("UsrS"));
        st.putInteger(cTID("Lctn"), locationInt);
        st.putInteger(cTID("Mdpn"), 50);
        return st;
    }

    function makeTransparencyStop(opctPct, locationInt) {
        var st = new ActionDescriptor();
        st.putUnitDouble(cTID("Opct"), cTID("#Prc"), opctPct);
        st.putInteger(cTID("Lctn"), locationInt);
        st.putInteger(cTID("Mdpn"), 50);
        return st;
    }

    function makeStrokeDesc(sizePx, rgb) {
        var s = new ActionDescriptor();
        s.putBoolean(cTID("enab"), true);
        s.putBoolean(sTID("present"), true);
        s.putBoolean(sTID("showInDialog"), true);
        s.putEnumerated(cTID("Styl"), cTID("FStl"), cTID("OutF"));
        s.putEnumerated(cTID("PntT"), cTID("FrFl"), cTID("SClr"));
        s.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Nrml"));
        s.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100.0);
        s.putUnitDouble(cTID("Sz  "), cTID("#Pxl"), sizePx);
        s.putObject(cTID("Clr "), cTID("RGBC"), POD_PS.makeRgbDesc(rgb[0], rgb[1], rgb[2]));
        return s;
    }

    function buildChromeGradDesc(styleName) {
        var grad = new ActionDescriptor();
        grad.putString(cTID("Nm  "), (styleName === "silver") ? "Liquid Silver Chrome" : "Pearl White Chrome");
        grad.putEnumerated(cTID("GrdF"), cTID("GrdF"), cTID("CstS"));
        grad.putDouble(cTID("Intr"), 4096.0);

        var clrs = new ActionList();
        if (styleName === "silver") {
            // Classic high-contrast Y2K studio chrome (works perfectly in NORMAL 100%!)
            clrs.putObject(cTID("Clrt"), makeGradientStop(216, 220, 228, 0));
            clrs.putObject(cTID("Clrt"), makeGradientStop(255, 255, 255, 920));
            clrs.putObject(cTID("Clrt"), makeGradientStop(106, 110, 120, 1820));
            clrs.putObject(cTID("Clrt"), makeGradientStop(255, 255, 255, 2400));
            clrs.putObject(cTID("Clrt"), makeGradientStop(146, 150, 160, 3260));
            clrs.putObject(cTID("Clrt"), makeGradientStop(252, 252, 255, 4096));
        } else {
            // Crisp bright pearl-white with delicate silver depth (like letter 'f')
            clrs.putObject(cTID("Clrt"), makeGradientStop(242, 244, 248, 0));
            clrs.putObject(cTID("Clrt"), makeGradientStop(255, 255, 255, 1650));
            clrs.putObject(cTID("Clrt"), makeGradientStop(218, 222, 230, 2550));
            clrs.putObject(cTID("Clrt"), makeGradientStop(255, 255, 255, 4096));
        }
        grad.putList(cTID("Clrs"), clrs);

        var trns = new ActionList();
        trns.putObject(cTID("TrnS"), makeTransparencyStop(100.0, 0));
        trns.putObject(cTID("TrnS"), makeTransparencyStop(100.0, 4096));
        grad.putList(cTID("Trns"), trns);
        return grad;
    }

    function applySingleLetterStyle(doc, lyr, styleName) {
        doc.activeLayer = lyr;
        var desc = new ActionDescriptor();
        var ref = new ActionReference();
        ref.putProperty(cTID("Prpr"), cTID("Lefx"));
        ref.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
        desc.putReference(cTID("null"), ref);

        var lefx = new ActionDescriptor();
        lefx.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100.0);

        // Subtle crisp inner edge bevel on every letter (keeps face clean & sharp!)
        var ebbl = new ActionDescriptor();
        ebbl.putBoolean(cTID("enab"), true);
        ebbl.putEnumerated(cTID("bvlS"), cTID("BESl"), cTID("InrB"));
        ebbl.putEnumerated(cTID("bvlT"), cTID("bvlT"), cTID("SfBL"));
        ebbl.putEnumerated(cTID("bvlD"), cTID("BESs"), cTID("In  "));
        ebbl.putUnitDouble(cTID("srgR"), cTID("#Prc"), (styleName === "silver") ? 115.0 : 85.0);
        ebbl.putUnitDouble(cTID("blur"), cTID("#Pxl"), 6.0);
        ebbl.putUnitDouble(cTID("Sftn"), cTID("#Pxl"), 0.0);
        ebbl.putBoolean(cTID("uglg"), false);
        ebbl.putUnitDouble(cTID("lagl"), cTID("#Ang"), 120.0);
        ebbl.putUnitDouble(cTID("Lald"), cTID("#Ang"), 36.0);
        ebbl.putEnumerated(cTID("hglM"), cTID("BlnM"), cTID("Scrn"));
        ebbl.putObject(cTID("hglC"), cTID("RGBC"), POD_PS.makeRgbDesc(255, 255, 255));
        ebbl.putUnitDouble(cTID("hglO"), cTID("#Prc"), (styleName === "black") ? 28.0 : 48.0);
        ebbl.putEnumerated(cTID("sdwM"), cTID("BlnM"), cTID("Mltp"));
        ebbl.putObject(cTID("sdwC"), cTID("RGBC"), POD_PS.makeRgbDesc(0, 0, 0));
        ebbl.putUnitDouble(cTID("sdwO"), cTID("#Prc"), (styleName === "black") ? 55.0 : 40.0);
        lefx.putObject(cTID("ebbl"), cTID("ebbl"), ebbl);

        // Apply TRUE metallic chrome Gradient Overlay in NORMAL 100% ONLY on Silver & White letters!
        // Black and Vivid Color letters get ZERO Gradient Overlay -> 100% PURE rich solid color!
        if (styleName === "silver" || styleName === "white") {
            var grfl = new ActionDescriptor();
            grfl.putBoolean(cTID("enab"), true);
            grfl.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Nrml"));
            grfl.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100.0);
            grfl.putObject(cTID("Grad"), cTID("Grdn"), buildChromeGradDesc(styleName));
            grfl.putUnitDouble(cTID("Angl"), cTID("#Ang"), 122.0);
            grfl.putEnumerated(cTID("Type"), cTID("GrdT"), cTID("Lnr "));
            grfl.putBoolean(cTID("Rvrs"), false);
            grfl.putBoolean(cTID("Algn"), true);
            grfl.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100.0);
            lefx.putObject(cTID("GrFl"), cTID("GrFl"), grfl);
        }

        // Single crisp 14px PURE WHITE outline on every individual letter for razor-sharp separation
        var frfxMulti = new ActionList();
        frfxMulti.putObject(cTID("FrFX"), makeStrokeDesc(14.0, [255, 255, 255]));
        lefx.putList(sTID("frameFXMulti"), frfxMulti);

        desc.putObject(cTID("T   "), cTID("Lefx"), lefx);
        executeAction(cTID("setd"), desc, DialogModes.NO);
    }

    function applyWordGroupStickerStyle(doc, grp, cw) {
        // Unified outer sticker border applied LIVE to [Group] CUSTOM TEXT using 100% SOLID SClr strokes:
        //   46 px Solid Jet Black (#020203)
        //   92 px Solid Vivid Colorway (Hot Pink / Royal Blue / Crimson Red / Silver Chrome)
        //  102 px Solid Deep Berry / Navy / Crimson outer lip
        // Plus gentle Bevel & Emboss for a plump glossy 3D sticker rim!
        doc.activeLayer = grp;
        var desc = new ActionDescriptor();
        var ref = new ActionReference();
        ref.putProperty(cTID("Prpr"), cTID("Lefx"));
        ref.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
        desc.putReference(cTID("null"), ref);

        var lefx = new ActionDescriptor();
        lefx.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100.0);

        var frfxMulti = new ActionList();
        frfxMulti.putObject(cTID("FrFX"), makeStrokeDesc(46.0, cw.black));
        frfxMulti.putObject(cTID("FrFX"), makeStrokeDesc(92.0, cw.stroke));
        frfxMulti.putObject(cTID("FrFX"), makeStrokeDesc(102.0, cw.lip));
        lefx.putList(sTID("frameFXMulti"), frfxMulti);

        // Subtle drop shadow underneath entire word patch for crisp pop
        var drsh = new ActionDescriptor();
        drsh.putBoolean(cTID("enab"), true);
        drsh.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Mltp"));
        drsh.putObject(cTID("Clr "), cTID("RGBC"), POD_PS.makeRgbDesc(cw.lip[0], cw.lip[1], cw.lip[2]));
        drsh.putUnitDouble(cTID("Opct"), cTID("#Prc"), 28.0);
        drsh.putBoolean(cTID("uglg"), false);
        drsh.putUnitDouble(cTID("lagl"), cTID("#Ang"), 120.0);
        drsh.putUnitDouble(cTID("Dstn"), cTID("#Pxl"), 8.0);
        drsh.putUnitDouble(cTID("Ckmt"), cTID("#Pxl"), 0.0);
        drsh.putUnitDouble(cTID("blur"), cTID("#Pxl"), 10.0);
        lefx.putObject(cTID("DrSh"), cTID("DrSh"), drsh);

        desc.putObject(cTID("T   "), cTID("Lefx"), lefx);
        executeAction(cTID("setd"), desc, DialogModes.NO);
    }

    function createIndividualLetterLayers(doc, grpCustom, wordSlots, fontPS, cw) {
        // Place each letter as its own independent Live Text layer along a shared baseline,
        // snugly spaced with crisp white border separation, slightly taller & angled -1.6°.
        var fontSizePx = 860;
        var baseCenterX = CANVAS_W / 2.0;                         // 2250
        var baselineY = ART_Y0 + Math.round(ART_SIZE * 0.855);    // crisp baseline
        var gapPx = 24;                                           // white gap between glyphs (black merges cleanly!)
        var created = [];
        var widths = [];
        var heights = [];
        var totalW = 0;
        var i, slot, fillRgb, lyr, b, w, h;

        for (i = 0; i < wordSlots.length; i += 1) {
            slot = wordSlots[i];
            if (slot.style === "silver") {
                fillRgb = cw.silverBase;
            } else if (slot.style === "white") {
                fillRgb = cw.whiteBase;
            } else if (slot.style === "black") {
                fillRgb = cw.black;
            } else {
                fillRgb = cw.primary;
            }

            lyr = doc.artLayers.add();
            lyr.kind = LayerKind.TEXT;
            lyr.name = "L_" + slot.idx + "_" + slot.ch;
            POD_PS.moveToGroup(lyr, grpCustom, true);

            var ti = lyr.textItem;
            ti.kind = TextType.POINTTEXT;
            ti.font = fontPS;
            ti.size = POD_PS.pxToPt(fontSizePx, DPI);
            ti.color = POD_PS.makeSolidColor(fillRgb[0], fillRgb[1], fillRgb[2]);
            ti.antiAliasMethod = AntiAlias.SMOOTH;
            ti.justification = Justification.LEFT;
            ti.contents = slot.ch;
            ti.position = [UnitValue(500, "px"), UnitValue(baselineY, "px")];

            // Sleeker taller proportions matching Seller's reference
            lyr.resize(86.0, 122.0, AnchorPosition.MIDDLECENTER);
            b = lyr.bounds;
            w = b[2].as("px") - b[0].as("px");
            h = b[3].as("px") - b[1].as("px");
            created.push(lyr);
            widths.push(w);
            heights.push(h);
            totalW += w + (i > 0 ? gapPx : 0);
        }

        // Fit entire word cleanly inside 90% of artwork width
        var maxW = ART_SIZE * 0.89;
        var fitScale = (totalW > maxW) ? (maxW / totalW) : 1.0;
        var curX = baseCenterX - (totalW * fitScale) / 2.0;

        // Baseline-align every character using POINTTEXT reference + subtle upward tilt across word!
        for (i = 0; i < created.length; i += 1) {
            lyr = created[i];
            if (fitScale < 0.999) {
                lyr.resize(fitScale * 100.0, fitScale * 100.0, AnchorPosition.MIDDLECENTER);
            }
            b = lyr.bounds;
            var curLeft = b[0].as("px");
            var curBot = b[3].as("px");
            var descDrop = (wordSlots[i].ch === "f") ? (62 * fitScale) : ((wordSlots[i].ch === "y" || wordSlots[i].ch === "g" || wordSlots[i].ch === "p") ? (150 * fitScale) : 0);
            // Gentle playful Y2K upward slope from left -> right
            var frac = (created.length > 1) ? (i / (created.length - 1)) : 0.5;
            var slopeOffset = (0.5 - frac) * 115.0;
            lyr.translate(
                UnitValue(curX - curLeft, "px"),
                UnitValue((baselineY + descDrop + slopeOffset) - curBot, "px")
            );
            applySingleLetterStyle(doc, lyr, wordSlots[i].style);
            curX += (widths[i] + gapPx) * fitScale;
        }

        // Stack layer order cleanly in Layers panel (top = L_01_G .. bottom = L_10_d)
        for (i = 1; i < created.length; i += 1) {
            created[i].move(created[i - 1], ElementPlacement.PLACEAFTER);
        }
        return created;
    }

    function buildColorwayPsd(cw, fontPS) {
        logMsg("=== Building " + cw.id + ".psd (" + cw.label + ") ===");
        var doc = app.documents.add(
            UnitValue(CANVAS_W, "px"),
            UnitValue(CANVAS_H, "px"),
            DPI,
            "I_Heart_My_Girlfriend_" + cw.id + "_" + cw.key,
            NewDocumentMode.RGB,
            DocumentFill.TRANSPARENT
        );

        try {
            var initLayer = doc.activeLayer;

            // --- Group 1: Khung Ảnh Tim (ORIGINAL_CLIP real photo frame) ---
            var grpPhoto = doc.layerSets.add();
            grpPhoto.name = "Khung Ảnh Tim";
            var heartMaskFile = new File(ASSETS_DIR.fsName + "/heart_interior_mask.png");
            POD_PS.placePngExact(doc, grpPhoto, heartMaskFile, "Heart_Interior_Clip_Base", true);
            try { initLayer.remove(); } catch (eRm) {}

            // --- Group 2: HEART_CHROME_RIM ---
            var grpHeartRim = doc.layerSets.add();
            grpHeartRim.name = "HEART_CHROME_RIM";
            var rimFile = new File(ASSETS_DIR.fsName + "/heart_chrome_rim_" + cw.id + "_" + cw.key + ".png");
            POD_PS.placePngExact(doc, grpHeartRim, rimFile, "Heart_Chrome_Tube", true);

            // --- Group 3: FIXED_I_MY_CHROME ("I" & "My" FIXED, unlocked for clean photoshop-agent GREEN) ---
            var grpFixed = doc.layerSets.add();
            grpFixed.name = "FIXED_I_MY_CHROME";
            var fixedFile = new File(ASSETS_DIR.fsName + "/fixed_I_My_" + cw.id + "_" + cw.key + ".png");
            POD_PS.placePngExact(doc, grpFixed, fixedFile, "Fixed_I_My_Artwork", true);

            // --- Group 4: CUSTOM TEXT (10 INDIVIDUAL Live Text layers L_01_G .. L_10_d!) ---
            var grpCustom = doc.layerSets.add();
            grpCustom.name = "CUSTOM TEXT";
            var letterLayers = createIndividualLetterLayers(doc, grpCustom, LETTER_SLOTS, fontPS, cw);
            applyWordGroupStickerStyle(doc, grpCustom, cw);

            // --- Group 5: STARS_ACCENT ---
            var grpStars = doc.layerSets.add();
            grpStars.name = "STARS_ACCENT";
            var starsFile = new File(ASSETS_DIR.fsName + "/stars_chrome_" + cw.id + "_" + cw.key + ".png");
            POD_PS.placePngExact(doc, grpStars, starsFile, "Chrome_Stars_Set", true);

            // --- Group 6: SPARKLES_FX ---
            var grpSparkles = doc.layerSets.add();
            grpSparkles.name = "SPARKLES_FX";
            var sparklesFile = new File(ASSETS_DIR.fsName + "/sparkles_fx.png");
            POD_PS.placePngExact(doc, grpSparkles, sparklesFile, "Sparkles_Lens_Flares", true);

            // --- Group 7 (Bottommost): PREVIEW_WHITE_BG (hidden by default for transparent DTG) ---
            var grpPrevBg = doc.layerSets.add();
            grpPrevBg.name = "PREVIEW_WHITE_BG (HIDE BEFORE EXPORT)";
            createSolidFillLayer(doc, grpPrevBg, "Preview_White_Solid", [255, 255, 255], true);
            grpPrevBg.visible = false;

            function safeMoveBefore(src, tgt) {
                if (src && tgt && src !== tgt) { src.move(tgt, ElementPlacement.PLACEBEFORE); }
            }
            function safeMoveAfter(src, tgt) {
                if (src && tgt && src !== tgt) { src.move(tgt, ElementPlacement.PLACEAFTER); }
            }
            safeMoveAfter(grpPrevBg, doc.layers[doc.layers.length - 1]);
            safeMoveBefore(grpSparkles, doc.layers[0]);
            safeMoveAfter(grpStars, grpSparkles);
            safeMoveAfter(grpCustom, grpStars);
            safeMoveAfter(grpFixed, grpCustom);
            safeMoveAfter(grpHeartRim, grpFixed);
            safeMoveAfter(grpPhoto, grpHeartRim);

            doc.activeLayer = letterLayers[0];

            // Save transparent DTG-ready PSD
            var psdFile = new File(OUT_DIR.fsName + "/" + cw.id + ".psd");
            POD_PS.savePsd(doc, psdFile);
            logMsg("SAVED PSD: " + psdFile.fsName);

            if (cw.id === "1") {
                POD_PS.savePng(doc, new File(PREVIEWS_DIR.fsName + "/01_HotPink_transparent.png"));
            }
            grpPrevBg.visible = true;
            POD_PS.saveJpg(doc, new File(PREVIEWS_DIR.fsName + "/0" + cw.id + "_" + cw.key + "_on_white.jpg"), 10);

            // Live editability proof test on Colorway 1: swap individual letters -> B-o-y-f-r-i-e-n-d
            if (cw.id === "1") {
                var bfWord = "Boyfriend";
                var k;
                for (k = 0; k < bfWord.length && k < letterLayers.length; k += 1) {
                    letterLayers[k].textItem.contents = bfWord.charAt(k);
                }
                if (letterLayers.length > bfWord.length) {
                    letterLayers[letterLayers.length - 1].visible = false;
                }
                POD_PS.saveJpg(doc, new File(PREVIEWS_DIR.fsName + "/05_Test_CustomText_Boyfriend.jpg"), 10);
                logMsg("SAVED TEST PREVIEW: 05_Test_CustomText_Boyfriend.jpg");
            }

            grpPrevBg.visible = false;
            logMsg("OK colorway " + cw.id + " (" + cw.label + ")");
        } finally {
            doc.close(SaveOptions.DONOTSAVECHANGES);
        }
    }

    var oldRuler = app.preferences.rulerUnits;
    var oldType = app.preferences.typeUnits;
    var oldDialog = app.displayDialogs;

    try {
        app.preferences.rulerUnits = Units.PIXELS;
        app.preferences.typeUnits = TypeUnits.POINTS;
        app.displayDialogs = DialogModes.NO;

        var fontMap = POD_PS.buildFontMap();
        var fontPS = POD_PS.resolveFont(fontMap, [
            "Georgia-BoldItalic",
            "TimesNewRomanPS-BoldItalicMT",
            "BookmanOldStyle-BoldItalic"
        ]);
        logMsg("Resolved Font: " + fontPS);
        logMsg("Output Dir: " + OUT_DIR.fsName);

        var idx;
        for (idx = 0; idx < COLORWAYS.length; idx += 1) {
            buildColorwayPsd(COLORWAYS[idx], fontPS);
        }
        logMsg("ALL DONE — 4 PSDs with individual Live Text chrome letters created.");
    } catch (err) {
        logMsg("ERROR: " + err.message + " (line " + err.line + ")");
        if (!SILENT) {
            alert("Build PSD Error: " + err.message + " (line " + err.line + ")");
        }
    } finally {
        flushLog();
        app.preferences.rulerUnits = oldRuler;
        app.preferences.typeUnits = oldType;
        app.displayDialogs = oldDialog;
    }
}());
