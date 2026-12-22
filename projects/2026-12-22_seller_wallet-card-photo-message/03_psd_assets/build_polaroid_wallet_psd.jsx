//@target photoshop
/*
 * Printway 3.35" x 2.1" 2-Sided Metal Wallet Insert Card — Minimalist Polaroid Auto-PSD Builder (Pure ES3)
 * Canvas: 1022 x 1288 px @ 300 DPI (RGB 8-bit, TRANSPARENT background / KHONG NEN)
 *
 * Outputs 2 clean layered PSDs into ../04_psd_output/:
 *   1. WalletCard_Polaroid_Minimal_2Sides_NoBG.psd   (1 / 2 / 4 / 6 Polaroid photo layouts + 12 messages)
 *   2. WalletCard_Polaroid_SideSplit_2Sides_NoBG.psd (Editorial Side-Split 1 Photo + 12 left-aligned messages)
 *
 * Exports 6 real Photoshop verification previews into ./previews/polaroid/.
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

    function createSolidRectLayer(doc, group, layerName, x0, y0, x1, y1, r, g, b, visible) {
        var lyr = doc.artLayers.add();
        lyr.name = layerName;
        var sel = [
            [x0, y0],
            [x1, y0],
            [x1, y1],
            [x0, y1]
        ];
        doc.activeLayer = lyr;
        doc.selection.select(sel);
        doc.selection.fill(makeSolidColor(r, g, b), ColorBlendMode.NORMAL, 100, false);
        doc.selection.deselect();
        moveToGroup(lyr, group, true);
        lyr.visible = (visible !== false);
        return lyr;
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

    function placePhotoCoverInBox(doc, group, fileObj, layerName, boxX0, boxY0, boxX1, boxY1, angleDeg, clipToBase, offsetX) {
        if (!fileObj.exists) {
            throw new Error("Missing sample photo: " + fileObj.fsName);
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
            var padMult = (Math.abs(angleDeg) > 0.05) ? 1.12 : 1.03;
            var scale = Math.max(boxW / sw, boxH / sh) * padMult;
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
            var tgtCx = (boxX0 + boxX1) / 2.0 + (offsetX || 0);
            var tgtCy = (boxY0 + boxY1) / 2.0;
            dup.translate(UnitValue(tgtCx - curCx, "px"), UnitValue(tgtCy - curCy, "px"));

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

    function addBlackInkSwitchClipped(doc, targetGroup, layerName, y0, y1) {
        return addSolidColorSwitchClipped(doc, targetGroup, layerName, 35, 27, 20, y0, y1);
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
        var pGold = placePngExact(doc, previewGroup, new File(assetsFolder.fsName + "/preview_gold_metal.png"), "Preview_Gold_Metal", false);
        var pSilver = placePngExact(doc, previewGroup, new File(assetsFolder.fsName + "/preview_silver_metal.png"), "Preview_Silver_Metal", false);
        var pBlack = placePngExact(doc, previewGroup, new File(assetsFolder.fsName + "/preview_black_metal.png"), "Preview_Black_Metal", true);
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

    function buildPolaroidLayoutGroup(doc, parentGroup, polaroidFolder, layoutName, slots, isVisible) {
        var g = parentGroup.layerSets.add();
        g.name = layoutName;
        // Iterate bottom-to-top Z-order; moveToGroup(..., true) puts each new card ON TOP
        var i;
        for (i = 0; i < slots.length; i += 1) {
            var sl = slots[i];
            var cardGrp = g.layerSets.add();
            cardGrp.name = "Card_" + sl.n;
            moveToGroup(cardGrp, g, true);

            var paperName = "paper_" + layoutName + "_" + sl.n + ".png";
            var maskName = "mask_" + layoutName + "_" + sl.n + ".png";
            var tabsName = "tabs_" + layoutName + "_" + sl.n + ".png";

            placePngExact(doc, cardGrp, new File(polaroidFolder.fsName + "/" + paperName), "PAPER_" + sl.n, true);
            placePngExact(doc, cardGrp, new File(polaroidFolder.fsName + "/" + maskName), "PHOTO_" + sl.n + "_MASK", true);
            placePhotoCoverInBox(
                doc, cardGrp,
                sl.photo,
                "PHOTO_" + sl.n + "_IMAGE",
                sl.x0, sl.y0, sl.x1, sl.y1,
                sl.angle, true, sl.dx || 0
            );
            placePngExact(doc, cardGrp, new File(polaroidFolder.fsName + "/" + tabsName), "CORNER_TABS_" + sl.n, true);
        }
        g.visible = isVisible;
        return g;
    }

    function main() {
        var scriptFile = new File($.fileName);
        var scriptFolder = scriptFile.parent;
        var assetsFolder = new Folder(scriptFolder.fsName + "/assets");
        var polaroidFolder = new Folder(assetsFolder.fsName + "/polaroid");
        var previewsFolder = new Folder(scriptFolder.fsName + "/previews/polaroid");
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
            "Printway 3.35x2.1in Minimalist Polaroid Auto-PSD Builder Log",
            "Canvas: " + CANVAS_W + "x" + CANVAS_H + " @ " + DPI + " DPI (Transparent)",
            "Output: " + outFolder.fsName
        ];

        var doc1 = null;
        var doc2 = null;
        try {
            app.displayDialogs = DialogModes.NO;
            app.preferences.rulerUnits = Units.PIXELS;
            app.preferences.typeUnits = TypeUnits.PIXELS;
            try { app.preferences.maximizeCompatibility = QueryStateType.ALWAYS; } catch (e1) {}

            var fontMap = buildFontMap();
            var serifFont = resolveFont(fontMap, [
                "Georgia",
                "PalatinoLinotype-Roman",
                "TimesNewRomanPSMT",
                "BookmanOldStyle",
                "ArialMT"
            ]);
            var serifItalicFont = resolveFont(fontMap, [
                "Georgia-Italic",
                "Georgia Italic",
                "TimesNewRomanPS-ItalicMT",
                "PalatinoLinotype-Italic",
                "Arial-ItalicMT"
            ]);
            var cleanSansFont = resolveFont(fontMap, [
                "SegoeUI",
                "Segoe UI",
                "Calibri",
                "ArialMT"
            ]);
            logLines.push("Fonts: serif=" + serifFont + ", serifItalic=" + serifItalicFont + ", sans=" + cleanSansFont);

            var heroFile = new File(assetsFolder.fsName + "/sample_hero_1photo.png");
            var spFiles = [];
            var si;
            for (si = 1; si <= 6; si += 1) {
                spFiles.push(new File(assetsFolder.fsName + "/sample_photo_" + si + ".png"));
            }
            var heartFile = new File(polaroidFolder.fsName + "/heart_thin_copper.png");
            var bracketsFile = new File(polaroidFolder.fsName + "/back_corner_brackets_copper.png");

            // ==================================================================
            // PSD 1: WalletCard_Polaroid_Minimal_2Sides_NoBG.psd (1/2/4/6 Photos)
            // ==================================================================
            doc1 = app.documents.add(
                UnitValue(CANVAS_W, "px"),
                UnitValue(CANVAS_H, "px"),
                DPI,
                "WalletCard_Polaroid_Minimal_2Sides_NoBG",
                NewDocumentMode.RGB,
                DocumentFill.TRANSPARENT
            );

            var pm1 = addPreviewMetalGroup(doc1, assetsFolder);

            // BACK (Copper L-brackets + matching heart + centered minimal dedication)
            var back1 = doc1.layerSets.add();
            back1.name = "BACK";
            back1.move(pm1.group, ElementPlacement.PLACEBEFORE);

            var backAccents1 = back1.layerSets.add();
            backAccents1.name = "BACK_ACCENTS (Copper)";
            placePngExact(doc1, backAccents1, bracketsFile, "Back_Corner_Brackets", true);
            placeIconCentered(doc1, backAccents1, heartFile, "Heart_Icon", 511, 1094, 28);
            var backBronzeSwitch1 = addSolidColorSwitchClipped(
                doc1, backAccents1, "DARK_BRONZE_ACCENTS (ON cho Bac/Vang)",
                143, 81, 39, 644, CANVAS_H
            );

            var backText1 = back1.layerSets.add();
            backText1.name = "BACK_TEXT";
            backText1.move(backBronzeSwitch1, ElementPlacement.PLACEBEFORE);

            createPointText(
                doc1, backText1, "Giver Names (Back)",
                "Emma \u00B7 Noah \u00B7 Lily",
                cleanSansFont, 29, 50,
                511, 1168,
                Justification.CENTER, 244, 236, 224, true
            );

            var msgGroup1 = backText1.layerSets.add();
            msgGroup1.name = "Messages (Chon 1 trong 12)";
            var msgs1 = getPresetMessages();
            var msgMap1 = {};
            var mi;
            for (mi = 0; mi < msgs1.length; mi += 1) {
                var m1 = msgs1[mi];
                msgMap1[m1.name] = createMultilineTextSnapped(
                    doc1, msgGroup1, m1.name,
                    m1.text, serifItalicFont,
                    35, 152,
                    511, 858,
                    Justification.CENTER, 244, 236, 224, m1.vis
                );
            }
            var backTitle1 = createPointText(
                doc1, backText1, "Title (Back)",
                "DAD,",
                serifFont, 44, 160,
                511, 792,
                Justification.CENTER, 244, 236, 224, true
            );
            var backInkSwitch1 = addBlackInkSwitchClipped(
                doc1, backText1, "BLACK_TEXT_BACK (ON=Chu Den, OFF=Chu Trang)",
                644, CANVAS_H
            );

            // FRONT (4 Polaroid layout groups with true Z-ordered Card_N & copper corner tabs)
            var front1 = doc1.layerSets.add();
            front1.name = "FRONT";
            front1.move(back1, ElementPlacement.PLACEBEFORE);

            var photos1 = front1.layerSets.add();
            photos1.name = "PHOTOS (Chon 1 trong 4)";

            // 6_Photos: organic overlapping 2-row scattered collage (Z-order: 2, 1, 3, 4, 6, 5)
            var g6 = buildPolaroidLayoutGroup(
                doc1, photos1, polaroidFolder, "6_Photos",
                [
                    { n: 2, photo: spFiles[1], x0: 366, y0: 33,  x1: 657, y1: 221, angle:  2.4 },
                    { n: 1, photo: spFiles[0], x0: 62,  y0: 42,  x1: 357, y1: 236, angle: -3.8 },
                    { n: 3, photo: spFiles[2], x0: 662, y0: 45,  x1: 956, y1: 237, angle: -3.2 },
                    { n: 4, photo: spFiles[3], x0: 74,  y0: 247, x1: 368, y1: 439, angle:  3.4 },
                    { n: 6, photo: spFiles[5], x0: 658, y0: 248, x1: 952, y1: 442, angle:  3.6 },
                    { n: 5, photo: spFiles[4], x0: 367, y0: 238, x1: 659, y1: 428, angle: -2.6 }
                ],
                false
            );
            // 4_Photos: organic overlapping row like reference V2-04 (Z-order: 2, 1, 4, 3)
            var g4 = buildPolaroidLayoutGroup(
                doc1, photos1, polaroidFolder, "4_Photos",
                [
                    { n: 2, photo: spFiles[1], x0: 281, y0: 115, x1: 509, y1: 377, angle:  2.6 },
                    { n: 1, photo: spFiles[0], x0: 50,  y0: 81,  x1: 283, y1: 347, angle: -3.8, dx: 20 },
                    { n: 4, photo: spFiles[3], x0: 739, y0: 109, x1: 972, y1: 375, angle:  3.8 },
                    { n: 3, photo: spFiles[2], x0: 512, y0: 77,  x1: 738, y1: 339, angle: -2.4 }
                ],
                false
            );
            g4.move(g6, ElementPlacement.PLACEBEFORE);

            var g2 = buildPolaroidLayoutGroup(
                doc1, photos1, polaroidFolder, "2_Photos",
                [
                    { n: 1, photo: spFiles[0], x0: 101, y0: 64, x1: 500, y1: 391, angle: -2.8 },
                    { n: 2, photo: spFiles[1], x0: 522, y0: 75, x1: 919, y1: 400, angle:  2.4 }
                ],
                false
            );
            g2.move(g4, ElementPlacement.PLACEBEFORE);

            var g1 = buildPolaroidLayoutGroup(
                doc1, photos1, polaroidFolder, "1_Photo",
                [
                    { n: 1, photo: heroFile, x0: 120, y0: 69, x1: 901, y1: 472, angle: 0.0 }
                ],
                true
            );
            g1.move(g2, ElementPlacement.PLACEBEFORE);

            var bw1 = addBlackAndWhiteAdjustmentClipped(doc1, photos1, "Black & White (ON = Anh Den Trang)");

            // Front text on open metal (for 2/4/6 Photos; OFF by default)
            var frontTextMetal1 = front1.layerSets.add();
            frontTextMetal1.name = "FRONT_TEXT_ON_METAL (Cho 2-4-6 Photos)";
            frontTextMetal1.move(bw1, ElementPlacement.PLACEBEFORE);
            createPointText(
                doc1, frontTextMetal1, "Love + Giver Names (Metal)",
                "Love, Emma \u00B7 Noah \u00B7 Lily",
                serifItalicFont, 32, 10,
                926, 558,
                Justification.RIGHT, 244, 236, 224, true
            );
            createPointText(
                doc1, frontTextMetal1, "Title (Front Metal)",
                "DAD",
                serifFont, 64, 140,
                96, 566,
                Justification.LEFT, 244, 236, 224, true
            );
            frontTextMetal1.visible = false;
            var frontInkSwitch1 = addBlackInkSwitchClipped(
                doc1, frontTextMetal1, "BLACK_TEXT_FRONT (ON=Chu Den, OFF=Chu Trang)",
                460, 644
            );

            // Front text printed directly on vintage cream Polaroid chin (for 1_Photo; ON by default)
            var frontTextPaper1 = front1.layerSets.add();
            frontTextPaper1.name = "FRONT_TEXT_ON_PAPER (Cho 1_Photo)";
            frontTextPaper1.move(frontInkSwitch1, ElementPlacement.PLACEBEFORE);
            createPointText(
                doc1, frontTextPaper1, "Love + Giver Names (Paper)",
                "Love, Emma \u00B7 Noah \u00B7 Lily",
                serifItalicFont, 32, 10,
                894, 548,
                Justification.RIGHT, 43, 33, 24, true
            );
            createPointText(
                doc1, frontTextPaper1, "Title (Front Paper)",
                "DAD",
                serifFont, 62, 140,
                128, 556,
                Justification.LEFT, 43, 33, 24, true
            );
            frontTextPaper1.visible = true;

            var guides1 = addGuidesGroup(doc1, assetsFolder, front1);
            removeDefaultLayer1(doc1);

            // --- Export PSD 1 Previews ---
            // p01: Black Metal · P01 1 Photo Centered · Copper tabs + brackets
            pm1.group.visible = true; pm1.black.visible = true; pm1.silver.visible = false; pm1.gold.visible = false;
            guides1.visible = false;
            g1.visible = true; g2.visible = false; g4.visible = false; g6.visible = false;
            frontTextPaper1.visible = true; frontTextMetal1.visible = false;
            frontInkSwitch1.visible = false; backInkSwitch1.visible = false; backBronzeSwitch1.visible = false;
            bw1.visible = false;
            savePngWithTransparency(doc1, new File(previewsFolder.fsName + "/p01_black_1photo_centered.png"));
            logLines.push("PREVIEW OK: p01_black_1photo_centered.png");

            // p03: Champagne Gold · P03 2 Mini Polaroids · Espresso ink + Dark Bronze accents
            pm1.black.visible = false; pm1.silver.visible = false; pm1.gold.visible = true;
            g1.visible = false; g2.visible = true; g4.visible = false; g6.visible = false;
            frontTextPaper1.visible = false; frontTextMetal1.visible = true;
            frontInkSwitch1.visible = true; backInkSwitch1.visible = true; backBronzeSwitch1.visible = true;
            bw1.visible = false;
            savePngWithTransparency(doc1, new File(previewsFolder.fsName + "/p03_gold_2photos_duo.png"));
            logLines.push("PREVIEW OK: p03_gold_2photos_duo.png");

            // p04: Black Metal · 4 Overlapping Polaroids · Copper tabs + brackets
            pm1.black.visible = true; pm1.silver.visible = false; pm1.gold.visible = false;
            g1.visible = false; g2.visible = false; g4.visible = true; g6.visible = false;
            frontTextPaper1.visible = false; frontTextMetal1.visible = true;
            frontInkSwitch1.visible = false; backInkSwitch1.visible = false; backBronzeSwitch1.visible = false;
            bw1.visible = false;
            savePngWithTransparency(doc1, new File(previewsFolder.fsName + "/p04_black_4photos_strip.png"));
            logLines.push("PREVIEW OK: p04_black_4photos_strip.png");

            // p05: Silver Metal · 6 Overlapping Polaroids · Color · Espresso ink + Dark Bronze accents · 02_MOM
            pm1.black.visible = false; pm1.silver.visible = true; pm1.gold.visible = false;
            g1.visible = false; g2.visible = false; g4.visible = false; g6.visible = true;
            frontTextPaper1.visible = false; frontTextMetal1.visible = true;
            frontInkSwitch1.visible = true; backInkSwitch1.visible = true; backBronzeSwitch1.visible = true;
            bw1.visible = false;
            var frontMetalTitle = frontTextMetal1.artLayers.getByName("Title (Front Metal)");
            frontMetalTitle.textItem.contents = "MOM";
            backTitle1.textItem.contents = "MOM,";
            msgMap1["01_DAD"].visible = false;
            msgMap1["02_MOM"].visible = true;
            savePngWithTransparency(doc1, new File(previewsFolder.fsName + "/p05_silver_6photos_bw_mom.png"));
            logLines.push("PREVIEW OK: p05_silver_6photos_bw_mom.png");

            // Restore clean default transparent state (P01 1_Photo, No-BG, DAD)
            pm1.group.visible = false;
            pm1.black.visible = true; pm1.silver.visible = false; pm1.gold.visible = false;
            guides1.visible = false;
            g1.visible = true; g2.visible = false; g4.visible = false; g6.visible = false;
            frontTextPaper1.visible = true; frontTextMetal1.visible = false;
            frontInkSwitch1.visible = false; backInkSwitch1.visible = false; backBronzeSwitch1.visible = false;
            bw1.visible = false;
            frontMetalTitle.textItem.contents = "DAD";
            backTitle1.textItem.contents = "DAD,";
            msgMap1["02_MOM"].visible = false;
            msgMap1["01_DAD"].visible = true;

            // p06: True transparent export check
            savePngWithTransparency(doc1, new File(previewsFolder.fsName + "/p06_transparent_export.png"));
            logLines.push("PREVIEW OK: p06_transparent_export.png");

            var psd1File = new File(outFolder.fsName + "/WalletCard_Polaroid_Minimal_2Sides_NoBG.psd");
            savePsd(doc1, psd1File);
            logLines.push("PSD OK: " + psd1File.fsName);
            doc1.close(SaveOptions.DONOTSAVECHANGES);
            doc1 = null;

            // ==================================================================
            // PSD 2: WalletCard_Polaroid_SideSplit_2Sides_NoBG.psd (P02 Editorial)
            // ==================================================================
            doc2 = app.documents.add(
                UnitValue(CANVAS_W, "px"),
                UnitValue(CANVAS_H, "px"),
                DPI,
                "WalletCard_Polaroid_SideSplit_2Sides_NoBG",
                NewDocumentMode.RGB,
                DocumentFill.TRANSPARENT
            );

            var pm2 = addPreviewMetalGroup(doc2, assetsFolder);

            // BACK (Copper L-brackets + matching heart + left-aligned editorial dedication)
            var back2 = doc2.layerSets.add();
            back2.name = "BACK";
            back2.move(pm2.group, ElementPlacement.PLACEBEFORE);

            var backAccents2 = back2.layerSets.add();
            backAccents2.name = "BACK_ACCENTS (Copper)";
            placePngExact(doc2, backAccents2, bracketsFile, "Back_Corner_Brackets", true);
            placeIconCentered(doc2, backAccents2, heartFile, "Heart_Icon", 132, 1094, 28);
            var backBronzeSwitch2 = addSolidColorSwitchClipped(
                doc2, backAccents2, "DARK_BRONZE_ACCENTS (ON cho Bac/Vang)",
                143, 81, 39, 644, CANVAS_H
            );

            var backText2 = back2.layerSets.add();
            backText2.name = "BACK_TEXT";
            backText2.move(backBronzeSwitch2, ElementPlacement.PLACEBEFORE);

            createPointText(
                doc2, backText2, "Giver Names (Back)",
                "Emma \u00B7 Noah \u00B7 Lily",
                cleanSansFont, 29, 50,
                118, 1168,
                Justification.LEFT, 244, 236, 224, true
            );

            var msgGroup2 = backText2.layerSets.add();
            msgGroup2.name = "Messages (Chon 1 trong 12)";
            var msgs2 = getPresetMessages();
            for (mi = 0; mi < msgs2.length; mi += 1) {
                var m2 = msgs2[mi];
                createMultilineTextSnapped(
                    doc2, msgGroup2, m2.name,
                    m2.text, serifItalicFont,
                    35, 152,
                    118, 858,
                    Justification.LEFT, 244, 236, 224, m2.vis
                );
            }
            createPointText(
                doc2, backText2, "Title (Back)",
                "DAD,",
                serifFont, 48, 140,
                118, 792,
                Justification.LEFT, 244, 236, 224, true
            );
            var backInkSwitch2 = addBlackInkSwitchClipped(
                doc2, backText2, "BLACK_TEXT_BACK (ON=Chu Den, OFF=Chu Trang)",
                644, CANVAS_H
            );

            // FRONT (Left tilted Polaroid with copper corner tabs + Right open metal typography)
            var front2 = doc2.layerSets.add();
            front2.name = "FRONT";
            front2.move(back2, ElementPlacement.PLACEBEFORE);

            var photos2 = front2.layerSets.add();
            photos2.name = "PHOTOS";
            buildPolaroidLayoutGroup(
                doc2, photos2, polaroidFolder, "SideSplit_1_Photo",
                [
                    { n: 1, photo: heroFile, x0: 86, y0: 80, x1: 520, y1: 483, angle: -2.0 }
                ],
                true
            );
            var bw2 = addBlackAndWhiteAdjustmentClipped(doc2, photos2, "Black & White (ON = Anh Den Trang)");

            var frontText2 = front2.layerSets.add();
            frontText2.name = "FRONT_TEXT";
            frontText2.move(bw2, ElementPlacement.PLACEBEFORE);

            createPointText(
                doc2, frontText2, "Giver Names (Front)",
                "Emma \u00B7 Noah \u00B7 Lily",
                serifItalicFont, 32, 10,
                602, 404,
                Justification.LEFT, 244, 236, 224, true
            );
            createPointText(
                doc2, frontText2, "Love (Fixed)",
                "Love,",
                serifItalicFont, 32, 10,
                602, 358,
                Justification.LEFT, 244, 236, 224, true
            );
            createSolidRectLayer(doc2, frontText2, "Minimal_Dash", 602, 302, 650, 304, 214, 143, 94, true);
            createPointText(
                doc2, frontText2, "Title (Front)",
                "DAD",
                serifFont, 76, 180,
                602, 272,
                Justification.LEFT, 244, 236, 224, true
            );
            var frontInkSwitch2 = addBlackInkSwitchClipped(
                doc2, frontText2, "BLACK_TEXT_FRONT (ON=Chu Den, OFF=Chu Trang)",
                0, 644
            );

            addGuidesGroup(doc2, assetsFolder, front2);
            removeDefaultLayer1(doc2);

            // p02: Silver Metal · P02 Editorial Side-Split · Espresso ink + Dark Bronze accents
            pm2.group.visible = true; pm2.black.visible = false; pm2.silver.visible = true; pm2.gold.visible = false;
            frontInkSwitch2.visible = true;
            backInkSwitch2.visible = true;
            backBronzeSwitch2.visible = true;
            savePngWithTransparency(doc2, new File(previewsFolder.fsName + "/p02_silver_1photo_sidesplit.png"));
            logLines.push("PREVIEW OK: p02_silver_1photo_sidesplit.png");

            // Restore clean default transparent state
            pm2.group.visible = false;
            pm2.black.visible = true; pm2.silver.visible = false; pm2.gold.visible = false;
            frontInkSwitch2.visible = false;
            backInkSwitch2.visible = false;
            backBronzeSwitch2.visible = false;

            var psd2File = new File(outFolder.fsName + "/WalletCard_Polaroid_SideSplit_2Sides_NoBG.psd");
            savePsd(doc2, psd2File);
            logLines.push("PSD OK: " + psd2File.fsName);
            doc2.close(SaveOptions.DONOTSAVECHANGES);
            doc2 = null;

            writeUtf8File(new File(outFolder.fsName + "/build_polaroid_psd.log"), logLines.join("\r\n"));
            if (!isSilent) {
                alert("Hoan tat dung 2 file PSD Polaroid:\n" + psd1File.fsName + "\n" + psd2File.fsName);
            }
        } catch (err) {
            logLines.push("ERROR: " + err.message + " (line " + (err.line || "?") + ")");
            writeUtf8File(new File(outFolder.fsName + "/build_polaroid_psd.log"), logLines.join("\r\n"));
            if (!isSilent) {
                alert("Loi khi dung PSD Polaroid:\n" + err.message);
            }
        } finally {
            if (doc1 !== null) {
                try { doc1.close(SaveOptions.DONOTSAVECHANGES); } catch (c1) {}
            }
            if (doc2 !== null) {
                try { doc2.close(SaveOptions.DONOTSAVECHANGES); } catch (c2) {}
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
