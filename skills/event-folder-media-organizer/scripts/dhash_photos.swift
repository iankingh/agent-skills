import Foundation
import ImageIO
import CoreGraphics

struct PhotoHashItem: Codable {
    let folder: String
    let name: String
    let size: Int
    let hash: UInt64
    let w: Int
    let h: Int
}

func computeDHash(_ path: String) -> (UInt64, Int, Int)? {
    let url = URL(fileURLWithPath: path) as CFURL
    guard let src = CGImageSourceCreateWithURL(url, nil) else { return nil }
    let props = CGImageSourceCopyPropertiesAtIndex(src, 0, nil) as? [CFString: Any]
    let pw = (props?[kCGImagePropertyPixelWidth] as? Int) ?? 0
    let ph = (props?[kCGImagePropertyPixelHeight] as? Int) ?? 0
    let opts: [CFString: Any] = [
        kCGImageSourceCreateThumbnailFromImageAlways: true,
        kCGImageSourceCreateThumbnailWithTransform: true,
        kCGImageSourceThumbnailMaxPixelSize: 64
    ]
    guard let cg = CGImageSourceCreateThumbnailAtIndex(src, 0, opts as CFDictionary) else { return nil }
    let w = 9, h = 8
    var buf = [UInt8](repeating: 0, count: w * h)
    let cs = CGColorSpaceCreateDeviceGray()
    guard let ctx = CGContext(
        data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w,
        space: cs, bitmapInfo: CGImageAlphaInfo.none.rawValue
    ) else { return nil }
    ctx.interpolationQuality = .medium
    ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    var hash: UInt64 = 0
    var bit: UInt64 = 1
    for y in 0..<8 {
        for x in 0..<8 {
            if buf[y * 9 + x] > buf[y * 9 + x + 1] { hash |= bit }
            bit <<= 1
        }
    }
    return (hash, pw, ph)
}

guard CommandLine.arguments.count >= 3 else {
    print("Usage: dhash_bin <base_dir> <out_json>")
    exit(1)
}
let base = CommandLine.arguments[1]
let outPath = CommandLine.arguments[2]
let fm = FileManager.default
let skip: Set<String> = ["_模糊待確認", "模糊待確認2", "模糊待確認3", "模糊待確認4", "重複待刪除"]
let exts: Set<String> = ["jpg", "jpeg", "png", "heic", "webp"]

var jobs: [(String, String, String)] = []
if let dirs = try? fm.contentsOfDirectory(atPath: base) {
    for d in dirs.sorted() where !skip.contains(d) {
        let dp = "\(base)/\(d)"
        var isDir: ObjCBool = false
        guard fm.fileExists(atPath: dp, isDirectory: &isDir), isDir.boolValue else { continue }
        if let fns = try? fm.contentsOfDirectory(atPath: dp) {
            for fn in fns.sorted() where fn != ".DS_Store" {
                let ext = (fn as NSString).pathExtension.lowercased()
                if exts.contains(ext) { jobs.append((d, fn, "\(dp)/\(fn)")) }
            }
        }
    }
}

let lock = NSLock()
var results: [PhotoHashItem] = []
DispatchQueue.concurrentPerform(iterations: jobs.count) { i in
    autoreleasepool {
        let (d, fn, fp) = jobs[i]
        guard let (h, pw, ph) = computeDHash(fp) else { return }
        let sz = (try? fm.attributesOfItem(atPath: fp)[.size] as? Int) ?? 0
        lock.lock()
        results.append(PhotoHashItem(folder: d, name: fn, size: sz, hash: h, w: pw, h: ph))
        lock.unlock()
    }
}

let data = try JSONEncoder().encode(results)
try data.write(to: URL(fileURLWithPath: outPath))
print("Hashed \(results.count) images")
