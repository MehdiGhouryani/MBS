# Selected V1.0.15 CVS kernel carried in the V1.0.21 snapshot

The original standalone CVS plant module is stored as gzip to keep the repository
compact. The loader in src/mbs/legacy_plant.py decompresses it and verifies the
uncompressed SHA-256 before importing.

- Original file: MBS_TARGET_PLANT_V1_0_15.py
- Original size: 58,352 bytes
- Original SHA-256: 1ce938e851034e12d08427e36c3c1c4b3fa89de41e5e73ae5fa89f9d245c90b3
- Gzip size: 16,561 bytes
- Gzip SHA-256: b328539ae04098566fcaf1cf8e3a06ff9f8ada00c98ca0b1ea30937e4a7afe21

This is a selected V1.0.15 kernel import carried forward from the supplied V1.0.21 portable snapshot, not a V1.0.21 kernel and not the complete 92-file V1.0.21 Core package.
The initial-state JSON is a smoke-test fixture derived from the V1.0.19 Poincare
candidate report; it is not a paper-published initial state. All motor/pump
parameters in the real-kernel tests are synthetic software fixtures.
