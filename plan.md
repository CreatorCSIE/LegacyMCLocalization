# LegacyMCLocalization — Development Plan

> **Project:** LegacyMCLocalization  
> **Full Name:** Legacy Minecraft Localization Agent  
> **Status:** Early Development  
> **Plan Version:** Draft 0.1  
> **Last Updated:** 2026-12-05  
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

Failure handling:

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

The proposed rendering architecture requires two cooperating operations:

- Text replacement.
- String-width calculation.

They must not be activated independently when doing so could produce inconsistent layouts.

The agent should validate both hook installations before enabling the complete localization path.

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

Original JAR files and their SHA-1 values form the primary evidence baseline for version identification.

Readable source trees may be used for structural comparison, but they must not replace the original JAR as the authoritative source for bytecode claims.

### 3.2 Initial Static Investigation

The first rendering-entry investigation covers 13 representative versions:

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

The initial static investigation identified a common rendering shape across all 13 samples.

The relevant public rendering methods receive a complete `String` before entering the character-processing loop.

This supports the proposed rendering-entry interception strategy.

However, static compatibility does not establish runtime compatibility. Live verification remains mandatory.

### 3.3 Important Findings

The first investigation established several important facts:

- Classic and Infdev use `&` as the formatting-code introducer.
- Beta and later samples use `§`.
- `§k` appears in the pre6 sample and requires separate handling.
- FontRenderer class names and field names are not stable across versions.
- Width-table fields must be identified through type and initialization behavior rather than obfuscated names.
- Infdev 20100327 has a display-list implementation limited to the original 0–255 character range.
- GUI centering and button rendering may calculate string width before calling the actual drawing method.
- A drawing-only hook is therefore insufficient to guarantee correct localized alignment.

### 3.4 Current Hypotheses

| ID | Hypothesis | Current status |
|---|---|---|
| H1 | A stable complete-string rendering observation point exists across supported generations | Static side provisionally supported; live verification pending |
| H2 | Java 1.1-derived dictionaries provide useful coverage for older-era strings | To Verify |
| H3 | Localized string width can be made consistent throughout the rendering pipeline | Risk confirmed; proposed dual-hook solution pending |
| H4 | Dynamically appended resources can be discovered through the game's resource-loading path | To Verify |
| H5 | LegacyMCLocalization can coexist with QCL without interference | To Verify |

### 3.5 Evidence Status Terminology

All technical claims should use explicit status labels:

- **Confirmed:** Supported by reproducible source inspection or runtime evidence.
- **To Verify:** A hypothesis that has not yet been sufficiently tested.
- **Proposed:** A planned implementation without sufficient validation.
- **Deferred:** Intentionally postponed.
- **Rejected:** Investigated and determined unsuitable.

The project must not silently convert a proposed solution into a confirmed capability.

---

## 4. Compatibility Strategy

### 4.1 Behavioral Fingerprints

Compatibility detection must not rely on obfuscated class names or method names.

The proposed fingerprint combines:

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

Where appropriate, fingerprint data may be associated with the version registry used by MCWorldAgent, but LegacyMCLocalization must maintain its own font-related fingerprint definitions.

### 4.3 Support Levels

The project should use the following compatibility levels:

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

The initial architecture is divided into the following modules:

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

This is a logical module layout. The final package structure may change after the Phase 0 implementation findings.

### 5.3 Rendering Hook

The proposed primary hook is located at the earliest stable point where the complete visible string is available.

The current preferred candidates are the public drawing wrappers for:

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

The proposed solution is to apply the same localization decision to both drawing and width calculation.

The width method must also preserve the game's original formatting-code handling.

### 5.5 Hook Consistency

The rendering and width paths must use the same dictionary and formatting rules.

The implementation should avoid:

- Translating a string twice.
- Calculating width from one translation and drawing another.
- Applying different formatting-code rules between the two paths.
- Enabling one hook while the other is known to be incompatible.

The exact mechanism for sharing translation results remains an implementation decision to be validated.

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

Diagnostics should remain lightweight and should not significantly affect rendering performance.

---

## 6. Dictionary Pipeline

### 6.1 Dictionary Sources

The initial dictionary system uses three logical layers:

- Z1: Automatically derived language entries.
- Z2: Manually translated entries for ambiguous or version-drifted text.
- Z3: Era-specific supplements and explicit exclusions.

This structure separates mechanically reusable translations from manually maintained localization work.

### 6.2 Z1: Java 1.1 Language Snapshot

The Java 1.1 official language resources serve as the initial dictionary baseline.

