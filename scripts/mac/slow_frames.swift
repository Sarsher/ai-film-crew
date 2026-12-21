// Slow a piece of a clip with the in-between frames of macOS (VideoToolbox frame rate conversion, a neural model on the Mac, free, offline).
// It kept plates, wings and fingers whole where optical flow and ffmpeg's minterpolate tore them. Needs macOS 15.4 or newer on Apple silicon.
//   build:  swiftc -O slow_frames.swift -o slow_frames
//   run:    ./slow_frames clip.mp4 out_folder 36-64-1.4 238-268-1.2
//           a piece is first-end-factor: frames 36 to 63 (the end is not included) become 1.4 times longer -> out_folder/36.mp4, without sound
//           with "+" after the factor the move may run on into frame <end>; use it only when no cut follows there
// Slow calm frames only, at most about 1.25 to 1.6 times, and look at hands afterwards. FFMPEG and FFPROBE may name the programs' full paths.
import CoreVideo
import Foundation
import VideoToolbox

let args = CommandLine.arguments
func stop(_ text: String) -> Never { FileHandle.standardError.write((text + "\n").data(using: .utf8)!); exit(1) }
guard args.count >= 4 else { stop("usage: slow_frames clip.mp4 out_folder first-end-factor[+] ...") }

func tool(_ name: String) -> String {
    if let p = ProcessInfo.processInfo.environment[name.uppercased()] { return p }
    for d in ["/opt/homebrew/bin/", "/usr/local/bin/", "/usr/bin/"] where FileManager.default.isExecutableFile(atPath: d + name) { return d + name }
    stop("\(name) not found: set \(name.uppercased())")
}
func output(_ program: String, _ a: [String]) -> Data {
    let p = Process(), o = Pipe()
    p.executableURL = URL(fileURLWithPath: tool(program)); p.arguments = a; p.standardOutput = o
    try! p.run()
    let d = o.fileHandleForReading.readDataToEndOfFile()
    p.waitUntilExit()
    return d
}
let facts = String(decoding: output("ffprobe", ["-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", args[1]]), as: UTF8.self)
    .trimmingCharacters(in: .whitespacesAndNewlines).split(separator: ",").map(String.init)
guard facts.count >= 3, let W = Int(facts[0]), let H = Int(facts[1]) else { stop("cannot read \(args[1])") }
let rate = facts[2], bytes = W * H * 8                                    // rgba, 16 bit per channel
guard VTFrameRateConversionConfiguration.isSupported,
      let config = VTFrameRateConversionConfiguration(frameWidth: W, frameHeight: H, usePrecomputedFlow: false, qualityPrioritization: .quality, revision: .revision1)
else { stop("this Mac or this picture size (\(W)x\(H)) is not supported") }

func buffer(_ attributes: [String: Any]) -> CVPixelBuffer {
    var pool: CVPixelBufferPool?, b: CVPixelBuffer?
    CVPixelBufferPoolCreate(nil, nil, attributes as CFDictionary, &pool)
    guard let q = pool, CVPixelBufferPoolCreatePixelBuffer(nil, q, &b) == 0, let r = b else { stop("no picture buffer") }
    return r
}
func write(_ d: Data, to b: CVPixelBuffer) {
    CVPixelBufferLockBaseAddress(b, [])
    let base = CVPixelBufferGetBaseAddress(b)!, row = CVPixelBufferGetBytesPerRow(b)
    d.withUnsafeBytes { raw in
        let s = raw.bindMemory(to: UInt16.self)
        for y in 0..<H { let o = (base + y * row).assumingMemoryBound(to: Float16.self); for x in 0..<(W * 4) { o[x] = Float16(Float(s[y * W * 4 + x]) / 65535) } }
    }
    CVPixelBufferUnlockBaseAddress(b, [])
}
func read(_ b: CVPixelBuffer) -> Data {
    var d = Data(count: bytes)
    CVPixelBufferLockBaseAddress(b, .readOnly)
    let base = CVPixelBufferGetBaseAddress(b)!, row = CVPixelBufferGetBytesPerRow(b)
    d.withUnsafeMutableBytes { raw in
        let o = raw.bindMemory(to: UInt16.self)
        for y in 0..<H { let s = (base + y * row).assumingMemoryBound(to: Float16.self); for x in 0..<(W * 4) { o[y * W * 4 + x] = UInt16(min(max(Float(s[x]), 0), 1) * 65535 + 0.5) } }
    }
    CVPixelBufferUnlockBaseAddress(b, .readOnly)
    return d
}

