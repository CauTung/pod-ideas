// Auto-PSD Builder (Pure ES3 ExtendScript) — Car Visor Music Clip
// Matches vendor template: D:\Con Quạ\Template Mẫu.psd (1200 x 1200 px @ 300 DPI, SAFE ZONE 50..1149)
// Outputs:
//   - 04_psd_output/Car_Visor_Music_Clip.psd (or override folder via ._output_override.tmp)
//   - 03_psd_assets/previews/Car_Visor_Music_Clip_transparent.png
//   - 03_psd_assets/previews/Car_Visor_Music_Clip_with_guides.png
#target photoshop
#include "ps_common_es3.jsxinc"

var DPI = 300;
var CANVAS_W = 1200;
var CANVAS_H = 1200;

var SCRIPT_DIR = new Folder(File($.fileName).parent.fsName);
var ASSETS_DIR = new Folder(SCRIPT_DIR.fsName + "/assets");
var SAMPLES_DIR = new Folder(SCRIPT_DIR.fsName + "/sample_photos");
var PREVIEWS_DIR = new Folder(SCRIPT_DIR.fsName + "/previews");
if (!PREVIEWS_DIR.exists) { PREVIEWS_DIR.create(); }

var OUT_DIR = POD_PS.resolveOutputFolder(SCRIPT_DIR, "../04_psd_output");
var LOG_FILE = new File(SCRIPT_DIR.fsName + "/build_psd.log");
var SILENT = POD_PS.isSilentRun(SCRIPT_DIR);
var logLines = [];

function logMsg(msg) {
    logLines.push(msg);
}

function flushLog() {
    POD_PS.writeUtf8File(LOG_FILE, logLines.join("\r\n") + "\r\n");
}

function applyMaskFromRgbaPng(doc, targetLayer, maskPngFile) {
    // Flatten RGBA white-on-transparent onto solid black -> copy -> temp alpha channel -> RvlS Layer Mask
    var mDoc = app.open(maskPngFile);
    var whiteBuf = null;
    try {
        if (mDoc.mode !== DocumentMode.RGB) { mDoc.changeMode(ChangeMode.RGB); }
        var blackLyr = mDoc.artLayers.add();
        blackLyr.move(mDoc.layers[mDoc.layers.length - 1], ElementPlacement.PLACEAFTER);
        mDoc.activeLayer = blackLyr;
        mDoc.selection.selectAll();
        mDoc.selection.fill(POD_PS.makeSolidColor(0, 0, 0));
        mDoc.selection.deselect();
        mDoc.flatten();
        mDoc.selection.selectAll();
        mDoc.selection.copy();
    } finally {
        mDoc.close(SaveOptions.DONOTSAVECHANGES);
    }

    app.activeDocument = doc;
    var tmpChan = doc.channels.add();
    tmpChan.name = "PlaqueMaskTmp";
    doc.activeChannels = [tmpChan];
    doc.paste();
    doc.selection.load(tmpChan, SelectionType.REPLACE);
    doc.activeChannels = doc.componentChannels;
    tmpChan.remove();

    doc.activeLayer = targetLayer;
    var desc = new ActionDescriptor();
    desc.putClass(POD_PS.cTID("Nw  "), POD_PS.cTID("Chnl"));
    var ref = new ActionReference();
    ref.putEnumerated(POD_PS.cTID("Chnl"), POD_PS.cTID("Chnl"), POD_PS.cTID("Msk "));
    desc.putReference(POD_PS.cTID("At  "), ref);
    desc.putEnumerated(POD_PS.cTID("Usng"), POD_PS.cTID("UsrM"), POD_PS.cTID("RvlS"));
    executeAction(POD_PS.cTID("Mk  "), desc, DialogModes.NO);
    doc.selection.deselect();
}

function addTextLeftAt(doc, group, name, content, fontPS, sizePx, rgb, leftX, topY, tracking) {
    var lyr = group.artLayers.add();
    lyr.kind = LayerKind.TEXT;
    lyr.name = name;
    var ti = lyr.textItem;
    ti.kind = TextType.POINTTEXT;
    ti.font = fontPS;
    ti.size = POD_PS.pxToPt(sizePx, DPI);
    ti.color = POD_PS.makeSolidColor(rgb[0], rgb[1], rgb[2]);
    ti.justification = Justification.LEFT;
    if (tracking) { ti.tracking = tracking; }
    ti.contents = content;
    POD_PS.moveToGroup(lyr, group, true);
    var b = lyr.bounds;
    lyr.translate(UnitValue(leftX - b[0].as("px"), "px"), UnitValue(topY - b[1].as("px"), "px"));
    return lyr;
}

