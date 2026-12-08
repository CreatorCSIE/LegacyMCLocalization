# LegacyMCLocalization — Development Plan

> **Project:** LegacyMCLocalization  
> **Full Name:** Legacy Minecraft Localization Agent  
> **Status:** Early Development  
> **Plan Version:** Draft 0.3  
> **Last Updated:** 2026-12-06  
> **License:** GNU General Public License v3.0

---

## 1. Project Overview

### 1.1 Project Introduction

LegacyMCLocalization is an independent Java Agent project designed to provide runtime localization support for historical versions of Minecraft Java Edition, primarily covering the Classic, Indev, Infdev, Alpha, Beta, and Release Candidate eras.

The project aims to introduce localized text rendering into legacy Minecraft versions without modifying the original game JAR files or rewriting their internal text resources.

Instead of replacing strings throughout the game, LegacyMCLocalization intercepts text rendering operations and performs dictionary lookups immediately before visible text is drawn.

The project combines:

- Runtime Java bytecode instrumentation.
- Version-specific rendering-entry identification.
- Automatically derived localization dictionaries.
- Manually maintained localization supplements.
- Unicode glyph and font integration.
- Runtime miss logging and compatibility telemetry.
- Optional coexistence with existing localization and font patches.

### 1.2 Core Objectives

1. Provide runtime localization for historical Minecraft versions.
2. Avoid modifying or redistributing original Minecraft JAR files.
3. Minimize version-specific implementation through behavioral fingerprints.
4. Reuse official Java 1.1 language resources as a dictionary baseline.
5. Support text that cannot be covered by automatically derived dictionaries.
6. Integrate missing glyph support where the original font implementation is insufficient.
7. Preserve original rendering behavior when localization is unavailable or fails.
8. Establish a reproducible compatibility and verification process.

### 1.3 Non-Goals

The following are outside the initial project scope:

- Rewriting Minecraft's internal language system.
- Translating every internal game string regardless of visibility.
- Modifying original game JAR files.
- Replacing the entire Minecraft rendering engine.
- Providing a complete replacement for every historical font implementation.
- Guaranteeing bidirectional text layout for Arabic, Hebrew, and similar scripts.
- Distributing official Minecraft assets or game files.
- Replacing existing mobile localization solutions where they already work reliably.

### 1.4 Design Philosophy

LegacyMCLocalization follows several fundamental principles:

**Runtime-first:** Localization takes place during rendering, not through permanent game-file modification.

**Version-aware:** Compatibility is determined through behavioral fingerprints and actual verification, not class names alone.

**Dictionary-driven:** Translation is based on the actual visible string rather than a manually maintained resource-key whitelist.

**Fail-open:** Any localization failure should return the original English rendering path.

**Non-invasive:** The agent should remain independent of the game and other launcher projects.

**Evidence-driven:** Every compatibility claim must be supported by reproducible static or runtime evidence.

---

## 2. Design Principles & Failure Model

### 2.1 Runtime Replacement

The primary operation is:

1. Receive the complete string at a rendering entry.
2. Determine whether it belongs to a non-translatable category.
3. Look up the original string in the active dictionary.
4. Return the translated string if a valid entry exists.
5. Otherwise return the original string unchanged.

Conceptually:

```java
String localize(String input) {
    if (input == null || isDoNotTranslate(input)) {
        return input;
    }

    String translated = dictionary.get(input);

    return translated != null ? translated : input;
}
```

This is a conceptual example, not a commitment to a specific implementation.

### 2.2 Visible-String Principle

The project does not rely on manually enumerating every possible GUI string.

A string becomes a localization candidate only when it actually reaches an instrumented rendering entry.

This naturally limits dictionary lookups to text that the game attempts to display.

The principle also allows future versions and previously unknown GUI elements to benefit from existing dictionary entries without requiring a complete resource-key inventory.

### 2.3 Fail-Open Model

The localization system must never become a critical dependency of Minecraft's rendering loop.

| Failure | Expected behavior |
|---|---|
| Dictionary miss | Return original string |
| Null input | Return original input |
| Unsupported format | Preserve original input |
| Missing glyph | Use the game's normal fallback behavior |
| Fingerprint mismatch | Do not install the corresponding hook |
| Hook installation failure | Disable localization for the affected compatibility profile |
| Runtime localization exception | Disable localization and preserve original rendering |
| Resource loading failure | Fall back to the original font/resource path |

A runtime failure should not repeatedly trigger expensive exception handling on every frame.

Where practical, the affected localization subsystem should enter a permanently disabled state for the current process.

### 2.4 Atomic Hook Activation

The rendering architecture requires two cooperating operations:

- Text replacement.
- String-width calculation.

They must not be activated independently when doing so could produce inconsistent layouts.

The agent should validate both hook installations before enabling the complete localization path.

Phase 0 live verification confirmed the importance of the width leg: localized width handling must follow the translated string rather than continue using the original English width.

If either hook cannot be installed or verified, the compatibility profile should remain disabled or fall back to a safe rendering-only mode only when that mode has been explicitly proven not to cause layout inconsistencies.

### 2.5 Idempotency

The implementation must prevent repeated localization of already translated strings.

This matters because rendering and width calculation may independently receive the same text, and some game paths may reuse translated output.

The implementation must define how it distinguishes:

- Original English strings.
- Already localized strings.
- Strings that happen to be identical in both languages.
- Strings containing preserved formatting codes.

A translated result must not accidentally enter a second translation pass and produce an unintended result.

### 2.6 Transformer-Order Awareness

Transformer registration order is part of the runtime compatibility contract.

The agent must not assume that its transformer receives original class bytes or that another agent's transformation will necessarily run after its own.

The established desktop JVMTI behavior is a forward registration chain: transformers execute in registration order, and each transformer receives the output produced by the preceding transformer.

Consequently, compatibility profiles involving other transformation agents must define the expected registration relationship explicitly.

The detailed coexistence contract is specified in §8.4.

---

## 3. Evidence & Reference Baseline

### 3.1 Evidence Sources

The project uses the following evidence sources:

1. Original Minecraft JAR files.
2. Bytecode inspection with `javap` and equivalent tools.
3. Reproducible class and method fingerprint analysis.
4. Runtime instrumentation tests.
5. Visual rendering tests.
6. Official Minecraft Java 1.1 language and font resources.
7. Existing localization and font-patch implementations.
8. Related project research from MCWorldAgent and Seashore-Launcher.
9. Controlled coexistence experiments recorded in `docs/research/phase1/`.

Original JAR files and their SHA-1 values form the primary evidence baseline for version identification.

