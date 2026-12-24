// Photoshop 2023 ES3 ExtendScript:
// 1. Upscale orig_02_pink_raw_sq.png (554x554) -> 1600x1600 using Preserve Details 2.0
//    (fallback: bicubicSmoother) and save orig_02_pink_1600.png
// 2. Load orig_02_old_cards_mask_1600.png as selection and run Content-Aware Fill
//    to remove the 2 old vertical cards cleanly, saving orig_02_pink_clean_bg.png
#target photoshop
app.displayDialogs = DialogModes.NO;

function savePNG(doc, outFile) {
    var opts = new PNGSaveOptions();
    opts.compression = 4;
    opts.interlaced = false;
    doc.saveAs(outFile, opts, true, Extension.LOWERCASE);
}

function resizePreserveDetails2(doc, targetPx) {
    try {
        // ActionManager call for Preserve Details 2.0 ("deepUpscale")
        var idImgS = charIDToTypeID("ImgS");
        var desc = new ActionDescriptor();
        desc.putUnitDouble(charIDToTypeID("Wdth"), charIDToTypeID("#Pxl"), targetPx);
        desc.putUnitDouble(charIDToTypeID("Hght"), charIDToTypeID("#Pxl"), targetPx);
        desc.putBoolean(stringIDToTypeID("scaleStyles"), true);
        desc.putBoolean(charIDToTypeID("CnsP"), true);
        desc.putEnumerated(charIDToTypeID("Intr"), charIDToTypeID("Intp"), stringIDToTypeID("deepUpscale"));
        desc.putInteger(stringIDToTypeID("noise"), 15);
        executeAction(idImgS, desc, DialogModes.NO);
        return "deepUpscale";
    } catch (e1) {
        try {
            doc.resizeImage(UnitValue(targetPx, "px"), UnitValue(targetPx, "px"), 72, ResampleMethod.BICUBICSMOOTHER);
            return "bicubicSmoother";
        } catch (e2) {
            doc.resizeImage(UnitValue(targetPx, "px"), UnitValue(targetPx, "px"), 72, ResampleMethod.BICUBIC);
            return "bicubic";
        }
    }
}

function contentAwareFill() {
    var idFl = charIDToTypeID("Fl  ");
    var desc = new ActionDescriptor();
    desc.putEnumerated(charIDToTypeID("Usng"), charIDToTypeID("FlCn"), stringIDToTypeID("contentAware"));
    desc.putBoolean(stringIDToTypeID("contentAwareColorAdaptationFill"), true);
    desc.putBoolean(stringIDToTypeID("contentAwareRotateFill"), false);
    desc.putBoolean(stringIDToTypeID("contentAwareScaleFill"), false);
    desc.putBoolean(stringIDToTypeID("contentAwareMirrorFill"), false);
    desc.putUnitDouble(charIDToTypeID("Opct"), charIDToTypeID("#Prc"), 100.0);
    desc.putEnumerated(charIDToTypeID("Md  "), charIDToTypeID("BlnM"), charIDToTypeID("Nrml"));
    executeAction(idFl, desc, DialogModes.NO);
}

var baseDir = new Folder(File($.fileName).parent.fsName);
var rawFile = new File(baseDir.fsName + "/orig_02_pink_raw_sq.png");
var maskFile = new File(baseDir.fsName + "/orig_02_old_cards_mask_1600.png");
var out1600 = new File(baseDir.fsName + "/orig_02_pink_1600.png");
var outClean = new File(baseDir.fsName + "/orig_02_pink_clean_bg.png");
var logFile = new File(baseDir.fsName + "/_ps_log.txt");

function logMsg(msg) {
    logFile.encoding = "UTF-8";
    logFile.open("a");
    logFile.writeln(msg);
    logFile.close();
}

if (logFile.exists) { logFile.remove(); }

try {
    var doc = app.open(rawFile);
    var method = resizePreserveDetails2(doc, 1600);
    logMsg("Resized 1600x1600 using: " + method);
    savePNG(doc, out1600);

    // Load mask file as selection via temporary channel
    var mDoc = app.open(maskFile);
    mDoc.selection.selectAll();
    mDoc.selection.copy();
    mDoc.close(SaveOptions.DONOTSAVECHANGES);

    app.activeDocument = doc;
    var tempChan = doc.channels.add();
    tempChan.name = "OldCardMask";
    doc.activeChannels = [tempChan];
    doc.paste();
    doc.selection.load(tempChan, SelectionType.REPLACE);
    doc.activeChannels = doc.componentChannels;
    tempChan.remove();

    // Small 2px feather for silky seamless blend at card edges
    doc.selection.feather(1.5);

    contentAwareFill();
    doc.selection.deselect();
    savePNG(doc, outClean);
    logMsg("OK: Saved " + outClean.fsName);

    doc.close(SaveOptions.DONOTSAVECHANGES);
} catch (err) {
    logMsg("ERROR: " + err.toString() + " (line " + err.line + ")");
    try {
        if (app.documents.length > 0) {
            app.activeDocument.close(SaveOptions.DONOTSAVECHANGES);
        }
    } catch (ignored) {}
}
