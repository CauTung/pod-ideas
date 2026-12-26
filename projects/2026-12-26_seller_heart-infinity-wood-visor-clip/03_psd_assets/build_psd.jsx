// Auto-PSD Builder (Pure ES3 ExtendScript) — v3 3D-Relief Calligraphic Heart & Infinity Wood Visor Clip
// Extracts & layers the APPROVED concept_v3_walnut_3d_relief.png into 6 pixel-locked colorways (01..06)
// Canvas: 1800 x 1800 px @ 300 DPI | RGB 8-bit | Transparent background outside cut-out
// Vendor Template: D:\Phương\car visor.psd (SAFE ZONE 76..1724, TEMPLATE hidden before export)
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

// 6 Pixel-Locked v3 3D-Relief Wood Colorways:
// [slug, textRgb, isRecessedEngraved]
var COLORWAYS = [
    ["01_RichWalnut_Birch",    [246, 234, 213], false],
    ["02_Birch_Walnut",        [ 78,  40,  18], true],
    ["03_HoneyOak_Cream",      [250, 241, 226], false],
    ["04_RusticCherry_Cream",  [248, 236, 226], false],
    ["05_DriftwoodSage_Ivory", [244, 239, 228], false],
    ["06_CharcoalAsh_Gold",    [232, 198, 128], false]
];

function apply3DWoodLayerStyle(doc, layer, isRecessed) {
    // Live Photoshop Bevel & Emboss (ebbl) + Drop Shadow (DrSh) matching v3 3D wood relief
    doc.activeLayer = layer;
    try {
        var cTID = POD_PS.cTID;
        var sTID = POD_PS.sTID;

        var desc = new ActionDescriptor();
        var ref = new ActionReference();
        ref.putProperty(cTID("Prpr"), cTID("Lefx"));
        ref.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
        desc.putReference(cTID("null"), ref);

        var lefx = new ActionDescriptor();
        lefx.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100.0);

        // --- Bevel & Emboss ---
        var ebbl = new ActionDescriptor();
        ebbl.putBoolean(cTID("enab"), true);
        ebbl.putEnumerated(cTID("bvlS"), cTID("BESl"), cTID("InrB")); // Inner Bevel
        ebbl.putEnumerated(cTID("bvlT"), cTID("bvlT"), cTID("SfBL")); // Smooth
        ebbl.putEnumerated(cTID("bvlD"), cTID("BESs"), isRecessed ? cTID("Out ") : cTID("In  "));
        ebbl.putUnitDouble(cTID("srgR"), cTID("#Prc"), isRecessed ? 110.0 : 135.0); // Depth
        ebbl.putUnitDouble(cTID("blur"), cTID("#Pxl"), 4.0);  // Size
        ebbl.putUnitDouble(cTID("Sftn"), cTID("#Pxl"), 0.0);  // Soften
        ebbl.putBoolean(cTID("uglg"), false);
        ebbl.putUnitDouble(cTID("lagl"), cTID("#Ang"), 120.0);
        ebbl.putUnitDouble(cTID("Lald"), cTID("#Ang"), 30.0);

        ebbl.putEnumerated(cTID("hglM"), cTID("BlnM"), cTID("Scrn"));
        var hCol = new ActionDescriptor();
        hCol.putDouble(cTID("Rd  "), 255.0);
        hCol.putDouble(cTID("Grn "), 248.0);
        hCol.putDouble(cTID("Bl  "), 236.0);
        ebbl.putObject(cTID("hglC"), cTID("RGBC"), hCol);
        ebbl.putUnitDouble(cTID("hglO"), cTID("#Prc"), isRecessed ? 26.0 : 62.0);

        ebbl.putEnumerated(cTID("sdwM"), cTID("BlnM"), cTID("Mltp"));
        var sCol = new ActionDescriptor();
        sCol.putDouble(cTID("Rd  "), 28.0);
        sCol.putDouble(cTID("Grn "), 14.0);
        sCol.putDouble(cTID("Bl  "), 6.0);
        ebbl.putObject(cTID("sdwC"), cTID("RGBC"), sCol);
        ebbl.putUnitDouble(cTID("sdwO"), cTID("#Prc"), isRecessed ? 72.0 : 64.0);
        lefx.putObject(cTID("ebbl"), cTID("ebbl"), ebbl);

        // --- Drop Shadow (grounded relief onto wood grain) ---
        var drsh = new ActionDescriptor();
        drsh.putBoolean(cTID("enab"), true);
        drsh.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Mltp"));
        var dCol = new ActionDescriptor();
        dCol.putDouble(cTID("Rd  "), 18.0);
        dCol.putDouble(cTID("Grn "), 9.0);
        dCol.putDouble(cTID("Bl  "), 4.0);
        drsh.putObject(cTID("Clr "), cTID("RGBC"), dCol);
        drsh.putUnitDouble(cTID("Opct"), cTID("#Prc"), isRecessed ? 18.0 : 68.0);
        drsh.putBoolean(cTID("uglg"), false);
        drsh.putUnitDouble(cTID("lagl"), cTID("#Ang"), 120.0);
        drsh.putUnitDouble(cTID("Dstn"), cTID("#Pxl"), isRecessed ? 2.0 : 5.0);
        drsh.putUnitDouble(cTID("Ckmt"), cTID("#Pxl"), 8.0);
        drsh.putUnitDouble(cTID("blur"), cTID("#Pxl"), isRecessed ? 3.0 : 6.0);
        lefx.putObject(cTID("DrSh"), cTID("DrSh"), drsh);

        desc.putObject(cTID("T   "), cTID("Lefx"), lefx);
        executeAction(cTID("setd"), desc, DialogModes.NO);
    } catch (eFx) {
        logMsg("FX_WARN [" + layer.name + "]: " + eFx.message);
    }
}

