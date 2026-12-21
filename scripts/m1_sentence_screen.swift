import Foundation
import NaturalLanguage

struct Scenario: Decodable {
    let id: String
    let family: String
    let split: String
    let kind: String
    let text: String
}

struct Match: Encodable {
    let first: String
    let second: String
    let cosine: Double
}

guard let embedding = NLEmbedding.sentenceEmbedding(for: .english) else {
    fatalError("The local English sentence embedding is unavailable")
}

let input = try JSONDecoder().decode([Scenario].self, from: FileHandle.standardInput.readDataToEndOfFile())
let vectors = input.map { scenario -> [Double] in
    guard let vector = embedding.vector(for: scenario.text) else {
        fatalError("No embedding for \(scenario.id)")
    }
    let norm = sqrt(vector.reduce(0) { $0 + $1 * $1 })
    precondition(norm.isFinite && norm > 0, "Invalid embedding for \(scenario.id)")
    return vector.map { $0 / norm }
}
var pairs: [String: Match] = [:]
for i in input.indices {
    for j in (i + 1)..<input.count {
        let first = input[i]
        let second = input[j]
        if first.split == second.split || first.kind != second.kind { continue }
        let score = zip(vectors[i], vectors[j]).reduce(0.0) { $0 + $1.0 * $1.1 }
        let key = [first.family, second.family].sorted().joined(separator: "|")
        if score > (pairs[key]?.cosine ?? -2) {
            pairs[key] = Match(first: first.id, second: second.id, cosine: score)
        }
    }
}
let ranked = pairs.values.sorted {
    if $0.cosine != $1.cosine { return $0.cosine > $1.cosine }
    if $0.first != $1.first { return $0.first < $1.first }
    return $0.second < $1.second
}
let output = Array(ranked.prefix(15))
FileHandle.standardOutput.write(try JSONEncoder().encode(output))
