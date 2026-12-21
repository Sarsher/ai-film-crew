// Masks of the people in front, one picture per frame: white = person. For repair.py ("keep"), to blur strangers behind the lead characters.
// Uses Apple Vision, free and offline. Needs macOS 14 or newer.
//   build:  swiftc -O person_masks.swift -o person_masks
//   frames: ffmpeg -i clip.mp4 -start_number 0 frames/%05d.png
//   run:    ./person_masks frames masks 2        2 = how many people to keep, the largest ones
// In wide shots it may take a guest for a lead, and it finds at most four people. Look at every shot; draw or copy the mask of a bad frame.
// Tables, cups and microphones are not people: leave them out of the blurred place, or add them to the masks.
import CoreImage
import Foundation
import ImageIO
import UniformTypeIdentifiers
import Vision

let args = CommandLine.arguments
guard args.count >= 3 else { print("usage: person_masks frames_folder out_folder [how many people]"); exit(1) }
let source = URL(fileURLWithPath: args[1]), target = URL(fileURLWithPath: args[2]), keep = args.count > 3 ? Int(args[3]) ?? 2 : 2
try FileManager.default.createDirectory(at: target, withIntermediateDirectories: true)
let context = CIContext(options: [.workingColorSpace: NSNull(), .outputColorSpace: NSNull()])
let files = try FileManager.default.contentsOfDirectory(at: source, includingPropertiesForKeys: nil).filter { ["png", "jpg"].contains($0.pathExtension.lowercased()) }.sorted { $0.path < $1.path }

func area(_ b: CVPixelBuffer) -> Double {
    CVPixelBufferLockBaseAddress(b, .readOnly)
    defer { CVPixelBufferUnlockBaseAddress(b, .readOnly) }
    let base = CVPixelBufferGetBaseAddress(b)!, row = CVPixelBufferGetBytesPerRow(b)
    var sum = 0.0
    for y in stride(from: 0, to: CVPixelBufferGetHeight(b), by: 4) { let p = (base + y * row).assumingMemoryBound(to: Float32.self); for x in stride(from: 0, to: CVPixelBufferGetWidth(b), by: 4) { sum += Double(p[x]) } }
    return sum
}
func save(_ b: CVPixelBuffer?, _ size: CGRect, _ to: URL) {
    var image = CIImage(color: .black).cropped(to: size)
    if let m = b {
        let red = CIVector(x: 1, y: 0, z: 0, w: 0)
        image = CIImage(cvPixelBuffer: m, options: [.colorSpace: NSNull()]).applyingFilter("CIColorMatrix", parameters: ["inputRVector": red, "inputGVector": red, "inputBVector": red])
    }
    guard let g = context.createCGImage(image, from: size, format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)),
          let d = CGImageDestinationCreateWithURL(to as CFURL, UTType.png.identifier as CFString, 1, nil) else { print("cannot write \(to.path)"); return }
    CGImageDestinationAddImage(d, g, nil)
    CGImageDestinationFinalize(d)
}

let lock = NSLock()
var empty: [String] = []
DispatchQueue.concurrentPerform(iterations: files.count) { n in autoreleasepool {
    let file = files[n], request = VNGeneratePersonInstanceMaskRequest(), handler = VNImageRequestHandler(url: file)
    guard let picture = CIImage(contentsOf: file) else { return }
    try? handler.perform([request])
    var mask: CVPixelBuffer?
    if let r = request.results?.first {
        let people = r.allInstances.compactMap { i in (try? r.generateScaledMaskForImage(forInstances: IndexSet(integer: i), from: handler)).map { (i, area($0)) } }.sorted { $0.1 > $1.1 }
        let chosen = IndexSet(people.prefix(keep).map { $0.0 })
        if !chosen.isEmpty { mask = try? r.generateScaledMaskForImage(forInstances: chosen, from: handler) }
    }
    save(mask, picture.extent, target.appendingPathComponent(file.deletingPathExtension().lastPathComponent + ".png"))
    if mask == nil { lock.lock(); empty.append(file.lastPathComponent); lock.unlock() }
} }
print("\(files.count) masks in \(target.path)" + (empty.isEmpty ? "" : "; nobody found in \(empty.count): \(empty.sorted().prefix(8).joined(separator: ", "))"))