function addTextRightAt(doc, group, name, content, fontPS, sizePx, rgb, rightX, topY) {
    var lyr = group.artLayers.add();
    lyr.kind = LayerKind.TEXT;
    lyr.name = name;
    var ti = lyr.textItem;
    ti.kind = TextType.POINTTEXT;
    ti.font = fontPS;
    ti.size = POD_PS.pxToPt(sizePx, DPI);
    ti.color = POD_PS.makeSolidColor(rgb[0], rgb[1], rgb[2]);
    ti.justification = Justification.RIGHT;
    ti.contents = content;
    POD_PS.moveToGroup(lyr, group, true);
    var b = lyr.bounds;
    lyr.translate(UnitValue(rightX - b[2].as("px"), "px"), UnitValue(topY - b[1].as("px"), "px"));
    return lyr;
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
        logMsg("Fonts: bold=" + fontBold + ", reg=" + fontReg);

        var doc = app.documents.add(
            UnitValue(CANVAS_W, "px"),
            UnitValue(CANVAS_H, "px"),
            DPI,
            "Car_Visor_Music_Clip",
            NewDocumentMode.RGB,
            DocumentFill.TRANSPARENT
        );

        // Remove default empty Layer 1 after creating our first group
        var defaultLayer = doc.layers[0];

        // 1) BG_COLLAGE_BW (8 clipped candid slots + Auto B&W Adjustment + Rounded Plaque Group Mask)
        var grpBg = doc.layerSets.add();
        grpBg.name = "BG_COLLAGE_BW";
        try { defaultLayer.remove(); } catch (e0) {}

        var bgSlots = [
            [1, 170,  52,  456,  340],
            [2, 456,  52,  744,  340],
            [3, 744,  52, 1030,  340],
            [4, 170, 340,  410,  792],
            [5, 790, 340, 1030,  792],
            [6, 170, 792,  456, 1148],
            [7, 456, 792,  744, 1148],
            [8, 744, 792, 1030, 1148]
        ];

        var i, slot, idx, x0, y0, x1, y1, subGrp;
        for (i = 0; i < bgSlots.length; i += 1) {
            slot = bgSlots[i];
            idx = slot[0];
            x0 = slot[1]; y0 = slot[2]; x1 = slot[3]; y1 = slot[4];
            subGrp = grpBg.layerSets.add();
            subGrp.name = "BG_" + idx;
            POD_PS.placePngAt(doc, subGrp, new File(ASSETS_DIR.fsName + "/bg_mask_" + idx + ".png"), "BG_" + idx + "_MASK", x0, y0, true);
            POD_PS.placePhotoCoverInBox(
                doc, subGrp,
                new File(SAMPLES_DIR.fsName + "/bg_0" + idx + ".png"),
                "BG_" + idx + "_IMAGE",
                x0, y0, x1, y1, true, 0.0, DPI
            );
        }

        // Apply rounded acrylic plaque mask strictly onto BG_COLLAGE_BW group
        applyMaskFromRgbaPng(doc, grpBg, new File(ASSETS_DIR.fsName + "/plaque_mask.png"));
        // Clip Auto Black & White adjustment strictly to BG_COLLAGE_BW (never touches HERO_PHOTO_COLOR!)
        POD_PS.addBlackAndWhiteAdjustmentClipped(doc, grpBg, "Black & White (Auto B&W Collage)", true);
        logMsg("Built BG_COLLAGE_BW with 8 clipped slots + plaque mask + Auto B&W adjustment.");

        // 2) HERO_PHOTO_COLOR (Soft card shadow + 488x488 square color hero portrait)
        var grpHero = doc.layerSets.add();
        grpHero.name = "HERO_PHOTO_COLOR";
        grpHero.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
        POD_PS.placePngExact(doc, grpHero, new File(ASSETS_DIR.fsName + "/hero_card_shadow.png"), "Hero_Drop_Shadow", true);
        POD_PS.placePngAt(doc, grpHero, new File(ASSETS_DIR.fsName + "/hero_mask.png"), "HERO_PHOTO_MASK", 356, 252, true);
        POD_PS.placePhotoCoverInBox(
            doc, grpHero,
            new File(SAMPLES_DIR.fsName + "/hero_color.png"),
            "HERO_PHOTO_IMAGE",
            356, 252, 844, 740, true, 0.0, DPI
        );
        logMsg("Built HERO_PHOTO_COLOR.");

        // 3) MUSIC_PLAYER_UI (Translucent dock + crisp icons + 4 editable Live Text layers)
        var grpUI = doc.layerSets.add();
        grpUI.name = "MUSIC_PLAYER_UI";
        grpUI.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
        POD_PS.placePngAt(doc, grpUI, new File(ASSETS_DIR.fsName + "/player_dark_dock.png"), "Player_Dark_Dock", 356, 740, true);
        POD_PS.placePngExact(doc, grpUI, new File(ASSETS_DIR.fsName + "/music_player_icons.png"), "Music_Player_Icons", true);

        var tSong = addTextLeftAt(doc, grpUI, "Song Title", "OUR FIRST VALENTINE", fontBold, 27, [255, 255, 255], 376, 764, 20);
        // Safety guard: ensure Song Title never touches the heart icon (x = 799)
        var tb = tSong.bounds;
        var maxTitleRight = 786;
        if (tb[2].as("px") > maxTitleRight) {
            var newSizePx = 27 * ((maxTitleRight - tb[0].as("px")) / (tb[2].as("px") - tb[0].as("px")));
            tSong.textItem.size = POD_PS.pxToPt(newSizePx, DPI);
            var nb = tSong.bounds;
            tSong.translate(UnitValue(376 - nb[0].as("px"), "px"), UnitValue(764 - nb[1].as("px"), "px"));
            logMsg("Auto-fit Song Title to " + newSizePx.toFixed(1) + " px to clear heart icon.");
        }
        addTextLeftAt(doc, grpUI, "Custom Text", "Drive Safe, I Love You", fontReg, 21, [232, 232, 238], 376, 800, 0);
        addTextLeftAt(doc, grpUI, "Time Start", "0:24", fontReg, 16, [212, 212, 220], 376, 859, 0);
        addTextRightAt(doc, grpUI, "Time End", "2:43", fontReg, 16, [212, 212, 220], 824, 859);
        logMsg("Built MUSIC_PLAYER_UI with 4 live text layers.");

        // 4) MUSIC_CODE_BAR (Isolated swappable black pill with generic headphone + soundwave code)
        var grpCode = doc.layerSets.add();
        grpCode.name = "MUSIC_CODE_BAR";
        grpCode.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
        POD_PS.placePngAt(doc, grpCode, new File(ASSETS_DIR.fsName + "/music_code_bar.png"), "Scannable_Code_Pill", 415, 982, true);
        logMsg("Built MUSIC_CODE_BAR.");

        // 5) Group-Temp (HIDE BEFORE EXPORT) — exact vendor SAFE ZONE guide from Template Mẫu.psd
        var grpTemp = doc.layerSets.add();
        grpTemp.name = "Group-Temp (HIDE BEFORE EXPORT)";
        grpTemp.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
        POD_PS.placePngAt(doc, grpTemp, new File(ASSETS_DIR.fsName + "/template_khung_guide.png"), "Khung", 0, 0, true);
        grpTemp.visible = false;

        // Save print-ready transparent preview (guides OFF)
        var outTransparentPng = new File(PREVIEWS_DIR.fsName + "/Car_Visor_Music_Clip_transparent.png");
        POD_PS.savePng(doc, outTransparentPng);
        logMsg("Saved transparent preview: " + outTransparentPng.fsName);

        // Save guide verification preview (guides ON)
        grpTemp.visible = true;
        var outGuidesPng = new File(PREVIEWS_DIR.fsName + "/Car_Visor_Music_Clip_with_guides.png");
        POD_PS.savePng(doc, outGuidesPng);
        logMsg("Saved guide preview: " + outGuidesPng.fsName);

        // Restore guides OFF before saving final PSD
        grpTemp.visible = false;
        var outPsd = new File(OUT_DIR.fsName + "/Car_Visor_Music_Clip.psd");
        POD_PS.savePsd(doc, outPsd);
        logMsg("Saved PSD: " + outPsd.fsName);
        logMsg("BUILD_OK");

        doc.close(SaveOptions.DONOTSAVECHANGES);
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
        alert("Hoan tat build Car_Visor_Music_Clip.psd!\nXem log tai: " + LOG_FILE.fsName);
    }
}

main();
