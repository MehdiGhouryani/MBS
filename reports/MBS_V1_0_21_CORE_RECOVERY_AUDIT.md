# MBS V1.0.21 Core Recovery and Integrity Audit

Date: 2026-12-12

## Recovery source

The original self-contained V1.0.21 Core archive was recovered from the embedded payload in the existing `MBS_V1_0_21_PRETRANSITION_EXTENSION.ipynb` Library notebook. The payload SHA-256 was checked before extraction.

- Release: `1.0.21`
- Archive: `MBS_V1_0_21_CORE.zip`
- Archive SHA-256: `c6d9d2586953979e65c0af535e3442dd60b8b7c94995a2503c179e9b85b1ca0f`
- Archive bytes: 232,892
- Manifest: 90 files, 682,760 total uncompressed file bytes
- Manifest SHA-256: `8d3b93644c3974fa6f9c16d35d90739e6ea7e09d65ec5a321b5d139d8d4bd585`
- Every manifest entry was checked against both byte size and SHA-256; 0 mismatches.

The archive itself remains embedded in the self-contained Notebook; this report records the exact recovery identity and validation. The recovered inventory contains Python, Markdown, JSON, CSV and text assets (plus bytecode); it contains no MATLAB `.m`, Simulink `.slx` or `.mdl` source file. A separate original Simulink implementation was therefore not recovered from this archive.

## Re-executed package QA

The recovered Core's `run_package_checks.py` was executed in a clean process.

- Process exit code: `0`
- Core V1.0.15 checks: `42/42 PASS`
- V1.0.21 release QA: `199/199 PASS`
- Overall release status: `PASS_WITH_PHYSIOLOGY_WARNINGS`
- Paper evidence items: `34`
- Source conflicts retained: `8`
- Automatic fitting decision: `BLOCKED_FOR_AUTOMATIC_FIT`
- Reported Rpa/Rpu correlation: `0.9999999999995435`

The 199/199 result validates the package's internal structural, evidence-policy, reproducibility and objective-contract tests. It does not certify physiological accuracy or authorize automatic parameter fitting.

## Relevant original source findings

The recovered Core includes the selected V1.0.15 CVS kernel and time-domain wrapper.

1. The ten storage compartments are explicit state variables. Their flow balances are internally conservative when no external volume rate is applied.
2. The CVS pressure-volume equations consume the compartment-specific unstressed volumes `V0`; the 2022 `V_total` schedule is not itself used as a direct pressure-state parameter in the selected runtime kernel.
3. The time-domain wrapper checks that initial storage volumes sum to the requested `expected_total_volume_ml`; during a prescribed volume transition, the separate proportional external source/sink is applied and accounted in a mass ledger.
4. The original package itself labels its initial compartment volumes as engineering fixtures, not paper-published initial states.

## Interpretation

The original Core archive is now recovered and hash-verified, and its QA has been re-executed. The remaining scientific blocker is not package integrity: it is the target-human mapping from `V_total` to the ten compartment states/unstressed-volume parameterization during the 60–70 s transition. The source does not provide enough information to replace the current proportional sink with a uniquely determined target-human rule.

No CVS, pump or controller coefficients were changed as part of this recovery audit.