Readable source trees may be used for structural comparison, but they must not replace the original JAR as the authoritative source for bytecode claims.

Detailed investigation evidence is maintained in the corresponding case files. This plan records conclusions and decisions rather than duplicating the complete investigation records.

### 3.2 Initial Static Investigation

The initial rendering-entry investigation covered 13 representative versions:

- Classic c0.27_st
- Classic c0.30-c
- Infdev inf-20100327
- Beta b1.0
- Beta b1.5_01
- Beta b1.7.3
- Beta 1.9-pre1
- Beta 1.9-pre2
- Beta 1.9-pre3-1402
- Beta 1.9-pre4-1435
- Beta 1.9-pre5
- Beta 1.9-pre6
- Release 1.1

The static investigation identified a common rendering shape across all 13 samples.

The relevant public rendering methods receive a complete `String` before entering the character-processing loop.

Live verification subsequently confirmed the rendering-entry strategy in:

- Beta b1.7.3
- Beta 1.9-pre6
- Release 1.0.0-rc1

This establishes live evidence for the representative versions listed above. It does not imply that all 13 statically investigated versions have completed live verification.

### 3.3 Important Findings

The investigations established the following findings:

- Classic and Infdev use `&` as the formatting-code introducer.
- Beta and later samples use `§`.
- `§k` appears in the pre6 sample and requires separate handling.
- FontRenderer class names and field names are not stable across versions.
- Width-table fields must be identified through type and initialization behavior rather than obfuscated names.
- Infdev 20100327 has a display-list implementation limited to the original 0–255 character range.
- GUI centering and button rendering may calculate string width before calling the actual drawing method.
- A drawing-only hook is therefore insufficient to guarantee correct localized alignment.
- The injection face has different language-resource characteristics across the investigated generations:
  - Classic c0.30-c and Infdev: 0 language files; visible strings are hardcoded through `ldc` strings.
  - Beta b1.7.3: 2 language files (`en_US` and `stats_US`), English-only.
  - Release 1.1: 56 language files.
- The Java 1.1 language data is used as a dictionary bridge and control anchor for Z1 derivation. It is not a runtime language-resource dependency of early versions. The dictionary hook and glyph path do not need to load `lang/` resources from the injection face.

The language-file distinction is important to the multilingual architecture: the availability of additional Java 1.1 language data is independent of QCL's runtime language or font-resource mechanism.

### 3.4 Current Hypotheses and Evidence Status

| ID | Hypothesis | Current status |
|---|---|---|
| H1 | A stable complete-string rendering observation point exists across supported generations | Confirmed live in b1.7.3, b1.9-pre6, and 1.0.0-rc1 |
| H2 | Java 1.1-derived dictionaries provide useful coverage for older-era strings | Z1 hit-rate investigation completed; measured coverage is recorded in the case file. No broader coverage claim is made here |
| H3 | Localized string width can be made consistent throughout the rendering pipeline | Confirmed live: the width leg follows translated width |
| H4 | Dynamically supplied resources can be discovered through the game's resource-loading path | Confirmed on desktop for boot/a shadowing and appended-resource visibility; Applet launch form remains open |
| H5 | LegacyMCLocalization can coexist with other agents and font transformations | Q1/Q2/Q2b controlled coexistence experiments support the tested registration-order and patch scenarios with medium-high confidence; actual QCL-agent-body and Classic/Infdev `&`-band cases remain open |

H4 is specifically a desktop result. It must not be generalized to the Applet launch form until that form is tested.

H5 must be interpreted within the tested scope. The controlled experiments improve confidence in the tested coexistence paths, but they do not establish universal compatibility with every QCL implementation or every historical font path.

The earlier three-version M2b co-run observation recorded approximately 4.6 million hook calls. This result is consistent with the corrected forward transformer-order semantics and does not require the previously assumed reverse-order explanation.

### 3.5 Evidence Status Terminology

All technical claims should use explicit status labels:

- **Confirmed:** Supported by reproducible source inspection or runtime evidence.
- **Observed:** Seen during a test or co-run, but not established as a controlled or universal result.
- **To Verify:** A hypothesis that has not yet been sufficiently tested.
- **Proposed:** A planned implementation without sufficient validation.
- **Deferred:** Intentionally postponed.
- **Rejected:** Investigated and determined unsuitable.

The project must not silently convert a proposed solution or limited observation into a confirmed general capability.

---

## 4. Compatibility Strategy

### 4.1 Behavioral Fingerprints

Compatibility detection must not rely on obfuscated class names or method names.

The fingerprint combines:

- Class structure.
- Field types.
- Field initialization patterns.
- Method descriptors.
- Method invocation relationships.
- Formatting-code constants.
- Font-related string constants.
- Character-width lookup behavior.

For example, a candidate FontRenderer may contain:

- An integer-array field used as a character-width table.
- A construction pattern involving `sipush 256` and `newarray int`.
- A formatting-code character pool such as `0123456789abcdef`.
- A pair of drawing methods receiving `String` arguments.
- A method that calculates the width of a string.

These features should be evaluated together.

No single feature should be considered sufficient for identifying a supported rendering implementation.

### 4.2 Version Profiles

Each supported version should have an independently identifiable compatibility profile.

A profile may contain:

- Version identifier.
- Original JAR SHA-1.
- Expected class fingerprint.
- Expected rendering-method fingerprint.
- Expected width-method fingerprint.
- Formatting-code configuration.
- Font resource configuration.
- Known incompatibilities.
- Verification status.
- Transformer coexistence requirements where applicable.

### 4.3 Support Levels

The project uses the following compatibility levels:

| Level | Meaning |
|---|---|
| Scanned | Static investigation completed |
| Hook Verified | Runtime hooks successfully identified and installed |
| Localization Verified | Translated text successfully rendered |
| Compatibility Verified | Rendering, width, formatting, and resource behavior passed |
| QCL Coexistence Verified | Additional coexistence tests passed |

A version must not be described as fully supported merely because its FontRenderer was identified.

### 4.4 Version Expansion

Version expansion should proceed through representative generations before filling every intermediate release.

Priority should be determined by:

- Historical importance.
- Structural differences.
- Availability of reliable original JAR files.
- Existing evidence.
- Expected implementation reuse.
- User demand.

The initial 13-version investigation is a representative matrix, not a promise that every version will immediately receive full support.

---

## 5. Agent Runtime Architecture

### 5.1 Independent Java Agent

LegacyMCLocalization should be distributed as an independent Java Agent JAR.

