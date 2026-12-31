#include "../../../plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/ps_common_es3.jsxinc"

/*
 * Auto-PSD Builder — Acrylic Wedding Photo Keychain (2 Approved Designs)
 * Template: D:\Con Qua\1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd (1200x2400 @ 300 DPI)
 * Output 1: 04_psd_output/01_clone_polaroid_heart/01_Polaroid_Heart_Flourish_Clear.psd
 * Output 2: 04_psd_output/02_safe_remix_arch_editorial/02_Arch_Editorial_Clear.psd
 * Pure ES3 ASCII — safe for Vietnamese paths on Windows.
 */
(function () {
    var TEMPLATE_PATH = "D:/Con Qu\u1EA1/1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd";
    var SCRIPT_DIR = new File($.fileName).parent;
    var PROJ_ROOT = SCRIPT_DIR.parent;
    var ASSETS_DIR = new Folder(SCRIPT_DIR.fsName + "/assets");
    var PREVIEWS_DIR = new Folder(SCRIPT_DIR.fsName + "/previews");
    var OUT_ROOT = POD_PS.resolveOutputFolder(SCRIPT_DIR, "../04_psd_output");
    if (!PREVIEWS_DIR.exists) { PREVIEWS_DIR.create(); }

    var LOG_FILE = new File(OUT_ROOT.fsName + "/build_psd.log");
    var LOG_LINES = [];
    function logMsg(msg) { LOG_LINES.push(msg); }
    function flushLog() { POD_PS.writeUtf8File(LOG_FILE, LOG_LINES.join("\r\n") + "\r\n"); }

    function findTopLayerSet(doc, exactName) {
        var i;
        for (i = 0; i < doc.layerSets.length; i += 1) {
            if (doc.layerSets[i].name === exactName) {
                return doc.layerSets[i];
            }
        }
        return null;
    }

    function placePngTopLevel(doc, fileObj, layerName, visible) {
        if (!fileObj.exists) {
            throw new Error("Missing PNG asset: " + fileObj.fsName);
        }
        var srcDoc = app.open(fileObj);
        try {
            if (srcDoc.mode !== DocumentMode.RGB) {
                srcDoc.changeMode(ChangeMode.RGB);
            }
            if (srcDoc.activeLayer.isBackgroundLayer) {
                srcDoc.activeLayer.isBackgroundLayer = false;
            }
            var dup = srcDoc.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
            app.activeDocument = doc;
            dup.name = layerName;
            dup.visible = (visible !== false);
            return dup;
        } finally {
            srcDoc.close(SaveOptions.DONOTSAVECHANGES);
        }
    }

    function createCenteredTextCenterY(doc, group, layerName, textStr, fontPS, sizePx, dpi, rgb, centerX, centerY, tracking, maxWidthPx) {
        var lyr = doc.artLayers.add();
        lyr.kind = LayerKind.TEXT;
        lyr.name = layerName;
        POD_PS.moveToGroup(lyr, group, true);

        var ti = lyr.textItem;
        ti.kind = TextType.POINTTEXT;
        ti.font = fontPS;
        ti.size = POD_PS.pxToPt(sizePx, dpi);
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

    function saveCompositePreviewOnStone(doc, fileObj, stoneRgb, keyHint) {
        var bg = doc.artLayers.add();
        bg.name = "_TMP_STONE_BG";
        bg.move(doc.layers[doc.layers.length - 1], ElementPlacement.PLACEAFTER);
        doc.activeLayer = bg;
        doc.selection.selectAll();
        doc.selection.fill(POD_PS.makeSolidColor(stoneRgb[0], stoneRgb[1], stoneRgb[2]));
        doc.selection.deselect();
        try {
            var jpgOpts = new JPEGSaveOptions();
            jpgOpts.quality = 9;
            jpgOpts.embedColorProfile = true;
            jpgOpts.formatOptions = FormatOptions.STANDARDBASELINE;
            doc.saveAs(fileObj, jpgOpts, true, Extension.LOWERCASE);
        } finally {
            bg.remove();
        }
        logMsg("  Saved preview (" + keyHint + "): " + fileObj.name);
    }

    var oldRuler = app.preferences.rulerUnits;
    var oldType = app.preferences.typeUnits;
    var oldDialog = app.displayDialogs;

    try {
        app.preferences.rulerUnits = Units.PIXELS;
        app.preferences.typeUnits = TypeUnits.POINTS;
        app.displayDialogs = DialogModes.NO;

        var fontMap = POD_PS.buildFontMap();
        var fontScript = POD_PS.resolveFont(fontMap, ["DancingScript-Bold", "Pacifico-Regular", "Satisfy-Regular", "Allura-Regular", "BrushScriptMT"]);
        var fontSerifItalic = POD_PS.resolveFont(fontMap, ["Georgia-Italic", "AppleGaramond-Italic", "Georgia-BoldItalic", "TimesNewRomanPS-ItalicMT"]);
        var fontDateSans = POD_PS.resolveFont(fontMap, ["Montserrat-Medium", "CenturyGothic", "Calibri", "ArialMT"]);

        logMsg("Resolved fonts:");
        logMsg("  Script (Design 01):      " + fontScript);
        logMsg("  Italic Serif (Design 02):" + fontSerifItalic);
        logMsg("  Tracked Sans (Design 02):" + fontDateSans);

        var tplFile = new File(TEMPLATE_PATH);
        if (!tplFile.exists) {
            throw new Error("Factory template not found: " + tplFile.fsName);
        }

        var DESIGNS = [
            {
                id: "01",
                skuDir: "01_clone_polaroid_heart",
                psdName: "01_Polaroid_Heart_Flourish_Clear.psd",
                prefix: "01_clone",
                photoMask: "photo_1_polaroid_mask.png",
                samplePhoto: "sample_photo_01.png",
                artLayerName: "Heart_Flourish_Line",
                artPng: "heart_flourish_line.png",
                stoneRgb: [242, 240, 236],
                texts: [
                    { name: "Name 2 (Right)", str: "Jason", font: fontScript, size: 78, rgb: [26, 26, 29], cx: 760, cy: 2226, trk: 0, maxW: 225 },
                    { name: "Name 1 (Left)",  str: "Grace", font: fontScript, size: 78, rgb: [26, 26, 29], cx: 438, cy: 2142, trk: 0, maxW: 225 }
                ]
            },
            {
                id: "02",
                skuDir: "02_safe_remix_arch_editorial",
                psdName: "02_Arch_Editorial_Clear.psd",
                prefix: "02_safe_remix",
                photoMask: "photo_2_arch_mask.png",
                samplePhoto: "sample_photo_02.png",
                artLayerName: "Divider_Heart_Rule",
                artPng: "divider_heart_rule.png",
                stoneRgb: [234, 229, 220],
                texts: [
                    { name: "Custom Date",  str: "JUNE 14, 2026", font: fontDateSans,    size: 30, rgb: [25, 25, 29], cx: 600, cy: 2258, trk: 140, maxW: 480 },
                    { name: "Couple Names", str: "Grace & Jason", font: fontSerifItalic, size: 66, rgb: [25, 25, 29], cx: 600, cy: 2124, trk: 0,   maxW: 530 }
                ]
            }
        ];

        var dIdx;
        for (dIdx = 0; dIdx < DESIGNS.length; dIdx += 1) {
            var cfg = DESIGNS[dIdx];
            var skuFolder = new Folder(OUT_ROOT.fsName + "/" + cfg.skuDir);
            if (!skuFolder.exists) { skuFolder.create(); }

            logMsg("=== Building " + cfg.psdName + " ===");
            var doc = app.open(tplFile);
            try {
                var dpi = doc.resolution;
                logMsg("  Opened template: " + doc.width.as("px") + "x" + doc.height.as("px") + " @ " + dpi + " DPI");

                // 1. Hide Group-Temp (keep factory guideline intact)
                var grpTemp = findTopLayerSet(doc, "Group-Temp");
                if (grpTemp) { grpTemp.visible = false; }

                // 2. Top-half pure black FILE CUT
                var lyrCut = placePngTopLevel(
                    doc,
                    new File(ASSETS_DIR.fsName + "/file_cut_solid_black.png"),
                    "FILE CUT (kh\u00f4ng c\u1ea7n s\u1eeda)",
                    true
                );

                // 3. Bottom-half FILE DESIGN group
                var grpDesign = doc.layerSets.add();
                grpDesign.name = "FILE DESIGN";

                // 3a. Clear acrylic preview guide (hidden by default for UV transparent print!)
                var lyrBody = POD_PS.placePngExact(
                    doc,
                    grpDesign,
                    new File(ASSETS_DIR.fsName + "/body_clear_preview.png"),
                    "Keychain_Base_Body",
                    false
                );

                // 3b. Khung Anh (ORIGINAL_CLIP group with clipped sample photo)
                var grpPhoto = grpDesign.layerSets.add();
                grpPhoto.name = "Khung \u1ea2nh";
                grpPhoto.move(lyrBody, ElementPlacement.PLACEBEFORE);

                var lyrMask = POD_PS.placePngExact(
                    doc,
                    grpPhoto,
                    new File(ASSETS_DIR.fsName + "/" + cfg.photoMask),
                    "PHOTO_1_MASK",
                    true
                );
                var lyrPhoto = POD_PS.placePngExact(
                    doc,
                    grpPhoto,
                    new File(ASSETS_DIR.fsName + "/" + cfg.samplePhoto),
                    "PHOTO_1_IMAGE",
                    true
                );
                POD_PS.clipLayerToBelow(doc, lyrPhoto);
                logMsg("  PHOTO_1_IMAGE clipped=" + lyrPhoto.grouped);

                // 3c. Adjustment Layer Black & White clipped directly to [Group] Khung Anh (FR-184)
                var lyrBW = POD_PS.addBlackAndWhiteAdjustmentClipped(doc, grpPhoto, "Black & White", false);
                logMsg("  Black & White clipped=" + lyrBW.grouped + " vis=" + lyrBW.visible);

                // 3d. Parametric vector flourish / divider rule (4x supersampled)
                var lyrArt = POD_PS.placePngExact(
                    doc,
                    grpDesign,
                    new File(ASSETS_DIR.fsName + "/" + cfg.artPng),
                    cfg.artLayerName,
                    true
                );
                lyrArt.move(lyrBW, ElementPlacement.PLACEBEFORE);

                // 3e. Live Text group
                var grpText = grpDesign.layerSets.add();
                grpText.name = "Text";
                grpText.move(lyrArt, ElementPlacement.PLACEBEFORE);

                var tIdx;
                for (tIdx = 0; tIdx < cfg.texts.length; tIdx += 1) {
                    var tx = cfg.texts[tIdx];
                    createCenteredTextCenterY(
                        doc, grpText, tx.name, tx.str, tx.font,
                        tx.size, dpi, tx.rgb, tx.cx, tx.cy, tx.trk, tx.maxW
                    );
                }

                // Final top-level order: FILE CUT -> FILE DESIGN -> Group-Temp (hidden)
                if (lyrCut !== doc.layers[0]) {
                    lyrCut.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
                }
                if (grpDesign !== lyrCut) {
                    grpDesign.move(lyrCut, ElementPlacement.PLACEAFTER);
                }
                if (grpTemp) {
                    var lastTop = doc.layers[doc.layers.length - 1];
                    if (grpTemp !== lastTop) {
                        grpTemp.move(lastTop, ElementPlacement.PLACEAFTER);
                    }
                    grpTemp.visible = false;
                }

                doc.activeLayer = grpText.layers[0];

                // Save production PSD
                var psdFile = new File(skuFolder.fsName + "/" + cfg.psdName);
                POD_PS.savePsd(doc, psdFile);
                logMsg("  SAVED PSD: " + psdFile.fsName);

                // Export transparent print-ready PNG (1200x2400)
                var printPng = new File(PREVIEWS_DIR.fsName + "/" + cfg.prefix + "_print.png");
                POD_PS.savePng(doc, printPng);
                logMsg("  SAVED PRINT PNG: " + printPng.name);

                // Export visual QA previews on stone with Clear Acrylic guide ON
                lyrBody.visible = true;
                saveCompositePreviewOnStone(doc, new File(PREVIEWS_DIR.fsName + "/" + cfg.prefix + "_preview.jpg"), cfg.stoneRgb, cfg.prefix + " Color");

                lyrBW.visible = true;
                saveCompositePreviewOnStone(doc, new File(PREVIEWS_DIR.fsName + "/" + cfg.prefix + "_bw_proof.jpg"), cfg.stoneRgb, cfg.prefix + " B&W");
                lyrBW.visible = false;
                lyrBody.visible = false;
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
