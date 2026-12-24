#target photoshop
app.displayDialogs = DialogModes.NO;

function savePNG(doc, outFile) {
    var opts = new PNGSaveOptions();
    opts.compression = 4;
    opts.interlaced = false;
    doc.saveAs(outFile, opts, true, Extension.LOWERCASE);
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
var logFile = new File(baseDir.fsName + "/_ps_log_cleanup_01_03_04.txt");

function logMsg(msg) {
    logFile.encoding = "UTF-8";
    logFile.open("a");
    logFile.writeln(msg);
    logFile.close();
}

if (logFile.exists) { logFile.remove(); }

var scenes = ["01_sage", "03_sage_cozy", "04_sage_wallet"];

try {
    for (var i = 0; i < scenes.length; i++) {
        var sid = scenes[i];
        var srcFile = new File(baseDir.fsName + "/orig_" + sid + "_clean_bg.png");
        var maskFile = new File(baseDir.fsName + "/orig_" + sid + "_cleanup_mask_1600.png");
        var outFile = new File(baseDir.fsName + "/orig_" + sid + "_clean_bg_v2.png");

        var doc = app.open(srcFile);
        var mDoc = app.open(maskFile);
        mDoc.selection.selectAll();
        mDoc.selection.copy();
        mDoc.close(SaveOptions.DONOTSAVECHANGES);

        app.activeDocument = doc;
        var tempChan = doc.channels.add();
        tempChan.name = "CleanupMask";
        doc.activeChannels = [tempChan];
        doc.paste();
        doc.selection.load(tempChan, SelectionType.REPLACE);
        doc.activeChannels = doc.componentChannels;
        tempChan.remove();

        doc.selection.feather(2.5);
        contentAwareFill();
        doc.selection.deselect();
        savePNG(doc, outFile);
        logMsg(sid + ": OK saved " + outFile.fsName);
        doc.close(SaveOptions.DONOTSAVECHANGES);
    }
    logMsg("DONE_ALL");
} catch (err) {
    logMsg("ERROR: " + err.toString() + " (line " + err.line + ")");
    try {
        while (app.documents.length > 0) {
            app.activeDocument.close(SaveOptions.DONOTSAVECHANGES);
        }
    } catch (ignored) {}
}