The initial runtime entry point is `premain`.

The project should not depend on MCWorldAgent's runtime classes, configuration implementation, or lifecycle.

Both projects may share research methods and compatible external metadata formats, but neither should require the other to function.

### 5.2 Proposed Runtime Components

The logical architecture is divided into the following modules:

```text
LegacyMCLocalization
│
├── agent
│   ├── Agent
│   ├── AgentConfig
│   └── AgentLifecycle
│
├── instrumentation
│   ├── Transformer
│   ├── FingerprintMatcher
│   ├── HookInstaller
│   └── CompatibilityProfile
│
├── localization
│   ├── LocalizationService
│   ├── Dictionary
│   ├── DictionaryLoader
│   ├── FormatCodeHandler
│   └── DoNotTranslate
│
├── font
│   ├── FontProfile
│   ├── GlyphResourceLoader
│   ├── WidthResolver
│   └── ResourceInjector
│
├── telemetry
│   ├── MissLogger
│   ├── RuntimeDiagnostics
│   └── CompatibilityReport
│
└── resources
    ├── dictionaries
    ├── fingerprints
    └── font metadata
```

This is a logical module layout. The final package structure may change after implementation findings.

### 5.3 Rendering Hook

The primary hook is located at the earliest stable point where the complete visible string is available.

The preferred candidates are the public drawing wrappers for:

- `drawStringWithShadow`
- `drawString`

The exact method selection must be verified for each compatibility profile.

The implementation should avoid unnecessarily modifying lower-level per-character rendering routines.

### 5.4 String-Width Hook

The second hook handles width calculation.

This is necessary because many GUI components calculate the width of the original English string before drawing it.

For example:

```text
Original string
      |
      v
getStringWidth("Options")
      |
      v
Calculate centered X coordinate
      |
      v
drawString("Options", X, Y)
```

If only the drawing method is intercepted, the text may be translated while retaining the original English width.

The implementation therefore applies the same localization decision to both drawing and width calculation.

Live verification confirmed that the width leg must follow the translated string's width.

The width method must also preserve the game's original formatting-code handling.

### 5.5 Hook Consistency

The rendering and width paths must use the same dictionary and formatting rules.

The implementation should avoid:

- Translating a string twice.
- Calculating width from one translation and drawing another.
- Applying different formatting-code rules between the two paths.
- Enabling one hook while the other is known to be incompatible.

The exact mechanism for sharing translation results remains an implementation decision.

### 5.6 Runtime Diagnostics

The agent should expose enough diagnostic information to establish:

- Which compatibility profile was selected.
- Which fingerprints matched.
- Which hooks were installed.
- Whether font resources were discovered.
- Which dictionary was loaded.
- How many strings were translated.
- How many strings missed.
- Whether a subsystem entered a disabled state.
- Whether an expected hook was never reached after installation.

Diagnostics should remain lightweight and should not significantly affect rendering performance.

---

## 6. Dictionary Pipeline

### 6.1 Dictionary Sources

The dictionary system uses three logical layers:

- Z1: Automatically derived language entries.
- Z2: Manually translated entries for ambiguous or version-drifted text.
- Z3: Era-specific supplements and explicit exclusions.

This structure separates mechanically reusable translations from manually maintained localization work.

### 6.2 Z1: Java 1.1 Language Snapshot

The official Java 1.1 language resources serve as the initial dictionary baseline.

The generation process should:

1. Extract the language entries from the local Java 1.1 client JAR.
2. Read the English source values.
3. Read corresponding target-language values.
4. Match entries using the English value.
5. Generate a value-to-value dictionary.
6. Classify ambiguous mappings.
7. Export a reproducible dictionary artifact.

The dictionary is based on text values rather than resource keys.

The Java 1.1 language snapshot is a derivation source and control anchor. It is not a runtime `lang/` dependency for early versions.

### 6.3 Matching Categories and Runtime Gating

Z1 entries are classified into three categories.

**Exact**

The English source values are identical.

The target-language value can be used automatically when the mapping is unambiguous.

**Normalized**

The English source values become identical after explicitly defined normalization.

Normalization may include whitespace and formatting-related differences.

The normalization rules must be conservative and reproducible.

**Ambiguous**

Multiple source entries share the same English value but produce different target-language values.

Ambiguous entries must not automatically select the first matching value.

They should be placed into a manual Z2 review queue.

The runtime dictionary loader applies an explicit classification gate:

- `OK` and `SHADOW` rows may enter the runtime dictionary.
- `AMBIGUOUS` rows are excluded.
- `PLACEHOLDER-MISMATCH` rows are excluded.

This prevents unresolved or invalid mappings from leaking into runtime localization.

### 6.4 Z2: Manual Corrections

Z2 handles cases where:

- The English wording changed between versions.
- The same English string has multiple possible translations.
- The Java 1.1 snapshot does not contain the relevant text.
- Historical terminology requires a deliberate translation decision.

Manual entries should be version-aware where necessary.

### 6.5 Z3a: Era-Specific Supplements

Z3a covers strings that exist only in particular historical generations or are absent from the Java 1.1 language baseline.

Examples may include:

- Historical GUI labels.
- Version-specific gameplay messages.
- Era-specific options.
- Historical loading and world-generation text.

Entries should be collected through actual runtime observations rather than an unrestricted manual whitelist.

### 6.6 Z3b: Do Not Translate

Certain strings must remain unchanged.

The exclusion categories include:

- Splash text and its variants.
- Easter-egg strings.
- Formatting-only strings.
- Resource paths.
- URLs.
- Placeholder-only content.
- Randomized formatting sequences.
- Editable `GuiTextField` initial values where editing-state rendering produces composite strings.
- Other strings explicitly designated as non-localizable.

The editable-field exclusion is implemented through key-based removal using `DNT_KEYS` in the Z1 derivation pipeline. It is intended to prevent inconsistent translation of editable initial values and their focused-state composite renderings.

Formatting placeholders such as `%s`, `%1$s`, and `%d` must remain intact.

The exact exclusion rules may vary by generation.

### 6.7 Formatting-Code Compatibility

Formatting-code handling must be generation-aware.

Initial families:

| Generation | Formatting introducer |
|---|---|
| Classic / Infdev | `&` |
| Beta and later | `§` |

Additional behavior:

- `§k` must be treated specially for generations where it exists.
- Formatting codes must not be translated as ordinary text.
- Formatting sequences must be preserved in the translated result.
- Multiple formatting codes must retain their original order and behavior.
- Width calculation must ignore formatting codes in the same manner as the original game.

