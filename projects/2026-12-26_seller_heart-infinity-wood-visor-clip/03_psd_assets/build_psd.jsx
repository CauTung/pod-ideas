// Auto-PSD Builder (Pure ES3 ExtendScript) — Heart & Infinity Wooden Car Visor Clip
// Builds 6 pixel-locked wood-colorway PSDs (01..06) matching D:\Phương\car visor.psd
// Canvas: 1800 x 1800 px @ 300 DPI | RGB 8-bit | Transparent background outside cut-out
#target photoshop
#include "ps_common_es3.jsxinc"

var DPI = 300;
var CANVAS_W = 1800;
var CANVAS_H = 1800;

var SCRIPT_DIR = new Folder(File($.fileName).parent.fsName);
var ASSETS_DIR = new Folder(SCRIPT_DIR.fsName + "/assets");
var SAMPLES_DIR = new Folder(SCRIPT_DIR.fsName + "/sample_photos");
var PREVIEWS_DIR = new Folder(SCRIPT_DIR.fsName + "/previews");
if (!PREVIEWS_DIR.exists) { PREVIEWS_DIR.create(); }

var OUT_DIR = POD_PS.resolveOutputFolder(SCRIPT_DIR, "../04_psd_output");
var LOG_FILE = new File(SCRIPT_DIR.fsName + "/build_psd.log");
var SILENT = POD_PS.isSilentRun(SCRIPT_DIR);
var logLines = [];

function logMsg(msg) { logLines.push(msg); }
function flushLog() { POD_PS.writeUtf8File(LOG_FILE, logLines.join("\r\n") + "\r\n"); }

var COLORWAYS = [
    ["01_Birch_Walnut",           [ 90,  50,  25]],
    ["02_HoneyOak_Espresso",      [ 59,  30,  13]],
    ["03_RichWalnut_Ivory",       [244, 232, 212]],
    ["04_RusticCherry_Mahogany",  [ 87,  33,  24]],
    ["05_DriftwoodSage_Charcoal", [ 42,  46,  43]],
    ["06_CharcoalAsh_Gold",       [227, 192, 125]]
];

function createCenteredLiveText(doc, group, name, contents, fontPS, sizePx, rgb, cx, topY) {
    var lyr = group.artLayers.add();
    lyr.kind = LayerKind.TEXT;
    lyr.name = name;
    var ti = lyr.textItem;
    ti.kind = TextType.POINTTEXT;
    ti.font = fontPS;
    ti.size = POD_PS.pxToPt(sizePx, DPI);
    ti.color = POD_PS.makeSolidColor(rgb[0], rgb[1], rgb[2]);
    ti.justification = Justification.CENTER;
    ti.contents = contents;
    POD_PS.moveToGroup(lyr, group, true);
    var b = lyr.bounds;
    var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
    var curTop = b[1].as("px");
    lyr.translate(UnitValue(cx - curCx, "px"), UnitValue(topY - curTop, "px"));
    return lyr;
}

function createCurvedTopNames(doc, group, contents, fontPS, sizePx, rgb, centerX, centerY) {
    var lyr = group.artLayers.add();
    lyr.kind = LayerKind.TEXT;
    lyr.name = "Top Names";
    var ti = lyr.textItem;
    ti.kind = TextType.POINTTEXT;
    ti.font = fontPS;
    ti.size = POD_PS.pxToPt(sizePx, DPI);
    ti.color = POD_PS.makeSolidColor(rgb[0], rgb[1], rgb[2]);
    ti.justification = Justification.CENTER;
    ti.contents = contents;
    // Curved arc along the upper-left heart arch (100% live-editable Warp Arc!)
    ti.warpStyle = WarpStyle.ARC;
    ti.warpBend = 52.0;
    ti.warpDirection = Direction.HORIZONTAL;
    POD_PS.moveToGroup(lyr, group, true);
    lyr.rotate(-42.0, AnchorPosition.MIDDLECENTER);
    var b = lyr.bounds;
    var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
    var curCy = (b[1].as("px") + b[3].as("px")) / 2.0;
    lyr.translate(UnitValue(centerX - curCx, "px"), UnitValue(centerY - curCy, "px"));
    return lyr;
}

