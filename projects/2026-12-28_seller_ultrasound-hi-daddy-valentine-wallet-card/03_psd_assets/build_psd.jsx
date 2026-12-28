// Auto-PSD Builder (Pure ES3 ExtendScript)
// Ultrasound "HI DADDY" 2-Sided Metal Wallet Insert Card — No-BG (2 Options: White Text & Black Text)
// Matches vendor template: Template_3.35x2.1in_Wallet Insert Card_2 sides.tif
// Canvas: 1022 x 1288 px @ 300 DPI | FRONT Safe Zone: [43,42,979,602] | BACK Safe Zone: [43,686,979,1246]
//
// Outputs in ../04_psd_output/ (or override folder via ._output_override.tmp):
//   1. 01_UltrasoundHiDaddy_NoBG_WhiteText.psd  (No-BG transparent, White ink for Black/Dark Metal)
//   2. 02_UltrasoundHiDaddy_NoBG_BlackText.psd  (No-BG transparent, Black ink for Silver/Gold/White Metal)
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

function autoFitWidthCentered(textLayer, startSizePx, cxPx, topYPx, maxWidthPx) {
    var b = textLayer.bounds;
    var curW = b[2].as("px") - b[0].as("px");
    if (curW > maxWidthPx && curW > 0) {
        var ratio = maxWidthPx / curW;
        var newPx = Math.max(12.0, startSizePx * ratio * 0.985);
        textLayer.textItem.size = POD_PS.pxToPt(newPx, DPI);
        var nb = textLayer.bounds;
        var curCx = (nb[0].as("px") + nb[2].as("px")) / 2.0;
        textLayer.translate(UnitValue(cxPx - curCx, "px"), UnitValue(topYPx - nb[1].as("px"), "px"));
        logMsg("  Auto-fit '" + textLayer.name + "' to " + newPx.toFixed(1) + " px");
    }
}

