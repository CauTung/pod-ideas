#include "../../../../plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/ps_common_es3.jsxinc"

/*
 * Auto-PSD Builder — Cruise Crew 2027 Concept 01 (Classic Retro Sunglasses + Anchor + Stripes)
 * Canvas:   4500 x 5100 px @ 300 DPI, RGB 8-bit, Transparent Background
 * Outputs:  04_psd_output/01_sunglasses_classic/Light.psd (Light Shirts)
 *           04_psd_output/01_sunglasses_classic/Dark.psd  (Dark Shirts)
 * Structure: Identical FRONT & BACK groups inside each PSD (structural_sig locked!)
 * Pure ES3 ASCII — safe for Vietnamese paths on Windows.
 */
(function () {
    var CANVAS_W = 4500;
    var CANVAS_H = 5100;
    var DPI = 300;

    var SCRIPT_DIR = new File($.fileName).parent;
    var ASSETS_DIR = new Folder(SCRIPT_DIR.fsName + "/assets");
    var PREVIEWS_DIR = new Folder(SCRIPT_DIR.fsName + "/previews");
    var OUT_ROOT = POD_PS.resolveOutputFolder(SCRIPT_DIR, "../../04_psd_output/01_sunglasses_classic");
    if (!PREVIEWS_DIR.exists) { PREVIEWS_DIR.create(); }

    var LOG_FILE = new File(OUT_ROOT.fsName + "/build_psd.log");
    var LOG_LINES = [];
    function logMsg(msg) { LOG_LINES.push(msg); }
    function flushLog() { POD_PS.writeUtf8File(LOG_FILE, LOG_LINES.join("\r\n") + "\r\n"); }

    function cTID(s) { return app.charIDToTypeID(s); }
    function sTID(s) { return app.stringIDToTypeID(s); }

    function createCenteredTextCenterY(doc, group, layerName, textStr, fontPS, sizePx, rgb, centerX, centerY, tracking, maxWidthPx) {
        var lyr = doc.artLayers.add();
        lyr.kind = LayerKind.TEXT;
        lyr.name = layerName;
        POD_PS.moveToGroup(lyr, group, true);

        var ti = lyr.textItem;
        ti.kind = TextType.POINTTEXT;
        ti.font = fontPS;
        ti.size = POD_PS.pxToPt(sizePx, DPI);
        ti.color = POD_PS.makeSolidColor(rgb[0], rgb[1], rgb[2]);
        ti.antiAliasMethod = AntiAlias.SMOOTH;
        ti.justification = Justification.CENTER;
        if (tracking !== 0) {
            ti.tracking = tracking;
        }
        ti.contents = textStr;
        ti.position = [UnitValue(centerX, "px"), UnitValue(centerY, "px")];

        var b = lyr.bounds;
        var w = b[2].as("px") - b[0].as("px");
        if (maxWidthPx && w > maxWidthPx) {
            var sc = (maxWidthPx / w) * 100.0;
            lyr.resize(sc, sc, AnchorPosition.MIDDLECENTER);
            b = lyr.bounds;
        }
        var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
        var curCy = (b[1].as("px") + b[3].as("px")) / 2.0;
        lyr.translate(UnitValue(centerX - curCx, "px"), UnitValue(centerY - curCy, "px"));
        return lyr;
    }

    function applyOutsideStroke(doc, layer, rgb, sizePx) {
        doc.activeLayer = layer;
        var desc = new ActionDescriptor();
        var ref = new ActionReference();
        ref.putProperty(cTID("Prpr"), cTID("Lefx"));
        ref.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
        desc.putReference(cTID("null"), ref);

        var fx = new ActionDescriptor();
        fx.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100.0);

        var st = new ActionDescriptor();
        st.putBoolean(cTID("enab"), true);
        st.putEnumerated(cTID("Styl"), cTID("FStl"), cTID("OutF"));
        st.putEnumerated(cTID("PntT"), cTID("FrFl"), cTID("SClr"));
        st.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Nrml"));
        st.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100.0);
        st.putUnitDouble(cTID("Sz  "), cTID("#Pxl"), sizePx);
        st.putObject(cTID("Clr "), cTID("RGBC"), POD_PS.makeRgbDesc(rgb[0], rgb[1], rgb[2]));

        fx.putObject(cTID("FrFX"), cTID("FrFX"), st);
        desc.putObject(cTID("T   "), cTID("Lefx"), fx);
        executeAction(cTID("setd"), desc, DialogModes.NO);
    }

    function applyPerCharColors(doc, textLayer, textStr, fontPS, sizePt, colorsList) {
        doc.activeLayer = textLayer;
        try {
            var ref = new ActionReference();
            ref.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
            var lyrDesc = executeActionGet(ref);
            var txtDesc = lyrDesc.getObjectValue(cTID("Txt "));

            var rangeList = new ActionList();
            var i;
            for (i = 0; i < textStr.length; i += 1) {
                var rgb = colorsList[i % colorsList.length];
                var rDesc = new ActionDescriptor();
                rDesc.putInteger(cTID("From"), i);
                rDesc.putInteger(cTID("T   "), i + 1);
                var ts = new ActionDescriptor();
                ts.putString(sTID("fontPostScriptName"), fontPS);
                ts.putUnitDouble(cTID("Sz  "), cTID("#Pnt"), sizePt);
                ts.putObject(cTID("Clr "), cTID("RGBC"), POD_PS.makeRgbDesc(rgb[0], rgb[1], rgb[2]));
                rDesc.putObject(cTID("TxtS"), cTID("TxtS"), ts);
                rangeList.putObject(cTID("Txtt"), rDesc);
            }
            txtDesc.putList(cTID("Txtt"), rangeList);

            var setDesc = new ActionDescriptor();
            var setRef = new ActionReference();
            setRef.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
            setDesc.putReference(cTID("null"), setRef);
            setDesc.putObject(cTID("T   "), cTID("TxLr"), txtDesc);
            executeAction(cTID("setd"), setDesc, DialogModes.NO);
        } catch (eC) {
            logMsg("  [WARN] per-char color fallback on '" + textStr + "': " + eC.message);
        }
    }

    function savePreviewOnFabric(doc, fileObj, fabricRgb, label) {
        var bg = doc.artLayers.add();
        bg.name = "_TMP_FABRIC_BG";
        bg.move(doc.layers[doc.layers.length - 1], ElementPlacement.PLACEAFTER);
        doc.activeLayer = bg;
        doc.selection.selectAll();
        doc.selection.fill(POD_PS.makeSolidColor(fabricRgb[0], fabricRgb[1], fabricRgb[2]));
        doc.selection.deselect();
        try {
            var prevDoc = doc.duplicate("_TMP_PREV", true);
            try {
                prevDoc.resizeImage(UnitValue(1500, "px"), UnitValue(1700, "px"), 72, ResampleMethod.BICUBICAUTOMATIC);
                POD_PS.saveJpg(prevDoc, fileObj, 9);
            } finally {
                prevDoc.close(SaveOptions.DONOTSAVECHANGES);
            }
        } finally {
            app.activeDocument = doc;
            bg.remove();
        }
        logMsg("  Saved preview (" + label + "): " + fileObj.name);
    }

    function saveTransparentCheckPng(doc, fileObj) {
        var opts = new ExportOptionsSaveForWeb();
        opts.format = SaveDocumentType.PNG;
        opts.PNG8 = false;
        opts.transparency = true;
        opts.interlaced = false;
        opts.quality = 100;
        doc.exportDocument(fileObj, ExportType.SAVEFORWEB, opts);
    }

    var oldRuler = app.preferences.rulerUnits;
    var oldType = app.preferences.typeUnits;
    var oldDialog = app.displayDialogs;

    try {
        app.preferences.rulerUnits = Units.PIXELS;
        app.preferences.typeUnits = TypeUnits.POINTS;
        app.displayDialogs = DialogModes.NO;

        var fontMap = POD_PS.buildFontMap();
        var fontCruise = POD_PS.resolveFont(fontMap, ["Baloo2-Bold", "Montserrat-ExtraBold", "Oswald-Bold", "Arial-Black"]);
        var fontScript = POD_PS.resolveFont(fontMap, ["DancingScript-Bold", "Satisfy-Regular", "Pacifico-Regular", "BrushScriptMT"]);
        var fontCond = POD_PS.resolveFont(fontMap, ["Oswald-Bold", "BebasNeue-Regular", "Montserrat-ExtraBold", "ArialNarrow-Bold"]);
        var fontShip = POD_PS.resolveFont(fontMap, ["Montserrat-Black", "Baloo2-Bold", "Oswald-Bold", "Arial-Black"]);

        logMsg("Resolved fonts:");
        logMsg("  CRUISE / Year (Rounded): " + fontCruise);
        logMsg("  Crew / Name (Script):    " + fontScript);
        logMsg("  Quote L1/L2 (Condensed): " + fontCond);
        logMsg("  A SHIP (Heavy Display):  " + fontShip);

        var VARIANTS = [
            {
                name: "Light",
                fabricRgb: [247, 247, 245],
                stripesPng: "back_stripes_light.png",
                backAnchorPng: "back_anchor_light.png",
                backSunglassesPng: "back_sunglasses_helm_light.png",
                frontAnchorPng: "front_anchor_light.png",
                frontSunglassesPng: "front_sunglasses_light.png",
                inkRgb: [20, 21, 24],
                strokeRgb: [20, 21, 24],
                coral: [232, 106, 66],
                teal: [75, 192, 181],
                gold: [244, 185, 66],
                tmpPng: "_tmp_light_back.png"
            },
            {
                name: "Dark",
                fabricRgb: [22, 23, 26],
                stripesPng: "back_stripes_dark.png",
                backAnchorPng: "back_anchor_dark.png",
                backSunglassesPng: "back_sunglasses_helm_dark.png",
                frontAnchorPng: "front_anchor_dark.png",
                frontSunglassesPng: "front_sunglasses_dark.png",
                inkRgb: [245, 243, 236],
                strokeRgb: [245, 243, 236],
                coral: [238, 117, 77],
                teal: [89, 207, 196],
                gold: [247, 196, 79],
                tmpPng: "_tmp_dark_back.png"
            }
        ];

        var vIdx;
        for (vIdx = 0; vIdx < VARIANTS.length; vIdx += 1) {
            var v = VARIANTS[vIdx];
            logMsg("=== Building " + v.name + ".psd (4500x5100 @ 300 DPI) ===");
            var doc = app.documents.add(
                UnitValue(CANVAS_W, "px"),
                UnitValue(CANVAS_H, "px"),
                DPI,
                v.name,
                NewDocumentMode.RGB,
                DocumentFill.TRANSPARENT
            );
            try {
                var defaultEmptyLayer = doc.layers[0];

                // ---------------- GROUP: FRONT (left chest pocket print) ----------------
                var grpFront = doc.layerSets.add();
                grpFront.name = "FRONT";

                POD_PS.placePngAt(
                    doc, grpFront,
                    new File(ASSETS_DIR.fsName + "/" + v.frontAnchorPng),
                    "Front_Anchor_Rope",
                    2740, 460, true
                );
                POD_PS.placePngAt(
                    doc, grpFront,
                    new File(ASSETS_DIR.fsName + "/" + v.frontSunglassesPng),
                    "Front_Aviator_Sunglasses",
                    2688, 715, true
                );
                var lyrFrontYear = createCenteredTextCenterY(
                    doc, grpFront, "Custom Year (Front)", "2027",
                    fontCruise, 175, v.coral, 3168, 1215, 10, 430
                );
                applyPerCharColors(doc, lyrFrontYear, "2027", fontCruise, lyrFrontYear.textItem.size.as("pt"), [v.coral, v.teal, v.gold, v.coral]);
                applyOutsideStroke(doc, lyrFrontYear, v.strokeRgb, 10);

                createCenteredTextCenterY(
                    doc, grpFront, "Custom Name (Front)", "Name",
                    fontScript, 300, v.inkRgb, 3168, 1775, 0, 1080
                );
                grpFront.visible = false;

                // ---------------- GROUP: BACK (full-back classic retro sunglasses) ----------------
                var grpBack = doc.layerSets.add();
                grpBack.name = "BACK";

                // 1. Left retro stripes + anchor layered cleanly
                POD_PS.placePngAt(
                    doc, grpBack,
                    new File(ASSETS_DIR.fsName + "/" + v.stripesPng),
                    "Back_Left_Retro_Stripes",
                    695, 450, true
                );
                POD_PS.placePngAt(
                    doc, grpBack,
                    new File(ASSETS_DIR.fsName + "/" + v.backAnchorPng),
                    "Back_Left_Anchor_Rope",
                    560, 740, true
                );
                // 2. Wide aviator sunglasses + 6-spoke ship's helm
                POD_PS.placePngAt(
                    doc, grpBack,
                    new File(ASSETS_DIR.fsName + "/" + v.backSunglassesPng),
                    "Back_Aviator_Sunglasses_Helm",
                    1310, 1810, true
                );

                // 3. All Live Text grouped cleanly
                var grpText = grpBack.layerSets.add();
                grpText.name = "Text";
                grpText.move(grpBack.layers[0], ElementPlacement.PLACEBEFORE);

                // 3a. Custom Quote (3 bold stacked lines aligned neatly under sunglasses!)
                var grpQuote = grpText.layerSets.add();
                grpQuote.name = "Custom Quote";
                createCenteredTextCenterY(
                    doc, grpQuote, "Custom Text Line 3", "A SHIP",
                    fontShip, 635, v.inkRgb, 2610, 4290, 20, 2650
                );
                createCenteredTextCenterY(
                    doc, grpQuote, "Custom Text Line 2", "WE DON\u2019T GIVE",
                    fontCond, 355, v.inkRgb, 2610, 3695, 25, 2560
                );
                createCenteredTextCenterY(
                    doc, grpQuote, "Custom Text Line 1", "THIS WEEK",
                    fontCond, 455, v.inkRgb, 2610, 3305, 30, 2560
                );

                // 3b. Custom Year (Vertical 2-0-2-7 per-character layers FR-186!)
                var grpYear = grpText.layerSets.add();
                grpYear.name = "Custom Year (Vertical)";
                var yearSpecs = [
                    { name: "CHAR_04_Year", ch: "7", col: v.coral, cy: 4305 },
                    { name: "CHAR_03_Year", ch: "2", col: v.gold,  cy: 3560 },
                    { name: "CHAR_02_Year", ch: "0", col: v.teal,  cy: 2815 },
                    { name: "CHAR_01_Year", ch: "2", col: v.coral, cy: 2070 }
                ];
                var yIdx;
                for (yIdx = 0; yIdx < yearSpecs.length; yIdx += 1) {
                    var ys = yearSpecs[yIdx];
                    var ly = createCenteredTextCenterY(
                        doc, grpYear, ys.name, ys.ch,
                        fontCruise, 680, ys.col, 850, ys.cy, 0, 520
                    );
                    applyOutsideStroke(doc, ly, v.strokeRgb, 20);
                }

                // 3c. Header: "CRUISE" nested neatly inside giant sweeping "C" + "rew"
                var grpHdr = grpText.layerSets.add();
                grpHdr.name = "Static Header - CRUISE_Crew";

                // Large sweeping "Crew" seamlessly joined with giant leading "C"
                createCenteredTextCenterY(
                    doc, grpHdr, "Static Header - rew", "rew",
                    fontScript, 1060, v.inkRgb, 2740, 1385, 0, 2060
                );
                createCenteredTextCenterY(
                    doc, grpHdr, "Static Header - C", "C",
                    fontScript, 1520, v.inkRgb, 1715, 1140, 0, 820
                );
                var lyrCruise = createCenteredTextCenterY(
                    doc, grpHdr, "Static Header - CRUISE", "CRUISE",
                    fontCruise, 495, v.gold, 2860, 775, 15, 1980
                );
                applyPerCharColors(doc, lyrCruise, "CRUISE", fontCruise, lyrCruise.textItem.size.as("pt"), [v.gold, v.teal, v.coral, v.gold, v.teal, v.coral]);
                applyOutsideStroke(doc, lyrCruise, v.strokeRgb, 18);

                // Clean up default empty layer
                try { defaultEmptyLayer.remove(); } catch (eRem) {}

                // Top-level order: BACK (ON) -> FRONT (OFF)
                if (grpBack !== doc.layers[0]) {
                    grpBack.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
                }
                grpBack.visible = true;
                grpFront.visible = false;

                doc.activeLayer = grpText.layers[0];

                // Save production PSD
                var psdFile = new File(OUT_ROOT.fsName + "/" + v.name + ".psd");
                POD_PS.savePsd(doc, psdFile);
                logMsg("  SAVED PSD: " + psdFile.fsName);

                // Export temporary transparent PNG check (BACK)
                saveTransparentCheckPng(doc, new File(OUT_ROOT.fsName + "/" + v.tmpPng));

                // Export lightweight QA previews on shirt fabric tones
                savePreviewOnFabric(doc, new File(PREVIEWS_DIR.fsName + "/" + v.name.toLowerCase() + "_back_preview.jpg"), v.fabricRgb, v.name + " BACK");

                grpBack.visible = false;
                grpFront.visible = true;
                savePreviewOnFabric(doc, new File(PREVIEWS_DIR.fsName + "/" + v.name.toLowerCase() + "_front_preview.jpg"), v.fabricRgb, v.name + " FRONT");

                grpFront.visible = false;
                grpBack.visible = true;
            } finally {
                doc.close(SaveOptions.DONOTSAVECHANGES);
            }
        }
        logMsg("ALL_DONE_OK");
    } catch (err) {
        logMsg("ERROR: " + err.message + " (line " + err.line + ")");
    } finally {
        flushLog();
        app.preferences.rulerUnits = oldRuler;
        app.preferences.typeUnits = oldType;
        app.displayDialogs = oldDialog;
    }
}());
