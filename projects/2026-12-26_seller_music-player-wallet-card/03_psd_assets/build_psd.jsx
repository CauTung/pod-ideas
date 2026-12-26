// Auto-PSD Builder (Pure ES3 ExtendScript)
// Music Player 2-Sided Metal Wallet Insert Card — Concept 01 (No-BG, 2 Options: White Text & Black Text)
// Matches vendor template: D:\Dương Minh Hiếu\Template_3.35x2.1in_Wallet Insert Card_2 sides.tif
// Canvas: 1022 x 1288 px @ 300 DPI | FRONT Safe Zone: [43,42,979,602] | BACK Safe Zone: [43,686,979,1246]
//
// Outputs in ../04_psd_output/ (or override folder via ._output_override.tmp):
//   1. 01_MusicPlayer_NoBG_WhiteText.psd  (No-BG transparent, White ink for Black/Dark Metal)
//   2. 02_MusicPlayer_NoBG_BlackText.psd  (No-BG transparent, Black ink for Silver/Gold/White Metal)
//
// Previews in 03_psd_assets/previews/:
//   - 01_WhiteText_NoBG_transparent.png
//   - 02_BlackText_NoBG_transparent.png
//   - 01_WhiteText_on_BlackMetal.jpg
//   - 02_BlackText_on_SilverMetal.jpg
//   - 01_WhiteText_with_guides.jpg

#target photoshop
#include "ps_common_es3.jsxinc"

var DPI = 300;
var CANVAS_W = 1022;
var CANVAS_H = 1288;

var SCRIPT_DIR = new Folder(File($.fileName).parent.fsName);
var ASSETS_DIR = new Folder(SCRIPT_DIR.fsName + "/assets");
var SAMPLES_DIR = new Folder(SCRIPT_DIR.fsName + "/sample_photos");
var PREVIEWS_DIR = new Folder(SCRIPT_DIR.fsName + "/previews");
if (!PREVIEWS_DIR.exists) { PREVIEWS_DIR.create(); }

var OUT_DIR = POD_PS.resolveOutputFolder(SCRIPT_DIR, "../04_psd_output");
var LOG_FILE = new File(SCRIPT_DIR.fsName + "/build_psd.log");
var logLines = [];

function logMsg(msg) {
    logLines.push(msg);
}

function flushLog() {
    POD_PS.writeUtf8File(LOG_FILE, logLines.join("\r\n") + "\r\n");
}

function autoFitWidthLeft(textLayer, startSizePx, leftX, topY, maxRightX) {
    var b = textLayer.bounds;
    var curRight = b[2].as("px");
    var curLeft = b[0].as("px");
    if (curRight > maxRightX && (curRight - curLeft) > 0) {
        var ratio = (maxRightX - curLeft) / (curRight - curLeft);
        var newPx = Math.max(12.0, startSizePx * ratio * 0.985);
        textLayer.textItem.size = POD_PS.pxToPt(newPx, DPI);
        var nb = textLayer.bounds;
        textLayer.translate(UnitValue(leftX - nb[0].as("px"), "px"), UnitValue(topY - nb[1].as("px"), "px"));
        logMsg("  Auto-fit '" + textLayer.name + "' to " + newPx.toFixed(1) + " px");
    }
}

