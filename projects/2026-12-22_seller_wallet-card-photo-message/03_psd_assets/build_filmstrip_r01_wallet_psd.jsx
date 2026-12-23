//@target photoshop
/*
 * Printway 3.35" x 2.1" 2-Sided Metal Wallet Insert Card — Clean Retro 35mm Filmstrip (R01) Auto-PSD Builder (Pure ES3)
 * Canvas: 1022 x 1288 px @ 300 DPI (RGB 8-bit, TRANSPARENT background / KHONG NEN)
 *
 * Outputs 1 clean layered PSD into ../04_psd_output/:
 *   WalletCard_Filmstrip_R01_2Sides_NoBG.psd (1 / 2 / 4 / 6 tilted 35mm filmstrip photo layouts + 12 back messages)
 *
 * Exports 6 real Photoshop verification previews into ./previews/filmstrip_r01/:
 *   f01_silver_1photo.png
 *   f02_silver_2photos.png
 *   f03_gold_4photos.png
 *   f04_black_6photos.png
 *   f05_silver_6photos_guides.png
 *   f06_transparent_export.png
 */

(function () {
    var CANVAS_W = 1022;
    var CANVAS_H = 1288;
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

    function buildFontMap() {
        var map = {};
        var i;
        for (i = 0; i < app.fonts.length; i += 1) {
            var f = app.fonts[i];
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
        if (fontMap["georgia"]) {
            return fontMap["georgia"];
        }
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

    function placePngExact(doc, group, fileObj, layerName, visible) {
        if (!fileObj.exists) {
            throw new Error("Missing asset PNG: " + fileObj.fsName);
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

    function placePhotoCoverInSlot(doc, group, fileObj, layerName, slot, clipToBase) {
        if (!fileObj.exists) {
            throw new Error("Missing sample photo: " + fileObj.fsName);
        }
        var unrotW = slot.unrot_w;
        var unrotH = slot.unrot_h;
        var angleDeg = slot.angle_deg || 0;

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
            var scale = Math.max(unrotW / sw, unrotH / sh) * 1.08;
            var nw = Math.max(1, Math.round(sw * scale));
            var nh = Math.max(1, Math.round(sh * scale));
            srcDoc.resizeImage(UnitValue(nw, "px"), UnitValue(nh, "px"), DPI, ResampleMethod.BICUBICAUTOMATIC);

            var dup = srcDoc.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
            app.activeDocument = doc;
            dup.name = layerName;

            if (Math.abs(angleDeg) > 0.05) {
                doc.activeLayer = dup;
                dup.rotate(angleDeg, AnchorPosition.MIDDLECENTER);
            }

            var b = dup.bounds;
            var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
            var curCy = (b[1].as("px") + b[3].as("px")) / 2.0;
            var faceOffsetY = 0;
            if (nh > unrotH * 1.15) {
                faceOffsetY = Math.round(Math.max(0, nh - unrotH) * 0.22);
            }
            dup.translate(UnitValue(slot.cx - curCx, "px"), UnitValue(slot.cy + faceOffsetY - curCy, "px"));

            moveToGroup(dup, group, true);
            if (clipToBase) {
                doc.activeLayer = dup;
                dup.grouped = true;
            }
            return dup;
        } finally {
            srcDoc.close(SaveOptions.DONOTSAVECHANGES);
        }
    }

    function placeIconCentered(doc, group, fileObj, layerName, cx, cy, targetSizePx) {
        if (!fileObj.exists) {
            throw new Error("Missing icon: " + fileObj.fsName);
        }
        var srcDoc = app.open(fileObj);
        try {
            if (srcDoc.mode !== DocumentMode.RGB) {
                srcDoc.changeMode(ChangeMode.RGB);
            }
            if (srcDoc.activeLayer.isBackgroundLayer) {
                srcDoc.activeLayer.isBackgroundLayer = false;
            }
            srcDoc.resizeImage(UnitValue(targetSizePx, "px"), UnitValue(targetSizePx, "px"), DPI, ResampleMethod.BICUBICAUTOMATIC);
            var dup = srcDoc.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
            app.activeDocument = doc;
            dup.name = layerName;

            var b = dup.bounds;
            var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
            var curCy = (b[1].as("px") + b[3].as("px")) / 2.0;
            dup.translate(UnitValue(cx - curCx, "px"), UnitValue(cy - curCy, "px"));
            moveToGroup(dup, group, true);
            return dup;
        } finally {
            srcDoc.close(SaveOptions.DONOTSAVECHANGES);
        }
    }

    function pxToPt(px) {
        return px * 72.0 / DPI;
    }

    function createPointText(doc, group, layerName, text, fontPS, sizePx, tracking, xPx, yPx, just, r, g, b, visible) {
        var lyr = doc.artLayers.add();
        lyr.kind = LayerKind.TEXT;
        lyr.name = layerName;
        moveToGroup(lyr, group, true);

        var ti = lyr.textItem;
        ti.kind = TextType.POINTTEXT;
        ti.font = fontPS;
        ti.size = pxToPt(sizePx);
        ti.color = makeSolidColor(r, g, b);
        ti.antiAliasMethod = AntiAlias.SMOOTH;
        ti.justification = just;
        if (tracking) {
            ti.tracking = tracking;
        }
        ti.contents = text;
        ti.position = [UnitValue(xPx, "px"), UnitValue(yPx, "px")];
        lyr.visible = (visible !== false);
        return lyr;
    }

    function createMultilineTextSnapped(doc, group, layerName, text, fontPS, sizePx, autoLeadingPct, anchorX, topY, just, r, g, b, visible) {
        var lyr = doc.artLayers.add();
        lyr.kind = LayerKind.TEXT;
        lyr.name = layerName;
        moveToGroup(lyr, group, true);

        var ti = lyr.textItem;
        ti.kind = TextType.POINTTEXT;
        ti.font = fontPS;
        ti.size = pxToPt(sizePx);
        ti.useAutoLeading = true;
        ti.autoLeadingAmount = autoLeadingPct;
        ti.color = makeSolidColor(r, g, b);
        ti.antiAliasMethod = AntiAlias.SMOOTH;
        ti.justification = just;
        ti.contents = text;
        ti.position = [UnitValue(anchorX, "px"), UnitValue(topY, "px")];

        var bnds = lyr.bounds;
        var curTop = bnds[1].as("px");
        var dx = 0;
        if (just === Justification.CENTER) {
            var curCx = (bnds[0].as("px") + bnds[2].as("px")) / 2.0;
            dx = anchorX - curCx;
        } else if (just === Justification.LEFT) {
            dx = anchorX - bnds[0].as("px");
        } else if (just === Justification.RIGHT) {
            dx = anchorX - bnds[2].as("px");
        }
        lyr.translate(UnitValue(dx, "px"), UnitValue(topY - curTop, "px"));
        lyr.visible = (visible !== false);
        return lyr;
    }

    function addBlackAndWhiteAdjustmentClipped(doc, targetGroup, layerName) {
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
        doc.activeLayer = bwLayer;
        bwLayer.grouped = true;
        bwLayer.visible = false;
        return bwLayer;
    }

    function addSolidColorSwitchClipped(doc, targetGroup, layerName, r, g, b, y0, y1) {
        var lyr = doc.artLayers.add();
        lyr.name = layerName;
        doc.activeLayer = lyr;
        doc.selection.select([[0, y0], [CANVAS_W, y0], [CANVAS_W, y1], [0, y1]]);
        doc.selection.fill(makeSolidColor(r, g, b), ColorBlendMode.NORMAL, 100, false);
        doc.selection.deselect();
        lyr.move(targetGroup, ElementPlacement.PLACEBEFORE);
        doc.activeLayer = lyr;
        lyr.grouped = true;
        lyr.visible = false;
        return lyr;
    }

    function savePngWithTransparency(doc, outFile) {
        var pngOpts = new PNGSaveOptions();
        pngOpts.compression = 6;
        pngOpts.interlaced = false;
        doc.saveAs(outFile, pngOpts, true, Extension.LOWERCASE);
    }

    function savePsd(doc, outFile) {
        var psdOpts = new PhotoshopSaveOptions();
        psdOpts.alphaChannels = true;
        psdOpts.annotations = true;
        psdOpts.embedColorProfile = true;
        psdOpts.layers = true;
        psdOpts.spotColors = false;
        doc.saveAs(outFile, psdOpts, true, Extension.LOWERCASE);
    }

    function removeDefaultLayer1(doc) {
        var li;
        for (li = doc.layers.length - 1; li >= 0; li -= 1) {
            if (doc.layers[li].typename === "ArtLayer" && doc.layers[li].name === "Layer 1") {
                try {
                    doc.layers[li].remove();
                } catch (rmErr) {}
            }
        }
    }

    function getPresetMessages() {
        return [
            { name: "12_CUSTOM_MESSAGE", vis: false, text: "Write your custom message here\r(press Enter to break lines; max ~220 chars\rrecommended for crisp printing/engraving)." },
            { name: "11b_UNCLE", vis: false, text: "Thank you for the fun, the advice\rand for always showing up. You're the best\runcle anyone could ask for." },
            { name: "11a_AUNTIE", vis: false, text: "Thank you for the fun, the advice\rand for always showing up. You're the best\raunt anyone could ask for." },
            { name: "10_BROTHER_SISTER", vis: false, text: "We grew up side by side.\rNo matter how far apart life takes us,\ryou'll always have me in your corner." },
            { name: "09_BESTIE", vis: false, text: "Friends like you are hard to find\rand impossible to forget. Here's to every laugh\rand every year still to come." },
            { name: "08_MY_GIRLFRIEND", vis: false, text: "Every day with you is my favorite day.\rKeep this close so you never forget\rhow much you mean to me." },
            { name: "07_MY_BOYFRIEND", vis: false, text: "Whenever you open your wallet,\rI hope you smile. You're my favorite person,\rand I'm so lucky you're mine." },
            { name: "06_MY_WIFE", vis: false, text: "You are my home, my best friend\rand my favorite person. Carry this as a reminder\rthat I love you more each day." },
            { name: "05_MY_HUSBAND", vis: false, text: "Thank you for every ordinary day\rthat feels like a gift. I'd choose you again,\revery single time." },
            { name: "04_GRANDMA", vis: false, text: "Your hugs are our favorite place.\rWhen we can't be there, keep this close\rand know we're thinking of you." },
            { name: "03_GRANDPA", vis: false, text: "You taught us the important things:\rbe kind, work hard and always save room\rfor dessert. Keep us close." },
            { name: "02_MOM", vis: false, text: "You carry us in your heart every day.\rNow you can carry us in your pocket too.\rThank you for everything." },
            { name: "01_DAD", vis: true, text: "Wherever you go, carry us with you.\rWhen the day gets hard, take this out\rand remember how much we love you." }
        ];
    }

    function addPreviewMetalGroup(doc, assetsFolder) {
        var previewGroup = doc.layerSets.add();
        previewGroup.name = "PREVIEW_METAL_BG (HIDE BEFORE EXPORT)";
        var pBlack = placePngExact(doc, previewGroup, new File(assetsFolder.fsName + "/preview_black_metal.png"), "Preview_Black_Metal", false);
        var pGold = placePngExact(doc, previewGroup, new File(assetsFolder.fsName + "/preview_gold_metal.png"), "Preview_Gold_Metal", false);
        var pSilver = placePngExact(doc, previewGroup, new File(assetsFolder.fsName + "/preview_silver_metal.png"), "Preview_Silver_Metal", true);
        previewGroup.visible = false;
        return { group: previewGroup, black: pBlack, silver: pSilver, gold: pGold };
    }

    function addGuidesGroup(doc, assetsFolder, topRef) {
        var guidesGroup = doc.layerSets.add();
        guidesGroup.name = "TEMPLATE_GUIDES (HIDE BEFORE EXPORT)";
        guidesGroup.move(topRef, ElementPlacement.PLACEBEFORE);
        var guidesLyr = placePngExact(doc, guidesGroup, new File(assetsFolder.fsName + "/printway_guides_overlay.png"), "Printway_DieCut_SafeZone", true);
        guidesLyr.opacity = 65;
        guidesGroup.visible = false;
        return guidesGroup;
    }

    function buildPhotoLayoutGroup(doc, parentGroup, filmFolder, layoutName, slotsSpec, photoFiles, isVisible) {
        var g = parentGroup.layerSets.add();
        g.name = layoutName;
        var i;
        for (i = 0; i < slotsSpec.length; i += 1) {
            var sl = slotsSpec[i];
            var photoFile = photoFiles[i];
            placePngExact(doc, g, new File(filmFolder.fsName + "/" + sl.mask_file), "PHOTO_" + sl.n + "_MASK", true);
            placePhotoCoverInSlot(doc, g, photoFile, "PHOTO_" + sl.n + "_IMAGE", sl, true);
        }
        g.visible = isVisible;
        return g;
    }

    function main() {
        var scriptFile = new File($.fileName);
        var scriptFolder = scriptFile.parent;
        var assetsFolder = new Folder(scriptFolder.fsName + "/assets");
        var filmFolder = new Folder(assetsFolder.fsName + "/filmstrip_r01");
        var previewsFolder = new Folder(scriptFolder.fsName + "/previews/filmstrip_r01");
        if (!previewsFolder.exists) {
            previewsFolder.create();
        }

        var outDirPath = "../04_psd_output";
        var overrideFile = new File(scriptFolder.fsName + "/._output_override.tmp");
        if (overrideFile.exists) {
            var ot = trimStr(readUtf8File(overrideFile));
            overrideFile.remove();
            if (ot.length > 0) {
                outDirPath = ot;
            }
        }
        var outFolder = resolveFolder(scriptFolder, outDirPath);
        if (!outFolder.exists) {
            outFolder.create();
        }

        var silentFile = new File(scriptFolder.fsName + "/._silent_run.tmp");
        var isSilent = silentFile.exists;
        if (isSilent) {
            silentFile.remove();
        }

        var prevDialogs = app.displayDialogs;
        var prevRuler = app.preferences.rulerUnits;
        var prevType = app.preferences.typeUnits;
        var prevMaxCompat = null;
        try { prevMaxCompat = app.preferences.maximizeCompatibility; } catch (e0) {}

        var logLines = [
            "Printway 3.35x2.1in Clean Retro 35mm Filmstrip (R01) Auto-PSD Builder Log",
            "Canvas: " + CANVAS_W + "x" + CANVAS_H + " @ " + DPI + " DPI (Transparent)",
            "Output: " + outFolder.fsName
        ];

        var doc = null;
        try {
            app.displayDialogs = DialogModes.NO;
            app.preferences.rulerUnits = Units.PIXELS;
            app.preferences.typeUnits = TypeUnits.PIXELS;
            try { app.preferences.maximizeCompatibility = QueryStateType.ALWAYS; } catch (e1) {}

            var specFile = new File(filmFolder.fsName + "/filmstrip_r01_spec.json");
            if (!specFile.exists) {
                throw new Error("Missing filmstrip_r01_spec.json: " + specFile.fsName);
            }
            var specText = readUtf8File(specFile);
            var spec = eval("(" + specText + ")");

            var fontMap = buildFontMap();
            var scriptFont = resolveFont(fontMap, [
                "DancingScript-Bold",
                "DancingScript-Regular",
                "Dancing Script Bold",
                "Dancing Script",
                "AlexBrush-Regular",
                "MarckScript-Regular",
                "SegoeScript",
                "Georgia-Italic"
            ]);
            var serifFont = resolveFont(fontMap, [
                "Georgia",
                "PalatinoLinotype-Roman",
                "TimesNewRomanPSMT",
                "ArialMT"
            ]);
            var serifItalicFont = resolveFont(fontMap, [
                "Georgia-Italic",
                "Georgia Italic",
                "TimesNewRomanPS-ItalicMT",
                "PalatinoLinotype-Italic"
            ]);
            logLines.push("Fonts: script=" + scriptFont + ", serif=" + serifFont + ", serifItalic=" + serifItalicFont);

            var heroFile = new File(assetsFolder.fsName + "/sample_hero_1photo.png");
            var spFiles = [];
            var si;
            for (si = 1; si <= 6; si += 1) {
                spFiles.push(new File(assetsFolder.fsName + "/sample_photo_" + si + ".png"));
            }
            var backTicksFile = new File(filmFolder.fsName + "/back_sprocket_ticks.png");
            var heartFile = new File(filmFolder.fsName + "/heart_thin_dark.png");

            doc = app.documents.add(
                UnitValue(CANVAS_W, "px"),
                UnitValue(CANVAS_H, "px"),
                DPI,
                "WalletCard_Filmstrip_R01_2Sides_NoBG",
                NewDocumentMode.RGB,
                DocumentFill.TRANSPARENT
            );

            var pm = addPreviewMetalGroup(doc, assetsFolder);

            // ---------------- BACK ----------------
            var backGrp = doc.layerSets.add();
            backGrp.name = "BACK";
            backGrp.move(pm.group, ElementPlacement.PLACEBEFORE);

            var backContent = backGrp.layerSets.add();
            backContent.name = "BACK_CONTENT";

            var backAccents = backContent.layerSets.add();
            backAccents.name = "BACK_ACCENTS";
            placePngExact(doc, backAccents, backTicksFile, "Back_Sprocket_Ticks", true);
            placeIconCentered(doc, backAccents, heartFile, "Heart_Icon", 511, 1094, 28);

            var backText = backContent.layerSets.add();
            backText.name = "BACK_TEXT";
            backText.move(backAccents, ElementPlacement.PLACEBEFORE);

            createPointText(
                doc, backText, "Giver Names (Back)",
                "Emma \u00B7 Noah \u00B7 Lily",
                serifFont, 29, 50,
                511, 1168,
                Justification.CENTER, 20, 23, 28, true
            );

            var msgGroup = backText.layerSets.add();
            msgGroup.name = "Messages (Chon 1 trong 12)";
            var msgs = getPresetMessages();
            var msgMap = {};
            var mi;
            for (mi = 0; mi < msgs.length; mi += 1) {
                var m = msgs[mi];
                msgMap[m.name] = createMultilineTextSnapped(
                    doc, msgGroup, m.name,
                    m.text, serifItalicFont,
                    35, 152,
                    511, 858,
                    Justification.CENTER, 20, 23, 28, m.vis
                );
            }

            var backTitle = createPointText(
                doc, backText, "Title (Back)",
                "DAD,",
                serifFont, 44, 160,
                511, 792,
                Justification.CENTER, 20, 23, 28, true
            );

            var whiteInkBack = addSolidColorSwitchClipped(
                doc, backContent, "WHITE_INK_BACK (ON cho Phoi Den)",
                244, 236, 224, 644, CANVAS_H
            );

            // ---------------- FRONT ----------------
            var frontGrp = doc.layerSets.add();
            frontGrp.name = "FRONT";
            frontGrp.move(backGrp, ElementPlacement.PLACEBEFORE);

            // Bottom of FRONT: PHOTOS (Chon 1 trong 4) + clipped B&W adjustment
            var photosGrp = frontGrp.layerSets.add();
            photosGrp.name = "PHOTOS (Chon 1 trong 4)";

            var g6 = buildPhotoLayoutGroup(
                doc, photosGrp, filmFolder, "6_Photos",
                spec.layouts["6_Photos"].slots,
                [spFiles[0], spFiles[1], spFiles[2], spFiles[3], spFiles[4], spFiles[5]],
                false
            );
            var g4 = buildPhotoLayoutGroup(
                doc, photosGrp, filmFolder, "4_Photos",
                spec.layouts["4_Photos"].slots,
                [spFiles[0], spFiles[1], spFiles[2], spFiles[3]],
                false
            );
            g4.move(g6, ElementPlacement.PLACEBEFORE);

            var g2 = buildPhotoLayoutGroup(
                doc, photosGrp, filmFolder, "2_Photos",
                spec.layouts["2_Photos"].slots,
                [spFiles[0], spFiles[1]],
                false
            );
            g2.move(g4, ElementPlacement.PLACEBEFORE);

            var g1 = buildPhotoLayoutGroup(
                doc, photosGrp, filmFolder, "1_Photo",
                spec.layouts["1_Photo"].slots,
                [heroFile],
                true
            );
            g1.move(g2, ElementPlacement.PLACEBEFORE);

            var bwSwitch = addBlackAndWhiteAdjustmentClipped(doc, photosGrp, "Black & White (ON = Anh Den Trang)");

            // Above PHOTOS: FRONT_INK_AND_STRIPS + clipped WHITE_INK_FRONT
            var frontInk = frontGrp.layerSets.add();
            frontInk.name = "FRONT_INK_AND_STRIPS";
            frontInk.move(bwSwitch, ElementPlacement.PLACEBEFORE);

            var stripsGrp = frontInk.layerSets.add();
            stripsGrp.name = "FILMSTRIP_FRAMES (Chon khop PHOTOS)";
            var s6 = placePngExact(doc, stripsGrp, new File(filmFolder.fsName + "/" + spec.layouts["6_Photos"].strip_file), "Strip_6_Photos", false);
            var s4 = placePngExact(doc, stripsGrp, new File(filmFolder.fsName + "/" + spec.layouts["4_Photos"].strip_file), "Strip_4_Photos", false);
            var s2 = placePngExact(doc, stripsGrp, new File(filmFolder.fsName + "/" + spec.layouts["2_Photos"].strip_file), "Strip_2_Photos", false);
            var s1 = placePngExact(doc, stripsGrp, new File(filmFolder.fsName + "/" + spec.layouts["1_Photo"].strip_file), "Strip_1_Photo", true);

            var frontText = frontInk.layerSets.add();
            frontText.name = "FRONT_TEXT";
            frontText.move(stripsGrp, ElementPlacement.PLACEBEFORE);

            var frontTitle = createPointText(
                doc, frontText, "Title (Front)",
                "DAD",
                serifFont, 42, 140,
                511, 586,
                Justification.CENTER, 20, 23, 28, true
            );
            var topScript = createPointText(
                doc, frontText, "Top Script (Front)",
                "Love, Emma \u00B7 Noah \u00B7 Lily",
                scriptFont, 44, 0,
                511, 88,
                Justification.CENTER, 20, 23, 28, true
            );

            var whiteInkFront = addSolidColorSwitchClipped(
                doc, frontInk, "WHITE_INK_FRONT (ON cho Phoi Den)",
                244, 236, 224, 0, 644
            );

            // Log text bounds for safe-zone verification
            var tsb = topScript.bounds;
            var ftb = frontTitle.bounds;
            logLines.push("Bounds Top Script (Front): [" + tsb[0].as("px") + ", " + tsb[1].as("px") + ", " + tsb[2].as("px") + ", " + tsb[3].as("px") + "]");
            logLines.push("Bounds Title (Front): [" + ftb[0].as("px") + ", " + ftb[1].as("px") + ", " + ftb[2].as("px") + ", " + ftb[3].as("px") + "]");

            var guidesGrp = addGuidesGroup(doc, assetsFolder, frontGrp);
            removeDefaultLayer1(doc);

            // --- Export 6 real Photoshop verification previews ---
            // f01: Silver Metal · 1 Photo · Dark Charcoal Ink · DAD
            pm.group.visible = true; pm.silver.visible = true; pm.gold.visible = false; pm.black.visible = false;
            guidesGrp.visible = false;
            g1.visible = true; g2.visible = false; g4.visible = false; g6.visible = false;
            s1.visible = true; s2.visible = false; s4.visible = false; s6.visible = false;
            whiteInkFront.visible = false; whiteInkBack.visible = false; bwSwitch.visible = false;
            backTitle.textItem.contents = "DAD,";
            frontTitle.textItem.contents = "DAD";
            msgMap["01_DAD"].visible = true;
            msgMap["02_MOM"].visible = false;
            savePngWithTransparency(doc, new File(previewsFolder.fsName + "/f01_silver_1photo.png"));
            logLines.push("PREVIEW OK: f01_silver_1photo.png");

            // f02: Silver Metal · 2 Photos · Dark Charcoal Ink · DAD
            g1.visible = false; g2.visible = true; g4.visible = false; g6.visible = false;
            s1.visible = false; s2.visible = true; s4.visible = false; s6.visible = false;
            savePngWithTransparency(doc, new File(previewsFolder.fsName + "/f02_silver_2photos.png"));
            logLines.push("PREVIEW OK: f02_silver_2photos.png");

            // f03: Champagne Gold Metal · 4 Photos · Dark Charcoal Ink · MOM
            pm.silver.visible = false; pm.gold.visible = true; pm.black.visible = false;
            g1.visible = false; g2.visible = false; g4.visible = true; g6.visible = false;
            s1.visible = false; s2.visible = false; s4.visible = true; s6.visible = false;
            backTitle.textItem.contents = "MOM,";
            frontTitle.textItem.contents = "MOM";
            msgMap["01_DAD"].visible = false;
            msgMap["02_MOM"].visible = true;
            savePngWithTransparency(doc, new File(previewsFolder.fsName + "/f03_gold_4photos.png"));
            logLines.push("PREVIEW OK: f03_gold_4photos.png");

            // f04: Black Metal · 6 Photos · WHITE INK (Front + Back) · DAD
            pm.silver.visible = false; pm.gold.visible = false; pm.black.visible = true;
            g1.visible = false; g2.visible = false; g4.visible = false; g6.visible = true;
            s1.visible = false; s2.visible = false; s4.visible = false; s6.visible = true;
            whiteInkFront.visible = true; whiteInkBack.visible = true;
            backTitle.textItem.contents = "DAD,";
            frontTitle.textItem.contents = "DAD";
            msgMap["02_MOM"].visible = false;
            msgMap["01_DAD"].visible = true;
            savePngWithTransparency(doc, new File(previewsFolder.fsName + "/f04_black_6photos.png"));
            logLines.push("PREVIEW OK: f04_black_6photos.png");

            // f05: Silver Metal · 6 Photos · TEMPLATE_GUIDES ON
            pm.silver.visible = true; pm.gold.visible = false; pm.black.visible = false;
            whiteInkFront.visible = false; whiteInkBack.visible = false;
            guidesGrp.visible = true;
            savePngWithTransparency(doc, new File(previewsFolder.fsName + "/f05_silver_6photos_guides.png"));
            logLines.push("PREVIEW OK: f05_silver_6photos_guides.png");

            // Restore clean default transparent state (1_Photo, No-BG, DAD, Silver inside hidden preview, Guides OFF)
            pm.group.visible = false;
            pm.silver.visible = true; pm.gold.visible = false; pm.black.visible = false;
            guidesGrp.visible = false;
            g1.visible = true; g2.visible = false; g4.visible = false; g6.visible = false;
            s1.visible = true; s2.visible = false; s4.visible = false; s6.visible = false;
            whiteInkFront.visible = false; whiteInkBack.visible = false; bwSwitch.visible = false;
            backTitle.textItem.contents = "DAD,";
            frontTitle.textItem.contents = "DAD";
            msgMap["02_MOM"].visible = false;
            msgMap["01_DAD"].visible = true;

            // f06: True transparent export check
            savePngWithTransparency(doc, new File(previewsFolder.fsName + "/f06_transparent_export.png"));
            logLines.push("PREVIEW OK: f06_transparent_export.png");

            var psdFile = new File(outFolder.fsName + "/WalletCard_Filmstrip_R01_2Sides_NoBG.psd");
            savePsd(doc, psdFile);
            logLines.push("PSD OK: " + psdFile.fsName);
            doc.close(SaveOptions.DONOTSAVECHANGES);
            doc = null;

            writeUtf8File(new File(outFolder.fsName + "/build_filmstrip_r01_psd.log"), logLines.join("\r\n"));
            if (!isSilent) {
                alert("Hoan tat dung file PSD Filmstrip R01:\n" + psdFile.fsName);
            }
        } catch (err) {
            logLines.push("ERROR: " + err.message + " (line " + (err.line || "?") + ")");
            writeUtf8File(new File(outFolder.fsName + "/build_filmstrip_r01_psd.log"), logLines.join("\r\n"));
            if (!isSilent) {
                alert("Loi khi dung PSD Filmstrip R01:\n" + err.message);
            }
        } finally {
            if (doc !== null) {
                try { doc.close(SaveOptions.DONOTSAVECHANGES); } catch (c1) {}
            }
            app.displayDialogs = prevDialogs;
            app.preferences.rulerUnits = prevRuler;
            app.preferences.typeUnits = prevType;
            if (prevMaxCompat !== null) {
                try { app.preferences.maximizeCompatibility = prevMaxCompat; } catch (e2) {}
            }
        }
    }

    main();
})();
