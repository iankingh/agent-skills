import Foundation
import ImageIO
import CoreGraphics
import Vision

struct PhotoMeta: Codable {
    let id: String
    let filename: String
    let ts: Int
}

struct BlurHitV2: Codable {
    let id: String
    let filename: String
    let ts: Int
    let hasFace: Bool
    let faceCount: Int
    let largestW: Int
    let score320: Double
    let scoreNoCap: Double
    let innerScore: Double
    let innerEye: Double
    let denoisedInner: Double
    let largestQual: Double
    let medQual: Double
    let reasons: [String]
}

func loadHighResCGImage(_ path: String, maxSize: Int = 1600) -> CGImage? {
    let url = URL(fileURLWithPath: path) as CFURL
    guard let src = CGImageSourceCreateWithURL(url, nil) else { return nil }
    let opts: [CFString: Any] = [
        kCGImageSourceCreateThumbnailFromImageAlways: true,
        kCGImageSourceCreateThumbnailWithTransform: true,
        kCGImageSourceThumbnailMaxPixelSize: maxSize
    ]
    return CGImageSourceCreateThumbnailAtIndex(src, 0, opts as CFDictionary)
}

func grayBuffer(_ cg: CGImage, roi: CGRect, capMaxDim: Double?) -> ([UInt8], Int, Int)? {
    guard let cropped = cg.cropping(to: roi) else { return nil }
    let rw = cropped.width, rh = cropped.height
    if rw < 20 || rh < 20 { return nil }
    let scale = capMaxDim.map { min(1.0, $0 / Double(max(rw, rh))) } ?? 1.0
    let w = max(20, Int(Double(rw) * scale))
    let h = max(20, Int(Double(rh) * scale))

    var buf = [UInt8](repeating: 0, count: w * h)
    let cs = CGColorSpaceCreateDeviceGray()
    guard let ctx = CGContext(
        data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w,
        space: cs, bitmapInfo: CGImageAlphaInfo.none.rawValue
    ) else { return nil }
    ctx.interpolationQuality = .high
    ctx.draw(cropped, in: CGRect(x: 0, y: 0, width: w, height: h))
    return (buf, w, h)
}

func laplacianFromBuf(_ buf: [UInt8], w: Int, h: Int) -> Double? {
    guard w >= 3 && h >= 3 else { return nil }
    var sum = 0.0, sumSq = 0.0
    var cnt = 0
    for y in 1..<(h - 1) {
        let row = y * w
        for x in 1..<(w - 1) {
            let lap = Double(
                Int(buf[row - w + x]) + Int(buf[row + w + x]) +
                Int(buf[row + x - 1]) + Int(buf[row + x + 1]) -
                4 * Int(buf[row + x])
            )
            sum += lap
            sumSq += lap * lap
            cnt += 1
        }
    }
    guard cnt > 0 else { return nil }
    let mean = sum / Double(cnt)
    return (sumSq / Double(cnt)) - mean * mean
}

func gaussian3x3(_ buf: [UInt8], w: Int, h: Int) -> [UInt8] {
    var out = buf
    guard w >= 3 && h >= 3 else { return out }
    for y in 1..<(h - 1) {
        let row = y * w
        for x in 1..<(w - 1) {
            let v =
                Int(buf[row - w + x - 1]) + 2 * Int(buf[row - w + x]) + Int(buf[row - w + x + 1]) +
                2 * Int(buf[row + x - 1]) + 4 * Int(buf[row + x]) + 2 * Int(buf[row + x + 1]) +
                Int(buf[row + w + x - 1]) + 2 * Int(buf[row + w + x]) + Int(buf[row + w + x + 1])
            out[row + x] = UInt8((v + 8) >> 4)
        }
    }
    return out
}

func laplacianVar(_ cg: CGImage, roi: CGRect, capMaxDim: Double? = 320.0, denoise: Bool = false) -> Double? {
    guard let (raw, w, h) = grayBuffer(cg, roi: roi, capMaxDim: capMaxDim) else { return nil }
    let buf = denoise ? gaussian3x3(raw, w: w, h: h) : raw
    return laplacianFromBuf(buf, w: w, h: h)
}

func rectFromNormalized(_ bb: CGRect, w: CGFloat, h: CGFloat, padRatio: CGFloat) -> CGRect {
    let padX = bb.width * padRatio
    let padY = bb.height * padRatio
    let x0 = max(0, (bb.origin.x - padX) * w)
    let yTop = max(0, (1.0 - (bb.origin.y + bb.height + padY)) * h)
    let cw = min(w - x0, (bb.width + 2 * padX) * w)
    let ch = min(h - yTop, (bb.height + 2 * padY) * h)
    return CGRect(x: x0, y: yTop, width: cw, height: ch)
}

func r1(_ v: Double) -> Double { round(v * 10) / 10 }
func r3(_ v: Double) -> Double { round(v * 1000) / 1000 }

let args = CommandLine.arguments
guard args.count >= 4 else {
    print("Usage: analyze_blur_v2_bin <img_dir> <meta_json> <out_json>")
    exit(1)
}
let baseDir = args[1]
let metaPath = args[2]
let outPath = args[3]

let metaData = try Data(contentsOf: URL(fileURLWithPath: metaPath))
let metas = try JSONDecoder().decode([PhotoMeta].self, from: metaData)
let fm = FileManager.default

let lock = NSLock()
var hits: [BlurHitV2] = []
var analyzed = 0

