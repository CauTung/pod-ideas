#target photoshop
app.displayDialogs = DialogModes.NO;
function savePNG(doc, outFile) {
    var opts = new PNGSaveOptions(); opts.compression = 4; opts.interlaced = false;
    doc.saveAs(outFile, opts, true, Extension.LOWERCASE);
}
function caf() {
    var desc = new ActionDescriptor();
    desc.putEnumerated(charIDToTypeID("Usng"), charIDToTypeID("FlCn"), stringIDToTypeID("contentAware"));
    desc.putBoolean(stringIDToTypeID("contentAwareColorAdaptationFill"), true);
    desc.putUnitDouble(charIDToTypeID("Opct"), charIDToTypeID("#Prc"), 100.0);
    desc.putEnumerated(charIDToTypeID("Md  "), charIDToTypeID("BlnM"), charIDToTypeID("Nrml"));
    executeAction(charIDToTypeID("Fl  "), desc, DialogModes.NO);
}
var baseDir = new Folder(File($.fileName).parent.fsName);
var logFile = new File(baseDir.fsName + "/_ps_log_p3.txt");
if (logFile.exists) { logFile.remove(); }
function log(m) { logFile.encoding = "UTF-8"; logFile.open("a"); logFile.writeln(m); logFile.close(); }
try {
    var pairs = [
        ["orig_01_sage_clean_bg_v2.png", "orig_01_p3_mask.png", "orig_01_sage_clean_bg_v3.png"],
        ["orig_04_sage_wallet_clean_bg_v2.png", "orig_04_p3_mask.png", "orig_04_sage_wallet_clean_bg_v3.png"]
    ];
    for (var i = 0; i < pairs.length; i++) {
        var doc = app.open(new File(baseDir.fsName + "/" + pairs[i][0]));
        var mDoc = app.open(new File(baseDir.fsName + "/" + pairs[i][1]));
        mDoc.selection.selectAll(); mDoc.selection.copy(); mDoc.close(SaveOptions.DONOTSAVECHANGES);
        app.activeDocument = doc;
        var ch = doc.channels.add(); ch.name = "P3"; doc.activeChannels = [ch]; doc.paste();
        doc.selection.load(ch, SelectionType.REPLACE); doc.activeChannels = doc.componentChannels; ch.remove();
        doc.selection.feather(2.5); caf(); doc.selection.deselect();
        savePNG(doc, new File(baseDir.fsName + "/" + pairs[i][2]));
        log("OK " + pairs[i][2]);
        doc.close(SaveOptions.DONOTSAVECHANGES);
    }
    log("DONE_ALL");
} catch (e) { log("ERROR " + e.toString()); }