function buildOneVariant(v, fontBold, fontReg, fontItalic) {
    var doc = app.documents.add(
        UnitValue(CANVAS_W, "px"),
        UnitValue(CANVAS_H, "px"),
        DPI,
        v.psdStem,
        NewDocumentMode.RGB,
        DocumentFill.TRANSPARENT
    );

    try {
        var defaultLayer = doc.layers[0];

        // 1) PREVIEW_BG (HIDE BEFORE EXPORT) — bottom-most, strictly OFF in saved PSD
        var grpPreview = doc.layerSets.add();
        grpPreview.name = "PREVIEW_BG (HIDE BEFORE EXPORT)";
        try { defaultLayer.remove(); } catch (e0) {}
        var lyrPrevSilver = POD_PS.placePngExact(doc, grpPreview, new File(ASSETS_DIR.fsName + "/preview_silver.png"), "Preview_Silver_Metal", false);
        var lyrPrevBlack = POD_PS.placePngExact(doc, grpPreview, new File(ASSETS_DIR.fsName + "/preview_black.png"), "Preview_Black_Metal", false);
        grpPreview.visible = false;

        // 2) BACK — centered minimalist dedication
        var grpBack = doc.layerSets.add();
        grpBack.name = "BACK";
        grpBack.move(doc.layers[0], ElementPlacement.PLACEBEFORE);

        POD_PS.createCenteredText(
            doc, grpBack, "Giver_Name",
            "Love, Lily", fontReg, 27, 10, 511, 1044,
            v.subRgb, 120, true, DPI
        );

        var tMsg = POD_PS.createCenteredText(
            doc, grpBack, "Custom_Message",
            "Out of every song in the world,\ryou are still my favorite one.",
            fontItalic, 42, 0, 511, 906,
            v.mainRgb, null, true, DPI
        );
        tMsg.textItem.useAutoLeading = false;
        tMsg.textItem.leading = POD_PS.pxToPt(56, DPI);
        var mb = tMsg.bounds;
        tMsg.translate(UnitValue(511 - (mb[0].as("px") + mb[2].as("px")) / 2.0, "px"), UnitValue(906 - mb[1].as("px"), "px"));

        POD_PS.createCenteredText(
            doc, grpBack, "Track_Header",
            "TRACK 01 \u00B7 ON REPEAT", fontReg, 22, 160, 511, 842,
            v.mutedRgb, 120, true, DPI
        );

        // 3) FRONT — Photo slot + Music Player UI
        var grpFront = doc.layerSets.add();
        grpFront.name = "FRONT";
        grpFront.move(doc.layers[0], ElementPlacement.PLACEBEFORE);

        // 3a) Music_Player_UI
        var grpUI = grpFront.layerSets.add();
        grpUI.name = "Music_Player_UI";

        POD_PS.createRightText(
            doc, grpUI, "Time_End",
            "forever", fontReg, 20, 0, 937, 458,
            v.mutedRgb, 120, true, DPI
        );
        POD_PS.createLeftText(
            doc, grpUI, "Time_Start",
            "2:19", fontReg, 20, 0, 85, 458,
            v.mutedRgb, 120, true, DPI
        );

        POD_PS.placePngExact(
            doc, grpUI,
            new File(ASSETS_DIR.fsName + "/player_controls_" + v.assetSuffix + ".png"),
            "Progress_Bar_and_Controls", true
        );
        POD_PS.placePngExact(
            doc, grpUI,
            new File(ASSETS_DIR.fsName + "/soundwave_code_" + v.assetSuffix + ".png"),
            "Soundwave_Code", true
        );

        var tMeta = POD_PS.createLeftText(
            doc, grpUI, "Couple Name & Since Date",
            "Jake & Lily \u00B7 Since 06/05/2020", fontReg, 25, 0, 424, 216,
            v.subRgb, 120, true, DPI
        );
        autoFitWidthLeft(tMeta, 25, 424, 216, 937);

        var tSong = POD_PS.createLeftText(
            doc, grpUI, "Song Name",
            "Our First Valentine", fontBold, 46, -10, 424, 152,
            v.mainRgb, 115, true, DPI
        );
        autoFitWidthLeft(tSong, 46, 424, 152, 937);

        POD_PS.createLeftText(
            doc, grpUI, "NOW PLAYING",
            "NOW PLAYING", fontReg, 21, 140, 424, 114,
            v.mutedRgb, 120, true, DPI
        );

        // 3b) Ảnh Khách (rounded-square clipped photo group above Music_Player_UI inside FRONT)
        var grpPhoto = grpFront.layerSets.add();
        grpPhoto.name = "\u1EA2nh Kh\u00E1ch";
        grpPhoto.move(grpFront.layers[0], ElementPlacement.PLACEBEFORE);

        POD_PS.placePngAt(
            doc, grpPhoto,
            new File(ASSETS_DIR.fsName + "/photo_mask.png"),
            "Photo_Mask", 85, 88, true
        );
        POD_PS.placePhotoCoverInBox(
            doc, grpPhoto,
            new File(SAMPLES_DIR.fsName + "/couple_hero.png"),
            "Couple_Photo", 85, 88, 389, 392, true, 0.0, DPI
        );

        // 4) TEMPLATE_GUIDES (HIDE BEFORE EXPORT) — top-most, strictly OFF
        var grpGuides = doc.layerSets.add();
        grpGuides.name = "TEMPLATE_GUIDES (HIDE BEFORE EXPORT)";
        grpGuides.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
        POD_PS.placePngExact(doc, grpGuides, new File(ASSETS_DIR.fsName + "/guides_overlay.png"), "Printway_Guides", true);
        grpGuides.visible = false;

        // Export 100% No-BG transparent PNG + Final No-BG PSD (GUIDES=OFF, PREVIEW_BG=OFF)
        var outTransparentPng = new File(PREVIEWS_DIR.fsName + "/" + v.previewPrefix + "_NoBG_transparent.png");
        POD_PS.savePng(doc, outTransparentPng);
        logMsg("Saved transparent PNG: " + outTransparentPng.fsName);

        var outPsd = new File(OUT_DIR.fsName + "/" + v.psdStem + ".psd");
        POD_PS.savePsd(doc, outPsd);
        logMsg("Saved PSD: " + outPsd.fsName);

        // Export preview JPG on matching metal finish (without modifying saved PSD!)
        grpPreview.visible = true;
        if (v.previewMetal === "black") {
            lyrPrevBlack.visible = true;
            lyrPrevSilver.visible = false;
        } else {
            lyrPrevBlack.visible = false;
            lyrPrevSilver.visible = true;
        }
        var outMetalJpg = new File(PREVIEWS_DIR.fsName + "/" + v.previewPrefix + "_on_" + (v.previewMetal === "black" ? "BlackMetal" : "SilverMetal") + ".jpg");
        POD_PS.saveJpg(doc, outMetalJpg, 10);
        logMsg("Saved metal preview JPG: " + outMetalJpg.fsName);

        if (v.exportGuidesPreview) {
            grpGuides.visible = true;
            var outGuidesJpg = new File(PREVIEWS_DIR.fsName + "/" + v.previewPrefix + "_with_guides.jpg");
            POD_PS.saveJpg(doc, outGuidesJpg, 10);
            logMsg("Saved guides preview JPG: " + outGuidesJpg.fsName);
        }
    } finally {
        doc.close(SaveOptions.DONOTSAVECHANGES);
    }
}

