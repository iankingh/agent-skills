import Foundation
import AppKit
import ImageIO

let args = CommandLine.arguments
guard args.count >= 3 else {
    print("Usage: swift make_contact_sheet.swift <samples_dir> <out_dir>")
    exit(1)
}
let baseDir = args[1]
let outDir = args[2]
let fm = FileManager.default
try? fm.createDirectory(atPath: outDir, withIntermediateDirectories: true)

func loadCGImage(_ path: String) -> CGImage? {
    let url = URL(fileURLWithPath: path) as CFURL
    guard let src = CGImageSourceCreateWithURL(url, nil) else { return nil }
    let opts: [CFString: Any] = [
        kCGImageSourceCreateThumbnailFromImageAlways: true,
        kCGImageSourceCreateThumbnailWithTransform: true,
        kCGImageSourceThumbnailMaxPixelSize: 480
    ]
    return CGImageSourceCreateThumbnailAtIndex(src, 0, opts as CFDictionary)
}

let dirs = ((try? fm.contentsOfDirectory(atPath: baseDir)) ?? [])
    .filter { $0.count == 8 && $0.allSatisfy({ $0.isNumber }) }.sorted()
var rows: [(String, [String])] = []
for d in dirs {
    let sub = "\(baseDir)/\(d)"
    let files = ((try? fm.contentsOfDirectory(atPath: sub)) ?? [])
        .filter { !$0.hasPrefix(".") && !$0.lowercased().hasSuffix(".mov") }
        .sorted().map { "\(sub)/\($0)" }
    if !files.isEmpty { rows.append((d, Array(files.prefix(3)))) }
}

let cellW = 360, cellH = 300, labelH = 30, chunk = 6
let colorSpace = CGColorSpaceCreateDeviceRGB()

for idx in stride(from: 0, to: rows.count, by: chunk) {
    let batch = Array(rows[idx..<min(idx + chunk, rows.count)])
    let w = cellW * 3
    let h = (cellH + labelH) * batch.count
    guard let ctx = CGContext(
        data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0,
        space: colorSpace, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
    ) else { continue }

    ctx.setFillColor(red: 0.12, green: 0.12, blue: 0.12, alpha: 1)
    ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))

    let nsCtx = NSGraphicsContext(cgContext: ctx, flipped: false)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = nsCtx
    let attrs: [NSAttributedString.Key: Any] = [
        .font: NSFont.boldSystemFont(ofSize: 18),
        .foregroundColor: NSColor.yellow
    ]

    for (r, item) in batch.enumerated() {
        let rowTop = h - r * (cellH + labelH)
        let labelY = rowTop - labelH
        let imgY = labelY - cellH
        ctx.setFillColor(red: 0.05, green: 0.05, blue: 0.05, alpha: 1)
        ctx.fill(CGRect(x: 0, y: labelY, width: w, height: labelH))
        ("DATE: \(item.0)" as NSString).draw(at: NSPoint(x: 12, y: labelY + 5), withAttributes: attrs)

        for (c, path) in item.1.enumerated() {
            if let cg = loadCGImage(path) {
                let iw = CGFloat(cg.width), ih = CGFloat(cg.height)
                let scale = min(CGFloat(cellW - 8) / iw, CGFloat(cellH - 8) / ih)
                let dw = iw * scale, dh = ih * scale
                let dx = CGFloat(c * cellW) + (CGFloat(cellW) - dw) / 2
                let dy = CGFloat(imgY) + (CGFloat(cellH) - dh) / 2
                ctx.draw(cg, in: CGRect(x: dx, y: dy, width: dw, height: dh))
            }
        }
    }
    NSGraphicsContext.restoreGraphicsState()

    if let outCG = ctx.makeImage() {
        let rep = NSBitmapImageRep(cgImage: outCG)
        if let data = rep.representation(using: .jpeg, properties: [.compressionFactor: 0.82]) {
            let outPath = "\(outDir)/sheet_\(idx / chunk + 1).jpg"
            try? data.write(to: URL(fileURLWithPath: outPath))
            print("Saved \(outPath)")
        }
    }
}