try? FileManager.default.createDirectory(atPath: args[2], withIntermediateDirectories: true)
for piece in args[3...] {
    let runsOn = piece.hasSuffix("+"), q = piece.replacingOccurrences(of: "+", with: "").split(separator: "-")
    guard q.count == 3, let first = Int(q[0]), let end = Int(q[1]), let factor = Double(q[2]), end > first, factor > 0 else { stop("cannot read \(piece)") }
    let raw = output("ffmpeg", ["-nostdin", "-v", "error", "-i", args[1], "-vf", "trim=start_frame=\(first):end_frame=\(end + (runsOn ? 1 : 0)),setpts=PTS-STARTPTS",
                                "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgba64le", "-"])
    let source = (0..<(raw.count / bytes)).map { raw.subdata(in: $0 * bytes..<($0 + 1) * bytes) }
    guard !source.isEmpty else { stop("no frames \(first)-\(end) in \(args[1])") }
    let count = Int((Double(end - first) * factor).rounded()), model = VTFrameProcessor()
    try model.startSession(configuration: config)
    let encoder = Process(), pipe = Pipe()
    encoder.executableURL = URL(fileURLWithPath: tool("ffmpeg")); encoder.standardInput = pipe
    encoder.arguments = ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba64le", "-s", "\(W)x\(H)", "-r", rate, "-i", "-", "-vf", "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                         "-c:v", "libx264", "-crf", "10", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "\(args[2])/\(first).mp4"]
    try encoder.run()
    for j in 0..<count {
        let at = min(Double(j) / factor, Double(source.count - 1)), i = Int(at), t = at - Double(i)
        var frame = source[i]
        if i + 1 < source.count && t > 0.96 {
            frame = source[i + 1]
        } else if i + 1 < source.count && t >= 0.04 {
            let a = buffer(config.sourcePixelBufferAttributes), b = buffer(config.sourcePixelBufferAttributes), o = buffer(config.destinationPixelBufferAttributes)
            write(source[i], to: a); write(source[i + 1], to: b)
            let time = { (v: Double) in CMTime(value: Int64(v * 1000), timescale: 24000) }
            guard let fa = VTFrameProcessorFrame(buffer: a, presentationTimeStamp: time(Double(i))), let fb = VTFrameProcessorFrame(buffer: b, presentationTimeStamp: time(Double(i + 1))),
                  let fo = VTFrameProcessorFrame(buffer: o, presentationTimeStamp: time(at)),
                  let job = VTFrameRateConversionParameters(sourceFrame: fa, nextFrame: fb, opticalFlow: nil, interpolationPhase: [Float(t)], submissionMode: .random, destinationFrames: [fo])
            else { stop("the frame model refused the task") }
            let wait = DispatchSemaphore(value: 0)
            var problem: Error?
            model.process(parameters: job) { _, e in problem = e; wait.signal() }
            wait.wait()
            if let e = problem { stop("frame model: \(e)") }
            frame = read(o)
        }
        pipe.fileHandleForWriting.write(frame)
    }
    pipe.fileHandleForWriting.closeFile()
    encoder.waitUntilExit()
    model.endSession()
    print("\(args[2])/\(first).mp4: frames \(first)-\(end - 1) x\(factor) -> \(count) frames")
}
