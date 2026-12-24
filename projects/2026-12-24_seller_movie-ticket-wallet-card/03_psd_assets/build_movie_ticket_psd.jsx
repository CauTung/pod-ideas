//@target photoshop
/*
 * Printway 3.35" x 2.1" 2-Sided Metal Wallet Insert Card
 * Couple "Admit One" Movie Ticket — Diagonal 35mm Filmstrip + Live Blurred BG
 * Auto-PSD Builder (Pure ES3)
 *
 * Outputs in ../04_psd_output/:
 *   1. MovieTicket_BrownGoldCream_2Sides.psd   (Default: 4_Photos_Film + Brown/Gold/Cream)
 *   2. MovieTicket_BlackWhiteSilver_2Sides.psd (Default: 1_Photo_Film  + Black/White/Silver)
 *
 * Both PSDs share identical structural layer hierarchy on Printway 1022 x 1288 px @ 300 DPI:
 *   - Genuine editable Smart Object Gaussian Blur on BG_PHOTO_IMAGE
 *   - Feathered soft-brush mask (BG_PHOTO_MASK) at perforation seam
 *   - Toggleable 4_Photos_Film & 1_Photo_Film inside PHOTOS
 *   - Clipped Black & White adjustment layer on PHOTOS (OFF in Brown, ON in Silver)
 *   - All 3 Seller headlines + all 3 Seller venue labels as LIVE editable Text layers
 *   - Synced anniversary date ("06.21.2019") on front DATE & back since
 *   - Hidden TEMPLATE_GUIDES (Printway die-cut & safe-zone)
 */

#include "assets/ticket_manifest.jsxinc"

