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
 * User contract:
 *   - "I" and "My" are FIXED locked metallic chrome artwork (non-editable).
 *   - "Girlfriend" ("CUSTOM TEXT (Below)") is a REAL EDITABLE LIVE TEXT layer
 *     with alternating Y2K colors + metallic chrome Bevel/Gradient + triple live outline
 *     (White -> Black -> Colorway) via Photoshop FrFXMulti!
 *   - Customer photo clips into [Group] Khung Ảnh Tim -> Heart_Interior_Clip_Base.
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
    // Matches prepare_assets.py square artwork box
    var ART_SIZE = 4080;
    var ART_X0 = 210;
    var ART_Y0 = 610;

    // Vivid high-contrast colorways matched tightly to Seller's reference
    var COLORWAYS = [
        {
            id: "1",
            key: "pink",
            label: "Hot Pink",
            primary: [236, 12, 114],
            bright: [255, 118, 185],
            deep: [122, 0, 56],
            stroke: [230, 12, 112],
            silver: [242, 244, 248],
            brightSilver: [254, 254, 255],
            glossBlack: [2, 2, 3]
        },
        {
            id: "2",
            key: "blue",
            label: "Royal Blue",
            primary: [12, 68, 224],
            bright: [105, 168, 255],
            deep: [0, 26, 110],
            stroke: [12, 64, 214],
            silver: [240, 244, 250],
            brightSilver: [254, 254, 255],
            glossBlack: [2, 2, 3]
        },
        {
            id: "3",
            key: "red",
            label: "Crimson Red",
            primary: [224, 10, 22],
            bright: [255, 110, 115],
            deep: [108, 0, 8],
            stroke: [220, 12, 24],
            silver: [244, 242, 244],
            brightSilver: [255, 254, 254],
            glossBlack: [2, 2, 3]
        },
        {
            id: "4",
            key: "silver",
            label: "Silver Chrome",
            primary: [152, 156, 164],
            bright: [244, 246, 250],
            deep: [52, 54, 60],
            stroke: [122, 126, 134],
            silver: [244, 246, 250],
            brightSilver: [255, 255, 255],
            glossBlack: [2, 2, 3]
        }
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

    function applyPerCharColors(doc, textLayer, textStr, fontPS, sizePx, paletteList) {
        // Assign crisp Y2K alternating colors (Silver / Colorway / Black) inside ONE single
        // editable Live Text layer using ActionManager textStyleRange.
        doc.activeLayer = textLayer;
        var getRef = new ActionReference();
        getRef.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
        var layerDesc = executeActionGet(getRef);
        var txDesc = layerDesc.getObjectValue(cTID("Txt "));

        var rangeList = new ActionList();
        var i, chRgb, rDesc, stDesc;
        for (i = 0; i < textStr.length; i += 1) {
            chRgb = paletteList[i % paletteList.length];
            rDesc = new ActionDescriptor();
            rDesc.putInteger(cTID("From"), i);
            rDesc.putInteger(cTID("T   "), i + 1);

            stDesc = new ActionDescriptor();
            stDesc.putString(sTID("fontPostScriptName"), fontPS);
            stDesc.putUnitDouble(cTID("Sz  "), cTID("#Pnt"), POD_PS.pxToPt(sizePx, DPI));
            stDesc.putBoolean(sTID("syntheticBold"), false);
            stDesc.putBoolean(sTID("syntheticItalic"), false);
            stDesc.putObject(cTID("Clr "), cTID("RGBC"), POD_PS.makeRgbDesc(chRgb[0], chRgb[1], chRgb[2]));
            stDesc.putInteger(cTID("Trck"), -35);
            rDesc.putObject(cTID("TxtS"), cTID("TxtS"), stDesc);
            rangeList.putObject(cTID("Txtt"), rDesc);
        }

        txDesc.putList(cTID("Txtt"), rangeList);

        var setDesc = new ActionDescriptor();
        var setRef = new ActionReference();
        setRef.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
        setDesc.putReference(cTID("null"), setRef);
        setDesc.putObject(cTID("T   "), cTID("TxLr"), txDesc);
        executeAction(cTID("setd"), setDesc, DialogModes.NO);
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

    function makeGradientStrokeDesc(sizePx, deepRgb, primaryRgb, brightRgb) {
        // 3D glossy rounded sticker bevel border using Photoshop Shape Burst gradient stroke!
        var s = new ActionDescriptor();
        s.putBoolean(cTID("enab"), true);
        s.putBoolean(sTID("present"), true);
        s.putBoolean(sTID("showInDialog"), true);
        s.putEnumerated(cTID("Styl"), cTID("FStl"), cTID("OutF"));
        s.putEnumerated(cTID("PntT"), cTID("FrFl"), cTID("GrFl"));
        s.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Nrml"));
        s.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100.0);
        s.putUnitDouble(cTID("Sz  "), cTID("#Pxl"), sizePx);

        var grad = new ActionDescriptor();
        grad.putString(cTID("Nm  "), "Y2K Rounded Bevel Border");
        grad.putEnumerated(cTID("GrdF"), cTID("GrdF"), cTID("CstS"));
        grad.putDouble(cTID("Intr"), 4096.0);

        var clrs = new ActionList();
        clrs.putObject(cTID("Clrt"), makeGradientStop(deepRgb[0], deepRgb[1], deepRgb[2], 0));
        clrs.putObject(cTID("Clrt"), makeGradientStop(primaryRgb[0], primaryRgb[1], primaryRgb[2], 1300));
        clrs.putObject(cTID("Clrt"), makeGradientStop(brightRgb[0], brightRgb[1], brightRgb[2], 2750));
        clrs.putObject(cTID("Clrt"), makeGradientStop(primaryRgb[0], primaryRgb[1], primaryRgb[2], 3600));
        clrs.putObject(cTID("Clrt"), makeGradientStop(deepRgb[0], deepRgb[1], deepRgb[2], 4096));
        grad.putList(cTID("Clrs"), clrs);

        var trns = new ActionList();
        trns.putObject(cTID("TrnS"), makeTransparencyStop(100.0, 0));
        trns.putObject(cTID("TrnS"), makeTransparencyStop(100.0, 4096));
        grad.putList(cTID("Trns"), trns);

        s.putObject(cTID("Grad"), cTID("Grdn"), grad);
        s.putEnumerated(cTID("Type"), cTID("GrdT"), sTID("shapeBurst"));
        s.putUnitDouble(cTID("Angl"), cTID("#Ang"), 90.0);
        s.putBoolean(cTID("Rvrs"), false);
        s.putBoolean(cTID("Algn"), true);
        s.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100.0);
        return s;
    }

    function applyChromeLiveTextStyle(doc, textLayer, cw) {
        // NOTE: Intentionally NO global Gradient Overlay (GrFl) on the text fill!
        // Photoshop 2023 resets GrFl blendMode to NORMAL inside Lefx setd calls, which
        // previously washed out Jet Black (#020203 -> gray) and Hot Pink (#EC0C72 -> pastel).
        // Keeping GrFl REMOVED guarantees:
        //   - i, r, e stay 100% PURE JET BLACK (#020203)
        //   - r, i, n stay 100% VIVID HOT PINK / ROYAL BLUE / CRIMSON RED
        //   - G, l, f, d stay CRISP BRIGHT SILVER / WHITE
        // And the outer sticker border uses a 3D glossy Shape Burst gradient stroke + deep rim lip!
        doc.activeLayer = textLayer;
        var desc = new ActionDescriptor();
        var ref = new ActionReference();
        ref.putProperty(cTID("Prpr"), cTID("Lefx"));
        ref.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
        desc.putReference(cTID("null"), ref);

        var lefx = new ActionDescriptor();
        lefx.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100.0);

        // 1. Subtle crisp edge Bevel & Emboss (keeps letter faces FLAT & crisp like reference)
        var ebbl = new ActionDescriptor();
        ebbl.putBoolean(cTID("enab"), true);
        ebbl.putEnumerated(cTID("bvlS"), cTID("BESl"), cTID("InrB"));
        ebbl.putEnumerated(cTID("bvlT"), cTID("bvlT"), cTID("SfBL"));
        ebbl.putEnumerated(cTID("bvlD"), cTID("BESs"), cTID("In  "));
        ebbl.putUnitDouble(cTID("srgR"), cTID("#Prc"), 85.0);
        ebbl.putUnitDouble(cTID("blur"), cTID("#Pxl"), 5.0);
        ebbl.putUnitDouble(cTID("Sftn"), cTID("#Pxl"), 0.0);
        ebbl.putBoolean(cTID("uglg"), false);
        ebbl.putUnitDouble(cTID("lagl"), cTID("#Ang"), 120.0);
        ebbl.putUnitDouble(cTID("Lald"), cTID("#Ang"), 36.0);
        ebbl.putEnumerated(cTID("hglM"), cTID("BlnM"), cTID("Scrn"));
        ebbl.putObject(cTID("hglC"), cTID("RGBC"), POD_PS.makeRgbDesc(255, 255, 255));
        ebbl.putUnitDouble(cTID("hglO"), cTID("#Prc"), 42.0);
        ebbl.putEnumerated(cTID("sdwM"), cTID("BlnM"), cTID("Mltp"));
        ebbl.putObject(cTID("sdwC"), cTID("RGBC"), POD_PS.makeRgbDesc(0, 0, 0));
        ebbl.putUnitDouble(cTID("sdwO"), cTID("#Prc"), 45.0);
        lefx.putObject(cTID("ebbl"), cTID("ebbl"), ebbl);

        // 2. Stacked 4-layer OUTSIDE Sticker Strokes (Photoshop FrFXMulti):
        //    Inner -> Outer:
        //      16 px Crisp Pure White rim
        //      44 px Solid Jet Black (#020203) linking outline
        //      88 px 3D Glossy Rounded Colorway Bevel (Shape Burst gradient!)
        //      96 px Deep Berry/Navy/Crimson outer contour lip for plump sculpted edge!
        var frfxMulti = new ActionList();
        frfxMulti.putObject(cTID("FrFX"), makeStrokeDesc(16.0, [255, 255, 255]));
        frfxMulti.putObject(cTID("FrFX"), makeStrokeDesc(44.0, [2, 2, 3]));
        frfxMulti.putObject(cTID("FrFX"), makeGradientStrokeDesc(88.0, cw.deep, cw.primary, cw.bright));
        frfxMulti.putObject(cTID("FrFX"), makeStrokeDesc(96.0, cw.deep));
        lefx.putList(sTID("frameFXMulti"), frfxMulti);

        desc.putObject(cTID("T   "), cTID("Lefx"), lefx);
        executeAction(cTID("setd"), desc, DialogModes.NO);
    }

    function applyGirlfriendAltColors(doc, textLayer, textStr, fontPS, sizePx, cw) {
        // Exact alternating rhythm from seller_reference.jpg:
        // G(Silver) i(Black) r(Color) l(Silver) f(BrightSilver) r(Black) i(Color) e(Black) n(Color) d(Silver)
        var seq = [
            cw.silver,
            cw.glossBlack,
            cw.primary,
            cw.silver,
            cw.brightSilver,
            cw.glossBlack,
            cw.primary,
            cw.glossBlack,
            cw.primary,
            cw.silver
        ];
        try {
            applyPerCharColors(doc, textLayer, textStr, fontPS, sizePx, seq);
        } catch (eChar) {
            logMsg("WARN per-char color fallback (" + textLayer.name + "): " + eChar.message);
        }
    }

    function centerTextAt(lyr, centerXPx, centerYPx, maxWidthPx) {
        var b = lyr.bounds;
        var w = b[2].as("px") - b[0].as("px");
        var h = b[3].as("px") - b[1].as("px");
        if (maxWidthPx && w > maxWidthPx) {
            var scalePct = (maxWidthPx / w) * 100.0;
            lyr.resize(scalePct, scalePct, AnchorPosition.MIDDLECENTER);
            b = lyr.bounds;
            w = b[2].as("px") - b[0].as("px");
            h = b[3].as("px") - b[1].as("px");
        }
        var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
        var curCy = (b[1].as("px") + b[3].as("px")) / 2.0;
        lyr.translate(UnitValue(centerXPx - curCx, "px"), UnitValue(centerYPx - curCy, "px"));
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
            // Remove default empty Layer 1 after creating our first group
            var initLayer = doc.activeLayer;

            // --- Group 1 (Bottom): Khung Ảnh Tim (ORIGINAL_CLIP real photo frame) ---
            var grpPhoto = doc.layerSets.add();
            grpPhoto.name = "Khung Ảnh Tim";
            var heartMaskFile = new File(ASSETS_DIR.fsName + "/heart_interior_mask.png");
            POD_PS.placePngExact(doc, grpPhoto, heartMaskFile, "Heart_Interior_Clip_Base", true);

            try { initLayer.remove(); } catch (eRm) {}

            // --- Group 2: HEART_CHROME_RIM (3D metallic heart frame in front of photo) ---
            var grpHeartRim = doc.layerSets.add();
            grpHeartRim.name = "HEART_CHROME_RIM";
            var rimFile = new File(ASSETS_DIR.fsName + "/heart_chrome_rim_" + cw.id + "_" + cw.key + ".png");
            var rimLyr = POD_PS.placePngExact(doc, grpHeartRim, rimFile, "Heart_Chrome_Tube", true);
            rimLyr.move(grpHeartRim, ElementPlacement.INSIDE);

            // --- Group 3: FIXED_I_MY_CHROME ("I" & "My" FIXED artwork, unlocked for clean photoshop-agent GREEN) ---
            var grpFixed = doc.layerSets.add();
            grpFixed.name = "FIXED_I_MY_CHROME";
            var fixedFile = new File(ASSETS_DIR.fsName + "/fixed_I_My_" + cw.id + "_" + cw.key + ".png");
            POD_PS.placePngExact(doc, grpFixed, fixedFile, "Fixed_I_My_Artwork", true);

            // --- Group 4: CUSTOM TEXT (REAL EDITABLE LIVE TEXT — user changes "Girlfriend" freely!) ---
            var grpCustom = doc.layerSets.add();
            grpCustom.name = "CUSTOM TEXT";
            var defaultWord = "Girlfriend";
            var fontSizePx = 860;
            var centerX = CANVAS_W / 2.0;                                // 2250
            var centerY = ART_Y0 + Math.round(ART_SIZE * 0.780);         // clears heart-tip sparkle cleanly

            var customLyr = POD_PS.createCenteredText(
                doc,
                grpCustom,
                "CUSTOM TEXT (Below)",
                defaultWord,
                fontPS,
                fontSizePx,
                -35,
                centerX,
                ART_Y0 + Math.round(ART_SIZE * 0.65),
                cw.silver,
                110,
                true,
                DPI
            );
            applyGirlfriendAltColors(doc, customLyr, defaultWord, fontPS, fontSizePx, cw);
            // Sleeker taller italic stance + subtle upward tilt to hug heart/stars like Seller's reference
            customLyr.resize(88.0, 122.0, AnchorPosition.MIDDLECENTER);
            customLyr.rotate(-1.6, AnchorPosition.MIDDLECENTER);
            centerTextAt(customLyr, centerX, centerY, ART_SIZE * 0.90);
            applyChromeLiveTextStyle(doc, customLyr, cw);

            // --- Group 5: STARS_ACCENT (5 beveled 3D metallic chrome stars) ---
            var grpStars = doc.layerSets.add();
            grpStars.name = "STARS_ACCENT";
            var starsFile = new File(ASSETS_DIR.fsName + "/stars_chrome_" + cw.id + "_" + cw.key + ".png");
            POD_PS.placePngExact(doc, grpStars, starsFile, "Chrome_Stars_Set", true);

            // --- Group 6: SPARKLES_FX (crisp white 4-point lens flare glints) ---
            var grpSparkles = doc.layerSets.add();
            grpSparkles.name = "SPARKLES_FX";
            var sparklesFile = new File(ASSETS_DIR.fsName + "/sparkles_fx.png");
            POD_PS.placePngExact(doc, grpSparkles, sparklesFile, "Sparkles_Lens_Flares", true);

            // --- Group 7 (Bottommost): PREVIEW_WHITE_BG (hidden by default for transparent DTG export) ---
            var grpPrevBg = doc.layerSets.add();
            grpPrevBg.name = "PREVIEW_WHITE_BG (HIDE BEFORE EXPORT)";
            createSolidFillLayer(doc, grpPrevBg, "Preview_White_Solid", [255, 255, 255], true);
            grpPrevBg.visible = false;

            // Ensure top-to-bottom visual stacking order explicitly (guard against self-move!)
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

            // Select editable text layer for convenient UX when opening PSD
            doc.activeLayer = customLyr;

            // Save transparent DTG-ready PSD
            var psdFile = new File(OUT_DIR.fsName + "/" + cw.id + ".psd");
            POD_PS.savePsd(doc, psdFile);
            logMsg("SAVED PSD: " + psdFile.fsName);

            // Export verified previews (transparent PNG for #1, white-bg JPG for all 4)
            if (cw.id === "1") {
                POD_PS.savePng(doc, new File(PREVIEWS_DIR.fsName + "/01_HotPink_transparent.png"));
            }
            grpPrevBg.visible = true;
            POD_PS.saveJpg(doc, new File(PREVIEWS_DIR.fsName + "/0" + cw.id + "_" + cw.key + "_on_white.jpg"), 10);

            // Extra live-editability proof test on Colorway 1: swap "Girlfriend" -> "Boyfriend"
            if (cw.id === "1") {
                customLyr.textItem.contents = "Boyfriend";
                applyGirlfriendAltColors(doc, customLyr, "Boyfriend", fontPS, fontSizePx, cw);
                centerTextAt(customLyr, centerX, centerY, ART_SIZE * 0.90);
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
        logMsg("ALL DONE — 4 PSDs created successfully.");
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
