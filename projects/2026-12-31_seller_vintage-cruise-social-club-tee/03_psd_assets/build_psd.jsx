/*
 * Auto-PSD Builder — Vintage 1-Color Cruise Social Club Tee (9 Comfort Colors Editions)
 * Canvas: 4500 x 5100 px @ 300 DPI, RGB 8-bit, Transparent Background
 * Fonts: AppleGaramond-Bold (tall flared vintage serif, lining figures) + BallantinesScriptEFBold (sweeping calligraphic script)
 * Archetype: 1-sided front-print monochrome tee, 100% Live Photoshop Text, 0 Disney/Mickey IP
 *
 * Strictly pure ES3 ASCII. Uses shared helper library ps_common_es3.jsxinc.
 */

#target photoshop
#include "../../../plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/ps_common_es3.jsxinc"

(function () {
    var SCRIPT_FILE = new File($.fileName);
    var SCRIPT_DIR = SCRIPT_FILE.parent;
    var ASSETS_DIR = new Folder(SCRIPT_DIR.fsName + "/assets");
    var PREVIEWS_DIR = new Folder(SCRIPT_DIR.fsName + "/previews");
    if (!PREVIEWS_DIR.exists) { PREVIEWS_DIR.create(); }
    var OUT_DIR = POD_PS.resolveOutputFolder(SCRIPT_DIR, "../04_psd_output");
    var LOG_FILE = new File(SCRIPT_DIR.fsName + "/build_psd.log");
    var SILENT = POD_PS.isSilentRun(SCRIPT_DIR);
    var PATINA_MASK_FILE = new File(ASSETS_DIR.fsName + "/vintage_text_patina_mask.png");

    var DPI = 300;
    var CANVAS_W = 4500;
    var CANVAS_H = 5100;
    var CENTER_X = 2250;

    // Layout constants synced with layout_metrics.json (3600 x 2979 at (450, 920), horizon~3624)
    var ART_X0 = 450;
    var ART_Y0 = 920;
    var WAVES_TOP_Y = 3670;

    // Text geometry matched tightly to Concept 01 (02_concepts/concept_01_polish_master.png)
    var TOP_ARC_SIZE_PX = 560;
    var TOP_ARC_TRACKING = 30;
    var TOP_ARC_MAX_W = 3680;
    var TOP_ARC_BEND = 27;
    var TOP_ARC_CX = CENTER_X;
    var TOP_ARC_CY = 805;

    var EST_YEAR_SIZE_PX = 225;
    var EST_YEAR_TRACKING = 30;
    var EST_LEFT_X = 470;
    var YEAR_RIGHT_X = 4030;
    var EST_YEAR_TOP_Y = 3355;

    var SCRIPT_SIZE_PX = 740;
    var SCRIPT_MAX_W = 3640;
    var SCRIPT_TOP_Y = 3700;

    var FAMILY_SIZE_PX = 230;
    var FAMILY_TRACKING = 65;
    var FAMILY_MAX_W = 2960;
    var FAMILY_TOP_Y = 4340;

    var BOTTOM_OPT_SIZE_PX = 120;
    var BOTTOM_OPT_TRACKING = 85;
    var BOTTOM_OPT_MAX_W = 3200;
    var BOTTOM_OPT_TOP_Y = 4660;

    var COLORWAYS = [
        { id: 1, slug: "Ivory",      label: "Ivory",       inkRgb: [91, 130, 179],  bgRgb: [243, 239, 230] },
        { id: 2, slug: "Pepper",     label: "Pepper",      inkRgb: [232, 205, 164], bgRgb: [59, 58, 59] },
        { id: 3, slug: "Moss",       label: "Moss",        inkRgb: [244, 232, 204], bgRgb: [78, 88, 71] },
        { id: 4, slug: "Chambray",   label: "Chambray",    inkRgb: [43, 70, 104],   bgRgb: [184, 199, 214] },
        { id: 5, slug: "Blossom",    label: "Blossom",     inkRgb: [168, 70, 76],   bgRgb: [232, 198, 200] },
        { id: 6, slug: "BlueSpruce", label: "Blue Spruce", inkRgb: [242, 213, 140], bgRgb: [59, 87, 86] },
        { id: 7, slug: "Mustard",    label: "Mustard",     inkRgb: [90, 56, 32],    bgRgb: [207, 162, 76] },
        { id: 8, slug: "Berry",      label: "Berry",       inkRgb: [246, 207, 211], bgRgb: [110, 52, 70] },
        { id: 9, slug: "White",      label: "White",       inkRgb: [79, 107, 76],   bgRgb: [248, 248, 246] }
    ];

    function pad2(n) {
        return (n < 10) ? ("0" + n) : String(n);
    }

    function addSwatchBackground(doc, rgb) {
        var bg = doc.artLayers.add();
        bg.name = "_TMP_PREVIEW_BG";
        bg.move(doc.layers[doc.layers.length - 1], ElementPlacement.PLACEAFTER);
        doc.activeLayer = bg;
        doc.selection.selectAll();
        doc.selection.fill(POD_PS.makeSolidColor(rgb[0], rgb[1], rgb[2]));
        doc.selection.deselect();
        return bg;
    }

    function applyTypeScaleAndBold(lyr, vScale, hScale, fauxBold) {
        var ti = lyr.textItem;
        if (vScale !== undefined) {
            try { ti.verticalScale = vScale; } catch (e1) {}
        }
        if (hScale !== undefined) {
            try { ti.horizontalScale = hScale; } catch (e2) {}
        }
        if (fauxBold === true) {
            try { ti.fauxBold = true; } catch (e3) {}
        }
    }

    function centerLayerHorizAndTopY(lyr, centerX, topY) {
        var b = lyr.bounds;
        var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
        var curTop = b[1].as("px");
        lyr.translate(UnitValue(centerX - curCx, "px"), UnitValue(topY - curTop, "px"));
    }

    var logLines = [];
    var oldDialogs = app.displayDialogs;
    var oldRuler = app.preferences.rulerUnits;
    var oldType = app.preferences.typeUnits;
    app.displayDialogs = DialogModes.NO;
    app.preferences.rulerUnits = Units.PIXELS;
    app.preferences.typeUnits = TypeUnits.POINTS;

    try {
        var fontMap = POD_PS.buildFontMap();
        var serifFont = POD_PS.resolveFont(fontMap, [
            "AppleGaramond-Bold",
            "AGaramondPro-Bold",
            "Calistoga-Regular",
            "WindsorPro-Bold",
            "Georgia-Bold"
        ]);
        var scriptFont = POD_PS.resolveFont(fontMap, [
            "BallantinesScriptEFBold",
            "DancingScript-Bold",
            "GreatVibes-Regular",
            "Allura-Regular"
        ]);
        logLines.push("[INFO] Output folder: " + OUT_DIR.fsName);
        logLines.push("[INFO] Resolved serifFont: " + serifFont);
        logLines.push("[INFO] Resolved scriptFont: " + scriptFont);
        logLines.push("[INFO] Patina mask exists: " + PATINA_MASK_FILE.exists);

        var i, cw, idx, artFile, wavesFile, iconsFile, doc, artGrp, textGrp;
        var wavesLyr, iconsLyr, lyrTop, lyrEst, lyrYear, lyrScript, lyrFamily, lyrBottom;
        var wb, famBounds, famCy, ib, icx, icy, psdFile, tmpPngFile, previewFile;

        for (i = 0; i < COLORWAYS.length; i += 1) {
            cw = COLORWAYS[i];
            idx = pad2(cw.id);
            artFile = new File(ASSETS_DIR.fsName + "/art_" + idx + "_" + cw.slug + ".png");
            wavesFile = new File(ASSETS_DIR.fsName + "/waves_" + idx + "_" + cw.slug + ".png");
            iconsFile = new File(ASSETS_DIR.fsName + "/icons_" + idx + "_" + cw.slug + ".png");

            doc = app.documents.add(
                UnitValue(CANVAS_W, "px"),
                UnitValue(CANVAS_H, "px"),
                DPI,
                "VintageCruise_" + cw.id,
                NewDocumentMode.RGB,
                DocumentFill.TRANSPARENT,
                1.0,
                BitsPerChannelType.EIGHT
            );

            try {
                artGrp = doc.layerSets.add();
                artGrp.name = "Artwork";

                textGrp = doc.layerSets.add();
                textGrp.name = "Text";

                // 1. Place Ocean_Waves_Layer below ship & palms (75% opacity for crisp script legibility)
                wavesLyr = POD_PS.placePngExact(doc, artGrp, wavesFile, "Ocean_Waves_Layer", true);
                wavesLyr.opacity = 75;
                if (doc.artLayers.length > 0 && doc.artLayers[doc.artLayers.length - 1].name === "Layer 1") {
                    doc.artLayers[doc.artLayers.length - 1].remove();
                }
                wb = wavesLyr.bounds;
                wavesLyr.translate(
                    UnitValue(CENTER_X - (wb[0].as("px") + wb[2].as("px")) / 2.0, "px"),
                    UnitValue(WAVES_TOP_Y - wb[1].as("px"), "px")
                );

                // 2. Place text-free vintage cruise illustration above ocean waves
                POD_PS.placePngAt(doc, artGrp, artFile, "Vintage_Cruise_Artwork", ART_X0, ART_Y0, true);

                // 3. Live Editable Text (exact Concept 01 typography & proportions)
                lyrBottom = POD_PS.createCenteredText(
                    doc, textGrp, "Custom Bottom Text", "CUSTOM TEXT",
                    serifFont, BOTTOM_OPT_SIZE_PX, BOTTOM_OPT_TRACKING,
                    CENTER_X, BOTTOM_OPT_TOP_Y, cw.inkRgb, null, false, DPI
                );
                POD_PS.autoFitTextWidth(lyrBottom, BOTTOM_OPT_SIZE_PX, CENTER_X, BOTTOM_OPT_TOP_Y, BOTTOM_OPT_MAX_W, "center", DPI);
                lyrBottom.visible = false;

                lyrFamily = POD_PS.createCenteredText(
                    doc, textGrp, "Custom Family Name", "THE ANDERSON FAMILY",
                    serifFont, FAMILY_SIZE_PX, FAMILY_TRACKING,
                    CENTER_X, FAMILY_TOP_Y, cw.inkRgb, null, true, DPI
                );
                applyTypeScaleAndBold(lyrFamily, 112, 100, true);
                centerLayerHorizAndTopY(lyrFamily, CENTER_X, FAMILY_TOP_Y);
                POD_PS.autoFitTextWidth(lyrFamily, FAMILY_SIZE_PX, CENTER_X, FAMILY_TOP_Y, FAMILY_MAX_W, "center", DPI);

                // Align bolder tight flank star & tilted anchor icons cleanly to family name line
                famBounds = lyrFamily.bounds;
                famCy = (famBounds[1].as("px") + famBounds[3].as("px")) / 2.0;
                iconsLyr = POD_PS.placePngExact(doc, artGrp, iconsFile, "Bottom_Flank_Icons", true);
                ib = iconsLyr.bounds;
                icx = (ib[0].as("px") + ib[2].as("px")) / 2.0;
                icy = (ib[1].as("px") + ib[3].as("px")) / 2.0;
                iconsLyr.translate(UnitValue(CENTER_X - icx, "px"), UnitValue(famCy - icy, "px"));

                lyrScript = POD_PS.createCenteredText(
                    doc, textGrp, "Custom Text (Script)", "Social Club",
                    scriptFont, SCRIPT_SIZE_PX, 0,
                    CENTER_X, SCRIPT_TOP_Y, cw.inkRgb, null, true, DPI
                );
                applyTypeScaleAndBold(lyrScript, 108, 100, false);
                centerLayerHorizAndTopY(lyrScript, CENTER_X, SCRIPT_TOP_Y);
                POD_PS.autoFitTextWidth(lyrScript, SCRIPT_SIZE_PX, CENTER_X, SCRIPT_TOP_Y, SCRIPT_MAX_W, "center", DPI);
                if (PATINA_MASK_FILE.exists) {
                    POD_PS.applyMaskFromPng(doc, lyrScript, PATINA_MASK_FILE);
                }

                lyrYear = POD_PS.createRightText(
                    doc, textGrp, "Custom Year", "2027",
                    serifFont, EST_YEAR_SIZE_PX, EST_YEAR_TRACKING,
                    YEAR_RIGHT_X, EST_YEAR_TOP_Y, cw.inkRgb, null, true, DPI
                );
                applyTypeScaleAndBold(lyrYear, 108, 100, true);
                var yb = lyrYear.bounds;
                lyrYear.translate(UnitValue(YEAR_RIGHT_X - yb[2].as("px"), "px"), UnitValue(EST_YEAR_TOP_Y - yb[1].as("px"), "px"));

                lyrEst = POD_PS.createLeftText(
                    doc, textGrp, "Static EST", "EST.",
                    serifFont, EST_YEAR_SIZE_PX, EST_YEAR_TRACKING,
                    EST_LEFT_X, EST_YEAR_TOP_Y, cw.inkRgb, null, true, DPI
                );
                applyTypeScaleAndBold(lyrEst, 108, 100, true);
                var eb = lyrEst.bounds;
                lyrEst.translate(UnitValue(EST_LEFT_X - eb[0].as("px"), "px"), UnitValue(EST_YEAR_TOP_Y - eb[1].as("px"), "px"));

                lyrTop = POD_PS.createCenteredText(
                    doc, textGrp, "Custom Top Curved Text", "SAIL AWAY",
                    serifFont, TOP_ARC_SIZE_PX, TOP_ARC_TRACKING,
                    CENTER_X, 340, cw.inkRgb, null, true, DPI
                );
                applyTypeScaleAndBold(lyrTop, 132, 92, true);
                centerLayerHorizAndTopY(lyrTop, CENTER_X, 340);
                POD_PS.autoFitTextWidth(lyrTop, TOP_ARC_SIZE_PX, CENTER_X, 340, TOP_ARC_MAX_W, "center", DPI);
                POD_PS.applyTextArcWarp(doc, lyrTop, TOP_ARC_BEND, 0, TOP_ARC_CX, TOP_ARC_CY);
                if (PATINA_MASK_FILE.exists) {
                    POD_PS.applyMaskFromPng(doc, lyrTop, PATINA_MASK_FILE);
                }

                // Save transparent PSD first
                psdFile = new File(OUT_DIR.fsName + "/" + cw.id + ".psd");
                POD_PS.savePsd(doc, psdFile);
                logLines.push("[OK] Saved " + psdFile.fsName + " (famCy=" + Math.round(famCy) + ")");

                // Export transparent verification PNGs for colorway 1 and 2
                if (cw.id === 1 || cw.id === 2) {
                    var pngDoc = doc.duplicate("_TMP_PNG_" + cw.id, false);
                    pngDoc.resizeImage(UnitValue(1125, "px"), UnitValue(1275, "px"), 72, ResampleMethod.BICUBICAUTOMATIC);
                    tmpPngFile = new File(OUT_DIR.fsName + "/_tmp_" + idx + ".png");
                    POD_PS.savePng(pngDoc, tmpPngFile);
                    pngDoc.close(SaveOptions.DONOTSAVECHANGES);
                    logLines.push("[OK] Exported transparent check PNG: " + tmpPngFile.fsName);
                }

                // Export lightweight fabric-swatch JPG preview (1125 x 1275)
                addSwatchBackground(doc, cw.bgRgb);
                doc.resizeImage(UnitValue(1125, "px"), UnitValue(1275, "px"), 72, ResampleMethod.BICUBICAUTOMATIC);
                previewFile = new File(PREVIEWS_DIR.fsName + "/" + idx + "_" + cw.slug + ".jpg");
                POD_PS.saveJpg(doc, previewFile, 9);
                logLines.push("[OK] Exported preview JPG: " + previewFile.fsName);
            } finally {
                doc.close(SaveOptions.DONOTSAVECHANGES);
            }
        }

        logLines.push("[DONE] Built all 9 PSDs successfully.");
        POD_PS.writeUtf8File(LOG_FILE, logLines.join("\n") + "\n");
        if (!SILENT) {
            alert("Done! Built 9 vintage cruise PSDs in:\n" + OUT_DIR.fsName);
        }
    } catch (err) {
        logLines.push("[ERROR] " + err.message + " (line " + err.line + ")");
        POD_PS.writeUtf8File(LOG_FILE, logLines.join("\n") + "\n");
        if (!SILENT) {
            alert("Error building PSDs:\n" + err.message + " (line " + err.line + ")");
        }
        throw err;
    } finally {
        app.displayDialogs = oldDialogs;
        app.preferences.rulerUnits = oldRuler;
        app.preferences.typeUnits = oldType;
    }
}());
