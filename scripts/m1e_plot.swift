import AppKit
import Charts
import SwiftUI

struct Sample: Decodable, Identifiable {
    let world: String
    let arm: String
    let step: Int
    let metric: String
    let count: Int

    var id: String { "\(world)/\(arm)/\(metric)/\(step)" }
}

struct Trajectories: View {
    let samples: [Sample]
    let arms = ["A", "B", "C", "D β=1", "E β=1"]
    let metrics = ["Canon recall", "Unfamiliar canon intrusion", "Known definitions correct"]
    let colors: [Color] = [
        Color(red: 0.21, green: 0.28, blue: 0.39),
        Color(red: 0.66, green: 0.29, blue: 0.12),
        Color(red: 0.50, green: 0.26, blue: 0.64),
        Color(red: 0.09, green: 0.35, blue: 0.66),
        Color(red: 0.03, green: 0.47, blue: 0.35),
    ]

    var body: some View {
        VStack(alignment: .leading, spacing: 22) {
            VStack(alignment: .leading, spacing: 6) {
                Text("M1e development trajectories").font(.system(size: 28, weight: .semibold))
                Text("Correct or intrusive responses out of 12 at fixed checkpoints").foregroundStyle(.secondary)
            }
            HStack(spacing: 21) {
                ForEach(Array(arms.indices), id: \.self) { i in
                    HStack(spacing: 6) {
                        RoundedRectangle(cornerRadius: 2).fill(colors[i]).frame(width: 19, height: 3)
                        Text(arms[i])
                    }
                }
            }.font(.system(size: 13, weight: .medium))
            ForEach(metrics, id: \.self) { metric in
                VStack(alignment: .leading, spacing: 4) {
                    Text(metric).font(.system(size: 15, weight: .semibold))
                    HStack(spacing: 30) {
                        panel(metric: metric, world: "W0")
                        panel(metric: metric, world: "W1")
                    }
                }
            }
            Text("Optimizer updates · fixed T2 wording for unfamiliar and established terms")
                .font(.system(size: 12)).foregroundStyle(.secondary)
        }
        .padding(28)
        .frame(width: 990)
        .background(.white)
        .environment(\.colorScheme, .light)
    }

    private func panel(metric: String, world: String) -> some View {
        let points = samples.filter { $0.metric == metric && $0.world == world }
        return VStack(alignment: .leading, spacing: 4) {
            Text(world).font(.system(size: 12, weight: .regular, design: .monospaced))
            Chart(points) { point in
                LineMark(
                    x: .value("Update", point.step), y: .value("Responses", point.count),
                    series: .value("Arm", point.arm)
                )
                .foregroundStyle(by: .value("Arm", point.arm))
                .lineStyle(StrokeStyle(lineWidth: 2))
                PointMark(x: .value("Update", point.step), y: .value("Responses", point.count))
                    .foregroundStyle(by: .value("Arm", point.arm)).symbolSize(19)
            }
            .chartForegroundStyleScale(domain: arms, range: colors)
            .chartLegend(.hidden)
            .chartXScale(domain: 0...500)
            .chartYScale(domain: 0...12)
            .chartXAxis {
                AxisMarks(values: [0, 50, 100, 200, 500]) { value in
                    AxisGridLine()
                    AxisValueLabel(anchor: value.as(Int.self) == 500 ? .topTrailing : .topLeading)
                }
            }
            .chartYAxis { AxisMarks(values: [0, 3, 6, 9, 12]) }
            .frame(width: 450, height: 145)
        }
    }
}

try MainActor.assumeIsolated {
    guard CommandLine.arguments.count == 3 else {
        throw CocoaError(.fileReadInvalidFileName)
    }
    let input = URL(fileURLWithPath: CommandLine.arguments[1])
    let output = URL(fileURLWithPath: CommandLine.arguments[2])
    let samples = try JSONDecoder().decode([Sample].self, from: Data(contentsOf: input))
    let renderer = ImageRenderer(content: Trajectories(samples: samples))
    renderer.scale = 2
    guard let image = renderer.cgImage,
          let png = NSBitmapImageRep(cgImage: image).representation(using: .png, properties: [:]) else {
        throw CocoaError(.fileWriteUnknown)
    }
    try png.write(to: output)
}
