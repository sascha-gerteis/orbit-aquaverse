import {demoRequest,demoFile} from './demo-storage.mjs';
import {createExperience} from './experience11.mjs';
/* 
 * QR Code generator library (TypeScript)
 * 
 * Copyright (c) Project Nayuki. (MIT License)
 * https://www.nayuki.io/page/qr-code-generator-library
 * 
 * Permission is hereby granted, free of charge, to any person obtaining a copy of
 * this software and associated documentation files (the "Software"), to deal in
 * the Software without restriction, including without limitation the rights to
 * use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of
 * the Software, and to permit persons to whom the Software is furnished to do so,
 * subject to the following conditions:
 * - The above copyright notice and this permission notice shall be included in
 *   all copies or substantial portions of the Software.
 * - The Software is provided "as is", without warranty of any kind, express or
 *   implied, including but not limited to the warranties of merchantability,
 *   fitness for a particular purpose and noninfringement. In no event shall the
 *   authors or copyright holders be liable for any claim, damages or other
 *   liability, whether in an action of contract, tort or otherwise, arising from,
 *   out of or in connection with the Software or the use or other dealings in the
 *   Software.
 */
/* Compiled from the official TypeScript source for local ORBIT asset QR labels. */
"use strict";
(function(qrcodegen) {
    class QrCode {
        version;
        errorCorrectionLevel;
        static encodeText(text, ecl) {
            const segs = qrcodegen.QrSegment.makeSegments(text);
            return QrCode.encodeSegments(segs, ecl);
        }
        static encodeBinary(data, ecl) {
            const seg = qrcodegen.QrSegment.makeBytes(data);
            return QrCode.encodeSegments([
                seg
            ], ecl);
        }
        static encodeSegments(segs, ecl, minVersion = 1, maxVersion = 40, mask = -1, boostEcl = true) {
            if (!(QrCode.MIN_VERSION <= minVersion && minVersion <= maxVersion && maxVersion <= QrCode.MAX_VERSION) || mask < -1 || mask > 7) throw new RangeError("Invalid value");
            let version;
            let dataUsedBits;
            for(version = minVersion;; version++){
                const dataCapacityBits = QrCode.getNumDataCodewords(version, ecl) * 8;
                const usedBits = QrSegment.getTotalBits(segs, version);
                if (usedBits <= dataCapacityBits) {
                    dataUsedBits = usedBits;
                    break;
                }
                if (version >= maxVersion) throw new RangeError("Data too long");
            }
            for (const newEcl of [
                QrCode.Ecc.MEDIUM,
                QrCode.Ecc.QUARTILE,
                QrCode.Ecc.HIGH
            ]){
                if (boostEcl && dataUsedBits <= QrCode.getNumDataCodewords(version, newEcl) * 8) ecl = newEcl;
            }
            let bb = [];
            for (const seg of segs){
                appendBits(seg.mode.modeBits, 4, bb);
                appendBits(seg.numChars, seg.mode.numCharCountBits(version), bb);
                for (const b of seg.getData())bb.push(b);
            }
            assert(bb.length == dataUsedBits);
            const dataCapacityBits = QrCode.getNumDataCodewords(version, ecl) * 8;
            assert(bb.length <= dataCapacityBits);
            appendBits(0, Math.min(4, dataCapacityBits - bb.length), bb);
            appendBits(0, (8 - bb.length % 8) % 8, bb);
            assert(bb.length % 8 == 0);
            for(let padByte = 0xEC; bb.length < dataCapacityBits; padByte ^= 0xEC ^ 0x11)appendBits(padByte, 8, bb);
            let dataCodewords = [];
            while(dataCodewords.length * 8 < bb.length)dataCodewords.push(0);
            bb.forEach((b, i)=>dataCodewords[i >>> 3] |= b << 7 - (i & 7));
            return new QrCode(version, ecl, dataCodewords, mask);
        }
        size;
        mask;
        modules = [];
        isFunction = [];
        constructor(version, errorCorrectionLevel, dataCodewords, msk){
            this.version = version;
            this.errorCorrectionLevel = errorCorrectionLevel;
            if (version < QrCode.MIN_VERSION || version > QrCode.MAX_VERSION) throw new RangeError("Version value out of range");
            if (msk < -1 || msk > 7) throw new RangeError("Mask value out of range");
            this.size = version * 4 + 17;
            let row = [];
            for(let i = 0; i < this.size; i++)row.push(false);
            for(let i = 0; i < this.size; i++){
                this.modules.push(row.slice());
                this.isFunction.push(row.slice());
            }
            this.drawFunctionPatterns();
            const allCodewords = this.addEccAndInterleave(dataCodewords);
            this.drawCodewords(allCodewords);
            if (msk == -1) {
                let minPenalty = 1000000000;
                for(let i = 0; i < 8; i++){
                    this.applyMask(i);
                    this.drawFormatBits(i);
                    const penalty = this.getPenaltyScore();
                    if (penalty < minPenalty) {
                        msk = i;
                        minPenalty = penalty;
                    }
                    this.applyMask(i);
                }
            }
            assert(0 <= msk && msk <= 7);
            this.mask = msk;
            this.applyMask(msk);
            this.drawFormatBits(msk);
            this.isFunction = [];
        }
        getModule(x, y) {
            return 0 <= x && x < this.size && 0 <= y && y < this.size && this.modules[y][x];
        }
        drawFunctionPatterns() {
            for(let i = 0; i < this.size; i++){
                this.setFunctionModule(6, i, i % 2 == 0);
                this.setFunctionModule(i, 6, i % 2 == 0);
            }
            this.drawFinderPattern(3, 3);
            this.drawFinderPattern(this.size - 4, 3);
            this.drawFinderPattern(3, this.size - 4);
            const alignPatPos = this.getAlignmentPatternPositions();
            alignPatPos.forEach((x, i)=>{
                alignPatPos.forEach((y, j)=>{
                    if (!(i == 0 && j == 0 || i == 0 && j == alignPatPos.length - 1 || i == alignPatPos.length - 1 && j == 0)) this.drawAlignmentPattern(x, y);
                });
            });
            this.drawFormatBits(0);
            this.drawVersion();
        }
        drawFormatBits(mask) {
            const data = this.errorCorrectionLevel.formatBits << 3 | mask;
            let rem = data;
            for(let i = 0; i < 10; i++)rem = rem << 1 ^ (rem >>> 9) * 0x537;
            const bits = (data << 10 | rem) ^ 0x5412;
            assert(bits >>> 15 == 0);
            for(let i = 0; i <= 5; i++)this.setFunctionModule(8, i, getBit(bits, i));
            this.setFunctionModule(8, 7, getBit(bits, 6));
            this.setFunctionModule(8, 8, getBit(bits, 7));
            this.setFunctionModule(7, 8, getBit(bits, 8));
            for(let i = 9; i < 15; i++)this.setFunctionModule(14 - i, 8, getBit(bits, i));
            for(let i = 0; i < 8; i++)this.setFunctionModule(this.size - 1 - i, 8, getBit(bits, i));
            for(let i = 8; i < 15; i++)this.setFunctionModule(8, this.size - 15 + i, getBit(bits, i));
            this.setFunctionModule(8, this.size - 8, true);
        }
        drawVersion() {
            if (this.version < 7) return;
            let rem = this.version;
            for(let i = 0; i < 12; i++)rem = rem << 1 ^ (rem >>> 11) * 0x1F25;
            const bits = this.version << 12 | rem;
            assert(bits >>> 18 == 0);
            for(let i = 0; i < 18; i++){
                const color = getBit(bits, i);
                const a = this.size - 11 + i % 3;
                const b = Math.floor(i / 3);
                this.setFunctionModule(a, b, color);
                this.setFunctionModule(b, a, color);
            }
        }
        drawFinderPattern(x, y) {
            for(let dy = -4; dy <= 4; dy++){
                for(let dx = -4; dx <= 4; dx++){
                    const dist = Math.max(Math.abs(dx), Math.abs(dy));
                    const xx = x + dx;
                    const yy = y + dy;
                    if (0 <= xx && xx < this.size && 0 <= yy && yy < this.size) this.setFunctionModule(xx, yy, dist != 2 && dist != 4);
                }
            }
        }
        drawAlignmentPattern(x, y) {
            for(let dy = -2; dy <= 2; dy++){
                for(let dx = -2; dx <= 2; dx++)this.setFunctionModule(x + dx, y + dy, Math.max(Math.abs(dx), Math.abs(dy)) != 1);
            }
        }
        setFunctionModule(x, y, isDark) {
            this.modules[y][x] = isDark;
            this.isFunction[y][x] = true;
        }
        addEccAndInterleave(data) {
            const ver = this.version;
            const ecl = this.errorCorrectionLevel;
            if (data.length != QrCode.getNumDataCodewords(ver, ecl)) throw new RangeError("Invalid argument");
            const numBlocks = QrCode.NUM_ERROR_CORRECTION_BLOCKS[ecl.ordinal][ver];
            const blockEccLen = QrCode.ECC_CODEWORDS_PER_BLOCK[ecl.ordinal][ver];
            const rawCodewords = Math.floor(QrCode.getNumRawDataModules(ver) / 8);
            const numShortBlocks = numBlocks - rawCodewords % numBlocks;
            const shortBlockLen = Math.floor(rawCodewords / numBlocks);
            let blocks = [];
            const rsDiv = QrCode.reedSolomonComputeDivisor(blockEccLen);
            for(let i = 0, k = 0; i < numBlocks; i++){
                let dat = data.slice(k, k + shortBlockLen - blockEccLen + (i < numShortBlocks ? 0 : 1));
                k += dat.length;
                const ecc = QrCode.reedSolomonComputeRemainder(dat, rsDiv);
                if (i < numShortBlocks) dat.push(0);
                blocks.push(dat.concat(ecc));
            }
            let result = [];
            for(let i = 0; i < blocks[0].length; i++){
                blocks.forEach((block, j)=>{
                    if (i != shortBlockLen - blockEccLen || j >= numShortBlocks) result.push(block[i]);
                });
            }
            assert(result.length == rawCodewords);
            return result;
        }
        drawCodewords(data) {
            if (data.length != Math.floor(QrCode.getNumRawDataModules(this.version) / 8)) throw new RangeError("Invalid argument");
            let i = 0;
            for(let right = this.size - 1; right >= 1; right -= 2){
                if (right == 6) right = 5;
                for(let vert = 0; vert < this.size; vert++){
                    for(let j = 0; j < 2; j++){
                        const x = right - j;
                        const upward = (right + 1 & 2) == 0;
                        const y = upward ? this.size - 1 - vert : vert;
                        if (!this.isFunction[y][x] && i < data.length * 8) {
                            this.modules[y][x] = getBit(data[i >>> 3], 7 - (i & 7));
                            i++;
                        }
                    }
                }
            }
            assert(i == data.length * 8);
        }
        applyMask(mask) {
            if (mask < 0 || mask > 7) throw new RangeError("Mask value out of range");
            for(let y = 0; y < this.size; y++){
                for(let x = 0; x < this.size; x++){
                    let invert;
                    switch(mask){
                        case 0:
                            invert = (x + y) % 2 == 0;
                            break;
                        case 1:
                            invert = y % 2 == 0;
                            break;
                        case 2:
                            invert = x % 3 == 0;
                            break;
                        case 3:
                            invert = (x + y) % 3 == 0;
                            break;
                        case 4:
                            invert = (Math.floor(x / 3) + Math.floor(y / 2)) % 2 == 0;
                            break;
                        case 5:
                            invert = x * y % 2 + x * y % 3 == 0;
                            break;
                        case 6:
                            invert = (x * y % 2 + x * y % 3) % 2 == 0;
                            break;
                        case 7:
                            invert = ((x + y) % 2 + x * y % 3) % 2 == 0;
                            break;
                        default:
                            throw new Error("Unreachable");
                    }
                    if (!this.isFunction[y][x] && invert) this.modules[y][x] = !this.modules[y][x];
                }
            }
        }
        getPenaltyScore() {
            let result = 0;
            for(let y = 0; y < this.size; y++){
                let runColor = false;
                let runX = 0;
                let runHistory = [
                    0,
                    0,
                    0,
                    0,
                    0,
                    0,
                    0
                ];
                for(let x = 0; x < this.size; x++){
                    if (this.modules[y][x] == runColor) {
                        runX++;
                        if (runX == 5) result += QrCode.PENALTY_N1;
                        else if (runX > 5) result++;
                    } else {
                        this.finderPenaltyAddHistory(runX, runHistory);
                        if (!runColor) result += this.finderPenaltyCountPatterns(runHistory) * QrCode.PENALTY_N3;
                        runColor = this.modules[y][x];
                        runX = 1;
                    }
                }
                result += this.finderPenaltyTerminateAndCount(runColor, runX, runHistory) * QrCode.PENALTY_N3;
            }
            for(let x = 0; x < this.size; x++){
                let runColor = false;
                let runY = 0;
                let runHistory = [
                    0,
                    0,
                    0,
                    0,
                    0,
                    0,
                    0
                ];
                for(let y = 0; y < this.size; y++){
                    if (this.modules[y][x] == runColor) {
                        runY++;
                        if (runY == 5) result += QrCode.PENALTY_N1;
                        else if (runY > 5) result++;
                    } else {
                        this.finderPenaltyAddHistory(runY, runHistory);
                        if (!runColor) result += this.finderPenaltyCountPatterns(runHistory) * QrCode.PENALTY_N3;
                        runColor = this.modules[y][x];
                        runY = 1;
                    }
                }
                result += this.finderPenaltyTerminateAndCount(runColor, runY, runHistory) * QrCode.PENALTY_N3;
            }
            for(let y = 0; y < this.size - 1; y++){
                for(let x = 0; x < this.size - 1; x++){
                    const color = this.modules[y][x];
                    if (color == this.modules[y][x + 1] && color == this.modules[y + 1][x] && color == this.modules[y + 1][x + 1]) result += QrCode.PENALTY_N2;
                }
            }
            let dark = 0;
            for (const row of this.modules)dark = row.reduce((sum, color)=>sum + (color ? 1 : 0), dark);
            const total = this.size * this.size;
            const k = Math.ceil(Math.abs(dark * 20 - total * 10) / total) - 1;
            assert(0 <= k && k <= 9);
            result += k * QrCode.PENALTY_N4;
            assert(0 <= result && result <= 2568888);
            return result;
        }
        getAlignmentPatternPositions() {
            if (this.version == 1) return [];
            else {
                const numAlign = Math.floor(this.version / 7) + 2;
                const step = Math.floor((this.version * 8 + numAlign * 3 + 5) / (numAlign * 4 - 4)) * 2;
                let result = [
                    6
                ];
                for(let pos = this.size - 7; result.length < numAlign; pos -= step)result.splice(1, 0, pos);
                return result;
            }
        }
        static getNumRawDataModules(ver) {
            if (ver < QrCode.MIN_VERSION || ver > QrCode.MAX_VERSION) throw new RangeError("Version number out of range");
            let result = (16 * ver + 128) * ver + 64;
            if (ver >= 2) {
                const numAlign = Math.floor(ver / 7) + 2;
                result -= (25 * numAlign - 10) * numAlign - 55;
                if (ver >= 7) result -= 36;
            }
            assert(208 <= result && result <= 29648);
            return result;
        }
        static getNumDataCodewords(ver, ecl) {
            return Math.floor(QrCode.getNumRawDataModules(ver) / 8) - QrCode.ECC_CODEWORDS_PER_BLOCK[ecl.ordinal][ver] * QrCode.NUM_ERROR_CORRECTION_BLOCKS[ecl.ordinal][ver];
        }
        static reedSolomonComputeDivisor(degree) {
            if (degree < 1 || degree > 255) throw new RangeError("Degree out of range");
            let result = [];
            for(let i = 0; i < degree - 1; i++)result.push(0);
            result.push(1);
            let root = 1;
            for(let i = 0; i < degree; i++){
                for(let j = 0; j < result.length; j++){
                    result[j] = QrCode.reedSolomonMultiply(result[j], root);
                    if (j + 1 < result.length) result[j] ^= result[j + 1];
                }
                root = QrCode.reedSolomonMultiply(root, 0x02);
            }
            return result;
        }
        static reedSolomonComputeRemainder(data, divisor) {
            let result = divisor.map((_)=>0);
            for (const b of data){
                const factor = b ^ result.shift();
                result.push(0);
                divisor.forEach((coef, i)=>result[i] ^= QrCode.reedSolomonMultiply(coef, factor));
            }
            return result;
        }
        static reedSolomonMultiply(x, y) {
            if (x >>> 8 != 0 || y >>> 8 != 0) throw new RangeError("Byte out of range");
            let z = 0;
            for(let i = 7; i >= 0; i--){
                z = z << 1 ^ (z >>> 7) * 0x11D;
                z ^= (y >>> i & 1) * x;
            }
            assert(z >>> 8 == 0);
            return z;
        }
        finderPenaltyCountPatterns(runHistory) {
            const n = runHistory[1];
            assert(n <= this.size * 3);
            const core = n > 0 && runHistory[2] == n && runHistory[3] == n * 3 && runHistory[4] == n && runHistory[5] == n;
            return (core && runHistory[0] >= n * 4 && runHistory[6] >= n ? 1 : 0) + (core && runHistory[6] >= n * 4 && runHistory[0] >= n ? 1 : 0);
        }
        finderPenaltyTerminateAndCount(currentRunColor, currentRunLength, runHistory) {
            if (currentRunColor) {
                this.finderPenaltyAddHistory(currentRunLength, runHistory);
                currentRunLength = 0;
            }
            currentRunLength += this.size;
            this.finderPenaltyAddHistory(currentRunLength, runHistory);
            return this.finderPenaltyCountPatterns(runHistory);
        }
        finderPenaltyAddHistory(currentRunLength, runHistory) {
            if (runHistory[0] == 0) currentRunLength += this.size;
            runHistory.pop();
            runHistory.unshift(currentRunLength);
        }
        static MIN_VERSION = 1;
        static MAX_VERSION = 40;
        static PENALTY_N1 = 3;
        static PENALTY_N2 = 3;
        static PENALTY_N3 = 40;
        static PENALTY_N4 = 10;
        static ECC_CODEWORDS_PER_BLOCK = [
            [
                -1,
                7,
                10,
                15,
                20,
                26,
                18,
                20,
                24,
                30,
                18,
                20,
                24,
                26,
                30,
                22,
                24,
                28,
                30,
                28,
                28,
                28,
                28,
                30,
                30,
                26,
                28,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30
            ],
            [
                -1,
                10,
                16,
                26,
                18,
                24,
                16,
                18,
                22,
                22,
                26,
                30,
                22,
                22,
                24,
                24,
                28,
                28,
                26,
                26,
                26,
                26,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28,
                28
            ],
            [
                -1,
                13,
                22,
                18,
                26,
                18,
                24,
                18,
                22,
                20,
                24,
                28,
                26,
                24,
                20,
                30,
                24,
                28,
                28,
                26,
                30,
                28,
                30,
                30,
                30,
                30,
                28,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30
            ],
            [
                -1,
                17,
                28,
                22,
                16,
                22,
                28,
                26,
                26,
                24,
                28,
                24,
                28,
                22,
                24,
                24,
                30,
                28,
                28,
                26,
                28,
                30,
                24,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30,
                30
            ]
        ];
        static NUM_ERROR_CORRECTION_BLOCKS = [
            [
                -1,
                1,
                1,
                1,
                1,
                1,
                2,
                2,
                2,
                2,
                4,
                4,
                4,
                4,
                4,
                6,
                6,
                6,
                6,
                7,
                8,
                8,
                9,
                9,
                10,
                12,
                12,
                12,
                13,
                14,
                15,
                16,
                17,
                18,
                19,
                19,
                20,
                21,
                22,
                24,
                25
            ],
            [
                -1,
                1,
                1,
                1,
                2,
                2,
                4,
                4,
                4,
                5,
                5,
                5,
                8,
                9,
                9,
                10,
                10,
                11,
                13,
                14,
                16,
                17,
                17,
                18,
                20,
                21,
                23,
                25,
                26,
                28,
                29,
                31,
                33,
                35,
                37,
                38,
                40,
                43,
                45,
                47,
                49
            ],
            [
                -1,
                1,
                1,
                2,
                2,
                4,
                4,
                6,
                6,
                8,
                8,
                8,
                10,
                12,
                16,
                12,
                17,
                16,
                18,
                21,
                20,
                23,
                23,
                25,
                27,
                29,
                34,
                34,
                35,
                38,
                40,
                43,
                45,
                48,
                51,
                53,
                56,
                59,
                62,
                65,
                68
            ],
            [
                -1,
                1,
                1,
                2,
                4,
                4,
                4,
                5,
                6,
                8,
                8,
                11,
                11,
                16,
                16,
                18,
                16,
                19,
                21,
                25,
                25,
                25,
                34,
                30,
                32,
                35,
                37,
                40,
                42,
                45,
                48,
                51,
                54,
                57,
                60,
                63,
                66,
                70,
                74,
                77,
                81
            ]
        ];
    }
    qrcodegen.QrCode = QrCode;
    function appendBits(val, len, bb) {
        if (len < 0 || len > 31 || val >>> len != 0) throw new RangeError("Value out of range");
        for(let i = len - 1; i >= 0; i--)bb.push(val >>> i & 1);
    }
    function getBit(x, i) {
        return (x >>> i & 1) != 0;
    }
    function assert(cond) {
        if (!cond) throw new Error("Assertion error");
    }
    class QrSegment {
        mode;
        numChars;
        bitData;
        static makeBytes(data) {
            let bb = [];
            for (const b of data)appendBits(b, 8, bb);
            return new QrSegment(QrSegment.Mode.BYTE, data.length, bb);
        }
        static makeNumeric(digits) {
            if (!QrSegment.isNumeric(digits)) throw new RangeError("String contains non-numeric characters");
            let bb = [];
            for(let i = 0; i < digits.length;){
                const n = Math.min(digits.length - i, 3);
                appendBits(parseInt(digits.substring(i, i + n), 10), n * 3 + 1, bb);
                i += n;
            }
            return new QrSegment(QrSegment.Mode.NUMERIC, digits.length, bb);
        }
        static makeAlphanumeric(text) {
            if (!QrSegment.isAlphanumeric(text)) throw new RangeError("String contains unencodable characters in alphanumeric mode");
            let bb = [];
            let i;
            for(i = 0; i + 2 <= text.length; i += 2){
                let temp = QrSegment.ALPHANUMERIC_CHARSET.indexOf(text.charAt(i)) * 45;
                temp += QrSegment.ALPHANUMERIC_CHARSET.indexOf(text.charAt(i + 1));
                appendBits(temp, 11, bb);
            }
            if (i < text.length) appendBits(QrSegment.ALPHANUMERIC_CHARSET.indexOf(text.charAt(i)), 6, bb);
            return new QrSegment(QrSegment.Mode.ALPHANUMERIC, text.length, bb);
        }
        static makeSegments(text) {
            if (text == "") return [];
            else if (QrSegment.isNumeric(text)) return [
                QrSegment.makeNumeric(text)
            ];
            else if (QrSegment.isAlphanumeric(text)) return [
                QrSegment.makeAlphanumeric(text)
            ];
            else return [
                QrSegment.makeBytes(QrSegment.toUtf8ByteArray(text))
            ];
        }
        static makeEci(assignVal) {
            let bb = [];
            if (assignVal < 0) throw new RangeError("ECI assignment value out of range");
            else if (assignVal < 1 << 7) appendBits(assignVal, 8, bb);
            else if (assignVal < 1 << 14) {
                appendBits(0b10, 2, bb);
                appendBits(assignVal, 14, bb);
            } else if (assignVal < 1000000) {
                appendBits(0b110, 3, bb);
                appendBits(assignVal, 21, bb);
            } else throw new RangeError("ECI assignment value out of range");
            return new QrSegment(QrSegment.Mode.ECI, 0, bb);
        }
        static isNumeric(text) {
            return QrSegment.NUMERIC_REGEX.test(text);
        }
        static isAlphanumeric(text) {
            return QrSegment.ALPHANUMERIC_REGEX.test(text);
        }
        constructor(mode, numChars, bitData){
            this.mode = mode;
            this.numChars = numChars;
            this.bitData = bitData;
            if (numChars < 0) throw new RangeError("Invalid argument");
            this.bitData = bitData.slice();
        }
        getData() {
            return this.bitData.slice();
        }
        static getTotalBits(segs, version) {
            let result = 0;
            for (const seg of segs){
                const ccbits = seg.mode.numCharCountBits(version);
                if (seg.numChars >= 1 << ccbits) return Infinity;
                result += 4 + ccbits + seg.bitData.length;
            }
            return result;
        }
        static toUtf8ByteArray(str) {
            str = encodeURI(str);
            let result = [];
            for(let i = 0; i < str.length; i++){
                if (str.charAt(i) != "%") result.push(str.charCodeAt(i));
                else {
                    result.push(parseInt(str.substring(i + 1, i + 3), 16));
                    i += 2;
                }
            }
            return result;
        }
        static NUMERIC_REGEX = /^[0-9]*$/;
        static ALPHANUMERIC_REGEX = /^[A-Z0-9 $%*+.\/:-]*$/;
        static ALPHANUMERIC_CHARSET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:";
    }
    qrcodegen.QrSegment = QrSegment;
})(qrcodegen || (qrcodegen = {}));
(function(qrcodegen) {
    (function(QrCode) {
        class Ecc {
            ordinal;
            formatBits;
            static LOW = new Ecc(0, 1);
            static MEDIUM = new Ecc(1, 0);
            static QUARTILE = new Ecc(2, 3);
            static HIGH = new Ecc(3, 2);
            constructor(ordinal, formatBits){
                this.ordinal = ordinal;
                this.formatBits = formatBits;
            }
        }
        QrCode.Ecc = Ecc;
    })(qrcodegen.QrCode || (qrcodegen.QrCode = {}));
})(qrcodegen || (qrcodegen = {}));
(function(qrcodegen) {
    (function(QrSegment) {
        class Mode {
            modeBits;
            numBitsCharCount;
            static NUMERIC = new Mode(0x1, [
                10,
                12,
                14
            ]);
            static ALPHANUMERIC = new Mode(0x2, [
                9,
                11,
                13
            ]);
            static BYTE = new Mode(0x4, [
                8,
                16,
                16
            ]);
            static KANJI = new Mode(0x8, [
                8,
                10,
                12
            ]);
            static ECI = new Mode(0x7, [
                0,
                0,
                0
            ]);
            constructor(modeBits, numBitsCharCount){
                this.modeBits = modeBits;
                this.numBitsCharCount = numBitsCharCount;
            }
            numCharCountBits(ver) {
                return this.numBitsCharCount[Math.floor((ver + 7) / 17)];
            }
        }
        QrSegment.Mode = Mode;
    })(qrcodegen.QrSegment || (qrcodegen.QrSegment = {}));
})(qrcodegen || (qrcodegen = {}));
var qrcodegen;