function main() {
    var origDialogs = app.displayDialogs;
    var origRuler = app.preferences.rulerUnits;
    var origType = app.preferences.typeUnits;
    app.displayDialogs = DialogModes.NO;
    app.preferences.rulerUnits = Units.PIXELS;
    app.preferences.typeUnits = TypeUnits.POINTS;

    try {
        var fontMap = POD_PS.buildFontMap();
        var fontBold = POD_PS.resolveFont(fontMap, ["SegoeUI-Bold", "Segoe UI Bold", "Arial-BoldMT", "Calibri-Bold"]);
        var fontReg = POD_PS.resolveFont(fontMap, ["SegoeUI", "Segoe UI Regular", "ArialMT", "Calibri"]);
        var fontItalic = POD_PS.resolveFont(fontMap, ["Georgia-Italic", "Georgia Italic", "TimesNewRomanPS-ItalicMT", "Calibri-Italic"]);
        logMsg("Fonts: bold=" + fontBold + ", reg=" + fontReg + ", italic=" + fontItalic);

        var variants = [
            {
                psdStem: "01_MusicPlayer_NoBG_WhiteText",
                previewPrefix: "01_WhiteText",
                assetSuffix: "white",
                previewMetal: "black",
                mainRgb: [255, 255, 255],
                subRgb: [228, 231, 238],
                mutedRgb: [216, 219, 226],
                exportGuidesPreview: true
            },
            {
                psdStem: "02_MusicPlayer_NoBG_BlackText",
                previewPrefix: "02_BlackText",
                assetSuffix: "black",
                previewMetal: "silver",
                mainRgb: [17, 18, 21],
                subRgb: [56, 59, 66],
                mutedRgb: [68, 71, 80],
                exportGuidesPreview: false
            }
        ];

        var i;
        for (i = 0; i < variants.length; i += 1) {
            logMsg("Building variant: " + variants[i].psdStem);
            buildOneVariant(variants[i], fontBold, fontReg, fontItalic);
        }

        logMsg("BUILD_OK");
    } catch (err) {
        logMsg("ERROR: " + err.toString() + " (line " + err.line + ")");
        try {
            while (app.documents.length > 0) {
                app.activeDocument.close(SaveOptions.DONOTSAVECHANGES);
            }
        } catch (ignored) {}
    } finally {
        app.displayDialogs = origDialogs;
        app.preferences.rulerUnits = origRuler;
        app.preferences.typeUnits = origType;
        flushLog();
    }
}

main();
