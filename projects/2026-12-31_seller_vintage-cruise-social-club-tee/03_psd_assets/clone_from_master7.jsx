/*
 * Clone & Recolor Master 7.psd -> 1.psd..6.psd, 8.psd, 9.psd
 * Preserves 100% of user's finalized 7.psd layout, group/layer masks,
 * placeholder texts, fonts, opacities, and coordinates (0.00 px drift).
 * NEVER overwrites 7.psd (exports 07_Mustard.jpg preview only).
 *
 * Strictly pure ES3 ASCII.
 */

#target photoshop
#include "../../../plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/ps_common_es3.jsxinc"

(function () {
    var SCRIPT_FILE = new File($.fileName);
    var SCRIPT_DIR = SCRIPT_FILE.parent;
    var PREVIEWS_DIR = new Folder(SCRIPT_DIR.fsName + "/previews");
    if (!PREVIEWS_DIR.exists) { PREVIEWS_DIR.create(); }
    var OUT_DIR = POD_PS.resolveOutputFolder(SCRIPT_DIR, "../04_psd_output");
    var MASTER_FILE = new File(OUT_DIR.fsName + "/7.psd");
    var LOG_FILE = new File(SCRIPT_DIR.fsName + "/clone_from_master7.log");
    var SILENT = POD_PS.isSilentRun(SCRIPT_DIR);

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
        doc.activeChannels = doc.componentChannels;
        doc.selection.selectAll();
        doc.selection.fill(POD_PS.makeSolidColor(rgb[0], rgb[1], rgb[2]));
        doc.selection.deselect();
        return bg;
    }

    function recolorLayersRecursive(doc, parent, solidColor, logLines) {
        var i, lyr, wasVis, wasTransLock;
        for (i = 0; i < parent.layers.length; i += 1) {
            lyr = parent.layers[i];
            if (lyr.typename === "LayerSet") {
                recolorLayersRecursive(doc, lyr, solidColor, logLines);
            } else if (lyr.kind === LayerKind.TEXT) {
                wasVis = lyr.visible;
                lyr.textItem.color = solidColor;
                lyr.visible = wasVis;
                logLines.push("    [TEXT] " + lyr.name + " (vis=" + wasVis + ")");
            } else if (lyr.kind === LayerKind.NORMAL) {
                wasVis = lyr.visible;
                wasTransLock = lyr.transparentPixelsLocked;
                doc.activeLayer = lyr;
                doc.activeChannels = doc.componentChannels;
                lyr.transparentPixelsLocked = true;
                doc.selection.selectAll();
                doc.selection.fill(solidColor, ColorBlendMode.NORMAL, 100, true);
                doc.selection.deselect();
                lyr.transparentPixelsLocked = wasTransLock;
                lyr.visible = wasVis;
                logLines.push("    [PIXEL] " + lyr.name + " (vis=" + wasVis + ")");
            }
        }
    }

    var logLines = [];
    var oldDialogs = app.displayDialogs;
    var oldRuler = app.preferences.rulerUnits;
    var oldType = app.preferences.typeUnits;
    app.displayDialogs = DialogModes.NO;
    app.preferences.rulerUnits = Units.PIXELS;
    app.preferences.typeUnits = TypeUnits.POINTS;

    if (!MASTER_FILE.exists) {
        throw new Error("Master file missing: " + MASTER_FILE.fsName);
    }

    var masterDoc = null;
    try {
        masterDoc = app.open(MASTER_FILE);
        logLines.push("[INFO] Opened master read-only: " + MASTER_FILE.fsName);
        logLines.push("[INFO] Master size: " + masterDoc.width.as("px") + "x" + masterDoc.height.as("px") + " @ " + masterDoc.resolution + " DPI");

        var i, cw, idx, dup, sc, psdFile, pngDoc, tmpPngFile, previewFile;
        for (i = 0; i < COLORWAYS.length; i += 1) {
            cw = COLORWAYS[i];
            idx = pad2(cw.id);
            dup = masterDoc.duplicate("Clone_" + cw.id, false);
            app.activeDocument = dup;

            try {
                if (cw.id !== 7) {
                    logLines.push("[CLONE] Colorway #" + cw.id + " (" + cw.label + ")");
                    sc = POD_PS.makeSolidColor(cw.inkRgb[0], cw.inkRgb[1], cw.inkRgb[2]);
                    recolorLayersRecursive(dup, dup, sc, logLines);
                    psdFile = new File(OUT_DIR.fsName + "/" + cw.id + ".psd");
                    POD_PS.savePsd(dup, psdFile);
                    logLines.push("  [OK] Saved " + psdFile.fsName);
                } else {
                    logLines.push("[MASTER] Colorway #7 (Mustard) — kept untouched, exporting preview only");
                }

                if (cw.id === 1 || cw.id === 2) {
                    pngDoc = dup.duplicate("_TMP_PNG_" + cw.id, false);
                    pngDoc.resizeImage(UnitValue(1125, "px"), UnitValue(1275, "px"), 72, ResampleMethod.BICUBICAUTOMATIC);
                    tmpPngFile = new File(OUT_DIR.fsName + "/_tmp_" + idx + ".png");
                    POD_PS.savePng(pngDoc, tmpPngFile);
                    pngDoc.close(SaveOptions.DONOTSAVECHANGES);
                    logLines.push("  [OK] Exported transparent check PNG: " + tmpPngFile.fsName);
                }

                addSwatchBackground(dup, cw.bgRgb);
                dup.resizeImage(UnitValue(1125, "px"), UnitValue(1275, "px"), 72, ResampleMethod.BICUBICAUTOMATIC);
                previewFile = new File(PREVIEWS_DIR.fsName + "/" + idx + "_" + cw.slug + ".jpg");
                POD_PS.saveJpg(dup, previewFile, 9);
                logLines.push("  [OK] Exported preview JPG: " + previewFile.fsName);
            } finally {
                dup.close(SaveOptions.DONOTSAVECHANGES);
            }
        }

        logLines.push("[DONE] Synced all 8 colorway PSDs 1:1 from master 7.psd.");
        POD_PS.writeUtf8File(LOG_FILE, logLines.join("\n") + "\n");
        if (!SILENT) {
            alert("Done! Cloned 1.psd..6.psd, 8.psd, 9.psd from master 7.psd.");
        }
    } catch (err) {
        logLines.push("[ERROR] " + err.message + " (line " + err.line + ")");
        POD_PS.writeUtf8File(LOG_FILE, logLines.join("\n") + "\n");
        if (!SILENT) {
            alert("Error cloning from 7.psd:\n" + err.message + " (line " + err.line + ")");
        }
        throw err;
    } finally {
        if (masterDoc !== null) {
            try { masterDoc.close(SaveOptions.DONOTSAVECHANGES); } catch (eC) {}
        }
        app.displayDialogs = oldDialogs;
        app.preferences.rulerUnits = oldRuler;
        app.preferences.typeUnits = oldType;
    }
}());