if(typeof window!=='undefined') window.OrbitQRCode=qrcodegen;

'use strict';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const viewKey=()=>(location.pathname.endsWith('/team.html')||location.pathname.endsWith('/team-work.html'))?'team':'management';
let experience=null,modalReturnFocus=null,modalPreviousOverflow='';
let lang=localStorage.getItem('orbit-lang')||'en',actorId=new URLSearchParams(location.search).get('actor')||localStorage.getItem('orbit-actor-'+viewKey())||(viewKey()==='team'?'mali':'mgr'),S=null,section=(location.pathname.endsWith('/team.html')||location.pathname.endsWith('/team-work.html'))?'Today':'Overview',tab='',showAll=false,modal=null,syncAt=null,offline=false,pending=0,draftTimer,poll;
const dict={
'Overview':'ภาพรวม','Park':'สวนสนุก','Team':'ทีมงาน','Business':'ธุรกิจ','Reports':'รายงาน','Today':'วันนี้','My Tools':'เครื่องมือของฉัน','Schedule':'ตารางงาน','My Team':'ทีมของฉัน','Ask ORBIT':'ถาม ORBIT','Report an Issue':'แจ้งปัญหา','Assign work':'มอบหมายงาน','Good morning':'สวัสดี','Your day, made clear.':'วันนี้ ทำงานอย่างชัดเจน','One park. One shared picture.':'สวนเดียว ข้อมูลชุดเดียว','Here’s what needs your attention today.':'สิ่งที่คุณควรใส่ใจในวันนี้','Your work, learning and progress in one place.':'งาน การเรียนรู้ และความคืบหน้าในที่เดียว','TODAY’S MAIN GOAL':'เป้าหมายหลักวันนี้','WEEKLY GOAL':'เป้าหมายรายสัปดาห์','Priority work':'งานสำคัญ','Your shift':'กะของคุณ','Learning in practice':'เรียนรู้ผ่านการทำงาน','Finish my day':'สรุปผลงานวันนี้','Start':'เริ่มงาน','Submit work':'ส่งงาน','Ask for help':'ขอความช่วยเหลือ','View task':'ดูงาน','View all work':'ดูงานทั้งหมด','Show priorities':'แสดงงานสำคัญ','Done means':'ผลลัพธ์ที่ต้องการ','Due':'กำหนดส่ง','Location':'สถานที่','Supervisor':'หัวหน้างาน','Learn':'เรียนรู้','Apply':'นำไปใช้','Open guide':'เปิดคู่มือ','Today’s progress':'ความคืบหน้าวันนี้','accepted':'อนุมัติแล้ว','submitted':'รอตรวจ','todo':'ยังไม่เริ่ม','in_progress':'กำลังทำ','returned':'ให้แก้ไข','Urgent':'ด่วน','High priority':'สำคัญ','Required check':'การตรวจที่จำเป็น','No new learning today':'ไม่มีการเรียนรู้ใหม่วันนี้','No learning assigned':'ยังไม่ได้มอบหมายหัวข้อเรียนรู้','Task history':'ประวัติงาน','Learning & updates':'การเรียนรู้และสรุปงาน','Current shift':'กะปัจจุบัน','History':'ประวัติ','All work':'งานทั้งหมด','Work awaiting review':'งานรอตรวจ','Help requests':'คำขอความช่วยเหลือ','Updates received':'ได้รับสรุปงาน','Tasks accepted':'งานที่อนุมัติแล้ว','Team today':'ทีมงานวันนี้','Daily goal':'เป้าหมายวันนี้','Progress':'ความคืบหน้า','Review':'ตรวจงาน','Help':'ช่วยเหลือ','Daily update':'สรุปงานประจำวัน','Submitted':'ส่งแล้ว','Not yet':'ยังไม่ส่ง','View team':'ดูทีมงาน','Support needed':'ต้องการความช่วยเหลือ','Weekly summary':'สรุปรายสัปดาห์','Close':'ปิด','Cancel':'ยกเลิก','Save draft':'บันทึกฉบับร่าง','Submit update':'ส่งสรุปงาน','What did you achieve today?':'วันนี้ทำอะไรสำเร็จบ้าง?','What did you learn?':'ได้เรียนรู้อะไรบ้าง?','How did it help, or how will you use it?':'สิ่งที่เรียนรู้มีประโยชน์อย่างไร หรือจะนำไปใช้อย่างไร?','What do you need help with?':'ต้องการให้ช่วยเรื่องอะไร?','Optional':'ไม่บังคับ','Attachments':'ไฟล์แนบ','Links':'ลิงก์','More details':'รายละเอียดเพิ่มเติม','Who':'มอบหมายให้','What':'งานที่ต้องทำ','When':'กำหนดเวลา','Learning focus':'หัวข้อเรียนรู้','Learning resource':'แหล่งเรียนรู้','Checklist':'รายการตรวจ','Priority':'ความสำคัญ','Reviewer':'ผู้ตรวจ','Repeat schedule':'การทำซ้ำ','No repeat':'ไม่ทำซ้ำ','Daily':'รายวัน','Weekly':'รายสัปดาห์','Normal':'ปกติ','Accept work':'รับงาน','Return for changes':'ส่งกลับให้แก้ไข','Feedback':'ข้อเสนอแนะ','Explain what needs changing':'อธิบายสิ่งที่ต้องแก้ไข','Work submitted':'ส่งงานแล้ว','Accepted':'รับงานแล้ว','Unfinished':'งานที่ยังไม่เสร็จ','Ready for review':'พร้อมให้ตรวจ','Shared database':'ฐานข้อมูลร่วม','Synced':'ซิงก์แล้ว','Offline — drafts on device':'ออฟไลน์ — ร่างอยู่ในอุปกรณ์','Connecting…':'กำลังเชื่อมต่อ…','Sample workspace':'พื้นที่ข้อมูลตัวอย่าง','Fictional records. Live connections are not configured.':'ข้อมูลสมมติ ยังไม่ได้เชื่อมต่อระบบจริง','Preview as':'แสดงในบทบาท','Account & connections':'บัญชีและการเชื่อมต่อ','Notifications':'การแจ้งเตือน','People':'พนักงาน','Weekly goals':'เป้าหมายรายสัปดาห์','Set weekly goal':'ตั้งเป้าหมายรายสัปดาห์','Add shift':'เพิ่มกะงาน','Operations':'งานปฏิบัติการ','Assets':'ทรัพย์สิน','Utilities':'สาธารณูปโภค','Stock':'สต็อก','Incidents':'เหตุการณ์','Training':'การฝึกอบรม','Tools':'เครื่องมือ','Saved work':'งานที่บันทึก','Marketing':'การตลาด','Sales':'ฝ่ายขาย','Finance':'การเงิน','Guest Service':'บริการลูกค้า','Engineering':'วิศวกรรม','Management':'การจัดการ','Create draft':'สร้างฉบับร่าง','Save':'บันทึก','Employee':'พนักงาน','Shift':'กะ','Draft saved on device':'บันทึกร่างในอุปกรณ์แล้ว','Draft saved to ORBIT':'บันทึกร่างใน ORBIT แล้ว','Your update is already submitted':'ส่งสรุปงานกะนี้แล้ว','Check your completed, submitted and unfinished work below.':'ตรวจสอบงานที่รับแล้ว งานที่ส่ง และงานคงค้างด้านล่าง','Carry forward':'เลื่อนงาน','Confirm owner and deadline':'ยืนยันผู้รับผิดชอบและกำหนดส่ง','No records yet':'ยังไม่มีข้อมูล','Awaiting connection':'รอการเชื่อมต่อ','Manual import':'นำเข้าข้อมูลด้วยตนเอง','Import data':'นำเข้าข้อมูล','Open report':'เปิดรายงาน','A clear next step for everyone.':'ทุกคนรู้ว่าควรทำอะไรต่อ','Tasks are shared across both dashboards.':'ทั้งสองหน้าจอใช้ข้อมูลงานชุดเดียวกัน','Urgent work':'งานเร่งด่วน','End-of-shift update':'สรุปงานเมื่อจบกะ','What should I do?':'ฉันควรทำอะไร?','What should I learn?':'ฉันควรเรียนรู้อะไร?','What did I achieve?':'ฉันทำอะไรสำเร็จบ้าง?','Weekly goal':'เป้าหมายรายสัปดาห์','See weekly history':'ดูประวัติรายสัปดาห์','Draft task suggestions':'ร่างข้อเสนองาน','Generate draft':'สร้างร่าง','Review draft':'ตรวจร่าง','Source records':'ข้อมูลต้นทาง','Open':'เปิด','Resolve':'แก้ไขแล้ว','Reply':'ตอบกลับ','Your reply':'คำตอบของคุณ','Report issue':'แจ้งปัญหา','Issue':'ปัญหา','What happened?':'เกิดอะไรขึ้น?','Restricted incident':'เหตุการณ์จำกัดสิทธิ์','Required safety checklist':'รายการตรวจความปลอดภัยที่จำเป็น','Complete':'เสร็จแล้ว','No upcoming shift':'ไม่มีกะถัดไป','New owner':'ผู้รับผิดชอบใหม่','New deadline':'กำหนดส่งใหม่','Confirm carry forward':'ยืนยันเลื่อนงาน','Tasks':'งาน','Reflections':'สรุปงาน','Actual accepted work':'งานที่ได้รับการยอมรับจริง','Applied learning':'การเรียนรู้ที่นำมาใช้','No tasks in this view':'ไม่มีงานในหน้านี้','Summary based on saved records':'สรุปจากข้อมูลที่บันทึกจริง','No help requests':'ไม่มีคำขอช่วยเหลือ','No updates yet':'ยังไม่มีสรุปงาน','View':'ดู','Working shift':'กะที่ทำงาน','Account':'บัญชี','Connected work':'งานที่เชื่อมกัน','Required':'จำเป็น','Current week':'สัปดาห์ปัจจุบัน','Mark all read':'อ่านทั้งหมดแล้ว','Save changes':'บันทึกการแก้ไข','Due today':'ครบกำหนดวันนี้','Completed result':'ผลลัพธ์งาน','Team progress':'ความคืบหน้าทีม','Sample only':'ข้อมูลตัวอย่าง','Awaiting qualified release':'รอผู้มีคุณสมบัติอนุญาตเปิด','On hold':'ระงับใช้งาน','Add to schedule':'เพิ่มลงตารางงาน','All departments':'ทุกแผนก','Use template':'ใช้แม่แบบ','No template':'ไม่ใช้แม่แบบ','Choose a task template':'เลือกแม่แบบงาน','End time':'เวลาสิ้นสุด','Start time':'เวลาเริ่มต้น','Your work is up to date':'ข้อมูลของคุณเป็นปัจจุบัน','Next useful action':'สิ่งที่ควรทำต่อ','Open tasks':'งานที่ยังไม่เสร็จ','Weekly history':'ประวัติรายสัปดาห์','Daily learning':'การเรียนรู้ประจำวัน','Create weekly goal':'สร้างเป้าหมายรายสัปดาห์','Manager feedback':'ความคิดเห็นหัวหน้า','Awaiting review':'รอตรวจ','Safety status':'สถานะความปลอดภัย','Schedule saved':'บันทึกตารางแล้ว','Text helper':'ตัวช่วยเรียบเรียง','Automation status':'สถานะระบบอัตโนมัติ','Learn during your shift':'เรียนรู้ระหว่างกะงาน','Source date':'วันที่ข้อมูล','Evidence':'หลักฐาน','Upload':'อัปโหลด','Submitted work':'งานที่ส่ง','Owner':'ผู้รับผิดชอบ','No new notifications':'ไม่มีการแจ้งเตือนใหม่','Team overview':'ภาพรวมทีม','A practical focus for this shift':'หัวข้อที่นำไปใช้ได้จริงในกะนี้','Saved drafts':'ฉบับร่างที่บันทึกไว้'};
dict['Sample workspace']='เดโมสาธารณะ · บันทึกในเบราว์เซอร์';dict['Fictional records. Live connections are not configured.']='ข้อมูลสมมติ ไม่ซิงก์ข้ามอุปกรณ์';dict['Synced']='บันทึกในเบราว์เซอร์แล้ว';
Object.assign(dict,{'Hello':'สวัสดี','Page guide':'คู่มือหน้านี้','Read or watch how this page works':'อ่านหรือดูวิธีใช้งานหน้านี้','Choose a sample employee':'เลือกพนักงานตัวอย่าง','Choose a demo role':'เลือกบทบาทสาธิต','Preview role':'บทบาทสาธิต','Start my work':'เริ่มงานของฉัน','In progress':'กำลังทำ','Not started':'ยังไม่เริ่ม','My department':'แผนกของฉัน','Daily work':'งานประจำวัน','Your next steps':'ขั้นตอนถัดไปของคุณ','Plan':'วางแผน','Do':'ลงมือทำ','Share':'ส่งผลลัพธ์','Learn and improve':'เรียนรู้และพัฒนา','Required work stays visible':'งานที่จำเป็นแสดงไว้เสมอ','Your work today':'งานของคุณวันนี้','Shift tasks':'งานประจำกะ','Opening workspace':'กำลังเปิดพื้นที่ทำงาน','Preview a role using fictional records.':'เลือกบทบาทเพื่อดูข้อมูลตัวอย่าง','Your assigned work and department tools appear together.':'งานที่ได้รับและเครื่องมือแผนกอยู่ในที่เดียวกัน','Upcoming shifts':'กะงานของคุณ','Previous shifts':'กะที่ผ่านมา','No tasks assigned to this shift':'ยังไม่มีงานที่มอบหมายในกะนี้','Work date':'วันที่ของกะ','Sample data':'ข้อมูลตัวอย่าง','Help with this page':'ช่วยเหลือเกี่ยวกับหน้านี้','Continue my work':'ทำงานต่อ'});
const englishStatus={'Sample workspace':'Public demo · browser storage','Fictional records. Live connections are not configured.':'Fictional records. Changes do not sync across devices.','Synced':'Saved in this browser','Shared database':'Shared demo records (this browser)',todo:'Not started',in_progress:'In progress',submitted:'Awaiting review',accepted:'Accepted',returned:'Changes needed'};
const T=s=>lang==='th'?(dict[s]||s):(englishStatus[s]||s);
const icons={home:'<path d="m3 10 9-7 9 7v10H3z"/><path d="M9 20v-7h6v7"/>',park:'<path d="M3 20h18M5 20V8l5-4 4 5 5-4v15M9 20v-6h6v6"/>',team:'<circle cx="9" cy="7" r="3"/><path d="M3 21v-4a6 6 0 0 1 12 0v4M16 4a3 3 0 0 1 0 6M17 14a5 5 0 0 1 4 5v2"/>',business:'<rect x="3" y="6" width="18" height="15" rx="2"/><path d="M8 6V3h8v3M3 12h18M10 12v3h4v-3"/>',reports:'<path d="M4 3h12l4 4v14H4zM8 17v-4M12 17V9M16 17v-6"/>',check:'<rect x="3" y="3" width="18" height="18" rx="4"/><path d="m7 12 3 3 7-7"/>',clock:'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2"/>',book:'<path d="M3 4h6a3 3 0 0 1 3 3v14a4 4 0 0 0-4-3H3zM21 4h-6a3 3 0 0 0-3 3v14a4 4 0 0 1 4-3h5z"/>',tools:'<path d="m14 6 4 4M4 20l8-8M15 3a6 6 0 0 0-5 8L3 18l3 3 7-7a6 6 0 0 0 8-5l-4 2-4-4z"/>',calendar:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v5M17 3v5M3 11h18M7 15h2M13 15h2"/>',chat:'<path d="M21 11a8 8 0 0 1-8 8H7l-4 3V6a3 3 0 0 1 3-3h7a8 8 0 0 1 8 8zM7 8h9M7 12h6"/>',alert:'<path d="m12 3 10 18H2zM12 9v5M12 17v1"/>',bell:'<path d="M5 17v-7a7 7 0 0 1 14 0v7l2 2H3zM9 22h6"/>',plus:'<path d="M12 4v16M4 12h16"/>',pin:'<path d="M18 10c0 5-6 11-6 11S6 15 6 10a6 6 0 0 1 12 0z"/><circle cx="12" cy="10" r="2"/>',settings:'<path d="M4 7h16M4 17h16"/><circle cx="9" cy="7" r="3"/><circle cx="16" cy="17" r="3"/>',close:'<path d="m5 5 14 14M19 5 5 19"/>',review:'<path d="M4 3h12l4 4v14H4zM8 11h8M8 16h5"/>',wave:'<path d="M2 16c4-7 7 7 11 0s6 0 9 0M2 9c4-7 7 7 11 0s6 0 9 0"/>',bolt:'<path d="m13 2-9 12h7l-1 8L21 9h-8z"/>',upload:'<path d="M4 15v6h16v-6M12 16V3m-5 5 5-5 5 5"/>',search:'<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>'};
const I=name=>`<span class="ico" aria-hidden="true"><svg viewBox="0 0 24 24">${icons[name]||icons.check}</svg></span>`;
const btn=(label,action,extra='',cls='')=>`<button type="button" class="btn ${cls}" data-action="${action}" ${extra}>${escape(T(label))}</button>`;
const name=p=>p?(lang==='th'?(p.nameTh||p.name):p.name):'—', person=id=>S.people.find(p=>p.id===id),avatar=p=>{if(!p)return '';const src=experience?.portrait?.(p);return `<span class="avatar ${src?'avatar-photo':''}"><span class="avatar-initials">${escape(p.initials||p.name?.split(' ').map(x=>x[0]).slice(0,2).join('')||'O')}</span>${src?`<img src="${escape(src)}" alt="" width="56" height="56" loading="lazy" decoding="async">`:''}</span>`;};
const title=t=>lang==='th'&&t.titleTh?t.titleTh:t.title;
const fmt=(d,opts={})=>d?new Intl.DateTimeFormat(lang==='th'?'th-TH':'en-GB',{timeZone:'Asia/Bangkok',day:'numeric',month:'short',...opts}).format(new Date(d)):'—';
const time=d=>fmt(d,{day:undefined,month:undefined,hour:'2-digit',minute:'2-digit',hour12:false});
const date=()=>new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Bangkok',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
const localTime=d=>{const t=new Date(new Date(d).getTime()+7*3600000);return t.toISOString().slice(0,16);};
const parseTime=v=>new Date(v.length===16?v+':00+07:00':v).toISOString();
function activeShift(id=S.actor.id){const now=new Date().toISOString(), ss=S.shifts.filter(s=>s.employeeId===id);return ss.find(s=>s.start<=now&&s.end>=now)||ss.find(s=>s.workDate===date())||ss.sort((a,b)=>b.start.localeCompare(a.start))[0];}
const work=id=>S.tasks.filter(t=>t.employeeId===id), ownWork=()=>work(S.actor.id);
const completed=t=>t.status==='accepted', isManager=()=>S.actor.level==='manager', canManage=()=>['manager','supervisor'].includes(S.actor.level), status=t=>`<span class="badge ${t.status==='accepted'?'green':t.status==='submitted'?'purple':t.status==='returned'?'orange':''}">${escape(T(t.status))}</span>`;
const empty=key=>`<div class="empty">${escape(T(key))}</div>`;
function toast(s){$('#toast').textContent=s;$('#toast').classList.add('show');setTimeout(()=>$('#toast').classList.remove('show'),3600);}
async function request(path,options={}){return demoRequest(path,options,actorId);}
async function refresh(renderNow=true){try{const before=S;S=await request('/api/state');offline=false;syncAt=new Date();localStorage.setItem('orbit-cache-'+actorId,JSON.stringify(S));if(renderNow&&(!before||before.version!==S.version||before.actor?.id!==S.actor.id))render();}catch(e){offline=true;if(!S){try{S=JSON.parse(localStorage.getItem('orbit-cache-'+actorId));}catch{}if(!S){$('#app').innerHTML=`<main class="loading"><div class="brandmark">O</div><h1>${escape(e.status===401?'Sign in to ORBIT':'Unable to connect')}</h1><p>${escape(e.message)}</p><a class="btn primary" target="_top" href="./index.html">Reload demo</a><button class="btn" data-action="reload">Try again</button></main>`;return;}}if(renderNow)render();}updateSync();}
function updateSync(){const n=$('#sync');if(n){n.classList.toggle('offline',offline||!navigator.onLine);n.textContent=T(offline||!navigator.onLine?'Offline — drafts on device':pending?'Connecting…':'Synced');n.title=syncAt?'Last sync '+time(syncAt):'';}}
async function command(action,payload={},rerender=true,id){if(!navigator.onLine||offline)throw new Error(lang==='th'?'ออฟไลน์ ข้อมูลฉบับร่างยังอยู่ในอุปกรณ์ เชื่อมต่อก่อนส่ง':'You are offline. Drafts stay on this device. Reconnect before submitting.');pending++;updateSync();try{const r=await request('/api/command',{method:'POST',body:JSON.stringify({id:id||crypto.randomUUID(),action,payload})});S={...S,...r.state};syncAt=new Date();localStorage.setItem('orbit-cache-'+actorId,JSON.stringify(S));if(rerender)render();return r.result;}catch(e){if(e.status===409)await refresh(false);throw e;}finally{pending--;updateSync();}}
function go(s){section=s;tab='';showAll=false;location.hash=encodeURIComponent(s);render();window.scrollTo({top:0,behavior:'instant'});}
function shell(inner){
 const teamView=viewKey()==='team'||!canManage();
 const nav=teamView?['Today','My Tools','Schedule','My Team']:['Overview','Park','Team','Business','Reports'];
 const map={Overview:'home',Park:'park',Team:'team',Business:'business',Reports:'reports',Today:'home','My Tools':'tools',Schedule:'calendar','My Team':'team'};
 const unseen=S.notifications.filter(n=>!n.read).length;
 return `<div class="shell aq-shell ${teamView?'aq-team-shell':'aq-management-shell'} ${new URLSearchParams(location.search).has('embedded')?'embedded':''}">
  <aside class="sidebar"><a class="brand" href="index.html" aria-label="ORBIT Aquaverse introduction"><span class="brandmark" aria-hidden="true"></span><span><span class="wordmark">ORBIT</span><span class="brand-sub">${teamView?'TEAM':'AQUAVERSE'}</span></span></a><div class="navlabel">${lang==='th'?(teamView?'พื้นที่ทำงานของคุณ':'ภาพรวมการจัดการ'):(teamView?'YOUR WORKSPACE':'MANAGEMENT VIEW')}</div><nav class="nav" aria-label="${teamView?'Employee':'Management'} navigation">${nav.map(n=>`<button type="button" data-action="nav" data-section="${n}" class="${section===n?'active':''}" ${section===n?'aria-current="page"':''}>${I(map[n])}<span>${escape(T(n))}</span></button>`).join('')}</nav>
  <div class="sidebar-bottom"><button class="help-nav assistant-nav" data-action="assistant">${I('chat')}<span><strong>${T('Ask ORBIT')}</strong><small>${lang==='th'?'งานและข้อมูลที่บันทึกของคุณ':'Your work and saved records'}</small></span></button><button class="help-nav" data-action="issue">${I('alert')}<span>${T('Report an Issue')}</span></button><button class="profile" data-action="account" aria-label="${T('Account & connections')}">${avatar(S.actor)}<span><span class="profile-name">${escape(name(S.actor))}</span><span class="profile-role">${escape(lang==='th'?(S.actor.roleTh||S.actor.role):S.actor.role)}</span></span>${I('settings')}</button></div></aside>
  <div class="main"><header class="topbar"><div class="breadcrumb"><span class="aq-property-icon">${I('park')}</span><span><strong>Columbia Pictures Aquaverse</strong><small>${teamView?escape(T(S.actor.department)):lang==='th'?'ภาพรวมทั้งสวน':'Whole park'}</small></span></div><a class="mobile-heading" href="index.html"><span class="brandmark" aria-hidden="true"></span><span>ORBIT</span></a><div class="top-actions"><span class="sync" id="sync">${T('Synced')}</span><button type="button" class="iconbtn guide-button" data-action="page-help" aria-label="${T('Page guide')}" title="${T('Read or watch how this page works')}"><span aria-hidden="true">?</span></button><button type="button" class="lang" data-action="language" aria-label="Switch language">${lang==='en'?'EN / ไทย':'ไทย / EN'}</button><button type="button" class="iconbtn" data-action="notifications" aria-label="${T('Notifications')}">${I('bell')}${unseen?`<span class="dot-count">${unseen}</span>`:''}</button><button type="button" class="iconbtn aq-mobile-account" data-action="account" aria-label="${T('Account & connections')}">${I('settings')}</button></div></header>
  <main id="content" class="content" tabindex="-1"><div class="sample-banner"><span class="aq-demo-note"><span class="aq-demo-chip">${T('Sample data')}</span><span>${lang==='th'?'บันทึกการเปลี่ยนแปลงในเบราว์เซอร์นี้':'Changes save in this browser'}</span></span>${S.canDemo?`<button type="button" class="aq-role-button" data-action="preview-role">${avatar(S.actor)}<span>${escape(name(S.actor))}<small>${T('Preview role')}</small></span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m7 10 5 5 5-5"/></svg></button>`:''}</div>${inner}<footer class="footer-note"><span>ORBIT Aquaverse 11</span><span>${T('Shared database')} · Asia/Bangkok</span><button type="button" data-action="page-help">${T('Help with this page')}</button></footer></main></div>
  <div class="floating-help"><button type="button" data-action="assistant">${I('chat')}<span>${T('Ask ORBIT')}</span></button><button type="button" data-action="issue">${I('alert')}<span>${T('Report an Issue')}</span></button></div></div>`;
}
function heading(h,p,actions=''){return `<div class="page-heading"><div><h1>${escape(h)}</h1><p>${escape(p)}</p></div>${actions||`<div class="date-label">${I('calendar')}${fmt(new Date(),{weekday:'short'})}</div>`}</div>`;}
function stats(items){return `<div class="stats">${items.map(([n,l,i])=>`<div class="stat"><div class="stat-icon">${I(i)}</div><div><div class="stat-num">${n}</div><div class="stat-label">${T(l)}</div></div></div>`).join('')}</div>`;}
function taskCard(t){
 const urgent=t.priority==='urgent',sh=S.shifts.find(s=>s.id===t.shiftId),learn=lang==='th'&&t.learningTh?t.learningTh:t.learning;
 const nextAction=['todo','returned'].includes(t.status)&&t.employeeId===S.actor.id?'start':t.status==='submitted'&&canManage()&&t.employeeId!==S.actor.id?'review':'task';
 const nextLabel=nextAction==='start'?'Start':nextAction==='review'?'Review':'View task';
 return `<article class="task-card ${urgent?'urgent':''} ${completed(t)?'task-accepted':''}"><div class="task-top"><div><div class="task-tags">${urgent?`<span class="badge red">${T('Urgent')}</span>`:t.priority==='high'?`<span class="badge orange">${T('High priority')}</span>`:''}${t.safety?`<span class="badge red">${T('Required check')}</span>`:''}${t.goalId?`<span class="badge">${T('Weekly goal')}</span>`:''}</div><h3><button class="task-title" type="button" data-action="task" data-id="${escape(t.id)}">${escape(title(t))}</button></h3></div>${status(t)}</div><p class="done"><strong>${T('Done means')}</strong> ${escape(t.done)}</p>${learn?`<div class="task-learning">${I('book')}<span><strong>${T('Learn')}</strong> ${escape(learn)}</span></div>`:''}<div class="task-bottom"><div class="task-meta">${I('clock')}<span>${T('Due')} <strong>${time(t.due)}</strong>${sh&&sh.workDate!==date()?' · '+fmt(t.due):''}</span></div><div class="actions">${btn(nextLabel,nextAction,`data-id="${escape(t.id)}"`,nextAction==='start'?'teal':'')}</div></div></article>`;
}
function priorities(tasks){return [...tasks].sort((a,b)=>(a.status==='accepted')-(b.status==='accepted')||Number(b.safety)-Number(a.safety)||({urgent:0,high:1,normal:2}[a.priority]-{urgent:0,high:1,normal:2}[b.priority])||new Date(a.due)-new Date(b.due));}
function today(){
 const sh=activeShift(),all=ownWork(),tasks=all.filter(t=>t.shiftId===sh?.id||(!['accepted','submitted'].includes(t.status)&&new Date(t.due)<new Date()));
 const awaiting=tasks.filter(t=>t.status==='submitted'),selected=priorities(tasks.filter(t=>!['accepted','submitted'].includes(t.status))),pinned=selected.filter(t=>t.safety||t.priority==='urgent'),normal=selected.filter(t=>!pinned.includes(t)),display=showAll?selected:[...pinned,...normal.slice(0,Math.max(3-pinned.length,0))];
 const learning=tasks.find(t=>t.learning),goal=tasks.find(t=>t.dailyGoal)?.dailyGoal||title(tasks.find(t=>t.goalId)||tasks[0]||{title:lang==='th'?'ตรวจสอบงานที่ได้รับมอบหมาย':'Review your assigned work'}),week=S.goals.find(g=>g.id===tasks.find(t=>t.goalId)?.goalId),accepted=tasks.filter(completed).length,ref=S.reflections.find(r=>r.shiftId===sh?.id&&r.employeeId===S.actor.id);
 const progressItems=[['Not started',tasks.filter(t=>['todo','returned'].includes(t.status)).length,'todo'],['In progress',tasks.filter(t=>t.status==='in_progress').length,'doing'],['Awaiting review',tasks.filter(t=>t.status==='submitted').length,'review'],['Accepted',accepted,'done']];
 return `<header class="aq-today-heading"><div><span class="eyebrow">${escape(T(S.actor.department))} · ${T('Daily work')}</span><h1>${T('Hello')}, <span>${escape(name(S.actor).split(' ')[0])}.</span></h1><p>${sh?`${time(sh.start)}–${time(sh.end)} · ${escape(sh.location)}`:T('Your work, learning and progress in one place.')}</p></div><div class="aq-today-heading-actions">${avatar(S.actor)}${btn('My department','nav','data-section="My Tools"','quiet')}</div></header>
 <section class="hero aq-today-hero"><div><p class="eyebrow">${T('TODAY’S MAIN GOAL')}</p><h2>${escape(goal)}</h2><p>${week?T('WEEKLY GOAL')+': '+escape(title(week)):T('Your assigned work and department tools appear together.')}</p><div class="aq-hero-actions">${selected[0]?btn(selected[0].status==='in_progress'?'Continue my work':'Start my work','task',`data-id="${escape(selected[0].id)}"`,'primary'):btn('My department','nav','data-section="My Tools"','primary')}${btn('Finish my day','finish','','aq-hero-secondary')}</div></div><div class="aq-shift-progress"><svg viewBox="0 0 120 120" role="img" aria-label="${accepted} of ${tasks.length} tasks accepted"><circle class="aq-progress-track" cx="60" cy="60" r="49"/><circle class="aq-progress-fill" cx="60" cy="60" r="49" pathLength="100" stroke-dasharray="${tasks.length?accepted/tasks.length*100:0} 100"/><text x="60" y="61" text-anchor="middle">${accepted}<tspan class="aq-progress-denominator">/${tasks.length}</tspan></text><text class="aq-progress-label" x="60" y="78" text-anchor="middle">${T('Accepted')}</text></svg></div></section>
 <div class="aq-progress-strip" aria-label="${T('Today’s progress')}">${progressItems.map(([label,count,cls])=>`<div class="aq-stage ${cls}"><span class="aq-stage-count">${count}</span><span>${T(label)}</span></div>`).join('')}</div>
 <nav class="tabs aq-today-tabs" aria-label="${T('Your work today')}">${['Current shift','Task history','Learning & updates'].map(v=>`<button type="button" class="tab ${(tab||'Current shift')===v?'active':''}" data-action="tab" data-tab="${v}" ${((tab||'Current shift')===v)?'aria-current="page"':''}>${T(v)}</button>`).join('')}</nav>
 ${tab==='Task history'?`<section class="card"><div class="card-head"><h2>${T('Task history')}</h2><span class="countbubble">${all.length} ${T('Tasks')}</span></div><div class="task-list">${priorities(all).map(taskCard).join('')||empty('No tasks in this view')}</div></section>`:tab==='Learning & updates'?reflectionHistory(S.actor.id):`<div class="grid aq-today-grid"><section><div class="card-head"><div><h2>${T('Priority work')}</h2>${pinned.length?`<p class="small muted">${T('Required work stays visible')}</p>`:''}</div><span class="countbubble">${selected.length} ${T('Open tasks')}</span></div><div class="task-list">${display.map(taskCard).join('')||`<div class="aq-clear-state">${I('check')}<h3>${T('Your work is up to date')}</h3><p>${lang==='th'?'เปิดเครื่องมือแผนกหรือบันทึกสรุปเมื่อจบกะ':'Open your department tools or write your shift update when you are ready.'}</p>${btn('My department','nav','data-section="My Tools"')}</div>`}</div>${selected.length>display.length||showAll?`<div class="aq-more-work">${btn(showAll?'Show priorities':'View all work','all-work','','full')}</div>`:''}${awaiting.length?`<details class="aq-accepted-work"><summary>${awaiting.length} ${T('Work awaiting review')}</summary><div class="task-list">${awaiting.map(taskCard).join('')}</div></details>`:''}${accepted?`<details class="aq-accepted-work"><summary>${accepted} ${T('Tasks accepted')}</summary><div class="task-list">${tasks.filter(completed).map(taskCard).join('')}</div></details>`:''}</section><aside class="stack"><section class="card aq-shift-card"><div class="card-head"><h2>${T('Your shift')}</h2><button class="iconbtn" data-action="nav" data-section="Schedule" aria-label="${T('Schedule')}">${I('calendar')}</button></div>${sh?`<div class="shift-line">${I('clock')}<div><strong>${time(sh.start)}–${time(sh.end)}</strong><div class="muted">${fmt(sh.start)}${new Date(sh.end).getTime()-new Date(sh.start).getTime()>0&&sh.workDate!==new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Bangkok'}).format(new Date(sh.end))?' · '+fmt(sh.end):''}</div></div></div><div class="shift-line">${I('pin')}<div><strong>${escape(sh.location)}</strong><div class="muted">${T('Location')}</div></div></div><div class="shift-line">${avatar(person(sh.supervisorId))}<div><strong>${escape(name(person(sh.supervisorId)))}</strong><div class="muted">${T('Supervisor')}</div></div></div>`:empty('No upcoming shift')}</section><section class="learning-box"><div class="aq-learning-head">${I('book')}<span class="eyebrow">${T('Learning in practice')}</span></div><h3>${learning?escape(lang==='th'&&learning.learningTh?learning.learningTh:learning.learning):T('No learning assigned')}</h3><p>${learning?escape(learning.apply||T('Learn during your shift')):T('No new learning today')}</p>${learning?.resource?`<a class="btn quiet" href="${safeLink(learning.resource)}" target="_blank" rel="noopener">${T('Open guide')}</a>`:''}</section><section class="card finish-card"><span class="eyebrow">${T('End-of-shift update')}</span><h2>${T('What did I achieve?')}</h2><p>${lang==='th'?'สรุปผลงาน สิ่งที่เรียนรู้ และสิ่งที่ต้องการความช่วยเหลือ รายการงานของคุณจะถูกเติมไว้แล้ว':'Share what you achieved, what you learned and any support you need. Your work list is already filled in.'}</p>${btn(ref?'View':'Finish my day',ref?'reflection':'finish',ref?`data-id="${escape(ref.id)}"`:'','primary full')}</section></aside></div>`}`;
}
function teamTable(){const all=S.people.filter(p=>p.id!=='mgr');const people=section==='Overview'?all.filter(p=>work(p.id).length||S.help.some(h=>h.employeeId===p.id)).slice(0,8):all;return `<div class="table-wrap"><table class="team-table"><thead><tr>${['Employee','Daily goal','Progress','Review','Help','Daily update'].map(x=>`<th>${T(x)}</th>`).join('')}</tr></thead><tbody>${people.map(p=>{const tasks=work(p.id),sh=activeShift(p.id),goal=tasks.find(t=>t.shiftId===sh?.id&&t.dailyGoal)||tasks.find(t=>t.shiftId===sh?.id),done=tasks.filter(completed).length,review=tasks.filter(t=>t.status==='submitted').length,help=S.help.filter(h=>h.employeeId===p.id&&h.status==='open').length,ref=S.reflections.find(r=>r.employeeId===p.id&&r.shiftId===sh?.id);return `<tr data-action="person" data-id="${p.id}" tabindex="0" role="button" aria-label="${escape(name(p))}"><td><div class="person-main">${avatar(p)}<div><div class="person-name">${escape(name(p))}</div><div class="person-sub">${escape(T(p.department))}</div></div></div></td><td class="goal-text">${escape(goal?.dailyGoal||title(goal||{title:'—'}))}</td><td><strong>${done}/${tasks.length}</strong><div class="progress"><i style="width:${tasks.length?done/tasks.length*100:0}%"></i></div></td><td>${review?`<span class="badge purple">${review}</span>`:'—'}</td><td>${help?`<span class="badge orange">${help}</span>`:'—'}</td><td><span class="badge ${ref?'green':''}">${T(ref?'Submitted':'Not yet')}</span></td></tr>`;}).join('')}</tbody></table></div><div class="team-mobile">${people.map(p=>{const tasks=work(p.id),sh=activeShift(p.id),goal=tasks.find(t=>t.shiftId===sh?.id&&t.dailyGoal)||tasks.find(t=>t.shiftId===sh?.id),done=tasks.filter(completed).length,review=tasks.filter(t=>t.status==='submitted').length,help=S.help.filter(h=>h.employeeId===p.id&&h.status==='open').length,ref=S.reflections.find(r=>r.employeeId===p.id&&r.shiftId===sh?.id);return `<button class="team-person-card" data-action="person" data-id="${p.id}"><div class="person-main">${avatar(p)}<div><strong>${escape(name(p))}</strong><p class="person-sub">${escape(T(p.department))}</p></div><span class="badge ${ref?'green':''}" style="margin-left:auto">${T(ref?'Submitted':'Not yet')}</span></div><p class="team-person-goal">${escape(goal?.dailyGoal||title(goal||{title:'—'}))}</p><div class="quick-stats"><span>${done}/${tasks.length} ${T('accepted')}</span><span>${review} ${T('Review')}</span><span>${help} ${T('Help')}</span></div><div class="progress"><i style="width:${tasks.length?done/tasks.length*100:0}%"></i></div></button>`;}).join('')}</div>`;}
function overview(){const tasks=S.tasks,review=tasks.filter(t=>t.status==='submitted'),help=S.help.filter(h=>h.status==='open'),refs=S.reflections.filter(r=>r.workDate===date());return heading(T('One park. One shared picture.'),T('Here’s what needs your attention today.'),btn('Assign work','assign','','primary'))+`<section class="hero"><div><p class="eyebrow">${T('Next useful action')}</p><h2>${review.length?(lang==='th'?`มี ${review.length} งานที่พร้อมให้ตรวจ`:`${review.length} submitted ${review.length===1?'task is':'tasks are'} ready for review`):help.length?(lang==='th'?`มี ${help.length} คนต้องการความช่วยเหลือ`:`${help.length} help ${help.length===1?'request needs':'requests need'} your attention`):T('A clear next step for everyone.')}</h2><p>${T('Tasks are shared across both dashboards.')}</p></div>${btn(review.length?'Review':'View team',review.length?'task':'nav',review.length?`data-id="${review[0].id}"`:'data-section="Team"','primary')}</section>`+stats([[tasks.filter(t=>t.priority==='urgent'&&!completed(t)).length,'Urgent work','alert'],[review.length,'Work awaiting review','review'],[help.length,'Help requests','chat'],[refs.length+'/'+S.people.filter(p=>p.id!=='mgr').length,'Updates received','check']])+`<section class="card"><div class="card-head"><h2>${T('Team today')}</h2>${btn('View team','nav','data-section="Team"','quiet')}</div>${teamTable()}</section><div class="grid equal"><section class="card"><div class="card-head"><h2>${T('Team progress')}</h2><span class="badge">${T('Actual accepted work')}</span></div>${S.people.filter(p=>work(p.id).length).map(p=>{const all=work(p.id),n=all.filter(completed).length;return `<div class="bar-row"><span>${escape(name(p))}</span><div class="progress"><i style="width:${n/all.length*100}%"></i></div><strong>${n}/${all.length}</strong></div>`;}).join('')}<p class="chart-caption">${T('Summary based on saved records')}</p></section><section class="card"><div class="card-head"><h2>${T('Support needed')}</h2></div>${help.length?help.slice(0,3).map(h=>`<div class="row"><div><strong class="small">${escape(name(person(h.employeeId)))}</strong><p class="small muted">${escape(h.message)}</p></div>${btn('Open','task',`data-id="${h.taskId}"`)}</div>`).join(''):empty('No help requests')}<div class="notice" style="margin-top:15px">${lang==='th'?'การเชื่อมต่อระบบภายนอกยังไม่พร้อม ตัวเลขในรายงานจะปรากฏหลังนำเข้าและตรวจสอบข้อมูล':'External systems are awaiting connection. Reports show figures only after data is imported and reconciled.'}</div></section></div>`;}
function reflectionHistory(id){const refs=S.reflections.filter(r=>r.employeeId===id).sort((a,b)=>b.createdAt.localeCompare(a.createdAt));return `<section class="card"><div class="card-head"><h2>${T('Learning & updates')}</h2>${btn('Weekly summary','weekly',`data-id="${id}"`,'quiet')}</div>${refs.length?`<div class="timeline">${refs.map(r=>`<article class="timeline-item"><strong>${fmt(r.createdAt)} · ${escape(r.workDate)}</strong><p>${escape(r.achievements)}</p>${r.learning?`<div class="learning-summary"><strong>${T('Learn')}:</strong> ${escape(r.learning)}<br><strong>${T('Apply')}:</strong> ${escape(r.application)}</div>`:''}<div style="margin-top:10px">${btn('View','reflection',`data-id="${r.id}"`,'quiet')}</div></article>`).join('')}</div>`:empty('No updates yet')}</section>`;}
function team(){return heading(T('Team overview'),T('A clear next step for everyone.'),`<div class="actions">${btn('Set weekly goal','goal')}${btn('Assign work','assign','','primary')}</div>`)+tabs(['People','Weekly history','Schedule','Weekly goals'])+(tab==='Weekly history'?`<div class="stack">${S.people.filter(p=>p.id!=='mgr').map(p=>`<section class="card"><div class="card-head"><h2>${escape(name(p))}</h2>${btn('Weekly summary','weekly',`data-id="${p.id}"`)}</div>${reflectionHistory(p.id)}</section>`).join('')}</div>`:tab==='Schedule'?schedule(true):tab==='Weekly goals'?`<div class="stack">${S.goals.map(g=>`<section class="card"><p class="eyebrow">${T('Weekly goal')} · ${escape(name(person(g.ownerId)))}</p><h2>${escape(title(g))}</h2><div class="task-list" style="margin-top:20px">${S.tasks.filter(t=>t.goalId===g.id).map(taskCard).join('')}</div></section>`).join('')||empty('No records yet')}</div>`:`<section class="card">${teamTable()}</section><div class="org-grid">${S.people.map(p=>`<button class="org-member" data-action="person" data-id="${p.id}">${avatar(p)}<div style="text-align:left"><h3>${escape(name(p))}</h3><p class="small muted">${escape(lang==='th'?p.roleTh:p.role)}</p><p class="small muted">${p.id==='mgr'?'Aquaverse':T('Supervisor')+': '+escape(name(person(p.managerId)))}</p></div></button>`).join('')}</div>`);}
function tabs(options){const active=tab||options[0];return `<div class="tabs">${options.map(x=>`<button class="tab ${active===x?'active':''}" data-action="tab" data-tab="${x}">${escape(T(x))}</button>`).join('')}</div>`;}
function schedule(management=false){
 const all=S.shifts.filter(s=>management||s.employeeId===S.actor.id).sort((a,b)=>a.start.localeCompare(b.start)),upcoming=all.filter(s=>s.end>=new Date().toISOString()),previous=all.filter(s=>s.end<new Date().toISOString()).reverse();
 const shiftCard=s=>{const tasks=priorities(S.tasks.filter(t=>t.shiftId===s.id)),current=s.start<=new Date().toISOString()&&s.end>=new Date().toISOString();return `<article class="calendar-day ${current?'aq-current-shift':''}"><div class="calendar-date">${new Intl.DateTimeFormat(lang==='th'?'th-TH':'en-GB',{timeZone:'Asia/Bangkok',day:'numeric'}).format(new Date(s.start))}<small>${fmt(s.start,{day:undefined,month:'short'})}</small></div><div class="aq-calendar-main"><div class="card-head"><div><h3>${management?escape(name(person(s.employeeId)))+' · ':''}${time(s.start)}–${time(s.end)}</h3><p class="muted">${escape(s.location)}</p></div>${current?`<span class="badge green">${T('Current shift')}</span>`:''}</div><div class="aq-shift-context"><span>${I('team')}${T('Supervisor')}: ${escape(name(person(s.supervisorId)))}</span><span>${I('calendar')}${fmt(s.start)}${s.workDate!==new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Bangkok'}).format(new Date(s.end))?' – '+fmt(s.end):''} · Asia/Bangkok</span></div>${tasks.length?`<details class="aq-shift-tasks"><summary>${tasks.length} ${T('Shift tasks')} · ${tasks.filter(completed).length} ${T('accepted')}</summary><div class="task-list">${tasks.map(taskCard).join('')}</div></details>`:`<p class="small muted aq-no-tasks">${T('No tasks assigned to this shift')}</p>`}</div></article>`;};
 return `${management?`<div class="actions aq-schedule-actions">${btn('Add shift','shift')}${btn('Confirm recurring work','recurring')}</div>`:heading(T('Schedule'),lang==='th'?'กะงาน สถานที่ และงานที่ได้รับมอบหมาย':'Your shifts, working locations and assigned tasks.')}${upcoming.length?`<h2 class="aq-section-heading">${T('Upcoming shifts')}</h2>${upcoming.map(shiftCard).join('')}`:empty('No upcoming shift')}${previous.length?`<details class="aq-previous-shifts" ${!upcoming.length?'open':''}><summary>${T('Previous shifts')} · ${previous.length}</summary>${previous.map(shiftCard).join('')}</details>`:''}`;
}
function park(){const options=['Operations','Assets','Utilities','Stock','Incidents','Training'];if(S.actor.department!=='Management'&&!['Engineering','Engineering & Maintenance'].includes(S.actor.department))options.splice(options.indexOf('Utilities'),1);return heading(T('Park'),lang==='th'?'งานปฏิบัติการและการตรวจสอบที่เชื่อมถึงทีม':'Operations and required checks, connected to your team.',btn('Assign work','assign','','primary'))+tabs(options)+(
tab==='Assets'?`<div class="actions" style="margin-bottom:18px">${btn('Register asset','asset-edit','','primary')}</div><div class="notice">${lang==='th'?'ทะเบียนทรัพย์สินและประวัติงานใช้ข้อมูลงานเดียวกัน สถานะความปลอดภัยคงเดิมจนมีขั้นตอนอนุญาตแยกต่างหาก':'Asset history uses the same task records. Safety release remains a separate qualified process.'}</div><div class="grid equal">${S.assets.map(a=>`<section class="card"><p class="eyebrow">${escape(a.id)}</p><h2>${escape(a.name)}</h2><p class="muted">${escape(a.location)}</p><div class="safety-lock">${T('Safety status')}: <strong>${escape(T(a.status))}</strong></div><h3>${T('Task history')}</h3><div class="task-list">${S.tasks.filter(t=>t.assetId===a.id).map(taskCard).join('')||empty('No records yet')}</div><div class="actions">${btn('Assign work','assign',`data-asset="${a.id}"`)}${btn('Asset details','asset',`data-id="${a.id}"`)}</div></section>`).join('')}</div>`:
tab==='Utilities'?`<div class="notice warn">${lang==='th'?'จุดมิเตอร์ 6 จุดตามแผน ยังไม่เชื่อมต่อ ไม่แสดงค่าศูนย์แทนข้อมูลที่ขาดหาย':'Six planned meter points. Telemetry is not connected; missing readings are never shown as zero.'}</div><div class="tool-grid">${S.meterPoints.map(m=>`<section class="card"><p class="eyebrow">${m.id}</p><h3>${escape(m.name)}</h3><p style="font-size:2rem;margin:18px 0">— <span class="small muted">${m.unit}</span></p><span class="badge orange">${T('Awaiting connection')}</span></section>`).join('')}</div><section class="card"><h3>${lang==='th'?'การติดตามที่คงไว้ในแผน':'Tracking retained in the plan'}</h3><p class="muted small">kWh, kW, demand, voltage, current, power factor; m³, flow, source timestamp, gateway health, abnormal after-hours use. Parent and child meters are not added together.</p></section>`:
tab==='Stock'?`<section class="card"><div class="card-head"><h2>${T('Stock')}</h2><span class="badge orange">${T('Sample only')}</span></div>${S.stock.map(item=>`<div class="row"><div><h3>${escape(item.name)}</h3><p class="small muted">${escape(item.id)} · Reorder ${item.reorder} ${escape(item.unit)}</p></div><strong>${item.onHand} ${escape(item.unit)}</strong>${item.onHand<item.reorder?btn('Assign work','assign',`data-title="${escape('Reorder '+item.name)}"`):'<span class="badge green">Sample count</span>'}</div>`).join('')}<p class="footer-note">${lang==='th'?'ยังไม่เชื่อมต่อ POS และการจัดซื้อ สร้างงานให้ผู้รับผิดชอบเพื่อตรวจนับหรือขอซื้อได้':'POS and purchasing are not connected. Create an owned task for stock count, reconciliation or purchase approval.'}</p></section>`:
tab==='Incidents'?`<div class="actions" style="margin-bottom:18px">${btn('Report an Issue','issue','','primary')}</div><section class="card">${S.incidents.map(i=>`<div class="submission"><div class="card-head"><h3>${escape(i.title)}</h3><span class="badge ${i.restricted?'red':'orange'}">${i.restricted?T('Restricted incident'):escape(i.status)}</span></div><p>${escape(i.description)}</p><p class="small muted">${escape(i.location)} · ${escape(name(person(i.reporterId)))} · ${fmt(i.createdAt)}</p></div>`).join('')||empty('No records yet')}</section>`:
tab==='Training'?`<div class="notice warn">${lang==='th'?'การสะท้อนการเรียนรู้ไม่ใช่การรับรองคุณสมบัติ ข้อมูลใบรับรองด้านล่างเป็นตัวอย่างเท่านั้น':'A learning reflection does not verify qualification. Certification records below are sample records only.'}</div><section class="card">${S.training.map(t=>`<div class="row"><div><h3>${escape(t.title)}</h3><p class="small muted">${escape(name(person(t.employeeId)))} · Expires ${escape(t.expires)}</p></div><span class="badge purple">${escape(t.status)}</span></div>`).join('')||empty('No records yet')}</section>`:
`<div class="notice warn">${lang==='th'?'การส่งหรือรับงานไม่เปิดเครื่องเล่นหรือปล่อยสระให้ใช้งาน ต้องดำเนินการอนุญาตโดยผู้มีคุณสมบัติต่างหาก':'Submitting or accepting a card never reopens a ride or releases a pool. A separate qualified operational release is required.'}</div><div class="task-list">${priorities(S.tasks.filter(t=>t.safety||t.assetId||t.kind==='maintenance')).map(taskCard).join('')||empty('No records yet')}</div>`);}
const tools=[['caption','Caption & video studio','สตูดิโอแคปชั่นและวิดีโอ','Draft captions, hooks and editing briefs.','Marketing','book'],['calendar','Content calendar','ปฏิทินคอนเทนต์','Plan a post; keep approval and publishing separate.','Marketing','calendar'],['search','Search & campaign planner','วางแผนแคมเปญและการค้นหา','Plan keywords, audience, message and budget.','Marketing','search'],['email','Email studio','สตูดิโออีเมล','Draft a message and campaign schedule.','Marketing','chat'],['influencer','Influencer desk','งานอินฟลูเอนเซอร์','Keep briefs, deliverables and follow-up work together.','Marketing','team'],['sales','Sales & quotations','ลูกค้าและใบเสนอราคา','Log a lead, draft a quote and plan follow-up.','Guest Service','business'],['guest','Guest follow-up','ติดตามลูกค้า','Prepare a response and track the next action.','Guest Service','chat'],['maintenance','Maintenance desk','งานซ่อมบำรุง','Faults, preventive work and asset history.','Engineering','tools'],['inspection','Inspection checklist','รายการตรวจ','Use the required check and submit evidence.','Operations','check'],['forms','Forms & requests','แบบฟอร์มและคำขอ','Request stock, purchasing, IT or HR support.','all','review']];
function toolCards(list){return `<div class="tool-grid">${list.map(([id,en,th,desc,,icon])=>`<button class="tool" data-action="tool" data-id="${id}">${I(icon)}<h3>${escape(lang==='th'?th:en)}</h3><p>${escape(desc)}</p></button>`).join('')}</div>`;}
function business(){return heading(T('Business'),lang==='th'?'เครื่องมือและงานในแผนก ใช้การมอบหมายงานชุดเดียวกัน':'Department tools and drafts, connected to the same work system.')+tabs(['Tools','Saved work'])+(tab==='Saved work'?savedBusiness():toolCards(tools));}
function myTools(){return heading(T('My Tools'),lang==='th'?'เครื่องมือสำหรับบทบาทของคุณ':'Useful tools for your role. Save a draft or link the work to a task.')+`<section class="card"><div class="card-head"><h2>${lang==='th'?'เครื่องมือแผนกฉบับเต็ม':'Full department workspace'}</h2></div><p class="small muted">${lang==='th'?'เปิดเครื่องมือและทะเบียนเดิมของ ORBIT':'Open the original ORBIT registers and department tools.'}</p><div class="actions" style="margin-top:14px"><a class="btn primary" href="${new URL('../management.html#directory',import.meta.url).href}" target="_top">${lang==='th'?'เปิดเครื่องมือเดิม':'Open original toolkit'}</a><a class="btn" href="${new URL('../park.html',import.meta.url).href}" target="_top">3D Park</a></div></section>`+toolCards(tools.filter(t=>t[4]==='all'||t[4]===S.actor.department))+'<div style="margin-top:24px">'+savedBusiness()+'</div>';}
function savedBusiness(){return `<section class="card"><div class="card-head"><h2>${T('Saved work')}</h2></div>${S.business.map(b=>`<article class="submission"><div class="card-head"><h3>${escape(b.title)}</h3><span class="badge">${escape(b.kind)}</span></div><p>${escape(b.details)}</p><p class="small muted">${escape(name(person(b.ownerId)))} · ${fmt(b.createdAt)} ${b.scheduledAt?' · '+fmt(b.scheduledAt)+' '+time(b.scheduledAt):''}</p><div class="notice warn" style="margin:12px 0 0">${escape(b.status)}</div></article>`).join('')||empty('No records yet')}</section>`;}
function reports(){return heading(T('Reports'),lang==='th'?'รายงานที่คงไว้จากแผน พร้อมสถานะข้อมูลจริง':'All reporting capabilities from the plan, with honest source status.')+`<div class="actions" style="margin-bottom:20px">${btn('Weekly summary','weekly',`data-id="${S.people.find(p=>p.id!=='mgr')?.id}"`)}${btn('Import data','import','','primary')}</div><div class="notice">${lang==='th'?'รายงาน 24 กลุ่ม คงระบบต้นทางไว้ นำเข้า CSV ที่มี source_id,date,value,unit แล้วตรวจสอบกระทบยอดก่อนใช้งาน':'24 report groups retain their original source systems. Import CSV with source_id,date,value,unit; reconciliation is required before figures are relied on.'}</div><div class="report-list">${S.reportDefinitions.map((r,i)=>{const imp=S.imports.find(x=>x.report===r);return `<article class="report-item">${I(i<12?'reports':'review')}<div style="flex:1;min-width:0"><h3>${escape(r)}</h3><p>${imp?`${imp.rows.length} imported rows · ${escape(imp.status)}`:T('Awaiting connection')}</p></div>${btn('Open','report',`data-id="${escape(r)}"`,'quiet')}</article>`;}).join('')}</div>`;}
function myTeam(){const me=S.actor,manager=person(me.managerId);return heading(T('My Team'),lang==='th'?'หัวหน้างานและข้อมูลติดต่อทีมของคุณ':'Your supervisor and your shared working context.')+`<section class="card"><h2>${T('Supervisor')}</h2><div class="row"><div class="person-main">${avatar(manager)}<div><h3>${escape(name(manager))}</h3><p class="small muted">${escape(manager?.role||'')}</p></div></div>${btn('Ask for help','help-general')}</div><p class="small muted">${lang==='th'?'สิทธิ์นี้แสดงข้อมูลงานของคุณเท่านั้น ผู้จัดการที่ได้รับอนุญาตจะเห็นงานของทีม':'This view shows your own work records. Authorised managers can see their teams.'}</p></section>`+reflectionHistory(me.id);}
function render(){
 if(!S)return;
 const teamView=viewKey()==='team'||!canManage(),valid=teamView?['Today','My Tools','Schedule','My Team']:['Overview','Park','Team','Business','Reports'];
 if(!valid.includes(section))section=valid[0];
 document.documentElement.lang=lang;document.documentElement.dataset.aquaverseView=teamView?'team':'management';document.title=section+' — ORBIT Aquaverse 11';
 const views={Today:today,Overview:overview,Team:team,Park:park,Business:business,Reports:reports,'My Tools':myTools,Schedule:()=>schedule(false),'My Team':myTeam};
 const enhanced=experience?.render?.(section);$('#app').innerHTML=shell(enhanced??views[section]());$('#app').inert=!!modal;updateSync();experience?.hydrate?.();
}
function safeLink(s){
 const value=typeof s==='string'?s.trim():'';
 if(/^https?:\/\//i.test(value)){try{return escape(new URL(value).href);}catch{return '#';}}
 if(value.startsWith('/guide/'))return escape(new URL('../guide.html'+(value==='/guide/video-openings'?'?topic=marketing':''),import.meta.url).href);
 const local=value.match(/^(?:(?:\.\.?\/)|\/)?guide\.html([?#].*)?$/);
 return local?escape(new URL('../guide.html'+(local[1]||''),import.meta.url).href):'#';
}
function field(label,name,value='',type='text',extra=''){return `<div><label for="f-${name}">${escape(T(label))}</label>${type==='textarea'?`<textarea id="f-${name}" name="${name}" ${extra}>${escape(value)}</textarea>`:`<input id="f-${name}" name="${name}" type="${type}" value="${escape(value)}" ${extra}>`}</div>`;}
function select(label,n,options,value='',extra=''){return `<div><label for="f-${n}">${escape(T(label))}</label><select id="f-${n}" name="${n}" ${extra}>${options.map(([v,l])=>`<option value="${escape(v)}" ${v===value?'selected':''}>${escape(l)}</option>`).join('')}</select></div>`;}
function openModal(titleText,body,footer='',wide=false){
 if(!modal){modalReturnFocus=document.activeElement;modalPreviousOverflow=document.body.style.overflow;}
 document.querySelectorAll('#modal-root video,#modal-root audio').forEach(n=>n.pause());
 modal={title:titleText};$('#modal-root').innerHTML=`<div class="overlay"><section class="dialog ${wide?'wide':''}" role="dialog" aria-modal="true" aria-label="${escape(titleText)}" tabindex="-1"><header class="modal-head"><div><p class="eyebrow">ORBIT ${viewKey()==='team'?'TEAM':'AQUAVERSE'}</p><h2>${escape(titleText)}</h2></div><button type="button" class="iconbtn" data-action="close" aria-label="${T('Close')}">${I('close')}</button></header><div class="modal-body">${body}</div>${footer?`<footer class="modal-foot">${footer}</footer>`:''}</section></div>`;document.body.style.overflow='hidden';$('#app').inert=true;$('.modal-head button').focus();
}
function closeModal(){
 clearTimeout(draftTimer);document.querySelectorAll('#modal-root video,#modal-root audio').forEach(n=>n.pause());$('#modal-root').innerHTML='';modal=null;$('#app').inert=false;document.body.style.overflow=modalPreviousOverflow;
 const target=modalReturnFocus?.isConnected?modalReturnFocus:$('#content');modalReturnFocus=null;target?.focus({preventScroll:true});
}
function errorIn(form,e){const el=form?.querySelector('[data-error]')||$('.modal-body [data-error]');if(el){el.textContent=e.message;el.focus?.();}else toast(e.message);}
function formShell(id,content,extras=''){return `<form id="${id}" class="form" ${extras}>${content}<p role="alert" data-error class="error-inline" tabindex="-1"></p></form>`;}
function uploadFields(ids=[]){return `<div><label for="evidence-file">${T('Attachments')}</label><input id="evidence-file" type="file" data-upload multiple accept="image/jpeg,image/png,image/webp,application/pdf,text/plain,text/csv,video/mp4"><div class="fieldhint">JPG, PNG, WebP, PDF, TXT, CSV, MP4 · 5 MB each · maximum 8 files</div><div data-files>${ids.map(id=>{const f=S.files.find(f=>f.id===id);return f?`<div class="draft-file" data-file-id="${id}">${escape(f.name)}</div>`:'';}).join('')}</div></div>`;}
function fileLinks(ids){return (ids||[]).map(id=>{const f=S.files.find(x=>x.id===id);return f?`<button class="text-button" data-action="file" data-id="${f.id}">${escape(f.name)}</button>`:'';}).join('<br>');}
function formFiles(form){return [...form.querySelectorAll('[data-file-id]')].map(n=>n.dataset.fileId);}
function taskModal(id){const t=S.tasks.find(t=>t.id===id);if(!t)return toast('Task unavailable');const me=t.employeeId===S.actor.id,manager=canManage()&&!me;const subs=S.submissions.filter(s=>s.taskId===id),reviews=S.reviews.filter(r=>r.taskId===id),help=S.help.filter(h=>h.taskId===id);const wk=S.goals.find(g=>g.id===t.goalId);
 const content=`<div class="task-tags">${status(t)}${t.safety?`<span class="badge red">${T('Required check')}</span>`:''}<span class="badge">${escape(name(person(t.employeeId)))}</span></div><p class="small muted">${T('Due')}: ${fmt(t.due)} ${time(t.due)} · ${escape(t.location||S.shifts.find(s=>s.id===t.shiftId)?.location||'')}</p>${wk?`<div class="notice" style="margin-top:15px"><strong>${T('Weekly goal')}:</strong> ${escape(title(wk))}</div>`:''}<h3>${T('Done means')}</h3><p class="prose">${escape(t.done)}</p>${t.learning?`<div class="learning-box" style="margin-top:18px"><p class="eyebrow">${T('What should I learn?')}</p><h3 style="margin:0">${escape(lang==='th'&&t.learningTh?t.learningTh:t.learning)}</h3><p>${T('Apply')}: ${escape(t.apply||'Use it in this task.')}</p>${t.resource?`<a href="${safeLink(t.resource)}" target="_blank" rel="noopener">${T('Open guide')}</a>`:''}</div>`:''}${t.safety?`<div class="safety-lock">${lang==='th'?'ต้องกรอกรายการตรวจให้ครบ การรับงานไม่เปลี่ยนสถานะความปลอดภัยของอุปกรณ์':'Complete every required check. Acceptance of work does not change the asset’s safety status or authorise reopening.'}</div>`:''}${t.checklist.length?`<h3>${T('Checklist')}</h3>${t.checklist.map((c,i)=>`<label class="check"><input type="checkbox" data-task-check="${id}" data-index="${i}" ${(t.checked||[]).includes(i)?'checked':''} ${!me||['submitted','accepted'].includes(t.status)?'disabled':''}>${escape(c)}</label>`).join('')}`:''}${fileLinks(t.attachments)}${subs.length?`<h3>${T('Submitted work')}</h3>${subs.map(s=>`<article class="submission"><p>${escape(s.note)}</p>${s.links.map(l=>`<a href="${safeLink(l)}" target="_blank" rel="noopener">${escape(l)}</a>`).join('')}${fileLinks(s.attachments)}<p class="small muted">${fmt(s.createdAt)} ${time(s.createdAt)}</p>${reviews.filter(r=>r.submissionId===s.id).map(r=>`<div class="learning-summary"><strong>${T(r.decision==='accept'?'Accepted':'Return for changes')}</strong><br>${escape(r.note||'Work accepted.')}<p class="small muted">${escape(name(person(r.reviewerId)))} · ${fmt(r.at)}</p></div>`).join('')}</article>`).join('')}`:''}${help.length?`<h3>${T('Help requests')}</h3>${help.map(h=>`<article class="submission"><span class="badge ${h.status==='open'?'orange':'green'}">${escape(h.status)}</span><p style="margin-top:10px">${escape(h.message)}</p>${h.replies.map(r=>`<div class="help-thread"><strong>${escape(name(person(r.by)))}</strong><p>${escape(r.message)}</p></div>`).join('')}${manager?`<div class="actions" style="margin-top:14px">${btn('Reply','help-reply',`data-id="${h.id}"`)}</div>`:''}</article>`).join('')}`:''}<details style="margin-top:22px"><summary>${T('History')}</summary><div class="timeline">${t.history.map(h=>`<div class="timeline-item"><strong class="small">${escape(h.action)}</strong><p>${fmt(h.at)} ${time(h.at)} · ${escape(name(person(h.actorId)))}${h.previous?'<br>Previous owner: '+escape(name(person(h.previous.employeeId)))+' · '+fmt(h.previous.due):''}</p></div>`).join('')||T('No records yet')}</div></details><p role="alert" data-error class="error-inline"></p>`;
 const buttons=(me&&['todo','returned'].includes(t.status)?btn('Start','start',`data-id="${id}"`,'teal'):'')+(me&&!['accepted','submitted'].includes(t.status)?btn('Submit work','submit-work',`data-id="${id}"`,'primary'):'')+(me?btn('Ask for help','help',`data-id="${id}"`):'')+(manager&&t.status==='submitted'?btn('Review','review',`data-id="${id}"`,'primary'):'')+(manager&&!['accepted','submitted'].includes(t.status)?btn('Carry forward','carry',`data-id="${id}"`):'');openModal(title(t),content,buttons||btn('Close','close'));modal.taskId=id;
}
function updateAssignmentLocation(form,shift){
 const input=form.elements.location;if(!input||!shift)return;
 const automatic=input.dataset.autoLocation!==undefined&&input.value===input.dataset.autoLocation;
 if(input.value.trim()&&!automatic)return;
 input.value=shift.location||'';input.dataset.autoLocation=input.value;
}
function assignModal(prefill={}){
 const targets=S.people.filter(p=>p.level!=='manager'&&(isManager()||p.department===S.actor.department)),chosen=targets.find(p=>p.id===prefill.employeeId)||targets[0],sh=activeShift(chosen?.id);
 const sourceLocation=String(prefill.location??'').trim();
 const options=targets.map(p=>[p.id,`${name(p)} — ${T(p.department)}`]);for(const dept of new Set(targets.map(p=>p.department)))options.push(['team:'+dept,T('Team')+': '+T(dept)]);
 const core=select('Who','employeeId',options,chosen?.id,'required')+field('What','title',prefill.title||'','text','required maxlength="200"')+field('When','due',localTime(sh?.end||new Date()),'datetime-local','required')+field('Done means','done',prefill.done||'','textarea','required maxlength="1000"');
 const more=field('Daily goal','dailyGoal',prefill.dailyGoal||'','text','maxlength="300"')+select('Shift','shiftId',S.shifts.filter(s=>s.employeeId===chosen?.id).map(s=>[s.id,`${s.workDate} ${time(s.start)}–${time(s.end)}`]),sh?.id)+select('Weekly goal','goalId',[['','—'],...S.goals.filter(g=>g.ownerId===chosen?.id).map(g=>[g.id,g.title])],prefill.goalId||'')+field('Learning focus','learning',prefill.learning||'')+field('Apply','apply',prefill.apply||'')+field('Learning resource','resource',prefill.resource||'','text','placeholder="https://… or guide.html?topic=marketing"')+field('Checklist','checklist',(prefill.checklist||[]).join('\n'),'textarea','placeholder="One check per line"')+`<div class="form-row">${field('Location','location',sourceLocation||sh?.location||'')}${select('Asset','assetId',[['','—'],...S.assets.map(a=>[a.id,a.id+' — '+a.name])],prefill.assetId||'')}</div><div class="form-row">${select('Priority','priority',[['normal',T('Normal')],['high',T('High priority')],['urgent',T('Urgent')]],'normal')}${select('Reviewer','reviewerId',S.people.filter(p=>['manager','supervisor'].includes(p.level)).map(p=>[p.id,name(p)]),'mgr')}</div>`+select('Repeat schedule','repeat',[['',T('No repeat')],['daily',T('Daily')],['weekly',T('Weekly')]])+`<p class="fieldhint">${lang==='th'?'งานซ้ำต้องยืนยันและมีกะรองรับก่อนสร้าง':'Recurring tasks require a shift and manager confirmation. Repeated confirmation does not duplicate tasks.'}</p><label class="check"><input name="safety" type="checkbox" ${prefill.safety?'checked':''}>${T('Required safety checklist')}</label>`+uploadFields();
 openModal(T('Assign work'),formShell('assign-form',select('Use template','templateId',[['',T('No template')],...S.templates.map(t=>[t.id,t.title])],prefill.templateId||'')+core+`<details ${prefill.learning?'open':''}><summary>${T('More details')}</summary><div class="form">${more}</div></details>`),`${btn('Cancel','close')}<button class="btn primary" type="submit" form="assign-form">${T('Assign work')}</button>`);
 const locationInput=$('#assign-form').elements.location;if(locationInput&&!sourceLocation)locationInput.dataset.autoLocation=locationInput.value;
 if(prefill.sourceKey)$('#assign-form').dataset.sourceKey=prefill.sourceKey;if(prefill.related)$('#assign-form').dataset.related=JSON.stringify(prefill.related);
}
function submitModal(id){const t=S.tasks.find(t=>t.id===id),cached=JSON.parse(localStorage.getItem('orbit-work-'+actorId+'-'+id)||'{}');openModal(T('Submit work'),`<p class="prose" style="margin-bottom:20px"><strong>${escape(title(t))}</strong><br>${T('Done means')}: ${escape(t.done)}</p>`+formShell('work-form',field('Completed result','note',cached.note||'','textarea','required maxlength="4000"')+field('Links','links',cached.links||'','textarea','placeholder="https://… (one per line)"')+uploadFields(cached.attachments||[]),`data-task="${id}" data-revision="${t.revision}"`),`<span class="draft-indicator" id="draft-label">${T('Saved drafts')}</span>${btn('Cancel','close')}<button type="submit" form="work-form" class="btn primary">${T('Submit work')}</button>`);}
function helpModal(id){const t=S.tasks.find(t=>t.id===id);openModal(T('Ask for help'),formShell('help-form',`<h3>${escape(title(t))}</h3>`+field('What do you need help with?','message','','textarea','required'),`data-task="${id}"`),`<button class="btn primary" type="submit" form="help-form">${T('Ask for help')}</button>`);}
function finishModal(){const sh=activeShift();if(!sh)return toast(T('No upcoming shift'));const existing=S.reflections.find(r=>r.shiftId===sh.id&&r.employeeId===S.actor.id);if(existing)return reflectionModal(existing.id);const tasks=ownWork().filter(t=>t.shiftId===sh.id),learning=tasks.some(t=>t.learning),key='orbit-reflection-'+actorId+'-'+sh.id;let draft=S.drafts.find(d=>d.shiftId===sh.id)||{};try{const local=JSON.parse(localStorage.getItem(key));if(local&&(!draft.updatedAt||local.updatedAt>draft.updatedAt))draft=local;}catch{}
 const inner=`<div class="notice"><strong>${T('Working shift')}:</strong> ${fmt(sh.start)} ${time(sh.start)} – ${fmt(sh.end)} ${time(sh.end)}<br>${T('Check your completed, submitted and unfinished work below.')}</div><ul class="list-clean">${tasks.map(t=>`<li>${status(t)} &nbsp; ${escape(title(t))}</li>`).join('')}</ul><p class="small muted">${lang==='th'?'สรุปงานไม่เปลี่ยนสถานะงาน ไม่อนุมัติงาน และไม่ลงเวลาออก':'This update leaves task status, approvals and clock-out unchanged.'}</p>`+field('What did you achieve today?','achievements',draft.achievements||'','textarea','required maxlength="3000"')+field('What did you learn?','learning',draft.learning||'','textarea','maxlength="2000"')+(!learning?`<label class="check"><input type="checkbox" name="noLearning" ${draft.noLearning?'checked':''}>${T('No new learning today')}</label>`:'')+field('How did it help, or how will you use it?','application',draft.application||'','textarea','maxlength="2000"')+field('What do you need help with?','support',draft.support||'','textarea','maxlength="2000"')+`<details><summary>${T('Attachments')} / ${T('Links')}</summary><div class="form">${uploadFields(draft.attachments||[])}${field('Links','links',(draft.links||[]).join('\n'),'textarea')}</div></details>`;
 openModal(T('End-of-shift update'),formShell('reflection-form',inner,`data-shift="${sh.id}"`),`<span class="draft-indicator" id="draft-label">${T('Draft saved on device')}</span>${btn('Save draft','save-draft')}<button type="submit" form="reflection-form" class="btn primary">${T('Submit update')}</button>`);modal.draftKey=key;
}
function reflectionModal(id){const r=S.reflections.find(r=>r.id===id);if(!r)return;openModal(T('End-of-shift update'),`<p class="small muted">${escape(name(person(r.employeeId)))} · ${escape(r.workDate)} · ${T('Submitted')}</p>${[['What did you achieve today?',r.achievements],['What did you learn?',r.noLearning?T('No new learning today'):r.learning],['How did it help, or how will you use it?',r.application],['What do you need help with?',r.support]].filter(([,v])=>v).map(([l,v])=>`<h3>${T(l)}</h3><p class="prose" style="white-space:pre-wrap">${escape(v)}</p>`).join('')}${fileLinks(r.attachments)}${(r.links||[]).map(l=>`<a href="${safeLink(l)}" target="_blank" rel="noopener">${escape(l)}</a>`).join('<br>')}<h3>${T('Source records')}</h3><ul class="list-clean">${(r.taskSnapshot||[]).map(t=>`<li>${escape(t.title)} · ${T(t.status)}</li>`).join('')||'<li>Previous shift sample update</li>'}</ul>`,btn('Close','close'));}
function personModal(id){const p=person(id);if(!p)return;const tasks=priorities(work(id));openModal(name(p),`<div class="person-main">${avatar(p)}<div><h3>${escape(lang==='th'?p.roleTh:p.role)}</h3><p class="muted small">${escape(T(p.department))}</p></div></div><h3>${T('All work')}</h3><div class="task-list">${tasks.map(taskCard).join('')||empty('No tasks in this view')}</div><h3>${T('Submitted work')}</h3>${S.submissions.filter(x=>tasks.some(t=>t.id===x.taskId)).map(x=>`<article class="submission"><strong class="small">${escape(title(tasks.find(t=>t.id===x.taskId)))}</strong><p>${escape(x.note)}</p>${fileLinks(x.attachments)}${S.reviews.filter(r=>r.submissionId===x.id).map(r=>`<div class="learning-summary"><strong>${T('Manager feedback')}</strong><p>${escape(r.note||T('Accepted'))}</p></div>`).join('')}</article>`).join('')||empty('No records yet')}<h3>${T('Learning & updates')}</h3>${reflectionHistory(id)}`,`${canManage()?btn('Assign work','assign',`data-employee="${id}"`,'primary'):''}${btn('Weekly summary','weekly',`data-id="${id}"`)}`,true);}
function weeklyModal(id,from,to){const p=person(id);if(!p)return;const now=date(),start=from||new Date(Date.now()-6*86400000).toISOString().slice(0,10),end=to||now,inRange=d=>d>=start&&d<=end;const tasks=work(id).filter(t=>inRange(new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Bangkok',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date(t.due)))),refs=S.reflections.filter(r=>r.employeeId===id&&inRange(r.workDate)),help=S.help.filter(h=>h.employeeId===id&&h.status==='open');
openModal(T('Weekly summary')+' · '+name(p),`<div class="week-picker"><input type="date" id="week-from" aria-label="From date" value="${start}"><input type="date" id="week-to" aria-label="To date" value="${end}">${btn('View','weekly-filter',`data-id="${id}"`)}</div><p class="fieldhint">${T('Summary based on saved records')} · ${T('Tasks')}: ${tasks.length}; ${T('Reflections')}: ${refs.length}</p><h3>${T('Actual accepted work')}</h3><ul class="list-clean">${tasks.filter(completed).map(t=>`<li>${escape(title(t))} <small class="muted">${escape(t.id)}</small></li>`).join('')||'<li>'+T('No records yet')+'</li>'}</ul><h3>${T('Applied learning')}</h3>${refs.filter(r=>r.learning&&!r.noLearning).map(r=>`<article class="submission"><p><strong>${escape(r.workDate)}</strong> · ${escape(r.learning)}</p><p class="muted">${escape(r.application)}</p></article>`).join('')||empty('No records yet')}<h3>${T('Unfinished')}</h3><ul class="list-clean">${tasks.filter(t=>!completed(t)).map(t=>`<li>${escape(title(t))} · ${T(t.status)} · ${fmt(t.due)} ${time(t.due)}</li>`).join('')||'<li>'+T('No records yet')+'</li>'}</ul><h3>${T('Support needed')}</h3><ul class="list-clean">${[...help.map(h=>h.message),...refs.map(r=>r.support).filter(Boolean)].map(t=>`<li>${escape(t)}</li>`).join('')||'<li>'+T('No help requests')+'</li>'}</ul><details><summary>${T('Source records')}</summary>${refs.map(r=>`<p class="small">${escape(r.id)} · ${escape(r.workDate)} · ${escape(r.achievements)}</p>`).join('')}</details>`,btn('Close','close'),true);}
function reviewModal(id){const t=S.tasks.find(t=>t.id===id),sub=S.submissions.find(s=>s.id===t.latestSubmissionId);openModal(T('Review'),`<h3>${escape(title(t))}</h3><div class="submission"><p>${escape(sub?.note)}</p>${fileLinks(sub?.attachments)}${(sub?.links||[]).map(l=>`<a href="${safeLink(l)}" target="_blank" rel="noopener">${escape(l)}</a>`).join('')}</div>${t.safety?`<div class="safety-lock">${lang==='th'?'การรับงานไม่เปลี่ยนสถานะอุปกรณ์ ยังต้องได้รับการอนุญาตด้านความปลอดภัยต่างหาก':'Accepting this work keeps equipment on hold. Operational safety release is separate.'}</div>`:''}`+formShell('review-form',select('Review','decision',[['accept',T('Accept work')],['return',T('Return for changes')]])+field('Feedback','note','','textarea','placeholder="For returned work, explain exactly what needs changing."'),`data-task="${id}" data-revision="${t.revision}"`),`<button type="submit" form="review-form" class="btn primary">${T('Save changes')}</button>`);}
function goalModal(){openModal(T('Set weekly goal'),formShell('goal-form',select('Who','employeeId',S.people.filter(p=>p.level!=='manager').map(p=>[p.id,name(p)]))+field('Weekly goal','title','','textarea','required maxlength="200"')+field('Week','week',date(),'date','required')),`<button class="btn primary" type="submit" form="goal-form">${T('Create weekly goal')}</button>`);}
function shiftModal(){openModal(T('Add shift'),formShell('shift-form',select('Employee','employeeId',S.people.filter(p=>p.id!=='mgr').map(p=>[p.id,name(p)]))+field('Start time','start',date()+'T09:00','datetime-local','required')+field('End time','end',date()+'T18:00','datetime-local','required')+field('Location','location','','text','required')),`<button class="btn primary" type="submit" form="shift-form">${T('Add to schedule')}</button>`);}
function carryModal(id){const t=S.tasks.find(t=>t.id===id),ps=S.people.filter(p=>p.level!=='manager');openModal(T('Confirm owner and deadline'),formShell('carry-form',`<p class="notice">${escape(title(t))}<br>${lang==='th'?'คงรหัสงานและประวัติเดิมไว้':'The original task ID and its complete history are preserved.'}</p>`+select('New owner','employeeId',ps.map(p=>[p.id,name(p)]),t.employeeId)+select('Shift','shiftId',S.shifts.filter(s=>s.employeeId===t.employeeId).map(s=>[s.id,s.workDate+' '+time(s.start)]),t.shiftId)+field('New deadline','due',localTime(t.due),'datetime-local','required')+`<label class="check"><input name="confirm" type="checkbox" required>${T('Confirm owner and deadline')}</label>`,`data-task="${id}" data-revision="${t.revision}"`),`<button type="submit" form="carry-form" class="btn primary">${T('Confirm carry forward')}</button>`);}
function issueModal(){openModal(T('Report an Issue'),formShell('issue-form',field('Issue','title','','text','required maxlength="200"')+field('Location','location',activeShift()?.location||'','text','required')+field('What happened?','description','','textarea','required')+select('Priority','priority',[['normal',T('Normal')],['urgent',T('Urgent')]])+`<label class="check"><input type="checkbox" name="restricted">${T('Restricted incident')}</label><p class="fieldhint">${lang==='th'?'เหตุฉุกเฉิน ให้ใช้ขั้นตอนแจ้งเหตุของสวนทันที ผู้รายงานและผู้จัดการที่ได้รับอนุญาตเท่านั้นที่อ่านบันทึกนี้ได้':'For an emergency, use the park’s immediate incident procedure. Only the reporter and authorised park managers can read this record.'}</p>`),`<button class="btn primary" type="submit" form="issue-form">${T('Report issue')}</button>`);}
function assistantModal(){const tasks=S.tasks.filter(t=>!completed(t)),open=S.help.filter(h=>h.status==='open');openModal(T('Ask ORBIT'),`<div class="notice warn">${lang==='th'?'ยังไม่เชื่อมต่อโมเดล AI ส่วนตัว ข้อมูลด้านล่างสรุปจากบันทึกจริง ไม่ได้สร้างโดย AI':'Private AI is not connected. The summary below is calculated directly from your saved records.'}</div><h3>${T('What should I do?')}</h3><ul class="list-clean">${priorities(tasks).slice(0,5).map(t=>`<li><button class="text-button" data-action="task" data-id="${t.id}">${escape(title(t))}</button> · ${T(t.status)} · ${time(t.due)}</li>`).join('')||'<li>'+T('No records yet')+'</li>'}</ul><h3>${T('What should I learn?')}</h3><ul class="list-clean">${tasks.filter(t=>t.learning).map(t=>`<li>${escape(t.learning)}<br><small>${escape(t.id)}</small></li>`).join('')||'<li>'+T('No learning assigned')+'</li>'}</ul><h3>${T('Support needed')}</h3><p class="prose">${open.length} ${T('Help requests')}</p>${canManage()?`<h3>${T('Draft task suggestions')}</h3><p class="small muted">${lang==='th'?'ใช้ตัวช่วยแยกเป้าหมายเป็นร่างงาน ผู้จัดการต้องตรวจและมอบหมายเอง':'Use the rule-based drafting helper to turn a goal into a proposed task. Review before assigning.'}</p>`+formShell('suggest-form',field('Weekly goal','goal','','textarea','required'))+`<button type="submit" form="suggest-form" class="btn primary" style="margin-top:14px">${T('Generate draft')}</button>`:''}`,btn('Close','close'));}
function toolModal(id){if(id==='forms')return issueModal();if(id==='maintenance'||id==='inspection'){if(canManage()){closeModal();go('Park');tab='Operations';render();}else{closeModal();go('Today');}return;}const tool=tools.find(t=>t[0]===id);if(!tool)return;openModal(lang==='th'?tool[2]:tool[1],`<div class="notice">${lang==='th'?'เครื่องมือบันทึกร่าง ไม่ได้เชื่อมต่อการเผยแพร่ ส่งอีเมล ออกใบแจ้งหนี้ หรือระบบ CRM ภายนอก':'Save a working draft here. Publishing, email delivery, invoicing and external CRM connections are not configured.'}</div>`+formShell('tool-form',field('Title','title','','text','required maxlength="200"')+field(id==='caption'?'Caption / opening ideas':id==='sales'?'Lead, quote items and next action':'Details','details','','textarea','required maxlength="6000"')+field('Schedule','scheduledAt','','datetime-local'),`data-kind="${id}"`),`<button class="btn primary" type="submit" form="tool-form">${T('Save draft')}</button>`);}
function reportModal(id){const imp=S.imports.find(i=>i.report===id);openModal(id,imp?`<div class="notice warn">${escape(imp.status)} · ${fmt(imp.createdAt)}. Imported values are unverified.</div><div class="table-wrap"><table class="team-table"><thead><tr><th>source_id</th><th>Date</th><th>Value</th><th>Unit</th></tr></thead><tbody>${imp.rows.slice(0,100).map(r=>`<tr><td>${escape(r.source_id)}</td><td>${r.date}</td><td>${r.value}</td><td>${escape(r.unit)}</td></tr>`).join('')}</tbody></table></div><p class="fieldhint">Showing up to 100 of ${imp.rows.length} rows. Reconcile against the original source before using this report.</p>`:`<div class="notice warn">${T('Awaiting connection')}</div><p class="prose">${lang==='th'?'ยังไม่มีข้อมูลที่ผ่านการตรวจสอบ ไม่แสดงตัวเลขสมมติเป็นผลจริง ใช้การนำเข้าข้อมูลและตรวจสอบกับระบบต้นทาง':'No verified data is available. Import a source export and reconcile it against the original system. ORBIT does not substitute sample figures for live results.'}</p>`,btn('Manual import','import',`data-report="${escape(id)}"`,'primary'));}
function importModal(report){openModal(T('Import data'),`<div class="notice">CSV headers: <strong>source_id,date,value,unit</strong>. Up to 500 rows. Source IDs must be unique within the export. Re-importing a report replaces its current imported batch; audit history retains the operation.</div>`+formShell('import-form',select('Report','report',S.reportDefinitions.map(r=>[r,r]),report||S.reportDefinitions[0])+`<div><label for="csv-file">CSV</label><input type="file" id="csv-file" name="csv" accept=".csv,text/csv" required></div>`),`<button class="btn primary" type="submit" form="import-form">${T('Import data')}</button>`);}
function previewRoles(){
 const people=S.demoPeople||S.people,departments=[...new Set(people.map(p=>p.department))];
 openModal(T(viewKey()==='team'?'Choose a sample employee':'Choose a demo role'),`<p class="prose">${T('Preview a role using fictional records.')}</p><div class="aq-role-current">${avatar(S.actor)}<div><strong>${escape(name(S.actor))}</strong><p class="muted">${escape(S.actor.role)} · ${escape(T(S.actor.department))}</p></div></div><label for="actor-select">${T('Preview as')}</label><select id="actor-select" aria-label="${T('Preview as')}">${departments.map(d=>`<optgroup label="${escape(T(d))}">${people.filter(p=>p.department===d).map(p=>`<option value="${escape(p.id)}" ${p.id===S.actor.id?'selected':''}>${escape(name(p))} — ${escape(p.role)}</option>`).join('')}</optgroup>`).join('')}</select><p class="fieldhint">${lang==='th'?'การเลือกบทบาทนี้ใช้ดูตัวอย่างเท่านั้น ไม่ใช่การเข้าสู่ระบบจริง':'This selector previews fictional roles. It is not an employee sign-in.'}</p>`,btn('Close','close'));
}
function accountModal(){openModal(T('Account & connections'),`<div class="aq-role-current">${avatar(S.actor)}<div><strong>${escape(name(S.actor))}</strong><p class="muted">${escape(S.actor.role)} · ${escape(T(S.actor.department))}</p></div></div><div class="actions aq-account-links">${S.canDemo?btn('Preview role','preview-role'):''}<a class="btn" href="${new URL('../management.html',import.meta.url).href}">ORBIT Aquaverse</a><a class="btn" href="${new URL('../team.html',import.meta.url).href}">ORBIT Team</a><a class="btn" href="${new URL('../guide.html',import.meta.url).href}">${T('Open guide')}</a></div><p class="prose">${lang==='th'?'ทั้งสองหน้าจอใช้ข้อมูลตัวอย่างร่วมกันในเบราว์เซอร์นี้ การเปลี่ยนแปลงไม่ซิงก์ไปอุปกรณ์อื่น':'Both views share the same sample work in this browser. Changes do not sync to other devices.'}</p><h3>${T('Automation status')}</h3>${['Ticketing / POS / stock','Finance / payroll / CRM','Advertising / marketplaces','Meters / CCTV / private AI'].map(c=>`<div class="connector"><span class="small">${escape(c)}</span><span class="badge orange">${T('Awaiting connection')}</span></div>`).join('')}<details class="aq-account-details"><summary>${T('More details')}</summary><p class="prose">${lang==='th'?'ระบบหลังบ้านที่ยืนยันตัวตนได้เก็บแยกไว้ในซอร์ส ยังต้องกำหนดบัญชีและเชื่อมต่อระบบจริงก่อนใช้งาน':'The authenticated backend implementation remains in the repository. Employee accounts and live source connections require configuration before operational use.'}</p><a href="https://github.com/sascha-gerteis/orbit-aquaverse" target="_blank" rel="noopener">${lang==='th'?'ดูซอร์สโครงการ':'Project source'}</a></details>`,btn('Close','close'));}
function assetModal(id){const a=S.assets.find(a=>a.id===id);if(!a)return toast('Asset unavailable');openModal(a.name,`<p class="eyebrow">${escape(a.id)}</p><div class="safety-lock">${T('Safety status')}: <strong>${escape(T(a.status))}</strong></div><div class="prose"><p><strong>${T('Location')}:</strong> ${escape(a.location)}</p><p><strong>${T('Owner')}:</strong> ${escape(name(person(a.ownerId)))}</p><p>Model / serial: ${escape(a.model||'—')} / ${escape(a.serial||'—')}</p><p>Criticality: ${escape(a.criticality||'—')} · Warranty: ${escape(a.warranty||'—')}</p><p>Next service: ${escape(a.nextService||'—')} · ${escape(a.serviceInterval||'')}</p>${a.documents?`<p><a href="${safeLink(a.documents)}" target="_blank" rel="noopener">${T('Open guide')}</a></p>`:''}</div><h3>${T('Task history')}</h3><div class="task-list">${S.tasks.filter(t=>t.assetId===id).map(taskCard).join('')||empty('No records yet')}</div><h3>${T('History')}</h3>${(a.history||[]).map(h=>`<p class="small muted">${escape(h.action)} · ${fmt(h.at)} ${time(h.at)} · ${escape(name(person(h.actorId)))}</p>`).join('')||empty('No records yet')}`,`${canManage()||['Engineering','Engineering & Maintenance'].includes(S.actor.department)?btn('Edit asset','asset-edit',`data-id="${id}"`):''}${btn('QR label','asset-qr',`data-id="${id}"`)}${canManage()?btn('Assign work','assign',`data-asset="${id}"`,'primary'):btn('Report an Issue','issue')}`);}
function assetEdit(id){const a=S.assets.find(a=>a.id===id)||{};openModal(a.id?'Edit asset':'Register asset',formShell('asset-form',(!a.id?field('Asset ID','assetId','','text','required maxlength="100"'):'')+field('Asset name','name',a.name||'','text','required')+field('Location','location',a.location||'','text','required')+select('Owner','ownerId',S.people.map(p=>[p.id,name(p)]),a.ownerId||S.actor.id)+field('Next service date','nextService',a.nextService||date(),'date','required')+`<details><summary>${T('More details')}</summary><div class="form">${field('Model','model',a.model||'')}${field('Serial','serial',a.serial||'')}${select('Criticality','criticality',[['normal','Normal'],['high','High'],['critical','Critical']],a.criticality||'normal')}${field('Warranty','warranty',a.warranty||'')}${field('Service interval / approved OEM instructions','serviceInterval',a.serviceInterval||'')}${field('Manual / approved SOP link','documents',a.documents||'')}</div></details><div class="safety-lock">Asset details cannot release equipment. Safety status remains on hold until the separate qualified operational process.</div>`,`data-asset="${a.id||''}"`),`<button type="submit" form="asset-form" class="btn primary">${T('Save changes')}</button>`);}
function assetQR(id){const a=S.assets.find(a=>a.id===id),url=new URL('team.html',location.href).href+'?asset='+encodeURIComponent(id);const q=window.OrbitQRCode.QrCode.encodeText(url,window.OrbitQRCode.QrCode.Ecc.MEDIUM);let path='';for(let y=0;y<q.size;y++)for(let x=0;x<q.size;x++)if(q.getModule(x,y))path+=`M${x+4},${y+4}h1v1h-1z `;const svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${q.size+8} ${q.size+8}" width="240" height="240" role="img" aria-label="Asset QR ${escape(id)}"><rect width="100%" height="100%" fill="white"/><path d="${path}" fill="#142e38"/></svg>`;openModal('Asset QR label',`<div style="text-align:center">${svg}<h3>${escape(a.name)}</h3><p>${escape(id)}</p></div><p class="prose" style="margin-top:20px">Scan with your device camera to open this asset. Sign-in and role permissions still apply. Generate labels from the final hosted address.</p><a href="${escape(url)}">${escape(url)}</a>`,btn('Close','close'));}
function reflectionPayload(form){const d=Object.fromEntries(new FormData(form));return {...d,shiftId:form.dataset.shift,noLearning:!!d.noLearning,links:(d.links||'').split('\n').map(s=>s.trim()).filter(Boolean),attachments:formFiles(form)};}
async function saveReflection(form,remote=true){const p=reflectionPayload(form);p.updatedAt=new Date().toISOString();const key='orbit-reflection-'+actorId+'-'+p.shiftId;localStorage.setItem(key,JSON.stringify(p));const label=$('#draft-label');if(label)label.textContent=T('Draft saved on device');if(remote&&navigator.onLine&&!offline){try{await command('reflection.draft',p,false);if(label&&document.contains(label))label.textContent=T('Draft saved to ORBIT');}catch(e){if(label&&document.contains(label))label.textContent=e.status===409?'Draft kept on device — sync again':T('Draft saved on device');}}}
document.addEventListener('input',e=>{const f=e.target.closest('form');if(!f)return;if(f.id==='assign-form'&&e.target.name==='location')delete e.target.dataset.autoLocation;if(f.id==='reflection-form'){saveReflection(f,false);clearTimeout(draftTimer);draftTimer=setTimeout(()=>{if(document.contains(f))saveReflection(f);},1200);}if(f.id==='work-form'){const p=Object.fromEntries(new FormData(f));p.attachments=formFiles(f);localStorage.setItem('orbit-work-'+actorId+'-'+f.dataset.task,JSON.stringify(p));if($('#draft-label'))$('#draft-label').textContent=T('Draft saved on device');}});
document.addEventListener('change',async e=>{try{
 if(await experience?.handleChange?.(e.target,e))return;
 if(e.target.id==='actor-select'){actorId=e.target.value;localStorage.setItem('orbit-actor-'+(actorId==='mgr'?'management':'team'),actorId);S=null;closeModal();await refresh(false);if(S){const management=actorId==='mgr';history.pushState({},'',management?'management.html':'team.html');section=management?'Overview':'Today';tab='';render();}return;}
 if(e.target.matches('[data-task-check]')){const id=e.target.dataset.taskCheck,t=S.tasks.find(t=>t.id===id);const checked=$$('[data-task-check]').filter(n=>n.checked).map(n=>Number(n.dataset.index));await command('task.check',{id,revision:t.revision,checked},false);taskModal(id);render();return;}
 if(e.target.matches('[data-upload]')){const f=e.target.closest('form'),box=f.querySelector('[data-files]');for(const file of e.target.files){if(box.querySelectorAll('[data-file-id]').length>=8)throw Error('Maximum 8 attachments');if(file.size>5*1024*1024)throw Error('Maximum 5 MB per file');const data=new FormData();data.append('file',file);e.target.disabled=true;const r=await request('/api/upload',{method:'POST',body:data});S.files.push(r.file);box.insertAdjacentHTML('beforeend',`<div class="draft-file" data-file-id="${r.file.id}">${escape(r.file.name)}</div>`);}e.target.disabled=false;if(f.id==='reflection-form')await saveReflection(f);return;}
 if(e.target.name==='employeeId'&&['assign-form','carry-form'].includes(e.target.form?.id)){const f=e.target.form,id=e.target.value,sh=activeShift(id);const sel=f.elements.shiftId;sel.innerHTML=S.shifts.filter(s=>s.employeeId===id).map(s=>`<option value="${s.id}">${s.workDate} ${time(s.start)}–${time(s.end)}</option>`).join('');if(sh){sel.value=sh.id;f.elements.due.value=localTime(sh.end);updateAssignmentLocation(f,sh);}if(f.elements.goalId)f.elements.goalId.innerHTML='<option value="">—</option>'+S.goals.filter(g=>g.ownerId===id).map(g=>`<option value="${g.id}">${escape(g.title)}</option>`).join('');}
 if(e.target.name==='shiftId'&&e.target.form?.elements.due){const sh=S.shifts.find(s=>s.id===e.target.value);if(sh){e.target.form.elements.due.value=localTime(sh.end);updateAssignmentLocation(e.target.form,sh);}}
 if(e.target.name==='templateId'){const tpl=S.templates.find(t=>t.id===e.target.value),f=e.target.form;if(tpl){f.elements.title.value=tpl.title;f.elements.done.value=tpl.done;f.elements.learning.value=tpl.learning||'';f.elements.checklist.value=tpl.checklist.join('\n');f.elements.safety.checked=!!tpl.safety;if(tpl.assetId)f.elements.assetId.value=tpl.assetId;}}
 }catch(err){if(e.target.matches('[data-upload]'))e.target.disabled=false;errorIn(e.target.closest('form'),err);}});
document.addEventListener('click',async e=>{const b=e.target.closest('[data-action]');if(!b)return;e.stopPropagation();const a=b.dataset.action,id=b.dataset.id;try{
 if(await experience?.handleAction?.(b,e))return;
 if(a==='page-help')return experience?.openHelp?.();if(a==='preview-role')return previewRoles();
 if(a==='nav')return go(b.dataset.section);if(a==='tab'){tab=b.dataset.tab;render();return;}if(a==='all-work'){showAll=!showAll;render();return;}
 if(a==='close')return closeModal();if(a==='language'){lang=lang==='en'?'th':'en';localStorage.setItem('orbit-lang',lang);closeModal();render();return;}if(a==='reload')return refresh();
 if(a==='task')return taskModal(id);if(a==='person')return personModal(id);if(a==='start'){b.disabled=true;await command('task.start',{id,revision:S.tasks.find(t=>t.id===id).revision});if(modal)taskModal(id);toast(T('in_progress'));return;}
 if(a==='asset')return assetModal(id);if(a==='asset-edit')return assetEdit(id);if(a==='asset-qr')return assetQR(id);if(a==='assign')return assignModal({employeeId:b.dataset.employee,title:b.dataset.title,assetId:b.dataset.asset});if(a==='submit-work')return submitModal(id);if(a==='help')return helpModal(id);if(a==='finish')return finishModal();if(a==='reflection')return reflectionModal(id);if(a==='review')return reviewModal(id);if(a==='carry')return carryModal(id);if(a==='goal')return goalModal();if(a==='shift')return shiftModal();if(a==='weekly')return weeklyModal(id);if(a==='weekly-filter')return weeklyModal(id,$('#week-from').value,$('#week-to').value);if(a==='issue')return issueModal();if(a==='assistant')return assistantModal();if(a==='account')return accountModal();if(a==='tool')return toolModal(id);if(a==='import')return importModal(b.dataset.report);if(a==='report')return reportModal(id);
 if(a==='help-general'){const t=ownWork().find(t=>!completed(t))||ownWork()[0];return t?helpModal(t.id):issueModal();}
 if(a==='save-draft'){await saveReflection($('#reflection-form'));toast(T(offline||!navigator.onLine?'Draft saved on device':'Draft saved to ORBIT'));return;}
 if(a==='help-reply'){const h=S.help.find(h=>h.id===id);return openModal(T('Reply'),formShell('reply-form',`<div class="notice">${escape(h.message)}</div>`+field('Your reply','message','','textarea','required')+`<label class="check"><input type="checkbox" name="resolve">${T('Resolve')}</label>`,`data-id="${id}"`),`<button type="submit" form="reply-form" class="btn primary">${T('Reply')}</button>`);}
 if(a==='notifications'){openModal(T('Notifications'),S.notifications.slice().reverse().map(n=>`<article class="notification"><strong class="small">${escape(n.title)}</strong><p>${fmt(n.at)} ${time(n.at)}</p>${n.taskId?btn('View task','task',`data-id="${n.taskId}"`,'quiet'):''}</article>`).join('')||empty('No new notifications'),btn('Mark all read','read-notifications'));return;}
 if(a==='read-notifications'){await command('notification.read',{});closeModal();return;}
 if(a==='file'){const blob=await demoFile(id),f=S.files.find(f=>f.id===id),link=document.createElement('a');link.href=URL.createObjectURL(blob);link.download=f.name;link.click();setTimeout(()=>URL.revokeObjectURL(link.href),3000);return;}
 if(a==='recurring'){return openModal('Confirm recurring work',`<p class="prose">${lang==='th'?'สร้างเฉพาะงานซ้ำครั้งถัดไปที่มีกะรองรับ พร้อมแจ้งเจ้าของงาน ยืนยันอีกครั้งไม่สร้างงานซ้ำ':'Create the next daily or weekly instance only where an employee already has an assigned shift. Every generated task retains its source ID to prevent duplicates.'}</p><p data-error role="alert" class="error-inline"></p>`,btn('Confirm','confirm-recurring','','primary'));}
 if(a==='confirm-recurring'){const result=await command('recurrence.generate');closeModal();toast(result.count+' recurring tasks created');return;}
 }catch(err){b.disabled=false;errorIn(b.closest('form'),err);}});
document.addEventListener('submit',async e=>{e.preventDefault();const form=e.target,d=Object.fromEntries(new FormData(form)),submit=$(`[type="submit"][form="${form.id}"]`);if(submit)submit.disabled=true;try{
 if(await experience?.handleSubmit?.(form,e))return;
 let result;
 if(form.id==='assign-form'){const team=d.employeeId.startsWith('team:')?d.employeeId.slice(5):null;result=await command('task.assign',{...d,team,employeeId:team?undefined:d.employeeId,due:parseTime(d.due),checklist:d.checklist.split('\n').map(s=>s.trim()).filter(Boolean),safety:!!d.safety,attachments:formFiles(form),sourceKey:form.dataset.sourceKey,related:form.dataset.related?JSON.parse(form.dataset.related):null});closeModal();toast(T('Assign work')+' · '+result.tasks.length);return;}
 if(form.id==='work-form'){await command('task.submit',{id:form.dataset.task,revision:Number(form.dataset.revision),note:d.note,links:d.links.split('\n').map(l=>l.trim()).filter(Boolean),attachments:formFiles(form)});localStorage.removeItem('orbit-work-'+actorId+'-'+form.dataset.task);closeModal();toast(T('Work submitted'));return;}
 if(form.id==='help-form'){await command('help.create',{id:form.dataset.task,message:d.message});closeModal();toast(T('Help requests'));return;}
 if(form.id==='reply-form'){await command('help.reply',{id:form.dataset.id,message:d.message,resolve:!!d.resolve});closeModal();toast(T('Reply'));return;}
 if(form.id==='review-form'){await command('task.review',{id:form.dataset.task,revision:Number(form.dataset.revision),...d});closeModal();toast(T(d.decision==='accept'?'Accepted':'Return for changes'));return;}
 if(form.id==='reflection-form'){clearTimeout(draftTimer);const payload=reflectionPayload(form);await command('reflection.submit',payload);localStorage.removeItem('orbit-reflection-'+actorId+'-'+payload.shiftId);closeModal();toast(T('Submit update'));return;}
 if(form.id==='goal-form'){await command('goal.create',d);closeModal();toast(T('Weekly goal'));return;}
 if(form.id==='asset-form'){await command('asset.save',{...d,id:form.dataset.asset||undefined});closeModal();toast(T('Save changes'));return;}
 if(form.id==='shift-form'){await command('shift.create',{...d,start:parseTime(d.start),end:parseTime(d.end)});closeModal();toast(T('Schedule saved'));return;}
 if(form.id==='carry-form'){await command('task.carry',{...d,id:form.dataset.task,revision:Number(form.dataset.revision),due:parseTime(d.due),confirm:!!d.confirm});closeModal();toast(T('Carry forward'));return;}
 if(form.id==='issue-form'){await command('incident.create',{...d,restricted:!!d.restricted});closeModal();toast(T('Report issue'));return;}
 if(form.id==='suggest-form'){const goal=d.goal;closeModal();assignModal({title:goal.length>120?goal.slice(0,120):goal,done:'Submit the agreed result with evidence and a short explanation.',dailyGoal:goal,learning:'Choose one practical technique that supports this goal.',checklist:['Confirm the expected result','Prepare a first version','Check it and submit evidence'],sourceKey:'suggestion-'+goal.toLowerCase().trim()});toast(lang==='th'?'ร่างงานเท่านั้น ตรวจสอบก่อนมอบหมาย':'Draft only — review before assigning');return;}
 if(form.id==='tool-form'){await command('business.save',{...d,kind:form.dataset.kind,scheduledAt:d.scheduledAt?parseTime(d.scheduledAt):''});closeModal();toast(T('Save draft'));return;}
 if(form.id==='import-form'){const file=form.elements.csv.files[0];if(file.size>200000)throw Error('CSV must be under 200 KB');const rows=parseCSV(await file.text());await command('import.create',{report:d.report,rows});closeModal();toast(T('Import data'));return;}
 if(form.id==='membership-form'){await command('membership.set',d);closeModal();toast(T('Save changes'));return;}
 }catch(err){errorIn(form,err);}finally{if(submit)submit.disabled=false;}});
function parseCSV(csv){const rows=[];let row=[],cell='',quoted=false;for(let i=0;i<csv.length;i++){const c=csv[i];if(c==='"'){if(quoted&&csv[i+1]==='"'){cell+='"';i++;}else quoted=!quoted;}else if(c===','&&!quoted){row.push(cell);cell='';}else if((c==='\n'||c==='\r')&&!quoted){if(c==='\r'&&csv[i+1]==='\n')i++;row.push(cell);if(row.some(c=>c.trim()))rows.push(row);row=[];cell='';}else cell+=c;}if(quoted)throw Error('CSV has an unclosed quoted field');row.push(cell);if(row.some(c=>c.trim()))rows.push(row);const headers=rows.shift()?.map(s=>s.replace(/^\uFEFF/,'').trim());if(!['source_id','date','value','unit'].every(h=>headers?.includes(h)))throw Error('Required CSV headers: source_id,date,value,unit');return rows.map(r=>Object.fromEntries(headers.map((h,i)=>[h,(r[i]||'').trim()])));}
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&modal){e.preventDefault();closeModal();return;}if(['Enter',' '].includes(e.key)&&e.target.matches('[role="button"][data-action]')){e.preventDefault();e.target.click();}if(e.key==='Tab'&&modal){const dialog=$('.dialog'),focus=[...dialog.querySelectorAll('button:not(:disabled),a[href],input:not(:disabled),select:not(:disabled),textarea:not(:disabled),summary,[tabindex="0"]')].filter(n=>n.getClientRects().length&&!n.closest('[hidden]'));if(!focus.length){e.preventDefault();dialog.focus();}else if(e.shiftKey&&(document.activeElement===focus[0]||!dialog.contains(document.activeElement))){e.preventDefault();focus.at(-1).focus();}else if(!e.shiftKey&&(document.activeElement===focus.at(-1)||!dialog.contains(document.activeElement))){e.preventDefault();focus[0].focus();}}});
document.addEventListener('click',e=>{if(modal&&e.target.classList.contains('overlay'))closeModal();});
window.addEventListener('online',async()=>{await refresh(!modal);if($('#reflection-form'))await saveReflection($('#reflection-form'));toast(T('Synced'));});window.addEventListener('offline',()=>{offline=true;updateSync();});
window.addEventListener('storage',e=>{if(e.key==='orbit-actor-'+viewKey()){actorId=e.newValue;refresh(!modal);}});
window.addEventListener('hashchange',()=>{if(location.hash){section=decodeURIComponent(location.hash.slice(1));tab='';render();}});
const X=createExperience({getState:()=>S,getLang:()=>lang,getSection:()=>section,getTab:()=>tab,setTab:v=>{tab=v;render();},go,render,openModal,closeModal,toast,command,refresh,taskCard,taskModal,assignModal,personModal,toolModal,schedule,teamTable,reflectionHistory,weeklyModal,assetModal,field,select,formShell,formatDate:fmt,formatTime:time,button:btn,icon:I,savedBusiness});
experience=X;
if(location.hash)section=decodeURIComponent(location.hash.slice(1));refresh().then(()=>{const asset=new URLSearchParams(location.search).get('asset');if(asset&&S)assetModal(asset);const query=new URLSearchParams(location.search);if(query.has('assign')&&S)assignModal({employeeId:query.get('employeeId')||'',title:query.get('title')||'',done:query.get('done')||'',sourceKey:query.get('sourceKey'),safety:query.get('safety')==='1',checklist:query.get('safety')==='1'?['Follow the approved site SOP','Record the required checks and evidence','Request qualified sign-off']:[],related:query.get('sourceModule')?{module:query.get('sourceModule'),id:query.get('sourceId')}:null});if(query.has('issue')&&S)issueModal();});poll=setInterval(()=>{if(!document.hidden&&!pending)refresh(!modal);},6000);