function buildOneVariant(v, fontBoldSerif, fontSerif, fontItalic, fontSans, fontScript) {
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

        // 2) BACK — centered quote, 3 tilted hearts & cursive signature
        var grpBack = doc.layerSets.add();
        grpBack.name = "BACK";
        grpBack.move(doc.layers[0], ElementPlacement.PLACEBEFORE);

        POD_PS.placePngExact(
            doc, grpBack,
            new File(ASSETS_DIR.fsName + "/three_hearts_" + v.assetSuffix + ".png"),
            "Three_Small_Hearts", true
        );

        var tGiver = POD_PS.createCenteredText(
            doc, grpBack, "Giver Name",
            "Love, Mommy & Little Lily", fontScript, 38, 0, 511, 1054,
            v.mainRgb, null, true, DPI
        );
        autoFitWidthCentered(tGiver, 38, 511, 1054, 860);

        var tQuote = POD_PS.createCenteredText(
            doc, grpBack, "CUSTOM QUOTE",
            "Our first Valentine\u2019s\ras three",
            fontSerif, 58, 0, 511, 796,
            v.mainRgb, 128, true, DPI
        );
        // Re-center bounds precisely after multiline leading
        var qb = tQuote.bounds;
        var qcx = (qb[0].as("px") + qb[2].as("px")) / 2.0;
        tQuote.translate(UnitValue(511 - qcx, "px"), UnitValue(796 - qb[1].as("px"), "px"));
        autoFitWidthCentered(tQuote, 58, 511, 796, 860);

        // 3) FRONT — Photo slot (left) + Typography & ECG Heart (right)
        var grpFront = doc.layerSets.add();
        grpFront.name = "FRONT";
        grpFront.move(doc.layers[0], ElementPlacement.PLACEBEFORE);

        // 3a) Card_Text_and_Icons
        var grpUI = grpFront.layerSets.add();
        grpUI.name = "Card_Text_and_Icons";

        POD_PS.placePngExact(
            doc, grpUI,
            new File(ASSETS_DIR.fsName + "/heartbeat_heart_" + v.assetSuffix + ".png"),
            "Heartbeat_Heart", true
        );

        var tDue = POD_PS.createCenteredText(
            doc, grpUI, "SEE YOU TIME",
            "SEE YOU JULY 2027", fontSans, 24, 120, 712, 404,
            v.subRgb, null, true, DPI
        );
        autoFitWidthCentered(tDue, 24, 712, 404, 460);

        var tMsg = POD_PS.createCenteredText(
            doc, grpUI, "CUSTOM message",
            "I can\u2019t wait to meet you", fontItalic, 31, 0, 712, 242,
            v.subRgb, null, true, DPI
        );
        autoFitWidthCentered(tMsg, 31, 712, 242, 470);

        var tHead = POD_PS.createCenteredText(
            doc, grpUI, "CUSTOM TEXT",
            "HI DADDY", fontBoldSerif, 70, 15, 712, 156,
            v.mainRgb, null, true, DPI
        );
        autoFitWidthCentered(tHead, 70, 712, 156, 470);

        // 3b) Ảnh Khách (rounded-rect clipped ultrasound photo group)
        var grpPhoto = grpFront.layerSets.add();
        grpPhoto.name = "\u1EA2nh Kh\u00E1ch";
        grpPhoto.move(grpFront.layers[0], ElementPlacement.PLACEBEFORE);

        POD_PS.placePngAt(
            doc, grpPhoto,
            new File(ASSETS_DIR.fsName + "/photo_mask.png"),
            "Photo_Mask", 88, 87, true
        );
        POD_PS.placePhotoCoverInBox(
            doc, grpPhoto,
            new File(SAMPLES_DIR.fsName + "/ultrasound_sample.png"),
            "Ultrasound_Photo", 88, 87, 452, 557, true, 0.0, DPI
        );

        // 4) Card_Border_Frame (thin single rounded rectangle on both FRONT & BACK inside safe zone)
        var grpFrame = doc.layerSets.add();
        grpFrame.name = "Card_Border_Frame";
        grpFrame.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
        POD_PS.placePngExact(
            doc, grpFrame,
            new File(ASSETS_DIR.fsName + "/card_frame_" + v.assetSuffix + ".png"),
            "Rounded_Border", true
        );

        // 5) TEMPLATE_GUIDES (HIDE BEFORE EXPORT) — top-most, strictly OFF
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
        var fontBoldSerif = POD_PS.resolveFont(fontMap, ["Georgia-Bold", "Georgia Bold", "TimesNewRomanPS-BoldMT", "Cambria-Bold"]);
        var fontSerif = POD_PS.resolveFont(fontMap, ["Georgia", "TimesNewRomanPSMT", "Cambria"]);
        var fontItalic = POD_PS.resolveFont(fontMap, ["Georgia-Italic", "Georgia Italic", "TimesNewRomanPS-ItalicMT", "Cambria-Italic"]);
        var fontSans = POD_PS.resolveFont(fontMap, ["SegoeUI", "Segoe UI Regular", "ArialMT", "Calibri"]);
        var fontScript = POD_PS.resolveFont(fontMap, ["SegoeScript", "Segoe Script", "Gabriola", "Georgia-Italic"]);
        logMsg("Fonts: boldSerif=" + fontBoldSerif + ", serif=" + fontSerif + ", italic=" + fontItalic + ", sans=" + fontSans + ", script=" + fontScript);

        var variants = [
            {
                psdStem: "01_UltrasoundHiDaddy_NoBG_WhiteText",
                previewPrefix: "01_WhiteText",
                assetSuffix: "white",
                previewMetal: "black",
                mainRgb: [255, 255, 255],
                subRgb: [240, 242, 245],
                exportGuidesPreview: true
            },
            {
                psdStem: "02_UltrasoundHiDaddy_NoBG_BlackText",
                previewPrefix: "02_BlackText",
                assetSuffix: "black",
                previewMetal: "silver",
                mainRgb: [17, 18, 21],
                subRgb: [36, 38, 44],
                exportGuidesPreview: false
            }
        ];

        var i;
        for (i = 0; i < variants.length; i += 1) {
            logMsg("Building variant: " + variants[i].psdStem);
            buildOneVariant(variants[i], fontBoldSerif, fontSerif, fontItalic, fontSans, fontScript);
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