function createCenteredLiveText(doc, group, name, contents, fontPS, sizePx, rgb, cx, topY, isRecessed) {
    var lyr = group.artLayers.add();
    lyr.kind = LayerKind.TEXT;
    lyr.name = name;
    var ti = lyr.textItem;
    ti.kind = TextType.POINTTEXT;
    ti.font = fontPS;
    ti.size = POD_PS.pxToPt(sizePx, DPI);
    ti.color = POD_PS.makeSolidColor(rgb[0], rgb[1], rgb[2]);
    ti.antiAliasMethod = AntiAlias.SMOOTH;
    ti.justification = Justification.CENTER;
    ti.contents = contents;
    POD_PS.moveToGroup(lyr, group, true);
    var b = lyr.bounds;
    var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
    var curTop = b[1].as("px");
    lyr.translate(UnitValue(cx - curCx, "px"), UnitValue(topY - curTop, "px"));
    apply3DWoodLayerStyle(doc, lyr, isRecessed);
    return lyr;
}

function createCurvedTopNames(doc, group, contents, fontPS, sizePx, rgb, centerX, centerY, isRecessed) {
    var lyr = group.artLayers.add();
    lyr.kind = LayerKind.TEXT;
    lyr.name = "Top Names";
    var ti = lyr.textItem;
    ti.kind = TextType.POINTTEXT;
    ti.font = fontPS;
    ti.size = POD_PS.pxToPt(sizePx, DPI);
    ti.color = POD_PS.makeSolidColor(rgb[0], rgb[1], rgb[2]);
    ti.antiAliasMethod = AntiAlias.SMOOTH;
    ti.justification = Justification.CENTER;
    ti.contents = contents;
    ti.warpStyle = WarpStyle.ARC;
    ti.warpBend = 36.0;
    ti.warpDirection = Direction.HORIZONTAL;
    POD_PS.moveToGroup(lyr, group, true);
    lyr.rotate(-34.0, AnchorPosition.MIDDLECENTER);
    var b = lyr.bounds;
    var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
    var curCy = (b[1].as("px") + b[3].as("px")) / 2.0;
    lyr.translate(UnitValue(centerX - curCx, "px"), UnitValue(centerY - curCy, "px"));
    apply3DWoodLayerStyle(doc, lyr, isRecessed);
    return lyr;
}

