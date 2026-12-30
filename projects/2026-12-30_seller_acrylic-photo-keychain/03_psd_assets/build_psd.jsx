/*
 * Auto-PSD Builder — Rectangular Acrylic Photo Keychain (3 Finishes)
 * Template: D:\Con Qua\1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd (1200x2400 @ 300 DPI)
 * Output:   bg1_Black.psd, bg2_White.psd, bg3_Clear.psd (identical structural_sig)
 * Pure ES3 ASCII — safe for Vietnamese paths on Windows.
 */
(function () {
    var TEMPLATE_PATH = "D:/Con Qu\u1EA1/1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd";
    var PROJ_ROOT = "D:/T\u00e0i Li\u1ec7u/pod-ideas/projects/2026-12-30_seller_acrylic-photo-keychain";
    var ASSETS_DIR = PROJ_ROOT + "/03_psd_assets/assets";
    var PREVIEWS_DIR = PROJ_ROOT + "/03_psd_assets/previews";
    var OUT_DIR = PROJ_ROOT + "/04_psd_output";
    var LOG_FILE = new File(OUT_DIR + "/build_psd.log");
    var LOG_LINES = [];

    function logMsg(msg) {
        LOG_LINES.push(msg);
    }

    function flushLog() {
        LOG_FILE.encoding = "UTF8";
        if (LOG_FILE.open("w")) {
            LOG_FILE.write(LOG_LINES.join("\r\n") + "\r\n");
            LOG_FILE.close();
        }
    }

    function cTID(s) { return app.charIDToTypeID(s); }
    function sTID(s) { return app.stringIDToTypeID(s); }

    function makeSolidColor(r, g, b) {
        var sc = new SolidColor();
        sc.rgb.red = r;
        sc.rgb.green = g;
        sc.rgb.blue = b;
        return sc;
    }

    function pxToPt(px, dpi) {
        return (px * 72.0) / dpi;
    }

    function moveToGroup(layer, group, toTop) {
        if (!group) { return layer; }
        layer.move(group, toTop ? ElementPlacement.INSIDE : ElementPlacement.PLACEATEND);
        return layer;
    }

    function placePngExact(doc, group, filePath, layerName, visible) {
        var f = new File(filePath);
        if (!f.exists) {
            throw new Error("Missing PNG asset: " + f.fsName);
        }
        var srcDoc = app.open(f);
        try {
            if (srcDoc.mode !== DocumentMode.RGB) {
                srcDoc.changeMode(ChangeMode.RGB);
            }
            if (srcDoc.activeLayer.isBackgroundLayer) {
                srcDoc.activeLayer.isBackgroundLayer = false;
            }
            var dup = srcDoc.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
            app.activeDocument = doc;
            dup.name = layerName;
            if (group) {
                moveToGroup(dup, group, true);
            }
            dup.visible = (visible !== false);
            return dup;
        } finally {
            srcDoc.close(SaveOptions.DONOTSAVECHANGES);
        }
    }

    function clipLayerToBelow(doc, layer) {
        doc.activeLayer = layer;
        try {
            var d = new ActionDescriptor();
            var r = new ActionReference();
            r.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
            d.putReference(cTID("null"), r);
            executeAction(cTID("GrpL"), d, DialogModes.NO);
        } catch (eG) {
            try { layer.grouped = true; } catch (eG2) {}
        }
        return layer.grouped;
    }

    function addBlackAndWhiteClipped(doc, group, layerName, visible) {
        var mkDesc = new ActionDescriptor();
        var mkRef = new ActionReference();
        mkRef.putClass(cTID("AdjL"));
        mkDesc.putReference(cTID("null"), mkRef);

        var adjDesc = new ActionDescriptor();
        var bwDesc = new ActionDescriptor();
        bwDesc.putInteger(cTID("Rd  "), 40);
        bwDesc.putInteger(cTID("Yllw"), 60);
        bwDesc.putInteger(cTID("Grn "), 40);
        bwDesc.putInteger(cTID("Cyn "), 60);
        bwDesc.putInteger(cTID("Bl  "), 20);
        bwDesc.putInteger(cTID("Mgnt"), 80);
        bwDesc.putBoolean(sTID("useTint"), false);
        adjDesc.putObject(cTID("Type"), sTID("blackAndWhite"), bwDesc);
        mkDesc.putObject(cTID("Usng"), cTID("AdjL"), adjDesc);
        executeAction(cTID("Mk  "), mkDesc, DialogModes.NO);

        var bwLayer = doc.activeLayer;
        bwLayer.name = layerName;
        if (group) {
            moveToGroup(bwLayer, group, true);
        }
        bwLayer.grouped = true;
        bwLayer.visible = (visible === true);
        return bwLayer;
    }

    function buildFontMap() {
        var map = {};
        var i;
        for (i = 0; i < app.fonts.length; i += 1) {
            var fn = app.fonts[i].postScriptName;
            if (fn) {
                map[fn.toLowerCase()] = fn;
            }
        }
        return map;
    }

    function resolveFont(fontMap, candidates) {
        var i, k;
        for (i = 0; i < candidates.length; i += 1) {
            k = candidates[i].toLowerCase();
            if (fontMap.hasOwnProperty(k)) {
                return fontMap[k];
            }
        }
        for (i = 0; i < candidates.length; i += 1) {
            k = candidates[i].toLowerCase();
            for (var mk in fontMap) {
                if (fontMap.hasOwnProperty(mk) && mk.indexOf(k) !== -1) {
                    return fontMap[mk];
                }
            }
        }
        return candidates[candidates.length - 1];
    }

    function createCenteredText(doc, group, layerName, textStr, fontPS, sizePx, dpi, rgb, centerX, centerY, tracking, maxWidthPx) {
        var lyr = doc.artLayers.add();
        lyr.kind = LayerKind.TEXT;
        lyr.name = layerName;
        moveToGroup(lyr, group, true);

        var ti = lyr.textItem;
        ti.kind = TextType.POINTTEXT;
        ti.font = fontPS;
        ti.size = pxToPt(sizePx, dpi);
        ti.color = makeSolidColor(rgb[0], rgb[1], rgb[2]);
        ti.antiAliasMethod = AntiAlias.SMOOTH;
        ti.justification = Justification.CENTER;
        if (tracking !== 0) {
            ti.tracking = tracking;
        }
        ti.contents = textStr;
        ti.position = [UnitValue(centerX, "px"), UnitValue(centerY, "px")];

        var b = lyr.bounds;
        var w = b[2].as("px") - b[0].as("px");
        if (maxWidthPx && w > maxWidthPx) {
            var sc = (maxWidthPx / w) * 100.0;
            lyr.resize(sc, sc, AnchorPosition.MIDDLECENTER);
            b = lyr.bounds;
        }
        var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
        var curCy = (b[1].as("px") + b[3].as("px")) / 2.0;
        lyr.translate(UnitValue(centerX - curCx, "px"), UnitValue(centerY - curCy, "px"));
        return lyr;
    }

    function findTopLayerSet(doc, exactName) {
        var i;
        for (i = 0; i < doc.layerSets.length; i += 1) {
            if (doc.layerSets[i].name === exactName) {
                return doc.layerSets[i];
            }
        }
        return null;
    }

    function saveTransparentPng(doc, fileObj) {
        var opts = new ExportOptionsSaveForWeb();
        opts.format = SaveDocumentType.PNG;
        opts.PNG8 = false;
        opts.transparency = true;
        opts.interlaced = false;
        opts.quality = 100;
        doc.exportDocument(fileObj, ExportType.SAVEFORWEB, opts);
    }

    function saveCompositePreviewOnStone(doc, fileObj, stoneRgb, keyHint) {
        // Insert temporary stone background at bottom strictly for visual QA preview, then remove
        var bg = doc.artLayers.add();
        bg.name = "_TMP_STONE_BG";
        bg.move(doc.layers[doc.layers.length - 1], ElementPlacement.PLACEAFTER);
        doc.activeLayer = bg;
        doc.selection.selectAll();
        doc.selection.fill(makeSolidColor(stoneRgb[0], stoneRgb[1], stoneRgb[2]));
        doc.selection.deselect();
        try {
            var jpgOpts = new JPEGSaveOptions();
            jpgOpts.quality = 9;
            jpgOpts.embedColorProfile = true;
            jpgOpts.formatOptions = FormatOptions.STANDARDBASELINE;
            doc.saveAs(fileObj, jpgOpts, true, Extension.LOWERCASE);
        } finally {
            bg.remove();
        }
        logMsg("  Saved preview (" + keyHint + "): " + fileObj.name);
    }

    var VARIANTS = [
        {
            name: "bg1_Black",
            bodyPng: "body_black.png",
            bodyVisible: true,
            dashPng: "divider_dash_white.png",
            inkRgb: [246, 245, 240],
            exportFontProofs: true
        },
        {
            name: "bg2_White",
            bodyPng: "body_white.png",
            bodyVisible: true,
            dashPng: "divider_dash_dark.png",
            inkRgb: [25, 25, 29],
            exportFontProofs: false
        },
        {
            name: "bg3_Clear",
            bodyPng: "body_clear_preview.png",
            bodyVisible: false,
            dashPng: "divider_dash_dark.png",
            inkRgb: [25, 25, 29],
            exportFontProofs: false
        }
    ];

    var oldRuler = app.preferences.rulerUnits;
    var oldType = app.preferences.typeUnits;
    var oldDialog = app.displayDialogs;

    try {
        app.preferences.rulerUnits = Units.PIXELS;
        app.preferences.typeUnits = TypeUnits.POINTS;
        app.displayDialogs = DialogModes.NO;

        var fontMap = buildFontMap();
        var font1 = resolveFont(fontMap, ["BebasNeue-Regular", "BebasKai", "AgencyFB-Reg", "ArialNarrow-Bold"]);
        var font2 = resolveFont(fontMap, ["DancingScript-Bold", "Allura-Regular", "AlexBrush-Regular", "BrushScriptMT"]);
        var font3 = resolveFont(fontMap, ["Georgia-BoldItalic", "Georgia-Italic", "AppleGaramond-BoldItalic", "TimesNewRomanPS-BoldItalicMT"]);
        var fontSub = resolveFont(fontMap, ["CenturyGothic", "Montserrat-Medium", "Calibri", "ArialMT"]);

        logMsg("Resolved fonts:");
        logMsg("  Font 1 (Minimal Tall Sans): " + font1);
        logMsg("  Font 2 (Script):            " + font2);
        logMsg("  Font 3 (Italic Serif):      " + font3);
        logMsg("  Subtitle (Name/Date):       " + fontSub);

        var tplFile = new File(TEMPLATE_PATH);
        if (!tplFile.exists) {
            throw new Error("Factory template not found: " + tplFile.fsName);
        }

        var vIdx;
        for (vIdx = 0; vIdx < VARIANTS.length; vIdx += 1) {
            var v = VARIANTS[vIdx];
            logMsg("=== Building " + v.name + ".psd ===");
            var doc = app.open(tplFile);
            try {
                var dpi = doc.resolution;
                logMsg("  Opened template: " + doc.width.as("px") + "x" + doc.height.as("px") + " @ " + dpi + " DPI");

                // 1. Hide Group-Temp (keep intact for factory inspection!)
                var grpTemp = findTopLayerSet(doc, "Group-Temp");
                if (grpTemp) {
                    grpTemp.visible = false;
                }

                // 2. Top-half solid pure black FILE CUT (top-level layer matching exact photoshop-agent convention)
                var lyrCut = placePngExact(
                    doc,
                    null,
                    ASSETS_DIR + "/file_cut_solid_black.png",
                    "FILE CUT (kh\u00f4ng c\u1ea7n s\u1eeda)",
                    true
                );

                // 3. Bottom-half FILE DESIGN group
                var grpDesign = doc.layerSets.add();
                grpDesign.name = "FILE DESIGN";

                // 3a. Keychain body base (hidden for Clear so transparent PNG exports cleanly!)
                var lyrBody = placePngExact(
                    doc,
                    grpDesign,
                    ASSETS_DIR + "/" + v.bodyPng,
                    "Keychain_Base_Body",
                    v.bodyVisible
                );

                // 3b. Khung Anh (ORIGINAL_CLIP container with real clipped photo base + B&W adjustment toggle)
                var grpPhoto = grpDesign.layerSets.add();
                grpPhoto.name = "Khung \u1ea2nh";
                grpPhoto.move(lyrBody, ElementPlacement.PLACEBEFORE);

                var lyrMask = placePngExact(
                    doc,
                    grpPhoto,
                    ASSETS_DIR + "/photo_1_mask.png",
                    "PHOTO_1_MASK",
                    true
                );
                var lyrPhoto = placePngExact(
                    doc,
                    grpPhoto,
                    ASSETS_DIR + "/sample_couple_photo.png",
                    "PHOTO_1_IMAGE",
                    true
                );
                lyrPhoto.grouped = true;
                var lyrBW = addBlackAndWhiteClipped(doc, grpPhoto, "Black & White", false);
                if (lyrBW !== grpPhoto.layers[0]) {
                    lyrBW.move(lyrPhoto, ElementPlacement.PLACEBEFORE);
                }
                doc.activeLayer = lyrBW;
                lyrBW.grouped = true;
                var hdDesc = new ActionDescriptor();
                var hdList = new ActionList();
                var hdRef = new ActionReference();
                hdRef.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
                hdList.putReference(hdRef);
                hdDesc.putList(cTID("null"), hdList);
                executeAction(cTID("Hd  "), hdDesc, DialogModes.NO);
                logMsg("  Black & White clipped=" + lyrBW.grouped + " vis=" + lyrBW.visible);

                // 3c. Minimalist pill divider dash
                var lyrDash = placePngExact(
                    doc,
                    grpDesign,
                    ASSETS_DIR + "/" + v.dashPng,
                    "Divider_Dash",
                    true
                );
                lyrDash.move(grpPhoto, ElementPlacement.PLACEBEFORE);

                // 3d. Text group containing Font 1 / Font 2 / Font 3 (matches toggleFontGroupVariant!)
                var grpText = grpDesign.layerSets.add();
                grpText.name = "Text";
                grpText.move(lyrDash, ElementPlacement.PLACEBEFORE);

                // Create in reverse order (Font 3 -> Font 2 -> Font 1) so all 3 stay INSIDE [Group] Text cleanly!
                var fontSpecs = [
                    { name: "Font 3", vis: false, fPS: font3, txt: "I'm yours, always", sz: 54, cy: 2136, trk: 10, maxW: 560 },
                    { name: "Font 2", vis: false, fPS: font2, txt: "I'm yours, always", sz: 66, cy: 2136, trk: 0,  maxW: 560 },
                    { name: "Font 1", vis: true,  fPS: font1, txt: "I'M YOURS, ALWAYS", sz: 62, cy: 2138, trk: 30, maxW: 560 }
                ];

                var fIdx;
                var fontGroupsByName = {};
                for (fIdx = 0; fIdx < fontSpecs.length; fIdx += 1) {
                    var fs = fontSpecs[fIdx];
                    var fg = grpText.layerSets.add();
                    fg.name = fs.name;
                    createCenteredText(doc, fg, "Custom Name or Date", "OLIVIA & JOSH", fontSub, 34, dpi, v.inkRgb, 600, 2248, 120, 520);
                    createCenteredText(doc, fg, "Custom Text", fs.txt, fs.fPS, fs.sz, dpi, v.inkRgb, 600, fs.cy, fs.trk, fs.maxW);
                    fg.visible = fs.vis;
                    fontGroupsByName[fs.name] = fg;
                }
                var fontGroups = [fontGroupsByName["Font 1"], fontGroupsByName["Font 2"], fontGroupsByName["Font 3"]];

                // Top-level stacking: FILE CUT top, FILE DESIGN middle, Group-Temp bottom (hidden)
                if (lyrCut !== doc.layers[0]) {
                    lyrCut.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
                }
                if (grpDesign !== lyrCut) {
                    grpDesign.move(lyrCut, ElementPlacement.PLACEAFTER);
                }
                if (grpTemp) {
                    var lastTop = doc.layers[doc.layers.length - 1];
                    if (grpTemp !== lastTop) {
                        grpTemp.move(lastTop, ElementPlacement.PLACEAFTER);
                    }
                    grpTemp.visible = false;
                }

                doc.activeLayer = fontGroups[0].layers[0];

                // Save production PSD
                var psdFile = new File(OUT_DIR + "/" + v.name + ".psd");
                var psdOpts = new PhotoshopSaveOptions();
                psdOpts.layers = true;
                psdOpts.embedColorProfile = true;
                psdOpts.alphaChannels = true;
                psdOpts.maximizeCompatibility = true;
                doc.saveAs(psdFile, psdOpts, true, Extension.LOWERCASE);
                logMsg("  SAVED PSD: " + psdFile.fsName);

                // Export print-ready transparent PNG (exact 1200x2400)
                var printPng = new File(PREVIEWS_DIR + "/" + v.name + "_print.png");
                saveTransparentPng(doc, printPng);
                logMsg("  SAVED PRINT PNG: " + printPng.name);

                // Export warm stone visual QA preview (showing Clear acrylic tint if hidden body)
                if (!v.bodyVisible) { lyrBody.visible = true; }
                saveCompositePreviewOnStone(doc, new File(PREVIEWS_DIR + "/" + v.name + "_font1.jpg"), [229, 225, 217], v.name + " Font1");
                if (!v.bodyVisible) { lyrBody.visible = false; }

                // Export Font 2, Font 3, and B&W toggle proof previews from bg1_Black
                if (v.exportFontProofs) {
                    fontGroups[0].visible = false;
                    fontGroups[1].visible = true;
                    saveCompositePreviewOnStone(doc, new File(PREVIEWS_DIR + "/proof_font2_script.jpg"), [229, 225, 217], "Font2 Script");

                    fontGroups[1].visible = false;
                    fontGroups[2].visible = true;
                    saveCompositePreviewOnStone(doc, new File(PREVIEWS_DIR + "/proof_font3_serif.jpg"), [229, 225, 217], "Font3 Serif");

                    fontGroups[2].visible = false;
                    fontGroups[0].visible = true;
                    lyrBW.visible = true;
                    saveCompositePreviewOnStone(doc, new File(PREVIEWS_DIR + "/proof_bw_toggle.jpg"), [229, 225, 217], "B&W Toggle");
                    lyrBW.visible = false;
                }
            } finally {
                doc.close(SaveOptions.DONOTSAVECHANGES);
            }
        }
        logMsg("ALL_DONE_OK");
    } catch (err) {
        logMsg("ERROR: " + err.message + " (line " + err.line + ")");
    } finally {
        flushLog();
        app.preferences.rulerUnits = oldRuler;
        app.preferences.typeUnits = oldType;
        app.displayDialogs = oldDialog;
    }
}());
