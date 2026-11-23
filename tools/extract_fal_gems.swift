import AppKit
import Foundation

// Extract the six individual Fal gems and remove only the connected neutral
// checkerboard background. The original Fal sheet remains untouched.
let root = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
let sourceURL = root.appendingPathComponent("assets/fal-gems/reference-sheet.png")
let outputURL = root.appendingPathComponent("assets/fal-gems/cutouts")
try FileManager.default.createDirectory(at: outputURL, withIntermediateDirectories: true)

guard let image = NSImage(contentsOf: sourceURL),
      let cgImage = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    fatalError("Could not open \(sourceURL.path)")
}
let source = NSBitmapImageRep(cgImage: cgImage)

struct Gem { let name: String; let x: Int; let y: Int; let width: Int; let height: Int }
let gems = [
    Gem(name: "white-diamond",    x: 10,  y: 55,  width: 330, height: 315),
    Gem(name: "sapphire-diamond", x: 345, y: 55,  width: 345, height: 315),
    Gem(name: "amethyst-round",   x: 690, y: 45,  width: 325, height: 330),
    Gem(name: "ruby-pear",        x: 30,  y: 635, width: 300, height: 365),
    Gem(name: "champagne-round",  x: 350, y: 635, width: 340, height: 365),
    Gem(name: "ice-emerald",      x: 715, y: 630, width: 300, height: 375),
]

func isNeutralBackground(_ color: NSColor) -> Bool {
    let c = color.usingColorSpace(.deviceRGB) ?? color
    let r = c.redComponent, g = c.greenComponent, b = c.blueComponent
    let brightest = max(r, max(g, b)), darkest = min(r, min(g, b))
    // The baked board is grey and medium/dark. Bright gem facets and coloured
    // refractions deliberately stay opaque.
    return brightest < 0.73 && brightest > 0.035 && (brightest - darkest) < 0.075
}

for gem in gems {
    let pixels = gem.width * gem.height
    var rgba = [UInt8](repeating: 0, count: pixels * 4)
    var background = [Bool](repeating: false, count: pixels)
    var visited = [Bool](repeating: false, count: pixels)

    for y in 0..<gem.height {
        for x in 0..<gem.width {
            let sx = gem.x + x
            // NSBitmapImageRep's coordinates already match the source sheet's
            // top-to-bottom crop coordinates in this decoded PNG.
            let sy = gem.y + y
            let color = source.colorAt(x: sx, y: sy) ?? .clear
            let rgb = color.usingColorSpace(.deviceRGB) ?? color
            let i = (y * gem.width + x) * 4
            rgba[i] = UInt8((rgb.redComponent * 255).rounded())
            rgba[i + 1] = UInt8((rgb.greenComponent * 255).rounded())
            rgba[i + 2] = UInt8((rgb.blueComponent * 255).rounded())
            rgba[i + 3] = 255
            background[y * gem.width + x] = isNeutralBackground(rgb)
        }
    }

    var queue = [(Int, Int)]()
    func enqueueIfBackground(_ x: Int, _ y: Int) {
        guard x >= 0, x < gem.width, y >= 0, y < gem.height else { return }
        let index = y * gem.width + x
        guard background[index], !visited[index] else { return }
        visited[index] = true
        queue.append((x, y))
    }
    for x in 0..<gem.width { enqueueIfBackground(x, 0); enqueueIfBackground(x, gem.height - 1) }
    for y in 0..<gem.height { enqueueIfBackground(0, y); enqueueIfBackground(gem.width - 1, y) }
    var head = 0
    while head < queue.count {
        let (x, y) = queue[head]; head += 1
        for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)] { enqueueIfBackground(x + dx, y + dy) }
    }
    for i in 0..<pixels where visited[i] { rgba[i * 4 + 3] = 0 }

    guard let out = NSBitmapImageRep(
        bitmapDataPlanes: nil, pixelsWide: gem.width, pixelsHigh: gem.height,
        bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
        colorSpaceName: .deviceRGB, bitmapFormat: .alphaNonpremultiplied,
        bytesPerRow: gem.width * 4, bitsPerPixel: 32
    ), let data = out.bitmapData else { fatalError("Could not create output bitmap") }
    _ = rgba.withUnsafeBytes { raw in memcpy(data, raw.baseAddress!, rgba.count) }
    guard let png = out.representation(using: .png, properties: [:]) else { fatalError("Could not encode \(gem.name)") }
    try png.write(to: outputURL.appendingPathComponent("\(gem.name).png"))
}

print("Extracted \(gems.count) transparent gem sprites to \(outputURL.path)")