The Classic / Infdev `&`-band implementation must account for the selected Unicode width architecture: direct indexing into the 65536-entry width table, rather than a QCL-style 256-to-4096 slot expansion.

### 6.8 Composite-String Countermeasures

Composite strings can be produced by GUI code before reaching the rendering hook.

The current investigation defines four countermeasure approaches, A/B/C/D.

D is a longest-key segment-replacement fallback for static concatenation surfaces, such as slider labels and hint lines.

The editable-field flicker case is handled separately through Z3b key exclusion. D is not a replacement for that DNT decision.

The broader use of D for static concatenation surfaces remains an open Phase 1 coverage decision. It must not be treated as a universally enabled translation rule without further validation.

### 6.9 Miss Logging

Dictionary misses are important research data.

The miss logger should record:

- Original string.
- Compatibility profile.
- Version identifier.
- Relevant formatting characteristics.
- Occurrence count.
- Optional context when available.

Repeated strings should be aggregated rather than producing an unbounded log for every rendered frame.

Miss logs become the primary input for Z2 and Z3a expansion.

### 6.10 Dictionary Reproducibility

Dictionary generation should be reproducible.

The project should retain:

- Original language-resource provenance.
- Extraction tool version.
- Normalization rules.
- Matching classifications.
- Manual overrides.
- DNT key definitions and audit information.
- Generated dictionary version.

The prototype dictionary pipeline is reproducible through the project scripts. The current Z1 derivation applies DNT key removal, and the generated dictionary is regenerated with that exclusion applied.

The project must not redistribute official Minecraft JAR files or extracted proprietary assets as part of its release.

---

## 7. Glyph & Font Integration

### 7.1 Problem Definition

Translating a string does not guarantee that the game can render it.

Historical Minecraft font implementations have different limitations in:

- Character indexing.
- Glyph availability.
- Glyph width calculation.
- Texture-page management.
- Character-range coverage.
- Display-list generation.

Font integration is therefore a separate subsystem from dictionary replacement.

### 7.2 Architecture Decision: Native Java 1.1 Unicode Path

The selected implementation route is to backport the native Java 1.1 Unicode rendering path into the injection face.

QCL is retained as a research reference and as a coexistence detection target. Its virtual slot-table mechanism is not the selected glyph architecture.

The chosen data and resource shape is:

- Direct code-point indexing into `glyph_sizes.bin[65536]`, following Java 1.1's `e[char]` model.
- On-demand Unicode page loading keyed by `char >> 8`.
- Page resource naming in the form `/font/glyph_%02X.png`.
- Each page is 256×256 pixels, containing a 16×16 grid of 16×16-pixel glyph cells.

**Glyph-cell dimensions must not be confused with final on-screen glyph dimensions.**

The previous plan's claim that QCL provides a verified full-16px rendering correction is withdrawn. The QCL rendering behavior measured in the Phase 0 C2 correction is half-scale with clipping, not a demonstrated full-16px fix.

Consequently:

- QCL is not evidence that the full-16px rendering issue has been solved.
- The selected native Java 1.1 backport does not inherit QCL's rendering-scale behavior as an assumed fix.
- The actual texture-quad scale, clipping behavior, and visible glyph dimensions must be established from the native rendering path and validated independently.
- No full-16px rendering guarantee is made until that behavior has been directly verified.

### 7.3 Glyph Resource and Coverage Model

The native Java 1.1 path uses direct indexing across a 65536-entry width table and does not impose QCL's 4096-slot budget.

The official Java 1.1 font asset set contains 222 Unicode glyph pages and its corresponding `glyph_sizes.bin`.

The page set covers the BMP scripts represented by the official Java 1.1 language resources. This does not mean that every Unicode code point or every script is supported.

Glyph pages are loaded on demand using the high byte of the character value:

```text
page = char >> 8
resource = /font/glyph_%02X.png
```

The implementation must ensure that the game's actual font rendering path can discover the required resources and that width lookup agrees with rendered glyphs.

If a required page is absent from the official 222-page set, a self-authored bitmap page may be supplied. Missing pages must be skipped safely without crashing the game.

### 7.4 Width Resolution

The chosen width model is the 65536-entry direct-index table following Java 1.1's `e[char]` model.

The implementation must account for:

- Existing ASCII widths.
- Width values for newly available glyphs.
- Formatting-code skipping.
- Version-specific width behavior.
- Width-table initialization.
- Character ranges beyond the original 256-entry table.
- Consistency between the width calculation and the actual glyph rendering path.

The previously investigated 256-to-4096 width-table expansion belongs to QCL's slot-table approach and is no longer the project's implementation direction.

The selected architecture does not use a `font.txt` slot budget.

### 7.5 Resource Loading

Phase 0 established that resource visibility and resource shadowing are different behaviors.

`Instrumentation.appendToSystemClassLoaderSearch()` makes appended resources visible, but does not shadow same-named resources already present in the game JAR. The game JAR remains earlier in the classpath.

The selected desktop resource channel for shadowing existing game resources is:

`-Xbootclasspath/a`

The relevant behavior is:

- Appended system-class-loader resources are additive.
- Existing game resources require a shadowing path.
- Boot classpath append provides the required parent-first resource delegation for the tested desktop launch form.
- Multiple boot/a entries can be stacked without conflict in the tested configuration.
- Class shadowing through boot/a is not a substitute for transforming a game class.

A boot-defined class cannot see game-domain classes across the relevant class-loader boundary. Replacing a game class's bytes must therefore use an ASM transformer.

Transformer hooks remain the appropriate fallback when a read-point or game-class behavior must be changed.

The Applet launch form remains unverified and is tracked as Phase 1 debt.

### 7.6 Font Compatibility Profiles

Font configuration should be version-specific where necessary.

A font profile may contain:

- Character-range information.
- Width-table behavior.
- Glyph resource paths.
- Texture-page layout.
- Rendering scale and quad geometry.
- Clipping behavior.
- Formatting-code behavior.
- Known limitations.
- QCL detection and coexistence information.

### 7.7 Text Direction and Unicode Limitations

Initial development focuses on left-to-right scripts.

The current per-character rendering pipeline does not support surrogate-pair composition. Non-BMP characters are therefore unreachable through the selected path.

The implementation does not provide E0–F8 private-use glyph pages.

Arabic and Hebrew page availability does not imply that shaping, joining, or bidirectional layout works. Full bidirectional layout and complex script shaping remain non-goals.

The supported glyph range is consequently bounded by the selected per-character path and the available page set. Missing pages require self-authored bitmap resources; their absence must not crash rendering.