function buildOneColorway(slug, inkRgb, fontScript, fontSerif, saveGuides) {
    var doc = app.documents.add(
        UnitValue(CANVAS_W, "px"),
        UnitValue(CANVAS_H, "px"),
        DPI,
        slug,
        NewDocumentMode.RGB,
        DocumentFill.TRANSPARENT
    );
    var defaultLayer = doc.layers[0];

    // 1) PHOTO_HEART (behind the wooden frame opening)
    var grpPhoto = doc.layerSets.add();
    grpPhoto.name = "PHOTO_HEART";
    try { defaultLayer.remove(); } catch (e0) {}
    POD_PS.placePngExact(doc, grpPhoto, new File(ASSETS_DIR.fsName + "/heart_photo_mask.png"), "HEART_PHOTO_MASK", true);
    POD_PS.placePhotoCoverInBox(
        doc, grpPhoto,
        new File(SAMPLES_DIR.fsName + "/couple_hero.png"),
        "HEART_PHOTO_IMAGE",
        349, 240, 1451, 1132, true, 0.0, DPI
    );

    // 2) WOOD_FRAME (real horizontal wood grain body + unbroken 2-layer inner trim + soft bevel)
    var grpWood = doc.layerSets.add();
    grpWood.name = "WOOD_FRAME";
    grpWood.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    POD_PS.placePngExact(doc, grpWood, new File(ASSETS_DIR.fsName + "/wood_body_" + slug + ".png"), "Wood_Body_Base", true);
    POD_PS.placePngExact(doc, grpWood, new File(ASSETS_DIR.fsName + "/wood_trim_" + slug + ".png"), "Wood_Inner_Trim_Heart_Infinity", true);
    POD_PS.placePngExact(doc, grpWood, new File(ASSETS_DIR.fsName + "/wood_bevel_shading.png"), "Wood_Bevel_Shading", true);

    // 3) CUSTOM_TEXT (5 live editable text layers + toggleable decorative tiny hearts)
    var grpText = doc.layerSets.add();
    grpText.name = "CUSTOM_TEXT";
    grpText.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    POD_PS.placePngExact(doc, grpText, new File(ASSETS_DIR.fsName + "/heart_accents_" + slug + ".png"), "Decorative_Hearts", true);

    createCurvedTopNames(doc, grpText, "Noah & Chloe", fontScript, 58, inkRgb, 434, 336);
    createCenteredLiveText(doc, grpText, "Left Text 1", "Drive", fontSerif, 80, inkRgb, 548, 1212);
    createCenteredLiveText(doc, grpText, "Left Text 2", "Safe", fontScript, 98, inkRgb, 548, 1308);
    createCenteredLiveText(doc, grpText, "Right Text 1", "I Love", fontScript, 80, inkRgb, 1228, 1218);
    createCenteredLiveText(doc, grpText, "Right Text 2", "You", fontSerif, 80, inkRgb, 1248, 1322);

    // 4) TEMPLATE (HIDE BEFORE EXPORT) — exact guides from D:\Phương\car visor.psd
    var grpTemp = doc.layerSets.add();
    grpTemp.name = "TEMPLATE (HIDE BEFORE EXPORT)";
    grpTemp.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    POD_PS.placePngExact(doc, grpTemp, new File(ASSETS_DIR.fsName + "/template_khung.png"), "Khung", true);
    POD_PS.placePngExact(doc, grpTemp, new File(ASSETS_DIR.fsName + "/template_preview.png"), "Preview", true);
    grpTemp.visible = false;

    // Export transparent print-ready PNG for showcase & die-cut verification
    var outPng = new File(PREVIEWS_DIR.fsName + "/" + slug + "_transparent.png");
    POD_PS.savePng(doc, outPng);

    if (saveGuides) {
        grpTemp.visible = true;
        var outGuides = new File(PREVIEWS_DIR.fsName + "/" + slug + "_with_guides.png");
        POD_PS.savePng(doc, outGuides);
        grpTemp.visible = false;
    }

    var outPsd = new File(OUT_DIR.fsName + "/" + slug + ".psd");
    POD_PS.savePsd(doc, outPsd);
    logMsg("OK: " + outPsd.name);
    doc.close(SaveOptions.DONOTSAVECHANGES);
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
        var fontScript = POD_PS.resolveFont(fontMap, ["LucidaCalligraphy-Italic", "SegoeScript-Bold", "BrushScriptMT", "FreestyleScript-Regular", "Georgia-Italic"]);
        var fontSerif = POD_PS.resolveFont(fontMap, ["Georgia-Bold", "BookmanOldStyle-Bold", "TimesNewRomanPS-BoldMT"]);
        logMsg("Fonts: script=" + fontScript + ", serif=" + fontSerif);

        var i;
        for (i = 0; i < COLORWAYS.length; i += 1) {
            buildOneColorway(COLORWAYS[i][0], COLORWAYS[i][1], fontScript, fontSerif, i === 0);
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

    if (!SILENT) {
        alert("Hoan tat build 6 file PSD van go!\nXem log tai: " + LOG_FILE.fsName);
    }
}

main();