DispatchQueue.concurrentPerform(iterations: metas.count) { idx in
    autoreleasepool {
        let m = metas[idx]
        let p = "\(baseDir)/\(m.filename)"
        guard fm.fileExists(atPath: p), let cg = loadHighResCGImage(p, maxSize: 1600) else { return }

        let w = CGFloat(cg.width), h = CGFloat(cg.height)
        let qualReq = VNDetectFaceCaptureQualityRequest()
        let handler = VNImageRequestHandler(cgImage: cg, options: [:])
        let faces = ((try? handler.perform([qualReq])) != nil) ? (qualReq.results ?? []) : []

        var reasons: [String] = []
        var hasFace = false
        var largestW = 0
        var score320 = 999.0
        var scoreNoCap = 999.0
        var innerScore = 999.0
        var innerEye = 999.0
        var denoisedInner = 999.0
        var largestQual = 1.0
        var medQual = 1.0

        if !faces.isEmpty,
           let largest = faces.max(by: { ($0.boundingBox.width * $0.boundingBox.height) < ($1.boundingBox.width * $1.boundingBox.height) }) {
            let bb = largest.boundingBox
            let paddedRect = rectFromNormalized(bb, w: w, h: h, padRatio: 0.15)
            let innerRect = rectFromNormalized(bb, w: w, h: h, padRatio: 0.0)
            if paddedRect.width >= 32 && paddedRect.height >= 32 && innerRect.width >= 20 && innerRect.height >= 20 {
                hasFace = true
                largestW = Int(round(paddedRect.width))
                score320 = laplacianVar(cg, roi: paddedRect, capMaxDim: 320.0, denoise: false) ?? 999.0
                innerScore = laplacianVar(cg, roi: innerRect, capMaxDim: 320.0, denoise: false) ?? score320
                denoisedInner = laplacianVar(cg, roi: innerRect, capMaxDim: 320.0, denoise: true) ?? innerScore

                // Unpadded inner eye band (top 18%..55% of raw face bounding box)
                let eyeRect = CGRect(
                    x: innerRect.origin.x + innerRect.width * 0.10,
                    y: innerRect.origin.y + innerRect.height * 0.18,
                    width: innerRect.width * 0.80,
                    height: innerRect.height * 0.37
                )
                innerEye = laplacianVar(cg, roi: eyeRect, capMaxDim: 320.0, denoise: false) ?? innerScore
                largestQual = Double(largest.faceCaptureQuality ?? 1.0)

                let quals = faces.compactMap { $0.faceCaptureQuality.map(Double.init) }.sorted()
                if !quals.isEmpty {
                    medQual = quals[quals.count / 2]
                }

                let noiseRatio = denoisedInner > 0.1 ? (score320 / denoisedInner) : 99.0

                // B2: High-ISO / netting noise inflation (exclude >320px closeups)
                if largestW <= 320 && ((denoisedInner < 30.0 && (noiseRatio >= 6.0 || largestQual < 0.25)) || (noiseRatio >= 10.0 && largestQual < 0.25)) {
                    reasons.append("B2_noise_inflation")
                }
                // B3: Unpadded inner face / inner eye blur (exclude >320px closeups)
                if largestW <= 320 && (innerScore < 105.0 || (innerScore < 140.0 && innerEye < 100.0)) {
                    reasons.append("B3_inner_face_eye")
                }
                // B4: Vision face capture quality + denoised sharpness compound
                if largestW <= 320 && largestQual < 0.22 && denoisedInner < 65.0 {
                    reasons.append("B4_vnqual_denoised")
                }
                // B5: Multi-face stage median quality blur
                if faces.count >= 3 && medQual < 0.20 {
                    reasons.append("B5_multiface_median")
                }
            }
        }

        if !hasFace {
            let center = CGRect(x: w * 0.25, y: h * 0.25, width: w * 0.5, height: h * 0.5)
            score320 = laplacianVar(cg, roi: center, capMaxDim: 320.0, denoise: false) ?? 999.0
            scoreNoCap = laplacianVar(cg, roi: center, capMaxDim: nil, denoise: false) ?? 999.0
            denoisedInner = laplacianVar(cg, roi: center, capMaxDim: nil, denoise: true) ?? scoreNoCap
            // B1: noFace without 320px downscale bug
            if scoreNoCap < 80.0 {
                reasons.append("B1_noface_nocap")
            }
        }

        lock.lock()
        analyzed += 1
        if !reasons.isEmpty {
            hits.append(BlurHitV2(
                id: m.id, filename: m.filename, ts: m.ts, hasFace: hasFace,
                faceCount: faces.count, largestW: largestW,
                score320: r1(score320), scoreNoCap: r1(scoreNoCap),
                innerScore: r1(innerScore), innerEye: r1(innerEye),
                denoisedInner: r1(denoisedInner),
                largestQual: r3(largestQual), medQual: r3(medQual),
                reasons: reasons
            ))
        }
        lock.unlock()
    }
}

hits.sort { $0.denoisedInner < $1.denoisedInner }
let outObj: [String: Any] = [
    "version": "v2",
    "totalMeta": metas.count,
    "analyzed": analyzed,
    "hitCount": hits.count,
    "hits": hits.map { [
        "id": $0.id, "filename": $0.filename, "ts": $0.ts,
        "hasFace": $0.hasFace, "faceCount": $0.faceCount, "largestW": $0.largestW,
        "score320": $0.score320, "scoreNoCap": $0.scoreNoCap,
        "innerScore": $0.innerScore, "innerEye": $0.innerEye,
        "denoisedInner": $0.denoisedInner, "largestQual": $0.largestQual,
        "medQual": $0.medQual, "reasons": $0.reasons
    ] }
]
let outData = try JSONSerialization.data(withJSONObject: outObj, options: [])
try outData.write(to: URL(fileURLWithPath: outPath))
print("v2 analyzed=\(analyzed) hits=\(hits.count)")