---

## 8. Runtime Integration & Coexistence

### 8.1 Launcher Independence

LegacyMCLocalization should work as an independent Java Agent.

The initial development and testing environment may use Attic and its existing legacy-version launch chain.

However, the project should not require Attic-specific runtime modifications.

The expected integration model is a standard Java Agent argument.

### 8.2 Data and Resource Placement

The project should support a configurable location for:

- Agent JAR.
- Dictionary files.
- Additional font resources.
- Runtime logs.
- Compatibility diagnostics.

The implementation must not assume that the game is always launched from a particular working directory.

### 8.3 QCL Coexistence Detection

QCL remains an important reference implementation and coexistence target, but it is no longer the selected glyph implementation route.

The agent implements three QCL detection states.

**Present**

Present is established through two complementary probes:

1. Bytecode-side detection of `/font/glyph_*` `ldc` string literals. This probe is independent of obfuscated class and member names.
2. A premain probe of the `font.txt` CJK character table.

The two paths provide complementary evidence for the presence of QCL-related font resources or patch behavior.

**Compatible**

Compatible is established when all of the following conditions hold:

- Present has been established.
- The expected FontRenderer shape is matched.
- The `§` formatting family is detected.

When these conditions hold, the agent selects **dict-only mode** and suppresses its own glyph leg.

This avoids installing a competing glyph implementation when the detected QCL environment is treated as compatible.

**Verified**

Verified is reached after Compatible when the dictionary hook is actually called for the first time.

This distinguishes a structurally compatible environment from one where the expected runtime hook has demonstrably been reached.

**UNVERIFIED diagnostic**

The agent also reports an `UNVERIFIED` negative state when an expected hook has been installed but receives no calls within the 30-second observation window.

The diagnostic identifies the possibility that a later full-replacement agent has swallowed the hook.

`UNVERIFIED` is a diagnostic state, not a fourth positive compatibility level. It must not be interpreted as Verified or as proof that QCL is absent.

### 8.4 Coexistence Requirements and Transformer Ordering

#### 8.4.1 Registration-Order Semantics

The earlier plan stated that the last registered transformer runs first. That statement is withdrawn.

Controlled b1.7.3 live experiments using both registration orders established the following behavior:

- JVMTI `ClassFileLoadHook` transformations execute in registration order.
- The first registered transformer executes first.
- Each subsequent transformer receives the bytecode produced by the preceding transformer.
- The final class definition uses the output of the last transformer in the chain.

The ordering is therefore a forward, chained transformation pipeline.

This is a verified runtime contract for the tested environment and must be reflected in agent-coexistence design.

#### 8.4.2 Coexistence with Full-Replacement Font Agents

When coexisting with a full-replacement font agent, LegacyMCLocalization must be registered **after** that agent.

For command-line ordering, the full-replacement agent must appear before LegacyMCLocalization.

Example:

```text
-javaagent:full-replacement-font-agent.jar
-javaagent:legacy-mc-localization-agent.jar
```

The reason is the forward transformation chain:

1. The full-replacement agent transforms the original class.
2. LegacyMCLocalization receives the patched class bytes.
3. LegacyMCLocalization can then identify the patched rendering structure and weave its hooks into that output.

If LegacyMCLocalization is registered before the full-replacement agent:

1. LegacyMCLocalization transforms the original class.
2. The later full-replacement agent receives that output.
3. Its full replacement can discard the earlier hook.
4. The localization hook receives no calls.

The controlled failure case produced zero hook calls, left the menu entirely English, and did not crash the game.

Therefore, the required coexistence rule is:

**Full-replacement font agent first; LegacyMCLocalization afterward.**

This rule applies to the tested full-replacement transformation model. Other transformer implementations must be evaluated according to their actual bytecode behavior.

#### 8.4.3 Idempotency and Transformation Input

The implementation must account for the fact that its input may already contain transformations from earlier agents.

Fingerprint matching and transformation logic must therefore distinguish:

- Original game bytecode.
- Bytecode modified by a compatible upstream agent.
- Bytecode already containing LegacyMCLocalization hooks.
- Bytecode replaced by a downstream agent.

Transformations must not assume that the class input is always the original JAR definition.

Idempotency checks must prevent duplicate hook insertion while still allowing the agent to recognize supported upstream patches.

#### 8.4.4 Coexistence Evidence and Remaining Limits

The Q1/Q2/Q2b controlled experiments cover the following scenarios:

- No QCL.
- QCL present but compatibility initially unknown.
- Compatible-state classification.
- Runtime transition to Verified.
- Existing font patch behavior.
- Different transformer registration orders.

These controlled results raise confidence in the tested coexistence behavior to medium-high.

The following evidence is still missing:

- Direct evidence from the actual QCL agent body using its Javassist in-place patching mechanism.
- A real QCL sample combined with the Classic / Infdev `&` formatting band.

The controlled full-replacement proxy tests must not be presented as proof that every behavior of the actual QCL agent body has been verified.

### 8.5 Relationship with MCWorldAgent

MCWorldAgent and LegacyMCLocalization are independent projects.

Potential shared research contracts include:

- Version identification through JAR SHA-1.
- Version metadata.
- Behavioral fingerprinting methodology.
- Reproducible bytecode investigation.
- Compatibility evidence formats.

LegacyMCLocalization should maintain its own font-specific fingerprint registry.

It must not depend on MCWorldAgent being installed or active.

### 8.6 Relationship with Seashore-Launcher

