// Zeichnet icon.png: swift symbol.swift
import AppKit
let n = 512.0, b = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 512, pixelsHigh: 512, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: b)
NSColor(red: 0.13, green: 0.16, blue: 0.2, alpha: 1).setFill(); NSRect(x: 0, y: 0, width: n, height: n).fill()
let f: [NSColor] = [.init(red: 0.98, green: 0.76, blue: 0.29, alpha: 1), .init(red: 0.93, green: 0.42, blue: 0.35, alpha: 1), .init(red: 0.33, green: 0.72, blue: 0.62, alpha: 1), .init(red: 0.95, green: 0.93, blue: 0.88, alpha: 1)]
for (i, c) in f.enumerated() { c.setFill(); NSBezierPath(roundedRect: .init(x: 104 + Double(i % 2) * 160, y: 104 + Double(i / 2) * 160, width: 144, height: 144), xRadius: i == 3 ? 72 : 34, yRadius: i == 3 ? 72 : 34).fill() }
try! b.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "icon.png"))
