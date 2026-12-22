//@target photoshop
/*
 * Printway 3.35" x 2.1" 2-Sided Metal Wallet Insert Card — Auto-PSD Builder (Pure ES3)
 * Template source: D:\Duong Minh Hieu\Template_3.35x2.1in_Wallet Insert Card_2 sides.tif
 * Canvas: 1022 x 1288 px @ 300 DPI (RGB 8-bit, TRANSPARENT background / KHONG NEN)
 *
 * Features per Seller brief:
 *   - Transparent background (for Black / Silver / Gold metal blanks)
 *   - PREVIEW_METAL_BG group (hidden by default) to preview Black / Silver / Gold
 *   - 4 clipping-mask photo groups: 1_Photo, 2_Photos, 4_Photos, 6_Photos
 *   - Real Photoshop Black & White adjustment layer (OFF by default) clipped to PHOTOS
 *   - FRONT_TEXT & BACK_TEXT Color Overlay FX (#141414, OFF by default = White text; ON = Black text)
 *   - All 11 preset messages (Auntie & Uncle split cleanly) + 12_CUSTOM_MESSAGE as live editable text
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
        if (fontMap["arial-boldmt"]) {
            return fontMap["arial-boldmt"];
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

    function placePhotoCoverInBox(doc, group, fileObj, layerName, boxX0, boxY0, boxX1, boxY1, clipToBase) {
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
            var scale = Math.max(boxW / sw, boxH / sh) * 1.02;
            var nw = Math.max(1, Math.round(sw * scale));
            var nh = Math.max(1, Math.round(sh * scale));
            srcDoc.resizeImage(UnitValue(nw, "px"), UnitValue(nh, "px"), DPI, ResampleMethod.BICUBICAUTOMATIC);

            var dup = srcDoc.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
            app.activeDocument = doc;
            dup.name = layerName;

            var b = dup.bounds;
            var curCx = (b[0].as("px") + b[2].as("px")) / 2.0;
            var curCy = (b[1].as("px") + b[3].as("px")) / 2.0;
            var tgtCx = (boxX0 + boxX1) / 2.0;
            var tgtCy = (boxY0 + boxY1) / 2.0;
            dup.translate(UnitValue(tgtCx - curCx, "px"), UnitValue(tgtCy - curCy, "px"));

            moveToGroup(dup, group, true);
            if (clipToBase) {
                dup.grouped = true;
            }
            return dup;
        } finally {
            srcDoc.close(SaveOptions.DONOTSAVECHANGES);
        }
    }

    function placeHeartCentered(doc, group, fileObj, layerName, cx, cy, targetSizePx) {
        if (!fileObj.exists) {
            throw new Error("Missing heart icon: " + fileObj.fsName);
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

    function createCenteredMultilineText(doc, group, layerName, text, fontPS, sizePx, leadingPx, cxPx, topYPx, r, g, b, visible) {
        var lyr = doc.artLayers.add();
        lyr.kind = LayerKind.TEXT;
        lyr.name = layerName;
        moveToGroup(lyr, group, true);

        var ti = lyr.textItem;
        ti.kind = TextType.POINTTEXT;
        ti.font = fontPS;
        ti.size = pxToPt(sizePx);
        ti.useAutoLeading = true;
        ti.autoLeadingAmount = 148;
        ti.color = makeSolidColor(r, g, b);
        ti.antiAliasMethod = AntiAlias.SMOOTH;
        ti.justification = Justification.CENTER;
        ti.contents = text;
        ti.position = [UnitValue(cxPx, "px"), UnitValue(topYPx, "px")];
        // Snap horizontally to exact center cxPx via rendered bounds
        var bnds = lyr.bounds;
        var curCx = (bnds[0].as("px") + bnds[2].as("px")) / 2.0;
        var curTop = bnds[1].as("px");
        lyr.translate(UnitValue(cxPx - curCx, "px"), UnitValue(topYPx - curTop, "px"));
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
        // Place directly above targetGroup and clip to it
        bwLayer.move(targetGroup, ElementPlacement.PLACEBEFORE);
        doc.activeLayer = bwLayer;
        bwLayer.grouped = true;
        bwLayer.visible = false;
        return bwLayer;
    }

    function addBlackTextSwitchClipped(doc, targetGroup, layerName, y0, y1) {
        var lyr = doc.artLayers.add();
        lyr.name = layerName;
        doc.activeLayer = lyr;
        doc.selection.select([[0, y0], [CANVAS_W, y0], [CANVAS_W, y1], [0, y1]]);
        doc.selection.fill(makeSolidColor(20, 20, 20), ColorBlendMode.NORMAL, 100, false);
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

    function main() {
        var scriptFile = new File($.fileName);
        var scriptFolder = scriptFile.parent;
        var assetsFolder = new Folder(scriptFolder.fsName + "/assets");
        var previewsFolder = new Folder(scriptFolder.fsName + "/previews");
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
            "Printway 3.35x2.1in Wallet Card Auto-PSD Builder Log",
            "Canvas: " + CANVAS_W + "x" + CANVAS_H + " @ " + DPI + " DPI (Transparent)",
            "Output: " + outFolder.fsName
        ];

        var doc = null;
        try {
            app.displayDialogs = DialogModes.NO;
            app.preferences.rulerUnits = Units.PIXELS;
            app.preferences.typeUnits = TypeUnits.PIXELS;
            try { app.preferences.maximizeCompatibility = QueryStateType.ALWAYS; } catch (e1) {}

            var fontMap = buildFontMap();
            var titleFont = resolveFont(fontMap, [
                "Bahnschrift",
                "ArialNarrow-Bold",
                "Arial Narrow Bold",
                "Oswald-Bold",
                "Impact",
                "Arial-BoldMT",
                "Arial Bold"
            ]);
            var serifItalicFont = resolveFont(fontMap, [
                "Georgia-Italic",
                "Georgia Italic",
                "TimesNewRomanPS-ItalicMT",
                "Times New Roman Italic",
                "PalatinoLinotype-Italic",
                "Arial-ItalicMT"
            ]);
            var cleanSansFont = resolveFont(fontMap, [
                "SegoeUI",
                "Segoe UI",
                "ArialMT",
                "Arial",
                "Calibri"
            ]);
            logLines.push("Fonts: title=" + titleFont + ", serifItalic=" + serifItalicFont + ", sans=" + cleanSansFont);

            // Create transparent RGB 8-bit document matching Printway TIFF exact dimensions
            doc = app.documents.add(
                UnitValue(CANVAS_W, "px"),
                UnitValue(CANVAS_H, "px"),
                DPI,
                "WalletCard_3.35x2.1in_2Sides_NoBG",
                NewDocumentMode.RGB,
                DocumentFill.TRANSPARENT
            );

            // ------------------------------------------------------------------
            // 1. PREVIEW_METAL_BG (BOTTOM, HIDDEN BY DEFAULT — KHONG NEN!)
            // ------------------------------------------------------------------
            var previewGroup = doc.layerSets.add();
            previewGroup.name = "PREVIEW_METAL_BG (HIDE BEFORE EXPORT)";
            var pGold = placePngExact(doc, previewGroup, new File(assetsFolder.fsName + "/preview_gold_metal.png"), "Preview_Gold_Metal", false);
            var pSilver = placePngExact(doc, previewGroup, new File(assetsFolder.fsName + "/preview_silver_metal.png"), "Preview_Silver_Metal", false);
            var pBlack = placePngExact(doc, previewGroup, new File(assetsFolder.fsName + "/preview_black_metal.png"), "Preview_Black_Metal", true);
            previewGroup.visible = false;

            // ------------------------------------------------------------------
            // 2. BACK SIDE (y = 644..1288, Die-Cut = 8..1012, 651..1280)
            // ------------------------------------------------------------------
            var backGroup = doc.layerSets.add();
            backGroup.name = "BACK";
            backGroup.move(previewGroup, ElementPlacement.PLACEBEFORE);

            var backTextGroup = backGroup.layerSets.add();
            backTextGroup.name = "BACK_TEXT";

            var backGiverNames = createPointText(
                doc, backTextGroup, "Giver Names (Back)",
                "Emma \u00B7 Noah \u00B7 Lily",
                cleanSansFont, 30, 40,
                511, 1170,
                Justification.CENTER, 255, 255, 255, true
            );

            var backHeart = placeHeartCentered(
                doc, backTextGroup,
                new File(assetsFolder.fsName + "/heart_outline_white.png"),
                "Heart_Icon", 511, 1094, 30
            );

            // All 11 preset messages (Auntie & Uncle split cleanly) + 12_CUSTOM_MESSAGE
            var msgGroup = backTextGroup.layerSets.add();
            msgGroup.name = "Messages (Chon 1 trong 12)";

            var messages = [
                { name: "12_CUSTOM_MESSAGE", vis: false, text: "Write your custom message here\r(press Enter to break lines; max ~220 chars\rrecommended for sharp printing/engraving)." },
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
            var msgLayers = {};
            var mi;
            for (mi = 0; mi < messages.length; mi += 1) {
                var m = messages[mi];
                msgLayers[m.name] = createCenteredMultilineText(
                    doc, msgGroup, m.name,
                    m.text, serifItalicFont,
                    36, 56,
                    511, 862,
                    255, 255, 255, m.vis
                );
            }

            var backTitle = createPointText(
                doc, backTextGroup, "Title (Back)",
                "DAD,",
                titleFont, 46, 180,
                511, 786,
                Justification.CENTER, 255, 255, 255, true
            );

            // 1-click clipped black fill switch: OFF = White Text (Black card), ON = Black Text (Silver/Gold card)
            var backBlackTextSwitch = addBlackTextSwitchClipped(
                doc, backTextGroup, "BLACK_TEXT_BACK (ON=Chu Den, OFF=Chu Trang)",
                644, CANVAS_H
            );

            // ------------------------------------------------------------------
            // 3. FRONT SIDE (y = 0..644, Die-Cut = 8..1012, 7..636)
            // ------------------------------------------------------------------
            var frontGroup = doc.layerSets.add();
            frontGroup.name = "FRONT";
            frontGroup.move(backGroup, ElementPlacement.PLACEBEFORE);

            // Optional white Polaroid bottom strip (OFF by default because Seller wants no background!)
            var optWhiteStrip = createSolidRectLayer(
                doc, frontGroup, "Optional_White_Strip (OFF = Khong Nen)",
                0, 460, CANVAS_W, 644, 255, 255, 255, false
            );

            // PHOTOS container (4 mutually exclusive clipping-mask layout groups)
            var photosGroup = frontGroup.layerSets.add();
            photosGroup.name = "PHOTOS (Chon 1 trong 4)";
            photosGroup.move(optWhiteStrip, ElementPlacement.PLACEBEFORE);

            var heroFile = new File(assetsFolder.fsName + "/sample_hero_1photo.png");
            var spFiles = [];
            var si;
            for (si = 1; si <= 6; si += 1) {
                spFiles.push(new File(assetsFolder.fsName + "/sample_photo_" + si + ".png"));
            }

            // 6_Photos (2 rows x 3 cols, 6px gutters, bleed full width 0..1022, y=0..460)
            var g6 = photosGroup.layerSets.add();
            g6.name = "6_Photos";
            var boxes6 = [
                { n: 1, x0: 0,   y0: 0,   x1: 336,  y1: 227 },
                { n: 2, x0: 342, y0: 0,   x1: 680,  y1: 227 },
                { n: 3, x0: 686, y0: 0,   x1: 1022, y1: 227 },
                { n: 4, x0: 0,   y0: 233, x1: 336,  y1: 460 },
                { n: 5, x0: 342, y0: 233, x1: 680,  y1: 460 },
                { n: 6, x0: 686, y0: 233, x1: 1022, y1: 460 }
            ];
            for (si = boxes6.length - 1; si >= 0; si -= 1) {
                var b6 = boxes6[si];
                createSolidRectLayer(doc, g6, "PHOTO_" + b6.n + "_MASK", b6.x0, b6.y0, b6.x1, b6.y1, 212, 215, 220, true);
                placePhotoCoverInBox(doc, g6, spFiles[b6.n - 1], "PHOTO_" + b6.n + "_IMAGE", b6.x0, b6.y0, b6.x1, b6.y1, true);
            }
            g6.visible = false;

            // 4_Photos (2 rows x 2 cols, 6px gutters)
            var g4 = photosGroup.layerSets.add();
            g4.name = "4_Photos";
            g4.move(g6, ElementPlacement.PLACEBEFORE);
            var boxes4 = [
                { n: 1, x0: 0,   y0: 0,   x1: 508,  y1: 227 },
                { n: 2, x0: 514, y0: 0,   x1: 1022, y1: 227 },
                { n: 3, x0: 0,   y0: 233, x1: 508,  y1: 460 },
                { n: 4, x0: 514, y0: 233, x1: 1022, y1: 460 }
            ];
            for (si = boxes4.length - 1; si >= 0; si -= 1) {
                var b4 = boxes4[si];
                createSolidRectLayer(doc, g4, "PHOTO_" + b4.n + "_MASK", b4.x0, b4.y0, b4.x1, b4.y1, 212, 215, 220, true);
                placePhotoCoverInBox(doc, g4, spFiles[b4.n - 1], "PHOTO_" + b4.n + "_IMAGE", b4.x0, b4.y0, b4.x1, b4.y1, true);
            }
            g4.visible = false;

            // 2_Photos (1 row x 2 cols, 6px center gutter)
            var g2 = photosGroup.layerSets.add();
            g2.name = "2_Photos";
            g2.move(g4, ElementPlacement.PLACEBEFORE);
            var boxes2 = [
                { n: 1, x0: 0,   y0: 0, x1: 508,  y1: 460 },
                { n: 2, x0: 514, y0: 0, x1: 1022, y1: 460 }
            ];
            for (si = boxes2.length - 1; si >= 0; si -= 1) {
                var b2 = boxes2[si];
                createSolidRectLayer(doc, g2, "PHOTO_" + b2.n + "_MASK", b2.x0, b2.y0, b2.x1, b2.y1, 212, 215, 220, true);
                placePhotoCoverInBox(doc, g2, spFiles[b2.n - 1], "PHOTO_" + b2.n + "_IMAGE", b2.x0, b2.y0, b2.x1, b2.y1, true);
            }
            g2.visible = false;

            // 1_Photo (Full bleed top photo, default ON)
            var g1 = photosGroup.layerSets.add();
            g1.name = "1_Photo";
            g1.move(g2, ElementPlacement.PLACEBEFORE);
            createSolidRectLayer(doc, g1, "PHOTO_1_MASK", 0, 0, CANVAS_W, 460, 212, 215, 220, true);
            placePhotoCoverInBox(doc, g1, heroFile, "PHOTO_1_IMAGE", 0, 0, CANVAS_W, 460, true);
            g1.visible = true;

            // Real Photoshop Black & White adjustment layer clipped to PHOTOS group (OFF by default)
            var bwLayer = addBlackAndWhiteAdjustmentClipped(doc, photosGroup, "Black & White (ON = Anh Den Trang)");

            // FRONT_TEXT group (above photos & B&W adjustment)
            var frontTextGroup = frontGroup.layerSets.add();
            frontTextGroup.name = "FRONT_TEXT";
            frontTextGroup.move(bwLayer, ElementPlacement.PLACEBEFORE);

            var frontGiverNames = createPointText(
                doc, frontTextGroup, "Giver Names (Front)",
                "Emma \u00B7 Noah \u00B7 Lily",
                serifItalicFont, 32, 10,
                960, 572,
                Justification.RIGHT, 255, 255, 255, true
            );

            var frontLoveFixed = createPointText(
                doc, frontTextGroup, "Love (Fixed)",
                "Love,",
                serifItalicFont, 32, 10,
                960, 528,
                Justification.RIGHT, 255, 255, 255, true
            );

            var frontTitle = createPointText(
                doc, frontTextGroup, "Title (Front)",
                "DAD",
                titleFont, 84, 150,
                62, 572,
                Justification.LEFT, 255, 255, 255, true
            );

            // 1-click clipped black fill switch: OFF = White Text (Black card), ON = Black Text (Silver/Gold card)
            var frontBlackTextSwitch = addBlackTextSwitchClipped(
                doc, frontTextGroup, "BLACK_TEXT_FRONT (ON=Chu Den, OFF=Chu Trang)",
                460, 644
            );

            // ------------------------------------------------------------------
            // 4. TEMPLATE_GUIDES (TOP, HIDDEN BY DEFAULT)
            // ------------------------------------------------------------------
            var guidesGroup = doc.layerSets.add();
            guidesGroup.name = "TEMPLATE_GUIDES (HIDE BEFORE EXPORT)";
            guidesGroup.move(frontGroup, ElementPlacement.PLACEBEFORE);
            var guidesLyr = placePngExact(doc, guidesGroup, new File(assetsFolder.fsName + "/printway_guides_overlay.png"), "Printway_DieCut_SafeZone", true);
            guidesLyr.opacity = 70;
            guidesGroup.visible = false;

            // Remove leftover default empty "Layer 1" if Photoshop created one
            var li;
            for (li = doc.layers.length - 1; li >= 0; li -= 1) {
                if (doc.layers[li].typename === "ArtLayer" && doc.layers[li].name === "Layer 1") {
                    try {
                        doc.layers[li].remove();
                    } catch (rmErr) {}
                }
            }

            // ------------------------------------------------------------------
            // 5. SAVE 4 VERIFICATION PREVIEWS
            // ------------------------------------------------------------------
            // Preview 1: Black metal + 1_Photo + Color + White text + Guides ON
            previewGroup.visible = true;
            pBlack.visible = true; pSilver.visible = false; pGold.visible = false;
            guidesGroup.visible = true; guidesLyr.opacity = 65;
            g1.visible = true; g2.visible = false; g4.visible = false; g6.visible = false;
            bwLayer.visible = false;
            frontBlackTextSwitch.visible = false;
            backBlackTextSwitch.visible = false;
            savePngWithTransparency(doc, new File(previewsFolder.fsName + "/preview_01_black_1photo_color.png"));
            logLines.push("PREVIEW OK: preview_01_black_1photo_color.png");

            // Preview 2: Silver metal + 4_Photos + B&W ON + Black text + 02_MOM
            guidesGroup.visible = false;
            pBlack.visible = false; pSilver.visible = true; pGold.visible = false;
            g1.visible = false; g2.visible = false; g4.visible = true; g6.visible = false;
            bwLayer.visible = true;
            frontTitle.textItem.contents = "MOM";
            backTitle.textItem.contents = "MOM,";
            msgLayers["01_DAD"].visible = false;
            msgLayers["02_MOM"].visible = true;
            frontBlackTextSwitch.visible = true;
            backBlackTextSwitch.visible = true;
            savePngWithTransparency(doc, new File(previewsFolder.fsName + "/preview_02_silver_4photos_bw.png"));
            logLines.push("PREVIEW OK: preview_02_silver_4photos_bw.png");

            // Preview 3: Gold metal + 6_Photos + Color + Black text + 05_MY_HUSBAND
            pBlack.visible = false; pSilver.visible = false; pGold.visible = true;
            g1.visible = false; g2.visible = false; g4.visible = false; g6.visible = true;
            bwLayer.visible = false;
            frontTitle.textItem.contents = "HUSBAND";
            backTitle.textItem.contents = "MY HUSBAND,";
            msgLayers["02_MOM"].visible = false;
            msgLayers["05_MY_HUSBAND"].visible = true;
            frontBlackTextSwitch.visible = true;
            backBlackTextSwitch.visible = true;
            savePngWithTransparency(doc, new File(previewsFolder.fsName + "/preview_03_gold_6photos_color.png"));
            logLines.push("PREVIEW OK: preview_03_gold_6photos_color.png");

            // ------------------------------------------------------------------
            // 6. RESTORE CLEAN DEFAULT STATE (KHONG NEN / TRANSPARENT!)
            // ------------------------------------------------------------------
            previewGroup.visible = false;
            pBlack.visible = true; pSilver.visible = false; pGold.visible = false;
            guidesGroup.visible = false;
            optWhiteStrip.visible = false;
            g1.visible = true; g2.visible = false; g4.visible = false; g6.visible = false;
            bwLayer.visible = false;
            frontTitle.textItem.contents = "DAD";
            backTitle.textItem.contents = "DAD,";
            msgLayers["05_MY_HUSBAND"].visible = false;
            msgLayers["01_DAD"].visible = true;
            frontBlackTextSwitch.visible = false;
            backBlackTextSwitch.visible = false;

            // Preview 4: True transparent export check
            savePngWithTransparency(doc, new File(previewsFolder.fsName + "/preview_04_transparent_export.png"));
            logLines.push("PREVIEW OK: preview_04_transparent_export.png");

            // Save final layered PSD
            var psdFile = new File(outFolder.fsName + "/WalletCard_3.35x2.1in_2Sides_NoBG.psd");
            var psdOpts = new PhotoshopSaveOptions();
            psdOpts.alphaChannels = true;
            psdOpts.annotations = true;
            psdOpts.embedColorProfile = true;
            psdOpts.layers = true;
            psdOpts.spotColors = false;
            doc.saveAs(psdFile, psdOpts, true, Extension.LOWERCASE);
            logLines.push("PSD OK: " + psdFile.fsName);

            writeUtf8File(new File(outFolder.fsName + "/build_psd.log"), logLines.join("\r\n"));
            if (!isSilent) {
                alert("Hoan tat dung file PSD:\n" + psdFile.fsName);
            }
        } catch (err) {
            logLines.push("ERROR: " + err.message + " (line " + (err.line || "?") + ")");
            writeUtf8File(new File(outFolder.fsName + "/build_psd.log"), logLines.join("\r\n"));
            if (!isSilent) {
                alert("Loi khi dung PSD:\n" + err.message);
            }
        } finally {
            if (doc !== null) {
                try { doc.close(SaveOptions.DONOTSAVECHANGES); } catch (closeErr) {}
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