QCL here means the standalone upstream project [ALLEN201123/Quanta-Craft-Launcher](https://github.com/ALLEN201123/Quanta-Craft-Launcher) — not a Seashore-owned component; Seashore hosts it under `reference/` and this repo inherits some of QCL's assets (glyph pages, legacy_cn dictionaries, coexistence detection).

Seashore-Launcher provides useful historical references:

- `LegacyChinesePack`.
- Existing QCL integration.
- Historical localization dictionaries.
- Existing manual translations.
- Existing compatibility exclusions.

These resources should be reviewed for reusable localization knowledge.

Old whitelist behavior must not be copied without review because it may both miss visible strings and translate content that should remain unchanged.

---

## 9. Development Roadmap

The roadmap is evidence-driven.

Phase completion means that its exit criteria have been satisfied, not merely that code has been written.

### Phase 0 — Research & Feasibility

**Objective:** Establish whether the proposed architecture is technically viable.

| Investigation | Objective | Result |
|---|---|---|
| ① Rendering Entry Shape Matrix | Identify stable complete-string rendering points | Static 13-version investigation completed; live verification completed for b1.7.3, b1.9-pre6, and 1.0.0-rc1 |
| ② Z1 Dictionary Hit Rate | Measure automatic dictionary coverage | Completed; measurement and detailed result are in the case file |
| ③ Glyph Width Recalculation | Verify localized width behavior | Completed |
| ④ Live Verification | Validate actual rendering and coexistence | Completed 2026-12-05, including M2b rework batch |
| ⑤ String Pipeline Fidelity | Verify formatting and placeholder preservation | Static side completed; live matrix executed in ④: 6 PASS / 10 SKIP / 0 FAIL |
| ⑥ ClassLoader Visibility | Verify appended resource discovery | Completed; resource shadowing behavior and selected desktop channel clarified |

**Hypothesis results:**

- H1: Confirmed live.
- H2: Z1 hit-rate measurement completed; the measured result remains documented in the case file.
- H3: Confirmed live; the width leg follows translated width.
- H4: Confirmed on desktop for boot/a shadowing and appended-resource visibility. Applet launch form remains open.
- H5: Controlled coexistence experiments Q1/Q2/Q2b support the tested scenarios with medium-high confidence. Actual QCL-agent-body and Classic/Infdev `&`-band evidence remain open.

**Phase status:** Closed on 2026-12-05.

**Exit criteria:**

- The rendering observation point is verified in representative live versions.
- Width handling has a validated implementation strategy.
- Dictionary coverage has been measured.
- Resource visibility and shadowing behavior have been tested.
- QCL and multi-agent coexistence findings have been documented with appropriate confidence.
- Known limitations and unsupported cases are explicitly recorded.

Phase 0 does not require every hypothesis to succeed or every investigation row to pass.

A skipped test remains an explicit limitation or follow-up item. It must not be silently treated as a pass.

### Phase 1 — Minimum Viable Agent

**Objective:** Implement the smallest functional runtime localization agent using the Phase 0 architecture decisions and Phase 1 coexistence findings.

Planned work:

- Establish project build structure.
- Maintain reproducible builds through `java/agent/build.ps1`.
- Implement `premain`.
- Implement agent configuration.
- Implement compatibility-profile selection.
- Implement behavioral fingerprint matching.
- Implement rendering and width hooks as a coordinated activation unit.
- Implement the native Java 1.1 Unicode rendering path backport.
- Implement the 65536-entry direct-index width model.
- Establish and validate actual glyph quad scale and clipping behavior independently of QCL.
- Implement boot/a resource integration for the tested desktop launch form.
- Implement the dictionary loader and its runtime classification gate.
- Apply the Z3b DNT key exclusions.
- Implement safe fallback behavior.
- Implement runtime diagnostics, including `UNVERIFIED`.
- Implement QCL Present / Compatible / Verified state handling.
- Account for forward transformer registration and weaving order.
- Enforce the required ordering when coexisting with a full-replacement font agent.
- Resolve or explicitly gate the outstanding Classic / Infdev `&`-band and character-range behavior.
- Continue Applet launch-form investigation.
- Obtain direct evidence from the actual QCL agent body.
- Decide whether and where static composite-string fallback D should be applied.

The current prototype agent build is reproducible through `java/agent/build.ps1`, producing `out/agent/l10n-agent.jar`. Its manifest resolves ASM through a relative Boot-Class-Path entry.

Fail-open behavior has been live-verified: when ASM is missing, the agent emits one stderr line and the game continues with untouched English rendering.

The current glyph page-strip compiler is production-line-verified. Its original `font.txt` layer must remain byte-order immutable; new layers may only be appended at the tail. The current QCL-oriented CJK append layer and slot guard are transitional and are to be removed when Phase 1 switches fully to the selected native Java 1.1 route.

**Exit criteria:**

At least one representative historical version can load the agent and demonstrate translated text with the selected glyph architecture, without modifying the original game JAR.

The agent must preserve safe fallback behavior when required dependencies or compatibility conditions are missing.

### Phase 2 — Rendering and Font Integration

**Objective:** Establish consistent translated rendering across the selected compatibility profiles.

Planned work:

- Complete the coordinated drawing and width hooks.
- Establish atomic hook activation.
- Implement generation-aware formatting-code handling.
- Complete the native Java 1.1 Unicode page-loading path.
- Complete 65536-entry direct-index width handling.
- Validate actual glyph quad scale and clipping.
- Validate centered text and GUI buttons.
- Verify boot/a resource behavior on supported desktop launch forms.
- Test missing-page handling and safe glyph fallback.
- Validate transformer coexistence and idempotency.
- Verify dict-only mode when QCL is classified Compatible.
- Verify the Verified transition and `UNVERIFIED` diagnostic behavior.

**Exit criteria:**

Localized text displays correctly, and its calculated width agrees with the actual rendering behavior for the verified profiles.

The selected glyph path must have a measured rendering geometry rather than relying on texture-cell dimensions or an assumed QCL correction.

### Phase 3 — Dictionary Pipeline

**Objective:** Make dictionary generation and expansion reproducible.

Planned work:

- Maintain Java 1.1 language extraction.
- Maintain Exact / Normalized / Ambiguous classification.
- Enforce runtime admission of only `OK` and `SHADOW` rows.
- Keep `AMBIGUOUS` and `PLACEHOLDER-MISMATCH` rows out of the runtime dictionary.
- Generate Z1 dictionaries.
- Maintain Z2 manual overrides.
- Maintain Z3a supplements.
- Maintain Z3b exclusions and DNT key audit.
- Implement miss aggregation and export.
- Record dictionary provenance.
- Evaluate static composite-string fallback coverage.

**Exit criteria:**

A dictionary can be regenerated from documented source inputs and rules, with manual corrections and exclusions applied deterministically.

### Phase 4 — Version Expansion

**Objective:** Expand verified compatibility across historical Minecraft generations.

Planned work:

- Expand version-specific fingerprints.
- Add additional rendering profiles.
- Extend font profiles.
- Add era-specific formatting behavior.
- Investigate additional historical versions.
- Reuse verified implementation patterns where appropriate.
- Maintain a compatibility matrix.

**Exit criteria:**

Each advertised supported version has an explicit verification level and a reproducible compatibility record.

### Phase 5 — Stabilization

**Objective:** Improve reliability and release readiness.

Planned work:

- Regression testing.
- Runtime failure-path testing.
- Dictionary consistency checks.
- QCL coexistence regression.
- Resource-loading regression.
- Performance measurements.
- Documentation.
- Release packaging.

**Exit criteria:**

The project can provide a reproducible release with documented compatibility, known limitations, and safe fallback behavior.

---

## 10. Validation & Regression Testing

### 10.1 Rendering Tests

The following should be tested:

- Normal English strings.
- Translated strings.
- Empty strings.
- Null inputs.
- Unknown strings.
- Repeated strings.
- Centered text.
- GUI buttons.
- Text shadows.
- Multiple rendering calls in the same frame.
- Long text exceeding screen width.
- Multiline text where supported.
- Editable text fields and their focused-state rendering.

### 10.2 Formatting Tests

Test cases should include:

- Classic `&` formatting.
- Beta `§` formatting.
- Single formatting codes.
- Multiple consecutive formatting codes.
- `§k` randomized formatting where applicable.
- Mixed English and translated text.
- Formatting codes adjacent to translated text.

The original formatting semantics must be preserved.

### 10.3 Placeholder Tests

Test cases should include:

- `%s`
- `%1$s`
- `%d`
- Multiple placeholders.
- Placeholders embedded in translated sentences.
- Literal percent signs.
- Placeholder-mismatch dictionary rows.

The translation pipeline must not alter placeholder identity, ordering, or formatting semantics.

### 10.4 Character Tests

Test cases should include:

- ASCII.
- Common Chinese characters.
- Extended Unicode characters within the supported BMP path.
- Characters outside the original 256-entry range.
- Mixed English and Chinese strings.
- Missing glyph pages.
- Non-BMP input as an explicitly unsupported case.

The current per-character path does not support surrogate-pair composition. Non-BMP characters must not be treated as a supported rendering target.

Unsupported characters or absent pages should fail safely.

### 10.5 Width and Glyph Geometry Tests

Compare:

- Original English width.
- Translated string width.
- Actual glyph rendering.
- Centered text positioning.
- Button label positioning.
- Formatting-code width behavior.
- Width lookup through the 65536-entry direct-index table.
- Actual texture-quad scale.
- Clipping and visible glyph boundaries.

A 16×16 texture cell is not sufficient evidence that a glyph is rendered at 16 screen pixels.

The test must establish that width calculation corresponds to the text actually drawn and that the rendered glyph geometry matches the intended font profile.

### 10.6 Runtime Tests

Verify:

- Agent loading.
- Reproducible agent build.
- Fingerprint matching.
- Hook installation.
- Atomic activation of drawing and width paths.
- Dictionary loading.
- Runtime dictionary classification gating.
- Resource loading and shadowing.
- Runtime miss logging.
- Failure handling.
- Subsystem disable behavior.
- Missing-ASM fail-open behavior.
- Normal game operation after localization failure.
- QCL state transitions.
- `UNVERIFIED` reporting when an expected hook receives no calls within the observation window.

### 10.7 Coexistence Tests

The following scenarios have been covered by Q1/Q2/Q2b controlled experiments with medium-high confidence:

- No QCL installed.
- QCL present but compatibility unknown.
- QCL detected as compatible.
- Runtime transition to Verified.
- Existing font-patch behavior.
- Different transformer registration orders.

The experiments establish the forward registration-order chain and the required ordering for the tested full-replacement font-agent model.

The following remain open:

- Direct testing of the actual QCL agent body using its Javassist in-place patching mechanism.
- A real QCL sample combined with the Classic / Infdev `&` formatting band.

The earlier three-version M2b co-run recorded approximately 4.6 million hook calls. This observation is consistent with the forward transformer-order model. It is not a substitute for the remaining actual-QCL-agent-body test.

### 10.8 Regression Baseline

Every newly supported version should have a reproducible record containing:

- Original JAR SHA-1.
- Runtime environment.
- Agent build identifier.
- Compatibility profile.
- Hook verification result.
- Dictionary version.
- Font configuration.
- Resource-loading channel.
- Transformer registration order where multiple agents are present.
- Test results.
- Known limitations.

---

## 11. Risks & Known Limitations

### 11.1 Historical Rendering Differences

Obfuscation, method restructuring, and font implementation changes may prevent a single fingerprint from covering every historical version.

**Mitigation:** Use behavioral fingerprints and independently verified compatibility profiles.

### 11.2 Layout Inconsistency

Localized text may be drawn using a width calculated from the original string.

**Mitigation:** Implement and validate coordinated drawing and width hooks. Phase 0 confirmed the width leg must follow translated width.

### 11.3 Incomplete Dictionary Coverage

The Java 1.1 language snapshot may not cover historical strings or changed wording.

**Mitigation:** Use miss logs and manually maintained Z2/Z3a supplements. The actual Z1 measurement remains documented in the Phase 0 case file; completion of the measurement must not be confused with universal dictionary coverage.

### 11.4 Ambiguous Translations

Identical English strings may map to different target-language values.

**Mitigation:** Do not automatically choose an arbitrary candidate. Exclude ambiguous rows from the runtime dictionary until manually resolved.

### 11.5 Glyph Availability and Unicode Boundaries

A translated string may contain characters unsupported by the original font or absent from the available glyph-page set.

The selected native Java 1.1 path has the following boundaries:

- The current per-character pipeline does not support surrogate-pair composition.
- Non-BMP characters are unreachable through this path.
- E0–F8 private-use pages are not provided.
- Arabic and Hebrew page existence does not establish shaping or bidirectional layout support.
- Missing pages outside the official 222-page set require self-authored bitmap resources.
- Texture-cell dimensions do not establish final on-screen glyph dimensions.
- QCL's measured half-scale and clipping behavior must not be described as a verified full-16px rendering correction.

**Mitigation:** Use the native 65536-entry width model, load pages on demand, supply missing BMP pages where required, and skip unavailable pages safely without crashing. Independently verify glyph scale and clipping. Do not claim universal Unicode support.

### 11.6 ClassLoader and Resource Shadowing

The agent and game may use different resource-loading paths. Appending a JAR to the system class loader makes resources visible but does not shadow same-named game resources.

**Mitigation:** Use boot/a for tested desktop resource shadowing. Use transformers when game-class bytecode must be changed. Keep the Applet launch form open until independently verified.

### 11.7 QCL and Multi-Agent Conflicts

Existing font patches and other Java Agents may modify overlapping classes or resource paths. Transformer registration order affects weaving order.

The established order is forward and chained: earlier registered transformers execute first, and later transformers receive their output.

For the tested full-replacement font-agent model, LegacyMCLocalization must be registered after the full-replacement agent. The opposite order can result in the localization hook being discarded by the later full replacement.

Q1/Q2/Q2b controlled experiments support the tested coexistence paths with medium-high confidence. Direct testing of the actual QCL agent body and the Classic / Infdev `&`-band with a real QCL sample remain outstanding.

**Mitigation:** Maintain explicit QCL detection states, enforce the required transformer order, test transformation idempotency, and keep compatibility claims scoped to the tested implementations.

### 11.8 Performance Overhead

Repeated dictionary lookups and miss logging may affect rendering performance.

**Mitigation:**

- Use efficient in-memory dictionary structures.
- Avoid repeated parsing during rendering.
- Aggregate miss records.
- Avoid disk writes on the rendering thread.
- Measure overhead against an unmodified baseline.

### 11.9 Script Shaping Limitations

Historical font renderers were not designed for modern complex text shaping.

**Mitigation:** Clearly document unsupported scripts and avoid claiming universal Unicode support. Arabic and Hebrew glyph-page availability alone does not imply correct shaping or bidirectional layout.

### 11.10 Unsupported or Unknown Versions

An unrecognized version may superficially resemble a known implementation.

**Mitigation:** Do not install hooks solely because a class name or partial fingerprint matches.

Unknown versions should remain untouched until a compatible profile is established.

### 11.11 Outstanding Follow-up Debt

Phase 0 is closed, but closure does not mean every investigation row or launch form is fully verified.

The following remain open:

- The ten skipped rows in the live string-pipeline matrix: R5–R9, R11–R13, R15, and R16.
- Classic / Infdev `&`-band live testing and character-range crash gating for characters at or above 256.
- Applet launch-form resource loading.
- Direct testing of the actual QCL agent body using its Javassist in-place patching mechanism.
- A real QCL sample combined with the Classic / Infdev `&` formatting band.
- The volume and completeness of the `verscan` `1.0.0-rc1.md` case.
- Font-set supply for the 16 characters missing from the official page set.
- The Phase 1 decision on A/B/C/D composite-string handling, especially the scope of fallback D.
- Final verification of glyph quad scale and clipping in the selected native Java 1.1 backport.

These items must not be silently marked complete as part of Phase 0 closure or the Q1/Q2/Q2b coexistence results.

---

## 12. Future Extensions

The following possibilities are intentionally deferred until the core localization pipeline is stable.

### 12.1 Additional Languages

Additional-language derivation from the Java 1.1 snapshot is a native capability of the selected glyph architecture.

The 65536-entry direct-index width model does not impose QCL's 4096-slot budget, and the official Java 1.1 language and glyph-page sets provide a multilingual baseline across the scripts represented in those resources.

This capability remains subject to the documented glyph and text-layout limitations:

- The available official page set is finite.
- Missing BMP pages require self-authored bitmaps.
- Non-BMP characters remain unsupported by the current per-character path.
- Arabic and Hebrew shaping and bidirectional layout are not guaranteed.

### 12.2 Expanded Historical Coverage

Potential future targets include:

- Additional Classic releases.
- Additional Indev and Infdev snapshots.
- Alpha versions.
- Beta versions.
- Release Candidates.
- Early Release versions beyond the initial baseline.

Each extension requires independent evidence.

### 12.3 Dictionary Tooling

Potential tools:

- Dictionary extraction utility.
- Exact / Normalized / Ambiguous classifier.
- Dictionary diff tool.
- Miss-log analyzer.
- Manual translation review interface.
- Version-specific localization coverage reports.

### 12.4 Better Font Integration

Future research may investigate:

- More efficient Unicode page loading.
- Additional self-authored glyph pages.
- More comprehensive width-table handling.
- Compatibility with additional historical font patches.
- Better handling of mixed-script text within the supported character model.
- More accurate glyph quad and clipping behavior across historical renderers.

Complex script shaping and non-BMP support are not implied by these extensions and would require a separate architectural decision.

### 12.5 Launcher Integration

Future launcher integrations may simplify:

- Agent installation.
- Dictionary selection.
- Font resource management.
- Compatibility diagnostics.
- Runtime log collection.

Such integrations should remain optional and must not compromise the standalone nature of the agent.

---

## Appendix A — Phase 0 Evidence Register

| ID | Document | Current status |
|---|---|---|
| ① | `draw-entry-shape-matrix.md` | Static 13-version investigation completed; live verification completed for b1.7.3 / b1.9-pre6 / 1.0.0-rc1 |
| ② | `z1-hitrate.md` | Completed |
| ③ | `glyph-width-recompute.md` | Completed |
| ④ | `live-verify.md` | Completed 2026-12-05, including M2b rework batch |
| ⑤ | `string-pipeline-fidelity.md` | Static side completed; live matrix executed in ④: 6 PASS / 10 SKIP / 0 FAIL |
| ⑥ | `classloader-visibility.md` | Completed; append visibility and resource shadowing distinction corrected |

Detailed findings belong in their corresponding investigation documents.

This plan should summarize conclusions rather than duplicate the complete evidence records.

Phase 0 is closed. The remaining SKIP rows and other follow-up items are tracked as open debt rather than being treated as failures or silently promoted to PASS.

## Appendix B — Related Projects

- **MCWorldAgent:** Shared historical version research, JAR identification methodology, and behavioral fingerprinting experience.
- **Seashore-Launcher:** Existing QCL and historical localization implementation references.
- **Attic-Corner-Launcher:** Initial practical launch and runtime testing environment.
- **legacyfix-attic:** Existing legacy runtime compatibility environment.

All integrations are optional unless explicitly stated otherwise.

## Appendix C — Plan Revision Policy

This document is a development plan, not a claim that all proposed technical solutions have been proven.

Changes should be made when:

- New evidence contradicts an assumption.
- A proposed hook fails live verification.
- A font implementation requires a different integration strategy.
- A compatibility issue changes the supported version range.
- A new test reveals an unanticipated failure mode.
- A previously selected architecture is superseded by stronger evidence.

Every substantial change should distinguish:

1. Previously established facts.
2. Newly verified findings.
3. Revised implementation decisions.
4. Deferred or rejected approaches.
5. Remaining open debt and confidence limitations.

The plan remains in Draft status while implementation and compatibility expansion continue. Phase 0 closure establishes the research baseline and selected architecture; Phase 1 coexistence experiments refine the runtime integration contract but do not mean Phase 1 or the complete project is finished.

---

**Current project status:** Early Development — Phase 0 closed; Phase 1 implementation and coexistence refinement.

**Current plan status:** Draft 0.3 — Phase 0 conclusions and Phase 1 QCL coexistence findings incorporated; implementation and outstanding compatibility debt remain subject to evidence-based revision.