The generation process should:

1. Extract the language entries from the local Java 1.1 client JAR.
2. Read the English source values.
3. Read corresponding target-language values.
4. Match entries using the English value.
5. Generate a value-to-value dictionary.
6. Classify ambiguous mappings.
7. Export a reproducible dictionary artifact.

The dictionary is based on text values rather than resource keys.

### 6.3 Matching Categories

Z1 entries are classified into three categories.

**Exact**

The observed era string is byte-identical to the `en_US` value of a Java 1.1 key.

The target-language value of that key can then be used automatically — provided no other key shares the same `en_US` value with a different target value (otherwise the entry falls into Ambiguous).

**Normalized**

The English source values become identical after explicitly defined normalization.

Normalization may include whitespace and formatting-related differences.

The normalization rules must be conservative and reproducible.

**Ambiguous**

Multiple source entries share the same English value but produce different target-language values.

Ambiguous entries must not automatically select the first matching value.

They should be placed into a manual Z2 review queue.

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

The initial exclusion categories include:

- Splash text and its variants.
- Easter-egg strings.
- Formatting-only strings.
- Resource paths.
- URLs.
- Placeholder-only content.
- Randomized formatting sequences.
- Other strings explicitly designated as non-localizable.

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

### 6.8 Miss Logging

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

### 6.9 Dictionary Reproducibility

Dictionary generation should be reproducible.

The project should retain:

- Original language-resource provenance.
- Extraction tool version.
- Normalization rules.
- Matching classifications.
- Manual overrides.
- Generated dictionary version.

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

### 7.2 Initial Reference

The initial research baseline includes:

- Official Java 1.1 font resources.
- `glyph_XX.png` Unicode pages.
- `glyph_sizes.bin`.
- Existing QCL Chinese glyph resources.
- Historical font implementation differences.

The initial QCL-related reference is useful for research, but its implementation details must not be assumed to be compatible with every target version.

### 7.3 Glyph Resource Integration

The proposed font integration path is:

1. Identify the active font implementation.
2. Determine its character-range limitations.
3. Determine how glyph widths are obtained.
4. Determine how glyph textures are loaded.
5. Provide the required glyph resources.
6. Ensure the game's actual rendering path can discover those resources.
7. Verify that width calculation and glyph rendering agree.

The existence of a Unicode texture page alone does not prove that the game can use it.

### 7.4 Width Resolution

The width system must account for:

- Existing ASCII widths.
- Newly introduced glyph widths.
- Formatting-code skipping.
- Version-specific width behavior.
- Existing width-table initialization.
- Character ranges beyond the original 256-entry table.

The proposed 256-to-4096 width-table expansion is a research direction, not a universal implementation guarantee.

The correct solution may differ between early Infdev and later font implementations.

### 7.5 Resource Loading

The project proposes using:

`Instrumentation.appendToSystemClassLoaderSearch()`

to make additional resources available through an appended JAR.

However, the following must be verified independently:

- The class loader used by the agent.
- The class loader used by the game.
- The resource lookup path used by the game.
- Whether `getResourceAsStream()` can discover appended resources.
- Whether `getResource()` can discover appended resources.
- Whether the game uses cached or preloaded resource references.

These questions are covered by Phase 0 investigation ⑥.

### 7.6 Font Compatibility Profiles

Font configuration should be version-specific where necessary.

A font profile may contain:

- Character-range information.
- Width-table behavior.
- Glyph resource paths.
- Texture-page layout.
- Formatting-code behavior.
- Known limitations.
- QCL compatibility information.

### 7.7 Text Direction Limitations

Initial development focuses on left-to-right scripts.

Full bidirectional layout and complex script shaping are not guaranteed.

Arabic, Hebrew, and similar scripts may require a substantially different text-layout solution.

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

### 8.3 QCL Coexistence

QCL is an important existing reference implementation and coexistence target.

The project should distinguish three states:

**Present**

The relevant QCL class or patch indicator exists.

**Compatible**

The detected QCL implementation appears structurally compatible with the proposed LegacyMCLocalization integration.

**Verified**

Runtime testing confirms that the expected font path actually uses the compatible patch.

The presence of `sj.class` alone must not be interpreted as proof that the QCL patch is active or compatible.

### 8.4 Coexistence Requirements

The project should avoid:

- Replacing QCL classes unnecessarily.
- Applying duplicate font modifications.
- Overwriting existing resource paths.
- Assuming that all QCL versions use identical implementation details.
- Treating the absence of an obvious conflict as proof of compatibility.

