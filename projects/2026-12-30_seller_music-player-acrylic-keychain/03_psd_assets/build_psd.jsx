/*
 * Auto-PSD Builder — Music Player Clear Acrylic Keychain (Square & Vinyl Disc x Black/White Ink)
 * Template: D:\Con Qua\1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd (1200x2400 @ 300 DPI)
 * Outputs:  bg1_Square_Black.psd, bg2_Square_White.psd, bg3_Vinyl_Black.psd, bg4_Vinyl_White.psd
 *           (identical structural_sig across all 4 PSDs; NO Spotify code!)
 * Pure ES3 ASCII — safe for Vietnamese paths on Windows.
 */
(function () {
    var TEMPLATE_PATH = "D:/Con Qu\u1EA1/1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd";
    var PROJ_ROOT = "D:/T\u00e0i Li\u1ec7u/pod-ideas/projects/2026-12-30_seller_music-player-acrylic-keychain";
    var ASSETS_DIR = PROJ_ROOT + "/03_psd_assets/assets";
    var PREVIEWS_DIR = PROJ_ROOT + "/03_psd_assets/previews";
    var OUT_DIR = PROJ_ROOT + "/04_psd_output";

    // Optional output directory override from run_build_psd.bat (UTF-8 no BOM)
    var overrideFile = new File(PROJ_ROOT + "/03_psd_assets/._output_override.tmp");
    if (overrideFile.exists) {
        overrideFile.encoding = "UTF8";
        if (overrideFile.open("r")) {
            var ov = overrideFile.read().replace(/^\uFEFF/, "").replace(/^\s+|\s+$/g, "");
            overrideFile.close();
            if (ov.length > 0) {
                OUT_DIR = ov.replace(/\\/g, "/");
            }
        }
    }

    var outFolder = new Folder(OUT_DIR);
    if (!outFolder.exists) {
        outFolder.create();
    }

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

    function placePhotoCover(doc, group, filePath, layerName, boxCx, boxCy, targetBoxW, targetBoxH) {
        var f = new File(filePath);
        if (!f.exists) {
            throw new Error("Missing photo asset: " + f.fsName);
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
            var b = dup.bounds;
            var curW = b[2].as("px") - b[0].as("px");
            var curH = b[3].as("px") - b[1].as("px");
            if (curW > 0 && curH > 0) {
                var sc = Math.max(targetBoxW / curW, targetBoxH / curH) * 100.0;
                dup.resize(sc, sc, AnchorPosition.MIDDLECENTER);
                b = dup.bounds;
                var cX = (b[0].as("px") + b[2].as("px")) / 2.0;
                var cY = (b[1].as("px") + b[3].as("px")) / 2.0;
                dup.translate(UnitValue(boxCx - cX, "px"), UnitValue(boxCy - cY, "px"));
            }
            dup.visible = true;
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
        clipLayerToBelow(doc, bwLayer);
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

    function createLeftText(doc, group, layerName, textStr, fontPS, sizePx, dpi, rgb, leftX, centerY, tracking, maxWidthPx) {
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
        ti.justification = Justification.LEFT;
        if (tracking !== 0) {
            ti.tracking = tracking;
        }
        ti.contents = textStr;
        ti.position = [UnitValue(leftX, "px"), UnitValue(centerY, "px")];

        var b = lyr.bounds;
        var w = b[2].as("px") - b[0].as("px");
        if (maxWidthPx && w > maxWidthPx) {
            var sc = (maxWidthPx / w) * 100.0;
            lyr.resize(sc, sc, AnchorPosition.MIDDLELEFT);
            b = lyr.bounds;
        }
        var curLeft = b[0].as("px");
        var curCy = (b[1].as("px") + b[3].as("px")) / 2.0;
        lyr.translate(UnitValue(leftX - curLeft, "px"), UnitValue(centerY - curCy, "px"));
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

    function saveQaJpgOnStone(doc, fileObj, stoneRgb, keyHint) {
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
        logMsg("  Saved QA preview (" + keyHint + "): " + fileObj.name);
    }

    var VARIANTS = [
        {
            name: "bg1_Square_Black",
            maskPng: "photo_mask_square.png",
            uiPng: "music_player_ui_black.png",
            vinylVisible: false,
            photoBox: 580,
            inkRgb: [22, 22, 26],
            qaStoneRgb: [223, 219, 211]
        },
        {
            name: "bg2_Square_White",
            maskPng: "photo_mask_square.png",
            uiPng: "music_player_ui_white.png",
            vinylVisible: false,
            photoBox: 580,
            inkRgb: [248, 248, 246],
            qaStoneRgb: [58, 61, 66]
        },
        {
            name: "bg3_Vinyl_Black",
            maskPng: "photo_mask_vinyl.png",
            uiPng: "music_player_ui_black.png",
            vinylVisible: true,
            photoBox: 310,
            inkRgb: [22, 22, 26],
            qaStoneRgb: [223, 219, 211]
        },
        {
            name: "bg4_Vinyl_White",
            maskPng: "photo_mask_vinyl.png",
            uiPng: "music_player_ui_white.png",
            vinylVisible: true,
            photoBox: 310,
            inkRgb: [248, 248, 246],
            qaStoneRgb: [58, 61, 66]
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
        var fontTitle = resolveFont(fontMap, ["SegoeUI-Bold", "Montserrat-Bold", "Calibri-Bold", "Arial-BoldMT"]);
        var fontSub = resolveFont(fontMap, ["SegoeUI", "Montserrat-Regular", "Calibri", "ArialMT"]);

        logMsg("Resolved fonts:");
        logMsg("  Song Title:  " + fontTitle);
        logMsg("  Custom Text: " + fontSub);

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

                // 1. Hide Group-Temp (factory guides preserved)
                var grpTemp = findTopLayerSet(doc, "Group-Temp");
                if (grpTemp) {
                    grpTemp.visible = false;
                }

                // 2. Top-half solid pure black FILE CUT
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

                // 3a. Frosted clear acrylic preview helper (OFF by default so print PNG is 100% transparent!)
                var lyrClearPrev = placePngExact(
                    doc,
                    grpDesign,
                    ASSETS_DIR + "/body_clear_preview.png",
                    "Clear_Acrylic_Preview",
                    false
                );

                // 3b. Khung Anh (ORIGINAL_CLIP group with clipped sample photo + B&W adjustment toggle)
                var grpPhoto = grpDesign.layerSets.add();
                grpPhoto.name = "Khung \u1ea2nh";
                grpPhoto.move(lyrClearPrev, ElementPlacement.PLACEBEFORE);

                var lyrMask = placePngExact(
                    doc,
                    grpPhoto,
                    ASSETS_DIR + "/" + v.maskPng,
                    "PHOTO_1_MASK",
                    true
                );
                var lyrPhoto = placePhotoCover(
                    doc,
                    grpPhoto,
                    ASSETS_DIR + "/sample_couple_photo.png",
                    "PHOTO_1_IMAGE",
                    600,
                    1688,
                    v.photoBox,
                    v.photoBox
                );
                lyrPhoto.grouped = true;

                var lyrBW = addBlackAndWhiteClipped(doc, grpPhoto, "Black & White", false);
                if (lyrBW !== grpPhoto.layers[0]) {
                    lyrBW.move(lyrPhoto, ElementPlacement.PLACEBEFORE);
                }
                clipLayerToBelow(doc, lyrBW);
                lyrBW.visible = false;
                logMsg("  Black & White clipped=" + lyrBW.grouped + " vis=" + lyrBW.visible);

                // 3c. Vinyl Disc Ring placed ABOVE Khung Anh so its inner lip covers the +3px bleed cleanly!
                var lyrVinyl = placePngExact(
                    doc,
                    grpDesign,
                    ASSETS_DIR + "/vinyl_disc_ring.png",
                    "Vinyl_Disc_Ring",
                    v.vinylVisible
                );
                lyrVinyl.move(grpPhoto, ElementPlacement.PLACEBEFORE);

                // 3d. Safe-generic Music Player UI (NO Spotify code!)
                var lyrUI = placePngExact(
                    doc,
                    grpDesign,
                    ASSETS_DIR + "/" + v.uiPng,
                    "Music_Player_UI",
                    true
                );
                lyrUI.move(lyrVinyl, ElementPlacement.PLACEBEFORE);

                // 3e. Live Text group
                var grpText = grpDesign.layerSets.add();
                grpText.name = "Text";
                grpText.move(lyrUI, ElementPlacement.PLACEBEFORE);

                createLeftText(doc, grpText, "Custom Text", "May & Andrew", fontSub, 30, dpi, v.inkRgb, 318, 2086, 15, 495);
                var lyrSong = createLeftText(doc, grpText, "Custom Song Name", "Our First Valentine", fontTitle, 44, dpi, v.inkRgb, 318, 2032, 0, 520);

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

                doc.activeLayer = lyrSong;

                // Save production PSD
                var psdFile = new File(OUT_DIR + "/" + v.name + ".psd");
                var psdOpts = new PhotoshopSaveOptions();
                psdOpts.layers = true;
                psdOpts.embedColorProfile = true;
                psdOpts.alphaChannels = true;
                psdOpts.maximizeCompatibility = true;
                doc.saveAs(psdFile, psdOpts, true, Extension.LOWERCASE);
                logMsg("  SAVED PSD: " + psdFile.fsName);

                // Export transparent print-ready PNG (Clear_Acrylic_Preview is OFF!)
                var printPng = new File(PREVIEWS_DIR + "/" + v.name + "_print.png");
                saveTransparentPng(doc, printPng);
                logMsg("  SAVED PRINT PNG: " + printPng.name);

                // Export QA JPG on matched stone surface (with subtle frosted preview enabled temporarily)
                lyrClearPrev.visible = true;
                saveQaJpgOnStone(doc, new File(PREVIEWS_DIR + "/" + v.name + "_qa.jpg"), v.qaStoneRgb, v.name);
                lyrClearPrev.visible = false;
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
