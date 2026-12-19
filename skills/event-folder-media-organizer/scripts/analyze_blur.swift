import Foundation
import ImageIO
import CoreGraphics
import Vision

struct PhotoMeta: Codable {
    let id: String
    let filename: String
    let ts: Int
}

struct BlurHit: Codable {
    let id: String
    let filename: String
    let ts: Int
    let hasFace: Bool
    let score: Double
    let eyeScore: Double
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

func detectLargestFaceRect(_ cg: CGImage) -> CGRect? {
    let req = VNDetectFaceRectanglesRequest()
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    guard (try? handler.perform([req])) != nil, let obs = req.results, !obs.isEmpty else { return nil }
    let largest = obs.max(by: { ($0.boundingBox.width * $0.boundingBox.height) < ($1.boundingBox.width * $1.boundingBox.height) })!
    let bb = largest.boundingBox
    let w = CGFloat(cg.width), h = CGFloat(cg.height)
    let padX = bb.width * 0.15
    let padY = bb.height * 0.15
    let x0 = max(0, (bb.origin.x - padX) * w)
    let yTop = max(0, (1.0 - (bb.origin.y + bb.height + padY)) * h)
    let cw = min(w - x0, (bb.width + 2 * padX) * w)
    let ch = min(h - yTop, (bb.height + 2 * padY) * h)
    guard cw >= 32 && ch >= 32 else { return nil }
    return CGRect(x: x0, y: yTop, width: cw, height: ch)
}

func laplacianVar(_ cg: CGImage, roi: CGRect) -> Double? {
    guard let cropped = cg.cropping(to: roi) else { return nil }
    let rw = cropped.width, rh = cropped.height
    if rw < 20 || rh < 20 { return nil }
    let scale = min(1.0, 320.0 / Double(max(rw, rh)))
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

    var sum = 0.0, sumSq = 0.0
    var cnt = 0
    for y in 1..<(h - 1) {
        let row = y * w
        for x in 1..<(w - 1) {
            let lap = Double(Int(buf[row - w + x]) + Int(buf[row + w + x]) + Int(buf[row + x - 1]) + Int(buf[row + x + 1]) - 4 * Int(buf[row + x]))
            sum += lap
            sumSq += lap * lap
            cnt += 1
        }
    }
    guard cnt > 0 else { return nil }
    let mean = sum / Double(cnt)
    return (sumSq / Double(cnt)) - mean * mean
}

func matchesTier(tier: Int, hasFace: Bool, score: Double, eye: Double) -> Bool {
    switch tier {
    case 1:
        return hasFace ? (score < 36.0 || (score < 58.0 && eye < 52.0)) : (score < 28.0)
    case 2:
        return hasFace ? (score < 55.0 || (score < 78.0 && eye < 68.0)) : (score < 45.0)
    case 3:
        return hasFace ? (score < 78.0 || (score < 105.0 && eye < 90.0)) : (score < 65.0)
    default:
        return hasFace ? (score < 98.0 || (score < 128.0 && eye < 110.0)) : (score < 80.0)
    }
}

let args = CommandLine.arguments
guard args.count >= 5 else {
    print("Usage: analyze_blur_bin <img_dir> <meta_json> <out_json> <tier(1-4)>")
    exit(1)
}
let baseDir = args[1]
let metaPath = args[2]
let outPath = args[3]
let tier = Int(args[4]) ?? 1

let metaData = try Data(contentsOf: URL(fileURLWithPath: metaPath))
let metas = try JSONDecoder().decode([PhotoMeta].self, from: metaData)
let fm = FileManager.default

let lock = NSLock()
var hits: [BlurHit] = []
var analyzed = 0

DispatchQueue.concurrentPerform(iterations: metas.count) { idx in
    autoreleasepool {
        let m = metas[idx]
        let p = "\(baseDir)/\(m.filename)"
        guard fm.fileExists(atPath: p), let cg = loadHighResCGImage(p, maxSize: 1600) else { return }

        var scoreVal = 999.0
        var eyeVal = 999.0
        var hasFace = false

        if let fr = detectLargestFaceRect(cg) {
            hasFace = true
            guard let s = laplacianVar(cg, roi: fr) else { return }
            scoreVal = s
            let eyeRect = CGRect(x: fr.origin.x + fr.width * 0.1, y: fr.origin.y + fr.height * 0.18, width: fr.width * 0.8, height: fr.height * 0.37)
            eyeVal = laplacianVar(cg, roi: eyeRect) ?? s
        } else {
            let w = CGFloat(cg.width), h = CGFloat(cg.height)
            let center = CGRect(x: w * 0.25, y: h * 0.25, width: w * 0.5, height: h * 0.5)
            guard let s = laplacianVar(cg, roi: center) else { return }
            scoreVal = s
            eyeVal = s
        }

        let isHit = matchesTier(tier: tier, hasFace: hasFace, score: scoreVal, eye: eyeVal)
        lock.lock()
        analyzed += 1
        if isHit {
            hits.append(BlurHit(
                id: m.id, filename: m.filename, ts: m.ts, hasFace: hasFace,
                score: round(scoreVal * 10) / 10, eyeScore: round(eyeVal * 10) / 10
            ))
        }
        lock.unlock()
    }
}

hits.sort { $0.score < $1.score }
let outObj: [String: Any] = [
    "tier": tier,
    "totalMeta": metas.count,
    "analyzed": analyzed,
    "hitCount": hits.count,
    "hits": hits.map { ["id": $0.id, "filename": $0.filename, "ts": $0.ts, "hasFace": $0.hasFace, "score": $0.score, "eyeScore": $0.eyeScore] }
]
let outData = try JSONSerialization.data(withJSONObject: outObj, options: [])
try outData.write(to: URL(fileURLWithPath: outPath))
print("tier=\(tier) analyzed=\(analyzed) hits=\(hits.count)")