(function () {
    var CANVAS_W = TICKET_MANIFEST.canvasW;
    var CANVAS_H = TICKET_MANIFEST.canvasH;
    var HALF_H = TICKET_MANIFEST.halfH;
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

    function placePhotoCoverInBox(doc, group, fileObj, layerName, boxX0, boxY0, boxX1, boxY1, clipToBase) {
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
            var scale = Math.max(boxW / sw, boxH / sh) * 1.04;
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
            var tgtCy = (boxY0 + boxY1) / 2.0;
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

    function convertToSmartObjectAndBlur(doc, layer, radiusPx, logLines, label) {
        doc.activeLayer = layer;
        try {
            executeAction(sTID("newPlacedLayer"), new ActionDescriptor(), DialogModes.NO);
            layer = doc.activeLayer;
            layer.applyGaussianBlur(radiusPx);
            logLines.push("[" + label + "] Smart Object Gaussian Blur (" + radiusPx + "px) applied.");
        } catch (eSO) {
            logLines.push("[" + label + "] Smart Filter fallback to raster blur: " + eSO.message);
            try {
                doc.activeLayer.applyGaussianBlur(radiusPx);
            } catch (eR) {
                logLines.push("[" + label + "] Raster blur error: " + eR.message);
            }
        }
        return doc.activeLayer;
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

        // Snap left & top bounds cleanly for exact layout consistency at 300 DPI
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

    function buildEdition(cfg, assetsFolder, demosFolder, previewsFolder, outFolder, fontMap, logLines) {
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
                new File(assetsFolder.fsName + "/" + cfg.backBgFile),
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
                new File(assetsFolder.fsName + "/" + cfg.heartFile),
                "Heart_Icon",
                cfg.heartPos[0], cfg.heartPos[1],
                true
            );
            placePngAt(
                doc, backTextGroup,
                new File(assetsFolder.fsName + "/" + cfg.hairlineFile),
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

            // 2a. FRONT_BG
            var frontBgGroup = frontGroup.layerSets.add();
            frontBgGroup.name = "FRONT_BG";
            placePngAt(
                doc, frontBgGroup,
                new File(assetsFolder.fsName + "/" + cfg.photoBaseFile),
                "Photo_Zone_Base_BG",
                cfg.photoBasePos[0], cfg.photoBasePos[1],
                true
            );
            placePngAt(
                doc, frontBgGroup,
                new File(assetsFolder.fsName + "/" + cfg.stubBgFile),
                "Stub_BG_Front",
                cfg.stubBgPos[0], cfg.stubBgPos[1],
                true
            );

            // 2b. PHOTOS group
            var photosGroup = frontGroup.layerSets.add();
            photosGroup.name = "PHOTOS (Chon 1_Photo hoac 4_Photos)";
            photosGroup.move(frontBgGroup, ElementPlacement.PLACEBEFORE);

            // BG_PHOTO_BLURRED (Always ON — Smart Object + live Gaussian Blur)
            var bgPhotoGroup = photosGroup.layerSets.add();
            bgPhotoGroup.name = "BG_PHOTO_BLURRED (Anh To Nen Mo)";
            var bgMask = placePngAt(
                doc, bgPhotoGroup,
                new File(assetsFolder.fsName + "/mask_bg_photo_feathered.png"),
                "BG_PHOTO_MASK",
                TICKET_MANIFEST.bgPhotoMask[0], TICKET_MANIFEST.bgPhotoMask[1],
                true
            );
            var bgPhoto = placePhotoCoverInBox(
                doc, bgPhotoGroup,
                new File(demosFolder.fsName + "/" + cfg.bgDemoFile),
                "BG_PHOTO_IMAGE",
                cfg.bgDemoBox[0], cfg.bgDemoBox[1], cfg.bgDemoBox[2], cfg.bgDemoBox[3],
                false
            );
            bgPhoto = convertToSmartObjectAndBlur(doc, bgPhoto, cfg.bgBlurRadius, logLines, tag);
            bgPhoto.name = "BG_PHOTO_IMAGE";
            clipLayerToBelow(doc, bgPhoto);

            // 1_Photo_Film
            var film1Group = photosGroup.layerSets.add();
            film1Group.name = "1_Photo_Film";
            film1Group.move(bgPhotoGroup, ElementPlacement.PLACEBEFORE);
            var f1Slot = TICKET_MANIFEST.film1Slot;
            placePngAt(
                doc, film1Group,
                new File(assetsFolder.fsName + "/mask_1photo_slot1.png"),
                "PHOTO_1_MASK",
                f1Slot[0], f1Slot[1],
                true
            );
            placePhotoCoverInBox(
                doc, film1Group,
                new File(demosFolder.fsName + "/" + cfg.film1DemoFile),
                "PHOTO_1_IMAGE",
                f1Slot[0], f1Slot[1], f1Slot[2], f1Slot[3],
                true
            );
            placePngAt(
                doc, film1Group,
                new File(assetsFolder.fsName + "/film_1photo_overlay.png"),
                "FILM_1_FRAME_OVERLAY",
                TICKET_MANIFEST.film1Overlay[0], TICKET_MANIFEST.film1Overlay[1],
                true
            );
            film1Group.visible = cfg.defaultShow1Photo;

            // 4_Photos_Film
            var film4Group = photosGroup.layerSets.add();
            film4Group.name = "4_Photos_Film";
            film4Group.move(film1Group, ElementPlacement.PLACEBEFORE);
            var slotNames = ["Slot_1_Top", "Slot_2_UpperMid", "Slot_3_LowerMid", "Slot_4_Bottom"];
            var i, sBox, sGrp;
            for (i = 0; i < 4; i += 1) {
                sGrp = film4Group.layerSets.add();
                sGrp.name = slotNames[i];
                sBox = TICKET_MANIFEST.film4Slots[i];
                placePngAt(
                    doc, sGrp,
                    new File(assetsFolder.fsName + "/mask_4photos_slot" + (i + 1) + ".png"),
                    "PHOTO_" + (i + 1) + "_MASK",
                    sBox[0], sBox[1],
                    true
                );
                placePhotoCoverInBox(
                    doc, sGrp,
                    new File(demosFolder.fsName + "/demo_brown_slot" + (i + 1) + ".png"),
                    "PHOTO_" + (i + 1) + "_IMAGE",
                    sBox[0], sBox[1], sBox[2], sBox[3],
                    true
                );
            }
            placePngAt(
                doc, film4Group,
                new File(assetsFolder.fsName + "/film_4photos_overlay.png"),
                "FILM_4_STRIP_OVERLAY",
                TICKET_MANIFEST.film4Overlay[0], TICKET_MANIFEST.film4Overlay[1],
                true
            );
            film4Group.visible = !cfg.defaultShow1Photo;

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
                new File(assetsFolder.fsName + "/" + cfg.perfFile),
                "Ticket_Perforation_Line",
                cfg.perfPos[0], cfg.perfPos[1],
                true
            );
            placePngAt(
                doc, perfGroup,
                new File(assetsFolder.fsName + "/" + cfg.notchesFile),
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

            // Headline options (3 presets)
            var hlGroup = frontTextGroup.layerSets.add();
            hlGroup.name = "Headline (Chon 1 trong 3)";
            var hl1 = createLeftText(
                doc, hlGroup, "01_A_Lifetime_With_You",
                "A Lifetime\rWith You", serifBold, 58, -5, TX, 144, cfg.valueColor, 108, cfg.defaultHeadline === 1
            );
            var hl2 = createLeftText(
                doc, hlGroup, "02_Forever_And_Always",
                "Forever &\rAlways", serifBold, 58, -5, TX, 144, cfg.valueColor, 108, cfg.defaultHeadline === 2
            );
            var hl3 = createLeftText(
                doc, hlGroup, "03_My_Favorite_Seat",
                "My Favorite\rSeat", serifBold, 54, -5, TX, 144, cfg.valueColor, 110, cfg.defaultHeadline === 3
            );

            // Metadata columns
            createLeftText(doc, frontTextGroup, "ROW Label (Fixed)", "ROW", monoReg, 18, 60, TX, 300, cfg.labelColor, null, true);
            createLeftText(doc, frontTextGroup, "ROW Value (Fixed)", "ALWAYS", monoBold, 21, 30, TX, 326, cfg.valueColor, null, true);

            createLeftText(doc, frontTextGroup, "SEAT Label (Fixed)", "SEAT", monoReg, 18, 60, COL2, 300, cfg.labelColor, null, true);
            createLeftText(doc, frontTextGroup, "SEAT Value (Fixed)", "NEXT TO YOU", monoBold, 21, 20, COL2, 326, cfg.valueColor, null, true);

            createLeftText(doc, frontTextGroup, "DATE Label (Fixed)", "DATE", monoReg, 18, 60, TX, 376, cfg.labelColor, null, true);
            createLeftText(doc, frontTextGroup, "Anniversary Date (Front)", "06.21.2019", monoBold, 21, 25, TX, 402, cfg.valueColor, null, true);

            createLeftText(doc, frontTextGroup, "DAYS TOGETHER Label (Fixed)", "DAYS TOGETHER", monoReg, 18, 30, COL2, 376, cfg.labelColor, null, true);
            createLeftText(doc, frontTextGroup, "Days Together", "2,795", monoBold, 21, 25, COL2, 402, cfg.valueColor, null, true);

            // Venue label options (3 presets)
            var venueGroup = frontTextGroup.layerSets.add();
            venueGroup.name = "Venue Label (Chon 1 trong 3)";
            var v1 = createLeftText(
                doc, venueGroup, "01_OUR_HOME",
                "VENUE \u00B7 OUR HOME", monoReg, 18, 40, TX, 452, cfg.labelColor, null, cfg.defaultVenue === 1
            );
            var v2 = createLeftText(
                doc, venueGroup, "02_FIRST_DATE",
                "VENUE \u00B7 FIRST DATE", monoReg, 18, 40, TX, 452, cfg.labelColor, null, cfg.defaultVenue === 2
            );
            var v3 = createLeftText(
                doc, venueGroup, "03_WHERE_WE_SAID_YES",
                "VENUE \u00B7 WHERE WE SAID YES", monoReg, 17, 25, TX, 452, cfg.labelColor, null, cfg.defaultVenue === 3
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
            savePng(doc, new File(previewsFolder.fsName + "/" + cfg.previewDefaultFile));
            logLines.push("[" + tag + "] Exported " + cfg.previewDefaultFile);

            // Switch preview (toggle 1_Photo <-> 4_Photos + Headline 01 + Venue 01)
            film1Group.visible = !cfg.defaultShow1Photo;
            film4Group.visible = cfg.defaultShow1Photo;
            hl1.visible = true; hl2.visible = false; hl3.visible = false;
            v1.visible = true; v2.visible = false; v3.visible = false;
            savePng(doc, new File(previewsFolder.fsName + "/" + cfg.previewSwitchFile));
            logLines.push("[" + tag + "] Exported " + cfg.previewSwitchFile);

            // Restore default state
            film1Group.visible = cfg.defaultShow1Photo;
            film4Group.visible = !cfg.defaultShow1Photo;
            hl1.visible = (cfg.defaultHeadline === 1);
            hl2.visible = (cfg.defaultHeadline === 2);
            hl3.visible = (cfg.defaultHeadline === 3);
            v1.visible = (cfg.defaultVenue === 1);
            v2.visible = (cfg.defaultVenue === 2);
            v3.visible = (cfg.defaultVenue === 3);

            // Optional guides verification preview (Brown PSD)
            if (cfg.previewGuidesFile) {
                guideGroup.visible = true;
                savePng(doc, new File(previewsFolder.fsName + "/" + cfg.previewGuidesFile));
                logLines.push("[" + tag + "] Exported " + cfg.previewGuidesFile);
                guideGroup.visible = false;
            }

            // Save PSD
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
    var demosFolder = new Folder(assetsFolder.fsName + "/demo_photos");
    var previewsFolder = new Folder(scriptDir.fsName + "/previews");
    if (!previewsFolder.exists) {
        previewsFolder.create();
    }

    var logFile = new File(scriptDir.fsName + "/build_psd.log");
    var logLines = ["Movie Ticket Wallet Card Auto-PSD Run", "Output dir: " + outFolder.fsName];

    try {
        var fontMap = buildFontMap();
        var editions = [
            {
                id: "BROWN",
                psdName: "MovieTicket_BrownGoldCream_2Sides.psd",
                backBgFile: "bg_cream_back.png",
                backBgLayerName: "Card_BG_Back (Cream)",
                backBgPos: TICKET_MANIFEST.bgCreamBack,
                backInk: [52, 32, 22],
                heartFile: "heart_gold.png",
                heartPos: TICKET_MANIFEST.heartGold,
                hairlineFile: "back_hairline_gold.png",
                hairlinePos: TICKET_MANIFEST.hairlineGold,
                photoBaseFile: "bg_brown_photo_base.png",
                photoBasePos: TICKET_MANIFEST.bgBrownPhotoBase,
                stubBgFile: "bg_brown_stub_front.png",
                stubBgPos: TICKET_MANIFEST.bgBrownStub,
                perfFile: "perforation_gold.png",
                perfPos: TICKET_MANIFEST.perfGold,
                notchesFile: "notches_brown.png",
                notchesPos: TICKET_MANIFEST.notchesBrown,
                labelColor: [216, 180, 108],
                valueColor: [247, 241, 229],
                namesColor: [247, 241, 229],
                bgDemoFile: "demo_brown_bg.png",
                // Full 554x644 dreamy golden-hour background photo (zero white gap in BOTH 4-photo & 1-photo modes)
                bgDemoBox: [0, 0, 554, 644],
                bgBlurRadius: 4.5,
                film1DemoFile: "demo_brown_1photo.png",
                defaultShow1Photo: false,
                bwDefaultOn: false,
                defaultHeadline: 2,
                defaultVenue: 2,
                previewDefaultFile: "preview_01_brown_4photos_default.png",
                previewSwitchFile: "preview_02_brown_1photo_switch.png",
                previewGuidesFile: "preview_05_brown_with_guides.png"
            },
            {
                id: "SILVER",
                psdName: "MovieTicket_BlackWhiteSilver_2Sides.psd",
                backBgFile: "bg_silver_back.png",
                backBgLayerName: "Card_BG_Back (Silver Brushed - OFF for Raw Blank)",
                backBgPos: TICKET_MANIFEST.bgSilverBack,
                backInk: [20, 22, 26],
                heartFile: "heart_black.png",
                heartPos: TICKET_MANIFEST.heartBlack,
                hairlineFile: "back_hairline_black.png",
                hairlinePos: TICKET_MANIFEST.hairlineBlack,
                photoBaseFile: "bg_silver_full_front.png",
                photoBasePos: TICKET_MANIFEST.bgSilverFullFront,
                stubBgFile: "bg_silver_stub_front.png",
                stubBgPos: TICKET_MANIFEST.bgSilverStub,
                perfFile: "perforation_black.png",
                perfPos: TICKET_MANIFEST.perfBlack,
                notchesFile: "notches_silver.png",
                notchesPos: TICKET_MANIFEST.notchesSilver,
                labelColor: [85, 92, 102],
                valueColor: [20, 22, 26],
                namesColor: [20, 22, 26],
                bgDemoFile: "demo_silver_1photo.png",
                bgDemoBox: [0, 0, 554, 644],
                bgBlurRadius: 14.0,
                film1DemoFile: "demo_silver_1photo.png",
                defaultShow1Photo: true,
                bwDefaultOn: true,
                defaultHeadline: 3,
                defaultVenue: 3,
                previewDefaultFile: "preview_03_silver_1photo_default.png",
                previewSwitchFile: "preview_04_silver_4photos_switch.png",
                previewGuidesFile: null
            }
        ];

        var idx;
        for (idx = 0; idx < editions.length; idx += 1) {
            buildEdition(editions[idx], assetsFolder, demosFolder, previewsFolder, outFolder, fontMap, logLines);
        }

        logLines.push("STATUS: OK");
        writeUtf8File(logFile, logLines.join("\r\n") + "\r\n");
        if (!isSilent) {
            alert("Hoan tat dung 2 file PSD Movie Ticket!\n" + outFolder.fsName);
        }
    } catch (err) {
        logLines.push("STATUS: ERROR");
        logLines.push(err.toString() + " (line " + err.line + ")");
        writeUtf8File(logFile, logLines.join("\r\n") + "\r\n");
        if (!isSilent) {
            alert("LOI khi dung PSD:\n" + err.toString() + " (line " + err.line + ")");
        }
        throw err;
    } finally {
        app.displayDialogs = origDialogs;
        app.preferences.rulerUnits = origRuler;
        app.preferences.typeUnits = origType;
    }
})();