When a compatible QCL implementation is detected, LegacyMCLocalization should reuse the available glyph functionality where possible.

When compatibility cannot be established, the agent should prefer a safe disabled state over speculative modification.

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

Investigations:

| Investigation | Objective | Hypothesis |
|---|---|---|
| ① Rendering Entry Shape Matrix | Identify stable complete-string rendering points | H1 |
| ② Z1 Dictionary Hit Rate | Measure automatic dictionary coverage | H2 |
| ③ Glyph Width Recalculation | Verify localized width behavior | H3 |
| ④ Live Verification | Validate actual rendering and coexistence | H1 / H5 |
| ⑤ String Pipeline Fidelity | Verify formatting and placeholder preservation | Supporting validation |
| ⑥ ClassLoader Visibility | Verify appended resource discovery | H4 |

**Current status:**

- Investigation ①: Static 13-version matrix completed.
- H1: Static side provisionally supported; live verification pending.
- H3: Layout-width risk confirmed; dual-hook solution proposed.
- Investigations ②–⑥: Pending or incomplete.

**Exit criteria:**

- The rendering observation point is verified in representative live versions.
- Width handling has a validated implementation strategy.
- Dictionary coverage has been measured.
- Resource visibility has been tested.
- QCL coexistence has a documented result.
- Known limitations and unsupported versions are explicitly recorded.

Phase 0 does not require every hypothesis to succeed.

A failed hypothesis should produce an architectural adjustment rather than being concealed.

### Phase 1 — Minimum Viable Agent

**Objective:** Implement the smallest functional runtime localization agent.

Planned work:

- Establish project build structure.
- Implement `premain`.
- Implement agent configuration.
- Implement compatibility-profile selection.
- Implement behavioral fingerprint matching.
- Implement a minimal rendering hook.
- Implement a minimal dictionary loader.
- Implement safe fallback behavior.
- Produce runtime diagnostics.

**Exit criteria:**

At least one representative historical version can load the agent and demonstrate a translated string without modifying the original game JAR.

### Phase 2 — Rendering and Font Integration

**Objective:** Establish consistent translated rendering.

Planned work:

- Implement the width hook.
- Establish atomic hook activation.
- Implement formatting-code handling.
- Integrate the required glyph resources.
- Implement width resolution for added glyphs.
- Validate centered text and GUI buttons.
- Verify resource discovery.

**Exit criteria:**

Localized text displays correctly, and its calculated width agrees with the actual rendering behavior.

### Phase 3 — Dictionary Pipeline

**Objective:** Make dictionary generation and expansion reproducible.

Planned work:

- Implement Java 1.1 language extraction.
- Implement Exact / Normalized / Ambiguous classification.
- Generate Z1 dictionaries.
- Establish Z2 manual overrides.
- Establish Z3a supplements.
- Implement Z3b exclusions.
- Implement miss aggregation and export.
- Record dictionary provenance.

**Exit criteria:**

A dictionary can be regenerated from documented source inputs and rules, with manual corrections applied deterministically.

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

The translation pipeline must not alter placeholder identity, ordering, or formatting semantics.

### 10.4 Character Tests

Test cases should include:

- ASCII.
- Common Chinese characters.
- Extended Unicode characters.
- Characters outside the original 256-entry range.
- Mixed English and Chinese strings.
- Non-BMP characters where the font implementation supports them.

Unsupported characters should fail safely.

### 10.5 Width Tests

Compare:

- Original English width.
- Translated string width.
- Actual glyph rendering.
- Centered text positioning.
- Button label positioning.
- Formatting-code width behavior.

The test must establish that the width calculation corresponds to the text actually drawn.

### 10.6 Runtime Tests

Verify:

- Agent loading.
- Fingerprint matching.
- Hook installation.
- Dictionary loading.
- Resource loading.
- Runtime miss logging.
- Failure handling.
- Subsystem disable behavior.
- Normal game operation after localization failure.

### 10.7 Coexistence Tests

Test at least:

- No QCL installed.
- QCL present but compatibility unknown.
- QCL detected as compatible.
- QCL compatibility verified at runtime.
- Existing font patch already supplying the required glyph resources.

### 10.8 Regression Baseline

Every newly supported version should have a reproducible record containing:

- Original JAR SHA-1.
- Runtime environment.
- Agent build identifier.
- Compatibility profile.
- Hook verification result.
- Dictionary version.
- Font configuration.
- Test results.
- Known limitations.

---

## 11. Risks & Known Limitations

### 11.1 Historical Rendering Differences

