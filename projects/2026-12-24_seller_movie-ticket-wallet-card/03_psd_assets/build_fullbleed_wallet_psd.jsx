//@target photoshop
/*
 * Printway 3.35" x 2.1" 2-Sided Metal Wallet Insert Card
 * Couple "Admit One" Movie Ticket — FULL-BLEED (1_Photo_Full & 4_Photos_Full 2x2)
 * Auto-PSD Builder (Pure ES3)
 *
 * Outputs in ../04_psd_output/:
 *   1. MovieTicket_FullBleed_01_BurgundyCream_2Sides.psd
 *   2. MovieTicket_FullBleed_02_BrownGoldCream_2Sides.psd
 *   3. MovieTicket_FullBleed_03_Black_2Sides.psd
 *   4. MovieTicket_FullBleed_04_White_2Sides.psd
 *   5. MovieTicket_FullBleed_05_Silver_2Sides.psd
 *   6. MovieTicket_FullBleed_06_CreamGoldBrown_2Sides.psd
 *
 * All 6 PSDs share identical structural layer hierarchy on Printway 1022 x 1288 px @ 300 DPI:
 *   - 1_Photo_Full (ON default) & 4_Photos_Full 2x2 grid (1-click toggle)
 *   - Clipped Black & White adjustment layer on PHOTOS (OFF in Brown, ON in Silver)
 *   - All 3 Seller headlines + all 3 Seller venue labels as LIVE editable Text layers
 *   - Synced anniversary date ("06.21.2019") on front DATE & back since
 *   - Hidden TEMPLATE_GUIDES (Printway die-cut & safe-zone)
 */

#include "assets/ticket_manifest.jsxinc"
#include "assets/full_bleed/fullbleed_manifest.jsxinc"

