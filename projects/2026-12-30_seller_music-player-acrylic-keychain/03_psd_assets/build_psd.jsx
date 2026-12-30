/*
 * Auto-PSD Builder -- Music Player Clear Acrylic Keychain (Square & Vinyl Disc x Black/White Ink)
 * Template: D:\Con Qua\1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd (1200x2400 @ 300 DPI)
 * Outputs:  bg1_Square_Black.psd, bg2_Square_White.psd, bg3_Vinyl_Black.psd, bg4_Vinyl_White.psd
 *           (identical structural_sig across all 4 PSDs; NO Spotify code!)
 * Uses shared plugin library `POD_PS` (ps_common_es3.jsxinc v2.1.0). Pure ES3 ASCII.
 */
#include "../../../plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/ps_common_es3.jsxinc"

(function () {
    var TEMPLATE_PATH = "D:/Con Qu\u1EA1/1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd";
    var SCRIPT_FOLDER = new File($.fileName).parent;
    var PROJ_ROOT = SCRIPT_FOLDER.parent.fsName.replace(/\\/g, "/");
    var ASSETS_DIR = PROJ_ROOT + "/03_psd_assets/assets";
    var PREVIEWS_DIR = PROJ_ROOT + "/03_psd_assets/previews";
    var OUT_FOLDER = POD_PS.resolveOutputFolder(SCRIPT_FOLDER, "../04_psd_output");
    var OUT_DIR = OUT_FOLDER.fsName.replace(/\\/g, "/");

    var LOG_FILE = new File(OUT_DIR + "/build_psd.log");
    var LOG_LINES = [];

    function logMsg(msg) {
        LOG_LINES.push(msg);
    }

    function flushLog() {
        POD_PS.writeUtf8File(LOG_FILE, LOG_LINES.join("\r\n") + "\r\n");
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

    function findTopLayerSet(doc, exactName) {
        var i;
        for (i = 0; i < doc.layerSets.length; i += 1) {
            if (doc.layerSets[i].name === exactName) {
                return doc.layerSets[i];
            }
        }
        return null;
    }

    function createLeftTextCenteredY(doc, group, layerName, textStr, fontPS, sizePx, dpi, rgb, leftX, centerY, tracking, maxWidthPx) {
        var topApprox = centerY - sizePx * 0.5;
        var lyr = POD_PS.createLeftText(
            doc, group, layerName, textStr, fontPS, sizePx, tracking,
            leftX, topApprox, rgb, null, true, dpi
        );
        if (maxWidthPx && maxWidthPx > 0) {
            POD_PS.autoFitTextWidth(lyr, sizePx, leftX, topApprox, maxWidthPx, "left", dpi);
        }
        var b = lyr.bounds;
        var curLeft = b[0].as("px");
        var curCy = (b[1].as("px") + b[3].as("px")) / 2.0;
        lyr.translate(UnitValue(leftX - curLeft, "px"), UnitValue(centerY - curCy, "px"));
        return lyr;
    }

    function saveTransparentPng(doc, fileObj) {
        var opts = new ExportOptionsSaveForWeb();
        opts.format = SaveDocumentType.PNG;
        opts.PNG8 = false;
        opts.transparency = true;
        opts.interlaced = false;
        opts.quality = 100;
        doc.exportDocument(fileObj, ExportType.SAVEFORWEB, opts);
    }

    function saveQaJpgOnStone(doc, fileObj, stoneRgb, keyHint) {
        var bg = doc.artLayers.add();
        bg.name = "_TMP_STONE_BG";
        bg.move(doc.layers[doc.layers.length - 1], ElementPlacement.PLACEAFTER);
        doc.activeLayer = bg;
        doc.selection.selectAll();
        doc.selection.fill(POD_PS.makeSolidColor(stoneRgb[0], stoneRgb[1], stoneRgb[2]));
        doc.selection.deselect();
        try {
            POD_PS.saveJpg(doc, fileObj, 9);
        } finally {
            bg.remove();
        }
        logMsg("  Saved QA preview (" + keyHint + "): " + fileObj.name);
    }

    var VARIANTS = [
        {
            name: "bg1_Square_Black",
            maskPng: "photo_mask_square.png",
            uiPng: "music_player_ui_black.png",
            vinylVisible: false,
            photoBox: 580,
            inkRgb: [22, 22, 26],
            qaStoneRgb: [223, 219, 211]
        },
        {
            name: "bg2_Square_White",
            maskPng: "photo_mask_square.png",
            uiPng: "music_player_ui_white.png",
            vinylVisible: false,
            photoBox: 580,
            inkRgb: [248, 248, 246],
            qaStoneRgb: [58, 61, 66]
        },
        {
            name: "bg3_Vinyl_Black",
            maskPng: "photo_mask_vinyl.png",
            uiPng: "music_player_ui_black.png",
            vinylVisible: true,
            photoBox: 310,
            inkRgb: [22, 22, 26],
            qaStoneRgb: [223, 219, 211]
        },
        {
            name: "bg4_Vinyl_White",
            maskPng: "photo_mask_vinyl.png",
            uiPng: "music_player_ui_white.png",
            vinylVisible: true,
            photoBox: 310,
            inkRgb: [248, 248, 246],
            qaStoneRgb: [58, 61, 66]
        }
    ];

    var oldRuler = app.preferences.rulerUnits;
    var oldType = app.preferences.typeUnits;
    var oldDialog = app.displayDialogs;

    try {
        app.preferences.rulerUnits = Units.PIXELS;
        app.preferences.typeUnits = TypeUnits.POINTS;
        app.displayDialogs = DialogModes.NO;

        var fontMap = POD_PS.buildFontMap();
        var fontTitle = POD_PS.resolveFont(fontMap, ["SegoeUI-Bold", "Montserrat-Bold", "Calibri-Bold", "Arial-BoldMT"]);
        var fontSub = POD_PS.resolveFont(fontMap, ["SegoeUI", "Montserrat-Regular", "Calibri", "ArialMT"]);

        logMsg("Using POD_PS (ps_common_es3.jsxinc v2.1.0)");
        logMsg("Resolved fonts:");
        logMsg("  Song Title:  " + fontTitle);
        logMsg("  Custom Text: " + fontSub);

        var tplFile = new File(TEMPLATE_PATH);
        if (!tplFile.exists) {
            throw new Error("Factory template not found: " + tplFile.fsName);
        }

        var vIdx;
        for (vIdx = 0; vIdx < VARIANTS.length; vIdx += 1) {
            var v = VARIANTS[vIdx];
            logMsg("=== Building " + v.name + ".psd ===");
            var doc = app.open(tplFile);
            try {
                var dpi = doc.resolution;
                logMsg("  Opened template: " + doc.width.as("px") + "x" + doc.height.as("px") + " @ " + dpi + " DPI");

                // 1. Hide Group-Temp (factory guides preserved)
                var grpTemp = findTopLayerSet(doc, "Group-Temp");
                if (grpTemp) {
                    grpTemp.visible = false;
                }

                // 2. Top-half solid pure black FILE CUT
                var lyrCut = placePngTopLevel(
                    doc,
                    new File(ASSETS_DIR + "/file_cut_solid_black.png"),
                    "FILE CUT (kh\u00f4ng c\u1ea7n s\u1eeda)",
                    true
                );

                // 3. Bottom-half FILE DESIGN group
                var grpDesign = doc.layerSets.add();
                grpDesign.name = "FILE DESIGN";

                // 3a. Frosted clear acrylic preview helper (OFF by default so print PNG is 100% transparent)
                var lyrClearPrev = POD_PS.placePngExact(
                    doc,
                    grpDesign,
                    new File(ASSETS_DIR + "/body_clear_preview.png"),
                    "Clear_Acrylic_Preview",
                    false
                );

                // 3b. Khung Anh (ORIGINAL_CLIP group with clipped sample photo + CLIPPED B&W adjustment FR-184)
                var grpPhoto = grpDesign.layerSets.add();
                grpPhoto.name = "Khung \u1ea2nh";
                grpPhoto.move(lyrClearPrev, ElementPlacement.PLACEBEFORE);

                POD_PS.placePngExact(
                    doc,
                    grpPhoto,
                    new File(ASSETS_DIR + "/" + v.maskPng),
                    "PHOTO_1_MASK",
                    true
                );
                var halfBox = v.photoBox / 2.0;
                var lyrPhoto = POD_PS.placePhotoCoverInBox(
                    doc,
                    grpPhoto,
                    new File(ASSETS_DIR + "/sample_couple_photo.png"),
                    "PHOTO_1_IMAGE",
                    600 - halfBox,
                    1688 - halfBox,
                    600 + halfBox,
                    1688 + halfBox,
                    true,
                    0,
                    dpi
                );

                // Clip Black & White directly onto PHOTO_1_IMAGE inside Khung Anh (single clip call -> grouped=true!)
                var lyrBW = POD_PS.addBlackAndWhiteAdjustmentClipped(doc, lyrPhoto, "Black & White", false);
                logMsg("  Black & White clipped=" + lyrBW.grouped + " vis=" + lyrBW.visible);

                // 3c. Vinyl Disc Ring placed ABOVE Khung Anh so its inner lip covers the +3px bleed cleanly
                var lyrVinyl = POD_PS.placePngExact(
                    doc,
                    grpDesign,
                    new File(ASSETS_DIR + "/vinyl_disc_ring.png"),
                    "Vinyl_Disc_Ring",
                    v.vinylVisible
                );
                lyrVinyl.move(grpPhoto, ElementPlacement.PLACEBEFORE);

                // 3d. Safe-generic Music Player UI (NO Spotify code!)
                var lyrUI = POD_PS.placePngExact(
                    doc,
                    grpDesign,
                    new File(ASSETS_DIR + "/" + v.uiPng),
                    "Music_Player_UI",
                    true
                );
                lyrUI.move(lyrVinyl, ElementPlacement.PLACEBEFORE);

                // 3e. Live Text group
                var grpText = grpDesign.layerSets.add();
                grpText.name = "Text";
                grpText.move(lyrUI, ElementPlacement.PLACEBEFORE);

                createLeftTextCenteredY(doc, grpText, "Custom Text", "May & Andrew", fontSub, 30, dpi, v.inkRgb, 318, 2086, 15, 495);
                var lyrSong = createLeftTextCenteredY(doc, grpText, "Custom Song Name", "Our First Valentine", fontTitle, 44, dpi, v.inkRgb, 318, 2032, 0, 520);

                // Top-level stacking: FILE CUT top, FILE DESIGN middle, Group-Temp bottom (hidden)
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

                doc.activeLayer = lyrSong;

                // Save production PSD via POD_PS.savePsd
                var psdFile = new File(OUT_DIR + "/" + v.name + ".psd");
                POD_PS.savePsd(doc, psdFile);
                logMsg("  SAVED PSD: " + psdFile.fsName);

                // Export transparent print-ready PNG (Clear_Acrylic_Preview is OFF)
                var printPng = new File(PREVIEWS_DIR + "/" + v.name + "_print.png");
                saveTransparentPng(doc, printPng);
                logMsg("  SAVED PRINT PNG: " + printPng.name);

                // Export QA JPG on matched stone surface (with subtle frosted preview enabled temporarily)
                lyrClearPrev.visible = true;
                saveQaJpgOnStone(doc, new File(PREVIEWS_DIR + "/" + v.name + "_qa.jpg"), v.qaStoneRgb, v.name);
                lyrClearPrev.visible = false;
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