Obfuscation, method restructuring, and font implementation changes may prevent a single fingerprint from covering every historical version.

**Mitigation:** Use behavioral fingerprints and independently verified compatibility profiles.

### 11.2 Layout Inconsistency

Localized text may be drawn using a width calculated from the original string.

**Mitigation:** Implement and validate coordinated drawing and width hooks.

### 11.3 Incomplete Dictionary Coverage

The Java 1.1 language snapshot may not cover historical strings or changed wording.

**Mitigation:** Use miss logs and manually maintained Z2/Z3a supplements.

### 11.4 Ambiguous Translations

Identical English strings may map to different target-language values.

**Mitigation:** Do not automatically choose an arbitrary candidate.

### 11.5 Glyph Availability

A translated string may contain characters unsupported by the original font.

**Mitigation:** Integrate additional glyph resources where technically feasible and maintain version-specific font profiles.

### 11.6 ClassLoader Differences

The agent and game may use different resource-loading paths.

**Mitigation:** Validate resource visibility before relying on dynamically appended font resources.

### 11.7 QCL Conflicts

Existing font patches may already modify the same rendering or resource-loading paths.

**Mitigation:** Use explicit detection, compatibility checks, and runtime verification.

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

**Mitigation:** Clearly document unsupported scripts and avoid claiming universal Unicode support.

### 11.10 Unsupported or Unknown Versions

An unrecognized version may superficially resemble a known implementation.

**Mitigation:** Do not install hooks solely because a class name or partial fingerprint matches.

Unknown versions should remain untouched until a compatible profile is established.

---

## 12. Future Extensions

The following possibilities are intentionally deferred until the core localization pipeline is stable.

### 12.1 Additional Languages

The dictionary architecture should allow additional target languages to be derived from the Java 1.1 language snapshot where suitable source data exists.

### 12.2 Coverage Expansion: In-Scope Debt vs. Future Extension

**Scope clarification:** the founding version range is Classic → Beta/RC. The following are therefore **Phase 0 sampling debt, not future extensions**:

- Alpha band (skipped by the 13-version static matrix; case-file ① §6).
- RC band (1.0.0-rc1/rc2) and the 1.0.0 rebuilds (unsampled; the "1.0_17" item was judged noise and closed — version-index has no such row).
- Additional Classic/Indev/Infdev builds, and the QCL-excluded variants needed for coexistence detection.

**Future extension (beyond the founding range)** — only where demand and evidence justify:

- Early Release versions beyond the 1.1 baseline (1.2+).
- Non-official rebuilds (high-fidelity reconstructions), reference-only, never factual basis.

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
- Alternative glyph resource layouts.
- More comprehensive width-table handling.
- Compatibility with additional historical font patches.
- Better handling of mixed-script text.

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
| ① | `draw-entry-shape-matrix.md` | Static 13-version investigation completed; live verification pending |
| ② | `z1-hitrate.md` | Pending |
| ③ | `glyph-width-recompute.md` | Pending |
| ④ | `live-verify.md` | Pending |
| ⑤ | `string-pipeline-fidelity.md` | Pending |
| ⑥ | `classloader-visibility.md` | Pending |

Detailed findings belong in their corresponding investigation documents.

This plan should summarize conclusions rather than duplicate the complete evidence records.

## Appendix B — Related Projects

- **MCWorldAgent:** Shared historical version research, JAR identification methodology, and behavioral fingerprinting experience.
- **Seashore-Launcher:** Existing QCL and historical localization implementation references.
- **Attic-Corner-Launcher:** Initial practical launch and runtime testing environment.
- **legacyfix-attic:** Existing legacy runtime compatibility environment.

All integrations are optional unless explicitly stated otherwise.

## Appendix C — Plan Revision Policy

This document is a development plan, not a claim that all proposed technical solutions have been proven.

Changes should be made when:

- New Phase 0 evidence contradicts an assumption.
- A proposed hook fails live verification.
- A font implementation requires a different integration strategy.
- A compatibility issue changes the supported version range.
- A new test reveals an unanticipated failure mode.

Every substantial change should distinguish:

1. Previously established facts.
2. Newly verified findings.
3. Revised implementation proposals.
4. Deferred or rejected approaches.

The plan remains in Draft status until Phase 0 has been reviewed and the core architecture has received an explicit technical decision.

---

**Current project status:** Early Development — Phase 0 research and feasibility investigation.

**Current plan status:** Draft 0.1 — suitable for guiding implementation planning; technical decisions remain subject to evidence-based revision.