(function () {
    var CANVAS_W = TICKET_MANIFEST.canvasW;
    var CANVAS_H = TICKET_MANIFEST.canvasH;
    var DPI = 300;

    function cTID(s) { return app.charIDToTypeID(s); }
    function sTID(s) { return app.stringIDToTypeID(s); }

    function readUtf8File(fileObj) {
        fileObj.encoding = "UTF-8";
        if (!fileObj.open("r")) {
            return "";
        }
        var content = fileObj.read();
        fileObj.close();
        if (content.length > 0 && content.charCodeAt(0) === 0xFEFF) {
            content = content.slice(1);
        }
        return content;
    }

    function writeUtf8File(fileObj, text) {
        fileObj.encoding = "UTF-8";
        if (fileObj.open("w")) {
            fileObj.write(text);
            fileObj.close();
        }
    }

    function trimStr(s) {
        return String(s).replace(/^\s+|\s+$/g, "");
    }

    function resolveFolder(baseFolder, relOrAbs) {
        if (/^([A-Za-z]:[\/\\]|\\\\|\/)/.test(relOrAbs)) {
            return new Folder(relOrAbs);
        }
        return new Folder(baseFolder.fsName + "/" + relOrAbs);
    }

    function makeSolidColor(r, g, b) {
        var sc = new SolidColor();
        sc.rgb.red = r;
        sc.rgb.green = g;
        sc.rgb.blue = b;
        return sc;
    }

    function pxToPt(px) {
        return px * 72.0 / DPI;
    }

    function buildFontMap() {
        var map = {};
        var i, f;
        for (i = 0; i < app.fonts.length; i += 1) {
            f = app.fonts[i];
            map[f.postScriptName.toLowerCase()] = f.postScriptName;
            if (f.name) {
                map[f.name.toLowerCase()] = f.postScriptName;
            }
            if (f.family && f.style) {
                map[(f.family + " " + f.style).toLowerCase()] = f.postScriptName;
            }
        }
        return map;
    }

    function resolveFont(fontMap, candidates) {
        var i, k;
        for (i = 0; i < candidates.length; i += 1) {
            k = String(candidates[i]).toLowerCase();
            if (fontMap[k]) {
                return fontMap[k];
            }
        }
        if (fontMap["georgia"]) { return fontMap["georgia"]; }
        if (fontMap["arial-boldmt"]) { return fontMap["arial-boldmt"]; }
        return app.fonts[0].postScriptName;
    }

    function moveToGroup(layer, group, toTop) {
        if (group.layers.length === 0) {
            layer.move(group, ElementPlacement.INSIDE);
        } else if (toTop) {
            layer.move(group.layers[0], ElementPlacement.PLACEBEFORE);
        } else {
            layer.move(group.layers[group.layers.length - 1], ElementPlacement.PLACEAFTER);
        }
    }

    function clipLayerToBelow(doc, layer) {
        doc.activeLayer = layer;
        try {
            layer.grouped = true;
        } catch (e1) {}
        if (!layer.grouped) {
            try {
                var grpDesc = new ActionDescriptor();
                var grpRef = new ActionReference();
                grpRef.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
                grpDesc.putReference(cTID("null"), grpRef);
                executeAction(cTID("GrpL"), grpDesc, DialogModes.NO);
            } catch (e2) {}
        }
    }

    function placePngAt(doc, group, fileObj, layerName, targetX0, targetY0, visible) {
        if (!fileObj.exists) {
            throw new Error("Missing PNG asset: " + fileObj.fsName);
        }
        var srcDoc = app.open(fileObj);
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
            dup.visible = true;
            var b = dup.bounds;
            var curX0 = b[0].as("px");
            var curY0 = b[1].as("px");
            dup.translate(UnitValue(targetX0 - curX0, "px"), UnitValue(targetY0 - curY0, "px"));
            moveToGroup(dup, group, true);
            dup.visible = (visible !== false);
            return dup;
        } finally {
            srcDoc.close(SaveOptions.DONOTSAVECHANGES);
        }
    }

    function placePngExact(doc, group, fileObj, layerName, visible) {
        if (!fileObj.exists) {
            throw new Error("Missing PNG asset: " + fileObj.fsName);
        }
        var srcDoc = app.open(fileObj);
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
            moveToGroup(dup, group, true);
            dup.visible = (visible !== false);
            return dup;
        } finally {
            srcDoc.close(SaveOptions.DONOTSAVECHANGES);
        }
    }

    function placePhotoCoverInBox(doc, group, fileObj, layerName, boxX0, boxY0, boxX1, boxY1, clipToBase, yBiasFrac) {
        if (!fileObj.exists) {
            throw new Error("Missing demo photo: " + fileObj.fsName);
        }
        var boxW = boxX1 - boxX0;
        var boxH = boxY1 - boxY0;
        var srcDoc = app.open(fileObj);
        try {
            if (srcDoc.mode !== DocumentMode.RGB) {
                srcDoc.changeMode(ChangeMode.RGB);
            }
            if (srcDoc.activeLayer.isBackgroundLayer) {
                srcDoc.activeLayer.isBackgroundLayer = false;
            }
            var sw = srcDoc.width.as("px");
            var sh = srcDoc.height.as("px");
            var scale = Math.max(boxW / sw, boxH / sh) * 1.03;
            var nw = Math.max(1, Math.round(sw * scale));
            var nh = Math.max(1, Math.round(sh * scale));
            srcDoc.resizeImage(UnitValue(nw, "px"), UnitValue(nh, "px"), DPI, ResampleMethod.BICUBICAUTOMATIC);

            var dup = srcDoc.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
            app.activeDocument = doc;
            dup.name = layerName;
            dup.visible = true;

            var b = dup.bounds;
            var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
            var curCy = (b[1].as("px") + b[3].as("px")) / 2.0;
            var tgtCx = (boxX0 + boxX1) / 2.0;
            var tgtCy = (boxY0 + boxY1) / 2.0 + (yBiasFrac ? boxH * yBiasFrac : 0);
            dup.translate(UnitValue(tgtCx - curCx, "px"), UnitValue(tgtCy - curCy, "px"));

            moveToGroup(dup, group, true);
            if (clipToBase) {
                clipLayerToBelow(doc, dup);
            }
            return dup;
        } finally {
            srcDoc.close(SaveOptions.DONOTSAVECHANGES);
        }
    }

    function addBlackAndWhiteAdjustmentClipped(doc, targetGroup, layerName, visible) {
        doc.activeLayer = targetGroup;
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
        bwLayer.move(targetGroup, ElementPlacement.PLACEBEFORE);
        clipLayerToBelow(doc, bwLayer);
        bwLayer.visible = (visible === true);
        return bwLayer;
    }

    function createLeftText(doc, group, layerName, text, fontPS, sizePx, tracking, xPx, topYPx, rgb, autoLeadPct, visible) {
        var lyr = doc.artLayers.add();
        lyr.kind = LayerKind.TEXT;
        lyr.name = layerName;
        moveToGroup(lyr, group, true);

        var ti = lyr.textItem;
        ti.kind = TextType.POINTTEXT;
        ti.font = fontPS;
        ti.size = pxToPt(sizePx);
        ti.color = makeSolidColor(rgb[0], rgb[1], rgb[2]);
        ti.antiAliasMethod = AntiAlias.SMOOTH;
        ti.justification = Justification.LEFT;
        if (tracking) {
            ti.tracking = tracking;
        }
        if (autoLeadPct) {
            ti.useAutoLeading = true;
            ti.autoLeadingAmount = autoLeadPct;
        }
        ti.contents = text;
        ti.position = [UnitValue(xPx, "px"), UnitValue(topYPx, "px")];

        var b = lyr.bounds;
        var curLeft = b[0].as("px");
        var curTop = b[1].as("px");
        lyr.translate(UnitValue(xPx - curLeft, "px"), UnitValue(topYPx - curTop, "px"));
        lyr.visible = (visible !== false);
        return lyr;
    }

    function savePng(doc, outFile) {
        var pngOpts = new PNGSaveOptions();
        pngOpts.compression = 6;
        pngOpts.interlaced = false;
        doc.saveAs(outFile, pngOpts, true, Extension.LOWERCASE);
    }

    function buildEdition(cfg, assetsFolder, fbFolder, demosFolder, previewsFolder, outFolder, fontMap, logLines) {
        var tag = cfg.id;
        logLines.push("=== Building " + cfg.psdName + " ===");

        var serifBold = resolveFont(fontMap, ["Georgia-Bold", "PalatinoLinotype-Bold", "TimesNewRomanPS-BoldMT"]);
        var serifItalic = resolveFont(fontMap, ["Georgia-Italic", "PalatinoLinotype-Italic", "TimesNewRomanPS-ItalicMT"]);
        var monoReg = resolveFont(fontMap, ["Consolas", "CourierNewPSMT"]);
        var monoBold = resolveFont(fontMap, ["Consolas-Bold", "CourierNewPS-BoldMT", "Arial-BoldMT"]);
        logLines.push("[" + tag + "] Fonts: serifBold=" + serifBold + ", serifItalic=" + serifItalic + ", monoReg=" + monoReg + ", monoBold=" + monoBold);

        var docName = cfg.psdName.replace(/\.psd$/i, "");
        var doc = app.documents.add(
            UnitValue(CANVAS_W, "px"),
            UnitValue(CANVAS_H, "px"),
            DPI,
            docName,
            NewDocumentMode.RGB,
            DocumentFill.TRANSPARENT
        );

        try {
            // 1. BACK SIDE (y = 644..1288)
            var backGroup = doc.layerSets.add();
            backGroup.name = "BACK";

            var backBgGroup = backGroup.layerSets.add();
            backBgGroup.name = "BACK_BG";
            placePngAt(
                doc, backBgGroup,
                new File(fbFolder.fsName + "/" + cfg.backBgFile),
                cfg.backBgLayerName,
                cfg.backBgPos[0], cfg.backBgPos[1],
                true
            );

            var backTextGroup = backGroup.layerSets.add();
            backTextGroup.name = "BACK_TEXT";

            createLeftText(
                doc, backTextGroup, "TERMS OF THIS TICKET (Fixed)",
                "TERMS OF THIS TICKET", monoBold, 31, 140, 84, 728, cfg.backInk, null, true
            );
            placePngAt(
                doc, backTextGroup,
                new File(cfg.heartPath),
                "Heart_Icon",
                cfg.heartPos[0], cfg.heartPos[1],
                true
            );
            placePngAt(
                doc, backTextGroup,
                new File(cfg.hairlinePath),
                "Back_Hairline_Rule",
                cfg.hairlinePos[0], cfg.hairlinePos[1],
                true
            );
            createLeftText(
                doc, backTextGroup, "Ticket Terms (Fixed)",
                "1. Valid for unlimited hugs, kisses and bad movies.\r" +
                "2. Holder is mine, forever.\r" +
                "3. Never expires.\r" +
                "4. Includes free snacks for life.",
                monoReg, 26, 15, 84, 838, cfg.backInk, 215, true
            );
            createLeftText(
                doc, backTextGroup, "Couple Names & Since Date (Back)",
                "Jake & Emily \u00B7 since 06.21.2019",
                serifItalic, 30, 10, 84, 1146, cfg.backInk, null, true
            );

            // 2. FRONT SIDE (y = 0..644)
            var frontGroup = doc.layerSets.add();
            frontGroup.name = "FRONT";
            frontGroup.move(backGroup, ElementPlacement.PLACEBEFORE);

            // 2a. FRONT_BG (clipped strictly inside Printway purple die-cut)
            var frontBgGroup = frontGroup.layerSets.add();
            frontBgGroup.name = "FRONT_BG";
            placePngAt(
                doc, frontBgGroup,
                new File(fbFolder.fsName + "/" + cfg.photoBaseFile),
                "Photo_Zone_Base_BG",
                cfg.photoBasePos[0], cfg.photoBasePos[1],
                true
            );
            placePngAt(
                doc, frontBgGroup,
                new File(fbFolder.fsName + "/" + cfg.stubBgFile),
                "Stub_BG_Front",
                cfg.stubBgPos[0], cfg.stubBgPos[1],
                true
            );

            // 2b. PHOTOS group (1_Photo_Full default ON, 4_Photos_Full 2x2 grid OFF)
            var photosGroup = frontGroup.layerSets.add();
            photosGroup.name = "PHOTOS (Chon 1_Photo_Full hoac 4_Photos_Full)";
            photosGroup.move(frontBgGroup, ElementPlacement.PLACEBEFORE);

            var full1Group = photosGroup.layerSets.add();
            full1Group.name = "1_Photo_Full";
            var b1 = FULLBLEED_MANIFEST.slot1Full;
            placePngAt(
                doc, full1Group,
                new File(fbFolder.fsName + "/mask_fb_1photo.png"),
                "PHOTO_1_MASK",
                b1[0], b1[1],
                true
            );
            placePhotoCoverInBox(
                doc, full1Group,
                new File(cfg.full1DemoPath),
                "PHOTO_1_IMAGE",
                b1[0], b1[1], b1[2], b1[3],
                true
            );
            full1Group.visible = true;

            var grid4Group = photosGroup.layerSets.add();
            grid4Group.name = "4_Photos_Full";
            grid4Group.move(full1Group, ElementPlacement.PLACEBEFORE);
            // Gutter backing sits at bottom of 4_Photos_Full behind the 4 clipped quadrants
            placePngAt(
                doc, grid4Group,
                new File(fbFolder.fsName + "/" + cfg.gutterFile),
                "Grid_2x2_Gutter_BG",
                cfg.gutterPos[0], cfg.gutterPos[1],
                true
            );
            var slotNames = ["Slot_1_TopLeft", "Slot_2_TopRight", "Slot_3_BottomLeft", "Slot_4_BottomRight"];
            var i, spec, sb, sGrp;
            for (i = 0; i < 4; i += 1) {
                spec = FULLBLEED_MANIFEST.grid4[i];
                sb = spec.box;
                sGrp = grid4Group.layerSets.add();
                sGrp.name = slotNames[i];
                // Place newer slots above gutter backing
                sGrp.move(grid4Group.layers[0], ElementPlacement.PLACEBEFORE);
                placePngAt(
                    doc, sGrp,
                    new File(fbFolder.fsName + "/" + spec.file),
                    "PHOTO_" + (i + 1) + "_MASK",
                    sb[0], sb[1],
                    true
                );
                placePhotoCoverInBox(
                    doc, sGrp,
                    new File(demosFolder.fsName + "/demo_brown_slot" + (i + 1) + ".png"),
                    "PHOTO_" + (i + 1) + "_IMAGE",
                    sb[0], sb[1], sb[2], sb[3],
                    true,
                    0.0
                );
            }
            grid4Group.visible = false;

            // Clipped Black & White adjustment layer on PHOTOS
            var bwLayer = addBlackAndWhiteAdjustmentClipped(
                doc, photosGroup, "Black & White (ON = Anh Den Trang)", cfg.bwDefaultOn
            );

            // 2c. Perforation & Tear Notches
            var perfGroup = frontGroup.layerSets.add();
            perfGroup.name = "Ticket_Perforation_And_Notches";
            perfGroup.move(bwLayer, ElementPlacement.PLACEBEFORE);
            placePngAt(
                doc, perfGroup,
                new File(cfg.perfPath),
                "Ticket_Perforation_Line",
                cfg.perfPos[0], cfg.perfPos[1],
                true
            );
            placePngAt(
                doc, perfGroup,
                new File(fbFolder.fsName + "/" + cfg.notchesFile),
                "Ticket_Tear_Notches",
                cfg.notchesPos[0], cfg.notchesPos[1],
                true
            );

            // 2d. FRONT_TEXT (all LIVE editable Text layers)
            var frontTextGroup = frontGroup.layerSets.add();
            frontTextGroup.name = "FRONT_TEXT";
            frontTextGroup.move(perfGroup, ElementPlacement.PLACEBEFORE);

            var TX = 594;
            var COL2 = 774;

            createLeftText(
                doc, frontTextGroup, "ADMIT ONE (Fixed)",
                "ADMIT ONE", monoBold, 22, 160, TX, 88, cfg.labelColor, null, true
            );

            var hlGroup = frontTextGroup.layerSets.add();
            hlGroup.name = "Headline (Chon 1 trong 3)";
            createLeftText(
                doc, hlGroup, "01_A_Lifetime_With_You",
                "A Lifetime\rWith You", serifBold, 58, -5, TX, 144, cfg.valueColor, 108, true
            );
            createLeftText(
                doc, hlGroup, "02_Forever_And_Always",
                "Forever &\rAlways", serifBold, 58, -5, TX, 144, cfg.valueColor, 108, false
            );
            createLeftText(
                doc, hlGroup, "03_My_Favorite_Seat",
                "My Favorite\rSeat", serifBold, 54, -5, TX, 144, cfg.valueColor, 110, false
            );

            createLeftText(doc, frontTextGroup, "ROW Label (Fixed)", "ROW", monoReg, 18, 60, TX, 300, cfg.labelColor, null, true);
            createLeftText(doc, frontTextGroup, "ROW Value (Fixed)", "ALWAYS", monoBold, 21, 30, TX, 326, cfg.valueColor, null, true);

            createLeftText(doc, frontTextGroup, "SEAT Label (Fixed)", "SEAT", monoReg, 18, 60, COL2, 300, cfg.labelColor, null, true);
            createLeftText(doc, frontTextGroup, "SEAT Value (Fixed)", "NEXT TO YOU", monoBold, 21, 20, COL2, 326, cfg.valueColor, null, true);

            createLeftText(doc, frontTextGroup, "DATE Label (Fixed)", "DATE", monoReg, 18, 60, TX, 376, cfg.labelColor, null, true);
            createLeftText(doc, frontTextGroup, "Anniversary Date (Front)", "06.21.2019", monoBold, 21, 25, TX, 402, cfg.valueColor, null, true);

            createLeftText(doc, frontTextGroup, "DAYS TOGETHER Label (Fixed)", "DAYS TOGETHER", monoReg, 18, 30, COL2, 376, cfg.labelColor, null, true);
            createLeftText(doc, frontTextGroup, "Days Together", "2,795", monoBold, 21, 25, COL2, 402, cfg.valueColor, null, true);

            var venueGroup = frontTextGroup.layerSets.add();
            venueGroup.name = "Venue Label (Chon 1 trong 3)";
            createLeftText(
                doc, venueGroup, "01_OUR_HOME",
                "VENUE \u00B7 OUR HOME", monoReg, 18, 40, TX, 452, cfg.labelColor, null, true
            );
            createLeftText(
                doc, venueGroup, "02_FIRST_DATE",
                "VENUE \u00B7 FIRST DATE", monoReg, 18, 40, TX, 452, cfg.labelColor, null, false
            );
            createLeftText(
                doc, venueGroup, "03_WHERE_WE_SAID_YES",
                "VENUE \u00B7 WHERE WE SAID YES", monoReg, 17, 25, TX, 452, cfg.labelColor, null, false
            );

            createLeftText(
                doc, frontTextGroup, "Venue Address",
                "214 MAPLE AVE, AUSTIN, TX", monoBold, 20, 15, TX, 479, cfg.valueColor, null, true
            );

            createLeftText(
                doc, frontTextGroup, "Couple Names (Front)",
                "JAKE & EMILY", monoBold, 24, 90, TX, 540, cfg.namesColor, null, true
            );

            // 3. TEMPLATE_GUIDES (TOP, HIDDEN BY DEFAULT)
            var guideGroup = doc.layerSets.add();
            guideGroup.name = "TEMPLATE_GUIDES (HIDE BEFORE EXPORT)";
            guideGroup.move(frontGroup, ElementPlacement.PLACEBEFORE);
            placePngExact(doc, guideGroup, new File(assetsFolder.fsName + "/guides_overlay.png"), "Printway_DieCut_SafeZone", true);
            guideGroup.visible = false;

            // --- Export Verification Previews ---
            savePng(doc, new File(previewsFolder.fsName + "/" + cfg.preview1Photo));
            logLines.push("[" + tag + "] Exported " + cfg.preview1Photo);

            // Switch to 4_Photos_Full (2x2 grid)
            full1Group.visible = false;
            grid4Group.visible = true;
            savePng(doc, new File(previewsFolder.fsName + "/" + cfg.preview4Photos));
            logLines.push("[" + tag + "] Exported " + cfg.preview4Photos);

            if (cfg.previewGuides) {
                guideGroup.visible = true;
                savePng(doc, new File(previewsFolder.fsName + "/" + cfg.previewGuides));
                logLines.push("[" + tag + "] Exported " + cfg.previewGuides);
                guideGroup.visible = false;
            }

            // Restore default (1_Photo_Full ON, 4_Photos_Full OFF)
            full1Group.visible = true;
            grid4Group.visible = false;

            var psdFile = new File(outFolder.fsName + "/" + cfg.psdName);
            var psdOpts = new PhotoshopSaveOptions();
            psdOpts.alphaChannels = true;
            psdOpts.layers = true;
            psdOpts.embedColorProfile = true;
            psdOpts.spotColors = false;
            doc.saveAs(psdFile, psdOpts, false, Extension.LOWERCASE);
            logLines.push("[" + tag + "] Saved PSD: " + psdFile.fsName);
        } finally {
            doc.close(SaveOptions.DONOTSAVECHANGES);
        }
    }

    var origDialogs = app.displayDialogs;
    var origRuler = app.preferences.rulerUnits;
    var origType = app.preferences.typeUnits;

    app.displayDialogs = DialogModes.NO;
    app.preferences.rulerUnits = Units.PIXELS;
    app.preferences.typeUnits = TypeUnits.PIXELS;

    var scriptFile = new File($.fileName);
    var scriptDir = scriptFile.parent;
    var silentFlag = new File(scriptDir.fsName + "/._silent_run.tmp");
    var isSilent = silentFlag.exists;

    var overrideFile = new File(scriptDir.fsName + "/._output_override.tmp");
    var outFolder;
    if (overrideFile.exists) {
        var ov = trimStr(readUtf8File(overrideFile));
        outFolder = ov ? resolveFolder(scriptDir, ov) : new Folder(scriptDir.parent.fsName + "/04_psd_output");
    } else {
        outFolder = new Folder(scriptDir.parent.fsName + "/04_psd_output");
    }
    if (!outFolder.exists) {
        outFolder.create();
    }

    var assetsFolder = new Folder(scriptDir.fsName + "/assets");
    var fbFolder = new Folder(assetsFolder.fsName + "/full_bleed");
    var demosFolder = new Folder(assetsFolder.fsName + "/demo_photos");
    var previewsFolder = new Folder(scriptDir.fsName + "/previews/full_bleed");
    if (!previewsFolder.exists) {
        previewsFolder.create();
    }

    var logFile = new File(scriptDir.fsName + "/build_fullbleed_psd.log");
    var logLines = ["Movie Ticket Full-Bleed Auto-PSD Run", "Output dir: " + outFolder.fsName];

    try {
        var fontMap = buildFontMap();
        var editions = [
            {
                id: "FB_01_BURGUNDY",
                psdName: "MovieTicket_FullBleed_01_BurgundyCream_2Sides.psd",
                backBgFile: "bg_burgundy_cream_back_fb.png",
                backBgLayerName: "Card_BG_Back (Cream #F6EFE2)",
                backBgPos: FULLBLEED_MANIFEST.burgundyCreamBackPos,
                backInk: [123, 24, 38],
                heartPath: fbFolder.fsName + "/heart_burgundy.png",
                heartPos: FULLBLEED_MANIFEST.heartBurgundyPos,
                hairlinePath: fbFolder.fsName + "/back_hairline_burgundy.png",
                hairlinePos: FULLBLEED_MANIFEST.hairlineBurgundyPos,
                photoBaseFile: "bg_burgundy_photo_base_fb.png",
                photoBasePos: FULLBLEED_MANIFEST.burgundyPhotoBasePos,
                stubBgFile: "bg_burgundy_stub_fb.png",
                stubBgPos: FULLBLEED_MANIFEST.burgundyStubPos,
                perfPath: fbFolder.fsName + "/perforation_cream_fb.png",
                perfPos: FULLBLEED_MANIFEST.perfCreamPos,
                notchesFile: "notches_cream_fb.png",
                notchesPos: FULLBLEED_MANIFEST.notchesCreamPos,
                labelColor: [242, 213, 217],
                valueColor: [255, 251, 247],
                namesColor: [255, 251, 247],
                gutterFile: "gutter_2x2_burgundy_cream.png",
                gutterPos: FULLBLEED_MANIFEST.gutterBurgundyPos,
                full1DemoPath: fbFolder.fsName + "/demo_fb_brown_1photo.png",
                bwDefaultOn: false,
                preview1Photo: "fb_01_burgundy_1photo.png",
                preview4Photos: "fb_02_burgundy_4photos.png",
                previewGuides: "fb_11_burgundy_with_guides.png"
            },
            {
                id: "FB_02_BROWN",
                psdName: "MovieTicket_FullBleed_02_BrownGoldCream_2Sides.psd",
                backBgFile: "bg_cream_back_fb.png",
                backBgLayerName: "Card_BG_Back (Cream #F5EDE0)",
                backBgPos: FULLBLEED_MANIFEST.creamBackPos,
                backInk: [52, 32, 22],
                heartPath: assetsFolder.fsName + "/heart_gold.png",
                heartPos: TICKET_MANIFEST.heartGold,
                hairlinePath: assetsFolder.fsName + "/back_hairline_gold.png",
                hairlinePos: TICKET_MANIFEST.hairlineGold,
                photoBaseFile: "bg_brown_photo_base_fb.png",
                photoBasePos: FULLBLEED_MANIFEST.brownPhotoBasePos,
                stubBgFile: "bg_brown_stub_fb.png",
                stubBgPos: FULLBLEED_MANIFEST.brownStubPos,
                perfPath: assetsFolder.fsName + "/perforation_gold.png",
                perfPos: TICKET_MANIFEST.perfGold,
                notchesFile: "notches_brown_fb.png",
                notchesPos: FULLBLEED_MANIFEST.notchesBrownPos,
                labelColor: [216, 180, 108],
                valueColor: [247, 241, 229],
                namesColor: [247, 241, 229],
                gutterFile: "gutter_2x2_cream.png",
                gutterPos: FULLBLEED_MANIFEST.gutterCreamPos,
                full1DemoPath: fbFolder.fsName + "/demo_fb_brown_1photo.png",
                bwDefaultOn: false,
                preview1Photo: "fb_03_brown_1photo.png",
                preview4Photos: "fb_04_brown_4photos.png",
                previewGuides: null
            },
            {
                id: "FB_03_BLACK",
                psdName: "MovieTicket_FullBleed_03_Black_2Sides.psd",
                backBgFile: "bg_silver_back_fb.png",
                backBgLayerName: "Card_BG_Back (Silver Brushed #E3E6EA)",
                backBgPos: FULLBLEED_MANIFEST.silverBackPos,
                backInk: [20, 22, 26],
                heartPath: assetsFolder.fsName + "/heart_black.png",
                heartPos: TICKET_MANIFEST.heartBlack,
                hairlinePath: assetsFolder.fsName + "/back_hairline_black.png",
                hairlinePos: TICKET_MANIFEST.hairlineBlack,
                photoBaseFile: "bg_black_photo_base_fb.png",
                photoBasePos: FULLBLEED_MANIFEST.blackPhotoBasePos,
                stubBgFile: "bg_black_stub_fb.png",
                stubBgPos: FULLBLEED_MANIFEST.blackStubPos,
                perfPath: fbFolder.fsName + "/perforation_silver_fb.png",
                perfPos: FULLBLEED_MANIFEST.perfSilverPos,
                notchesFile: "notches_silver_fb.png",
                notchesPos: FULLBLEED_MANIFEST.notchesSilverPos,
                labelColor: [196, 203, 212],
                valueColor: [242, 244, 247],
                namesColor: [242, 244, 247],
                gutterFile: "gutter_2x2_silver.png",
                gutterPos: FULLBLEED_MANIFEST.gutterSilverPos,
                full1DemoPath: demosFolder.fsName + "/demo_silver_1photo.png",
                bwDefaultOn: true,
                preview1Photo: "fb_05_black_1photo.png",
                preview4Photos: "fb_06_black_4photos.png",
                previewGuides: null
            },
            {
                id: "FB_04_WHITE",
                psdName: "MovieTicket_FullBleed_04_White_2Sides.psd",
                backBgFile: "bg_black_back_fb.png",
                backBgLayerName: "Card_BG_Back (Black Brushed #15171A)",
                backBgPos: FULLBLEED_MANIFEST.blackBackPos,
                backInk: [245, 246, 248],
                heartPath: fbFolder.fsName + "/heart_white.png",
                heartPos: FULLBLEED_MANIFEST.heartWhitePos,
                hairlinePath: fbFolder.fsName + "/back_hairline_white.png",
                hairlinePos: FULLBLEED_MANIFEST.hairlineWhitePos,
                photoBaseFile: "bg_white_photo_base_fb.png",
                photoBasePos: FULLBLEED_MANIFEST.whitePhotoBasePos,
                stubBgFile: "bg_white_stub_fb.png",
                stubBgPos: FULLBLEED_MANIFEST.whiteStubPos,
                perfPath: assetsFolder.fsName + "/perforation_black.png",
                perfPos: TICKET_MANIFEST.perfBlack,
                notchesFile: "notches_dark_fb.png",
                notchesPos: FULLBLEED_MANIFEST.notchesDarkPos,
                labelColor: [90, 96, 106],
                valueColor: [20, 22, 26],
                namesColor: [20, 22, 26],
                gutterFile: "gutter_2x2_white.png",
                gutterPos: FULLBLEED_MANIFEST.gutterWhitePos,
                full1DemoPath: demosFolder.fsName + "/demo_silver_1photo.png",
                bwDefaultOn: true,
                preview1Photo: "fb_07_white_1photo.png",
                preview4Photos: "fb_08_white_4photos.png",
                previewGuides: null
            },
            {
                id: "FB_05_SILVER",
                psdName: "MovieTicket_FullBleed_05_Silver_2Sides.psd",
                backBgFile: "bg_black_back_fb.png",
                backBgLayerName: "Card_BG_Back (Black Brushed #15171A)",
                backBgPos: FULLBLEED_MANIFEST.blackBackPos,
                backInk: [212, 219, 227],
                heartPath: fbFolder.fsName + "/heart_silver.png",
                heartPos: FULLBLEED_MANIFEST.heartSilverPos,
                hairlinePath: fbFolder.fsName + "/back_hairline_silver.png",
                hairlinePos: FULLBLEED_MANIFEST.hairlineSilverPos,
                photoBaseFile: "bg_silver_photo_base_fb.png",
                photoBasePos: FULLBLEED_MANIFEST.silverPhotoBasePos,
                stubBgFile: "bg_silver_stub_fb.png",
                stubBgPos: FULLBLEED_MANIFEST.silverStubPos,
                perfPath: assetsFolder.fsName + "/perforation_black.png",
                perfPos: TICKET_MANIFEST.perfBlack,
                notchesFile: "notches_dark_fb.png",
                notchesPos: FULLBLEED_MANIFEST.notchesDarkPos,
                labelColor: [85, 92, 102],
                valueColor: [20, 22, 26],
                namesColor: [20, 22, 26],
                gutterFile: "gutter_2x2_silver.png",
                gutterPos: FULLBLEED_MANIFEST.gutterSilverPos,
                full1DemoPath: demosFolder.fsName + "/demo_silver_1photo.png",
                bwDefaultOn: true,
                preview1Photo: "fb_09_silver_1photo.png",
                preview4Photos: "fb_10_silver_4photos.png",
                previewGuides: null
            },
            {
                id: "FB_06_CREAM_BROWN",
                psdName: "MovieTicket_FullBleed_06_CreamGoldBrown_2Sides.psd",
                backBgFile: "bg_brown_back_fb.png",
                backBgLayerName: "Card_BG_Back (Espresso Brown #342016)",
                backBgPos: FULLBLEED_MANIFEST.brownBackPos,
                backInk: [247, 241, 229],
                heartPath: fbFolder.fsName + "/heart_gold_bright.png",
                heartPos: FULLBLEED_MANIFEST.heartGoldBrightPos,
                hairlinePath: fbFolder.fsName + "/back_hairline_gold_bright.png",
                hairlinePos: FULLBLEED_MANIFEST.hairlineGoldBrightPos,
                photoBaseFile: "bg_cream_photo_base_fb.png",
                photoBasePos: FULLBLEED_MANIFEST.creamPhotoBasePos,
                stubBgFile: "bg_cream_stub_fb.png",
                stubBgPos: FULLBLEED_MANIFEST.creamStubPos,
                perfPath: fbFolder.fsName + "/perforation_antique_gold_fb.png",
                perfPos: FULLBLEED_MANIFEST.perfAntiqueGoldPos,
                notchesFile: "notches_espresso_fb.png",
                notchesPos: FULLBLEED_MANIFEST.notchesEspressoPos,
                labelColor: [168, 126, 52],
                valueColor: [52, 32, 22],
                namesColor: [52, 32, 22],
                gutterFile: "gutter_2x2_cream.png",
                gutterPos: FULLBLEED_MANIFEST.gutterCreamPos,
                full1DemoPath: fbFolder.fsName + "/demo_fb_brown_1photo.png",
                bwDefaultOn: false,
                preview1Photo: "fb_12_cream_brown_1photo.png",
                preview4Photos: "fb_13_cream_brown_4photos.png",
                previewGuides: null
            }
        ];

        var idx;
        for (idx = 0; idx < editions.length; idx += 1) {
            buildEdition(editions[idx], assetsFolder, fbFolder, demosFolder, previewsFolder, outFolder, fontMap, logLines);
        }

        logLines.push("STATUS: OK");
        writeUtf8File(logFile, logLines.join("\r\n") + "\r\n");
        if (!isSilent) {
            alert("Hoan tat dung 6 file PSD Full-Bleed!\n" + outFolder.fsName);
        }
    } catch (err) {
        logLines.push("STATUS: ERROR");
        logLines.push(err.toString() + " (line " + err.line + ")");
        writeUtf8File(logFile, logLines.join("\r\n") + "\r\n");
        if (!isSilent) {
            alert("LOI khi dung PSD Full-Bleed:\n" + err.toString() + " (line " + err.line + ")");
        }
        throw err;
    } finally {
        app.displayDialogs = origDialogs;
        app.preferences.rulerUnits = origRuler;
        app.preferences.typeUnits = origType;
    }
})();
