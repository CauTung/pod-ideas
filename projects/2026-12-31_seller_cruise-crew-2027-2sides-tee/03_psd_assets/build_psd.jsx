#include "../../../plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/ps_common_es3.jsxinc"

/*
 * Auto-PSD Builder — Cruise Crew 2027 (Concept 02: Vintage Coastal Porthole Emblem)
 * Canvas:   4500 x 5100 px @ 300 DPI, RGB 8-bit, Transparent Background
 * Outputs:  04_psd_output/Light.psd (Light Shirts)
 *           04_psd_output/Dark.psd  (Dark Shirts)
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
    var OUT_ROOT = POD_PS.resolveOutputFolder(SCRIPT_DIR, "../04_psd_output");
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

    function applySolidOffsetShadow(doc, layer, rgb, angleDeg, distPx) {
        doc.activeLayer = layer;
        var desc = new ActionDescriptor();
        var ref = new ActionReference();
        ref.putProperty(cTID("Prpr"), cTID("Lefx"));
        ref.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
        desc.putReference(cTID("null"), ref);

        var fx = new ActionDescriptor();
        fx.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100.0);

        var sh = new ActionDescriptor();
        sh.putBoolean(cTID("enab"), true);
        sh.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Nrml"));
        sh.putObject(cTID("Clr "), cTID("RGBC"), POD_PS.makeRgbDesc(rgb[0], rgb[1], rgb[2]));
        sh.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100.0);
        sh.putBoolean(cTID("uglg"), false);
        sh.putUnitDouble(cTID("lagl"), cTID("#Ang"), angleDeg);
        sh.putUnitDouble(cTID("Dstn"), cTID("#Pxl"), distPx);
        sh.putUnitDouble(cTID("Ckmt"), cTID("#Pxl"), 0.0);
        sh.putUnitDouble(cTID("blur"), cTID("#Pxl"), 0.0);
        sh.putUnitDouble(cTID("Nose"), cTID("#Prc"), 0.0);
        sh.putBoolean(cTID("AntA"), true);

        fx.putObject(cTID("DrSh"), cTID("DrSh"), sh);
        desc.putObject(cTID("T   "), cTID("Lefx"), fx);
        executeAction(cTID("setd"), desc, DialogModes.NO);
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

    function savePreviewOnFabric(doc, fileObj, fabricRgb, label) {
        var bg = doc.artLayers.add();
        bg.name = "_TMP_FABRIC_BG";
        bg.move(doc.layers[doc.layers.length - 1], ElementPlacement.PLACEAFTER);
        doc.activeLayer = bg;
        doc.selection.selectAll();
        doc.selection.fill(POD_PS.makeSolidColor(fabricRgb[0], fabricRgb[1], fabricRgb[2]));
        doc.selection.deselect();
        try {
            // Downscale temporary duplicate for crisp lightweight web preview JPG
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
        var fontDisplay = POD_PS.resolveFont(fontMap, ["Montserrat-Black", "Montserrat-ExtraBold", "Oswald-Bold", "Arial-Black"]);
        var fontHeavy = POD_PS.resolveFont(fontMap, ["Montserrat-ExtraBold", "Montserrat-Bold", "Arial-BoldMT"]);
        var fontScript = POD_PS.resolveFont(fontMap, ["Pacifico-Regular", "DancingScript-Bold", "Satisfy-Regular", "BrushScriptMT"]);

        logMsg("Resolved fonts:");
        logMsg("  Display (Header/Quote): " + fontDisplay);
        logMsg("  Heavy (EST./2027):      " + fontHeavy);
        logMsg("  Script (Front Name):    " + fontScript);

        var VARIANTS = [
            {
                name: "Light",
                fabricRgb: [247, 247, 245],
                backFrame: "back_porthole_frame_light.png",
                frontFrame: "front_helm_frame_light.png",
                headerRgb: [24, 36, 56],       // deep coastal navy
                headerShadowRgb: [232, 106, 66], // coral offset drop shadow
                ribbonTextRgb: [24, 36, 56],   // navy inside cream ribbons
                line1Rgb: [46, 154, 146],      // crisp ocean teal readable on white
                line2Rgb: [24, 36, 56],        // deep navy
                line3Rgb: [232, 106, 66],      // retro sunset coral
                line3StrokeRgb: [24, 36, 56],  // navy outline
                frontNameRgb: [24, 36, 56],    // deep navy
                tmpPng: "_tmp_light_back.png"
            },
            {
                name: "Dark",
                fabricRgb: [23, 29, 40],
                backFrame: "back_porthole_frame_dark.png",
                frontFrame: "front_helm_frame_dark.png",
                headerRgb: [245, 243, 236],    // warm bone-white
                headerShadowRgb: [238, 117, 77], // luminous coral offset drop shadow
                ribbonTextRgb: [24, 36, 56],   // navy inside bone-white ribbons
                line1Rgb: [89, 207, 196],      // bright coastal aqua
                line2Rgb: [245, 243, 236],     // warm bone-white
                line3Rgb: [238, 117, 77],      // luminous sunset coral
                line3StrokeRgb: [245, 243, 236], // bone-white outline
                frontNameRgb: [245, 243, 236], // warm bone-white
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
                // Remove default empty Layer 1 only after creating groups
                var defaultEmptyLayer = doc.layers[0];

                // ---------------- GROUP: FRONT (left chest pocket print) ----------------
                var grpFront = doc.layerSets.add();
                grpFront.name = "FRONT";

                POD_PS.placePngAt(
                    doc, grpFront,
                    new File(ASSETS_DIR.fsName + "/front_wave_scene.png"),
                    "Front_Wave_Scene",
                    2865, 705, true
                );
                POD_PS.placePngAt(
                    doc, grpFront,
                    new File(ASSETS_DIR.fsName + "/" + v.frontFrame),
                    "Front_Helm_Frame",
                    2620, 460, true
                );
                createCenteredTextCenterY(
                    doc, grpFront, "Custom Name (Front)", "Name",
                    fontScript, 260, v.frontNameRgb, 3220, 1790, 0, 1060
                );
                grpFront.visible = false;

                // ---------------- GROUP: BACK (full-back porthole emblem) ----------------
                var grpBack = doc.layerSets.add();
                grpBack.name = "BACK";

                POD_PS.placePngAt(
                    doc, grpBack,
                    new File(ASSETS_DIR.fsName + "/back_porthole_scene.png"),
                    "Back_Porthole_Scene",
                    1350, 1210, true
                );
                POD_PS.placePngAt(
                    doc, grpBack,
                    new File(ASSETS_DIR.fsName + "/" + v.backFrame),
                    "Back_Porthole_Frame_And_Ribbons",
                    470, 990, true
                );

                var grpText = grpBack.layerSets.add();
                grpText.name = "Text";
                grpText.move(grpBack.layers[0], ElementPlacement.PLACEBEFORE);

                // Custom Quote subgroup (3 crisp display lines)
                var grpQuote = grpText.layerSets.add();
                grpQuote.name = "Custom Quote";
                var lyrL3 = createCenteredTextCenterY(
                    doc, grpQuote, "Custom Text Line 3", "A SHIP",
                    fontDisplay, 600, v.line3Rgb, 2250, 4445, 20, 3450
                );
                applyOutsideStroke(doc, lyrL3, v.line3StrokeRgb, 18);

                createCenteredTextCenterY(
                    doc, grpQuote, "Custom Text Line 2", "WE DON\u2019T GIVE",
                    fontDisplay, 305, v.line2Rgb, 2250, 3925, 10, 3450
                );
                createCenteredTextCenterY(
                    doc, grpQuote, "Custom Text Line 1", "THIS WEEK",
                    fontDisplay, 330, v.line1Rgb, 2250, 3555, 20, 3150
                );

                // Year & EST. dead-center inside side ribbons (left x=871, right x=3629, y=2110)
                createCenteredTextCenterY(
                    doc, grpText, "Custom Year", "2027",
                    fontHeavy, 106, v.ribbonTextRgb, 3629, 2110, 20, 400
                );
                createCenteredTextCenterY(
                    doc, grpText, "Static Label - EST", "EST.",
                    fontHeavy, 106, v.ribbonTextRgb, 871, 2110, 20, 400
                );

                // Arched "CRUISE CREW" hugging top rim of circular porthole (center 2250, 910)
                var lyrHeader = createCenteredTextCenterY(
                    doc, grpText, "Static Header - CRUISE CREW", "CRUISE CREW",
                    fontDisplay, 400, v.headerRgb, 2250, 920, 15, 3400
                );
                POD_PS.applyTextArcWarp(doc, lyrHeader, 36, 0, 2250, 880);
                applySolidOffsetShadow(doc, lyrHeader, v.headerShadowRgb, 135, 20);

                // Remove default empty initial layer cleanly
                try { defaultEmptyLayer.remove(); } catch (eRem) {}

                // Keep top-level order strictly BACK (ON) then FRONT (OFF)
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

                // Export temporary transparent PNG check (BACK) in 04_psd_output/ (gitignored)
                saveTransparentCheckPng(doc, new File(OUT_ROOT.fsName + "/" + v.tmpPng));

                // Export lightweight QA previews on shirt fabric tones
                savePreviewOnFabric(doc, new File(PREVIEWS_DIR.fsName + "/" + v.name.toLowerCase() + "_back_preview.jpg"), v.fabricRgb, v.name + " BACK");

                grpBack.visible = false;
                grpFront.visible = true;
                savePreviewOnFabric(doc, new File(PREVIEWS_DIR.fsName + "/" + v.name.toLowerCase() + "_front_preview.jpg"), v.fabricRgb, v.name + " FRONT");

                // Restore default visibility before closing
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
