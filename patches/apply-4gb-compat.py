#!/usr/bin/env python3
from pathlib import Path

def replace_once(path: str, old: str, new: str) -> None:
    file = Path(path)
    source = file.read_text()
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one exact match, found {count}")
    file.write_text(source.replace(old, new, 1))

replace_once(
    "native/ios-app/Poki/History/BacktapeModel.swift",
    """    /// MLX needs a real GPU and room for about 1 GB of weights beside the app: an iPhone with 6 GB
    /// of memory or more (the page says so, see `requirement`).
    nonisolated static var supported: Bool {
        #if canImport(MLXLLM) && !targetEnvironment(simulator)
        return ProcessInfo.processInfo.physicalMemory >= 5_500_000_000
        #else
        return false
        #endif
    }""",
    """    /// Whether this build can attempt MLX on a physical device. Memory is a recommendation,
    /// not a hard block: devices below 6 GB may fail to load a model or be terminated by iOS.
    nonisolated static var supported: Bool {
        #if canImport(MLXLLM) && !targetEnvironment(simulator)
        return true
        #else
        return false
        #endif
    }

    /// Six gigabytes remains the recommended configuration, but no longer blocks an attempt.
    nonisolated static var memoryRecommended: Bool {
        ProcessInfo.processInfo.physicalMemory >= 5_500_000_000
    }""",
)

replace_once(
    "native/ios-app/Poki/History/BacktapeModel.swift",
    "                    generateParameters: GenerateParameters(maxTokens: maxTokens, temperature: temperature),",
    """                    generateParameters: GenerateParameters(
                        maxTokens: Self.memoryRecommended ? maxTokens : min(maxTokens, 64),
                        temperature: temperature
                    ),""",
)

replace_once(
    "native/ios-app/Poki/Settings/LocalModels.swift",
    """                    if !BacktapeModel.supported {
                        Text("This iPhone does not have the memory to run a downloaded model.")
                    } else {""",
    """                    if !BacktapeModel.supported {
                        Text("This build cannot run MLX models on this device.")
                    } else if !BacktapeModel.memoryRecommended {
                        Text("Experimental on this iPhone: it has less than 6 GB of memory. You can still download and try a model, but loading may fail or iOS may close Poki. Qwen 3 1.7B is the lighter option.")
                    } else {""",
)

replace_once(
    "native/ios-app/Poki/Settings/LocalModels.swift",
    'LabeledContent("Requires", value: AppLocalization.text("iPhone with 6 GB of Memory"))',
    'LabeledContent("Recommended", value: AppLocalization.text("iPhone with 6 GB of Memory"))',
)

replace_once(
    "native/ios-app/Poki/Settings/LocalModels.swift",
    '        if !BacktapeModel.supported { return "This iPhone does not have enough memory to run this model." }',
    '        if !BacktapeModel.supported { return "This build cannot run MLX models on this device." }\n'
    '        if !BacktapeModel.memoryRecommended { return "This iPhone has less than the recommended 6 GB of memory. You can still try this model, but loading may fail or iOS may close Poki. Qwen 3 1.7B uses less memory than Qwen 3.5 2B." }',
)

for path in (
    "native/ios-app/Poki/History/BacktapeModel.swift",
    "native/ios-app/Poki/Settings/LocalModels.swift",
):
    text = Path(path).read_text()
    if "memoryRecommended" not in text:
        raise SystemExit(f"{path}: compatibility edit did not apply")


replace_once(
    ".github/actions/build-ipa/action.yml",
    """        if [ "$(printf '%s\\n' 27.1 "$SDK" | sort -V | head -1)" != 27.1 ]; then
          echo "::error::The iOS SDK is $SDK. Poki needs 27.1 or later to fill the iPhone Duo's displays; run this job on the xcode-27 runner."
          exit 1
        fi""",
    """        if [ "$(printf '%s\\n' 27.1 "$SDK" | sort -V | head -1)" != 27.1 ]; then
          echo "::warning::Using iOS SDK $SDK for this non-Duo experimental build."
        fi""",
)

print("4GB experimental MLX changes and non-Duo SDK override applied and verified.")