function buildOneColorway(slug, textRgb, isRecessed, fontScript, fontSerif, saveGuides) {
    var doc = app.documents.add(
        UnitValue(CANVAS_W, "px"),
        UnitValue(CANVAS_H, "px"),
        DPI,
        slug,
        NewDocumentMode.RGB,
        DocumentFill.TRANSPARENT
    );
    var defaultLayer = doc.layers[0];

    // 1) PHOTO_HEART (behind real 3D wood relief frame)
    var grpPhoto = doc.layerSets.add();
    grpPhoto.name = "PHOTO_HEART";
    try { defaultLayer.remove(); } catch (e0) {}
    POD_PS.placePngExact(doc, grpPhoto, new File(ASSETS_DIR.fsName + "/heart_photo_mask.png"), "HEART_PHOTO_MASK", true);
    POD_PS.placePhotoCoverInBox(
        doc, grpPhoto,
        new File(SAMPLES_DIR.fsName + "/couple_hero.png"),
        "HEART_PHOTO_IMAGE",
        336, 352, 1505, 1225, true, 0.0, DPI
    );
    var shadowLyr = POD_PS.placePngExact(doc, grpPhoto, new File(ASSETS_DIR.fsName + "/heart_inner_recess_shadow.png"), "Heart_Inner_Recess_Shadow", true);
    POD_PS.clipLayerToBelow(doc, shadowLyr);

    // 2) WOOD_FRAME_3D (real approved calligraphic 3D wood relief plaque)
    var grpWood = doc.layerSets.add();
    grpWood.name = "WOOD_FRAME_3D";
    grpWood.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    POD_PS.placePngExact(doc, grpWood, new File(ASSETS_DIR.fsName + "/wood_frame_" + slug + ".png"), "Wood_3D_Relief_Frame", true);

    // 3) CUSTOM_TEXT_3D (5 live editable text layers + toggleable decorative hearts, ALL with live 3D Bevel + Shadow)
    var grpText = doc.layerSets.add();
    grpText.name = "CUSTOM_TEXT_3D";
    grpText.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    var heartsLyr = POD_PS.placePngExact(doc, grpText, new File(ASSETS_DIR.fsName + "/heart_accents_" + slug + ".png"), "Decorative_Hearts", true);
    apply3DWoodLayerStyle(doc, heartsLyr, isRecessed);

    createCurvedTopNames(doc, grpText, "Noah & Chloe", fontScript, 50, textRgb, 506, 368, isRecessed);
    createCenteredLiveText(doc, grpText, "Left Text 1", "Drive", fontSerif, 78, textRgb, 528, 1244, isRecessed);
    createCenteredLiveText(doc, grpText, "Left Text 2", "Safe", fontScript, 92, textRgb, 528, 1336, isRecessed);
    createCenteredLiveText(doc, grpText, "Right Text 1", "I Love", fontScript, 78, textRgb, 1278, 1254, isRecessed);
    createCenteredLiveText(doc, grpText, "Right Text 2", "You", fontSerif, 78, textRgb, 1280, 1346, isRecessed);

    // 4) TEMPLATE (HIDE BEFORE EXPORT) — exact guides from D:\Phương\car visor.psd
    var grpTemp = doc.layerSets.add();
    grpTemp.name = "TEMPLATE (HIDE BEFORE EXPORT)";
    grpTemp.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    var khungLyr = POD_PS.placePngExact(doc, grpTemp, new File(ASSETS_DIR.fsName + "/template_khung.png"), "Khung", true);
    var previewLyr = POD_PS.placePngExact(doc, grpTemp, new File(ASSETS_DIR.fsName + "/template_preview.png"), "Preview", true);
    grpTemp.visible = false;

    // Export transparent print-ready PNG for showcase & die-cut verification
    var outPng = new File(PREVIEWS_DIR.fsName + "/" + slug + "_transparent.png");
    POD_PS.savePng(doc, outPng);

    if (saveGuides) {
        // Show clean yellow dashed SAFE ZONE frame (Khung) without giant opaque Preview overlay
        previewLyr.visible = false;
        grpTemp.visible = true;
        var outGuides = new File(PREVIEWS_DIR.fsName + "/" + slug + "_with_guides.png");
        POD_PS.savePng(doc, outGuides);
        grpTemp.visible = false;
        previewLyr.visible = true;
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
            buildOneColorway(COLORWAYS[i][0], COLORWAYS[i][1], COLORWAYS[i][2], fontScript, fontSerif, i === 0);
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
        alert("Hoan tat build 6 file PSD 3D van go!\nXem log tai: " + LOG_FILE.fsName);
    }
}

main();
