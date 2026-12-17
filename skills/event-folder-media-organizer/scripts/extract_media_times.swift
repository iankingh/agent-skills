import Foundation
import ImageIO
import AVFoundation

struct MediaTimeMeta: Codable {
    let folder: String
    let name: String
    let ext: String
    let isVideo: Bool
    let ts: Double
    let tsSource: String
    let size: Int
}

let exifFmt: DateFormatter = {
    let f = DateFormatter()
    f.locale = Locale(identifier: "en_US_POSIX")
    f.timeZone = TimeZone.current
    f.dateFormat = "yyyy:MM:dd HH:mm:ss"
    return f
}()

let fnFmt: DateFormatter = {
    let f = DateFormatter()
    f.locale = Locale(identifier: "en_US_POSIX")
    f.timeZone = TimeZone.current
    f.dateFormat = "yyyyMMddHHmmss"
    return f
}()

func parseFilenameTime(_ name: String) -> Double? {
    guard let r = name.range(of: #"20\d{12}"#, options: .regularExpression) else { return nil }
    if let d = fnFmt.date(from: String(name[r])) { return d.timeIntervalSince1970 }
    return nil
}

func extractImageTime(_ path: String) -> Double? {
    let url = URL(fileURLWithPath: path) as CFURL
    guard let src = CGImageSourceCreateWithURL(url, nil),
          let props = CGImageSourceCopyPropertiesAtIndex(src, 0, nil) as? [CFString: Any] else { return nil }
    if let exif = props[kCGImagePropertyExifDictionary] as? [CFString: Any],
       let dto = exif[kCGImagePropertyExifDateTimeOriginal] as? String,
       let d = exifFmt.date(from: dto) {
        return d.timeIntervalSince1970
    }
    if let tiff = props[kCGImagePropertyTIFFDictionary] as? [CFString: Any],
       let dt = tiff[kCGImagePropertyTIFFDateTime] as? String,
       let d = exifFmt.date(from: dt) {
        return d.timeIntervalSince1970
    }
    return nil
}

func extractVideoTime(_ path: String) -> Double? {
    let asset = AVURLAsset(url: URL(fileURLWithPath: path))
    if let item = asset.creationDate, let d = item.dateValue {
        return d.timeIntervalSince1970
    }
    return nil
}

guard CommandLine.arguments.count >= 3 else {
    print("Usage: extract_times_bin <base_dir> <out_json>")
    exit(1)
}
let base = CommandLine.arguments[1]
let outPath = CommandLine.arguments[2]
let fm = FileManager.default
let skip: Set<String> = ["_模糊待確認", "模糊待確認2", "模糊待確認3", "模糊待確認4", "重複待刪除"]
let imgExts: Set<String> = ["jpg", "jpeg", "png", "heic", "webp"]
let vidExts: Set<String> = ["mov", "mp4", "m4v"]

var jobs: [(String, String, String, Bool)] = []
if let dirs = try? fm.contentsOfDirectory(atPath: base) {
    for d in dirs.sorted() where !skip.contains(d) {
        let dp = "\(base)/\(d)"
        var isDir: ObjCBool = false
        guard fm.fileExists(atPath: dp, isDirectory: &isDir), isDir.boolValue else { continue }
        if let fns = try? fm.contentsOfDirectory(atPath: dp) {
            for fn in fns.sorted() where fn != ".DS_Store" {
                let ext = (fn as NSString).pathExtension.lowercased()
                if imgExts.contains(ext) {
                    jobs.append((d, fn, "\(dp)/\(fn)", false))
                } else if vidExts.contains(ext) {
                    jobs.append((d, fn, "\(dp)/\(fn)", true))
                }
            }
        }
    }
}

let lock = NSLock()
var results: [MediaTimeMeta] = []
DispatchQueue.concurrentPerform(iterations: jobs.count) { i in
    autoreleasepool {
        let (d, fn, fp, isVid) = jobs[i]
        let attrs = try? fm.attributesOfItem(atPath: fp)
        let sz = (attrs?[.size] as? Int) ?? 0
        var ts: Double? = nil
        var src = "mtime"
        if isVid {
            if let t = extractVideoTime(fp) { ts = t; src = "av_creation" }
        } else {
            if let t = extractImageTime(fp) { ts = t; src = "exif" }
        }
        if ts == nil, let t = parseFilenameTime(fn) {
            ts = t; src = "filename"
        }
        if ts == nil {
            ts = (attrs?[.modificationDate] as? Date)?.timeIntervalSince1970 ?? 0
            src = "mtime"
        }
        let ext = (fn as NSString).pathExtension
        lock.lock()
        results.append(MediaTimeMeta(folder: d, name: fn, ext: ext, isVideo: isVid, ts: ts!, tsSource: src, size: sz))
        lock.unlock()
    }
}

let data = try JSONEncoder().encode(results)
try data.write(to: URL(fileURLWithPath: outPath))
print("Extracted timestamps for \(results.count) media files")
