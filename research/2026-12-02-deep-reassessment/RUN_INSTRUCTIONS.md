# Portable reproduction

The lane directories preserve the reviewed source bytes and saved results. Run in a fresh working copy so saved evidence is not replaced. The `reproduce.py` driver does this automatically: it verifies the file manifest, copies this package to a fresh external directory, executes selected scripts there, saves separate logs and a receipt, and verifies that the preserved package has not changed.

## Environment

The reviewed environment used Python 3.12.16, NumPy 2.3.5, mpmath 1.3.0 and SymPy 1.14.0. The exact package versions are in `requirements-replay.txt`. Install them in an environment of your choice if they are absent. The replay scripts do not install dependencies or request network access.

From this package directory, run:

```sh
python reproduce.py --suite smoke --output-dir ../replay-smoke-001
```

The output directory must not already exist and must be outside this package. A Windows path can be supplied instead. All subprocess commands use the current Python executable, and the driver uses filesystem APIs rather than platform-specific shell syntax.

`smoke` checks all saved direct closure curves from the public numeric input, then runs the material-restoring protocol and its noise follow-up, independent record review, validator mutations, duplicate-input identity check, interval verifier, exact action repair and independent bicycle verifier. It does not repeat the 4,096-draw closure nulls, the full orientation sweep, ghost sweeps, symbolic bicycle producer, or recovered Trust test suite. This is a portability check, not a new complete-corpus validation claim.

For a selected complete lane or all new producers/verifiers:

```sh
python reproduce.py --suite record --output-dir ../replay-record-001
python reproduce.py --suite closure --output-dir ../replay-closure-001
python reproduce.py --suite physics --output-dir ../replay-physics-001
python reproduce.py --suite trust --output-dir ../replay-trust-001
python reproduce.py --suite all --output-dir ../replay-all-001
```

Use a new output directory each time. The suite retains original reviewed code and parameters. Generated records and logs are under the chosen output directory; timestamps and receipts referring to regenerated output hashes can change without any changed mathematical result.

## Directory and input contracts

- `closure_lane/` and `record_lane/` must remain siblings. The independent record reviewer deliberately reads the neighboring record lane.
- `record_lane/source_cache/` contains **exactly three public, pinned inputs** required by the material-restoring protocol: the token contract, prior seed specification, and causal-history reference module. This narrow exception preserves the original import paths. It does not contain the private research cache. Their public URLs, commit and SHA256/Git-blob identities are in `record_lane/SOURCE_MANIFEST.json`.
- The causal-history reference is imported for its transition parser. Its own historical `main` expects omitted files from an earlier study and is not a standalone runnable study in this package. Run `record_lane/closed_probe.py` through the driver.
- The private closure notebooks are intentionally absent. Public replay uses the frozen numeric input and independent implementations. The original saved comparison includes original-notebook parity checks; a public replay reports `source_notebooks_checked: false` and fewer source-parity checks while reproducing the numerical curves/null comparisons. This is expected. The public Zenodo identities are in the closure source manifest.
- `physics_lane/` contains only the lane's `PUBLIC_SAFE_FILES.json` selection, including its required MIT-licensed phase reference. Its scripts locate inputs beside themselves.
- `trust_lane/` contains the selected `clean/` snapshot. Its fresh bicycle producer/verifier are self-contained. `recovered_source/dynamics/` is a historical source extract; some old entry points refer to omitted original-package files and are not launched by the driver. The recovered Trust component can be run in the working copy through the `trust` suite.

## Provenance references versus runtime dependencies

Some retained reports and manifests contain original workspace paths, private-repository source identifiers, or references to prior archives. They are evidence locators, not files the public replay needs. Private archives, the Systems Guide, transfer helpers, authentication data, cached notebooks, prior ZIP packages and interpreter caches are excluded. The privacy/source-selection receipt records the exact selection.

The file manifest covers the delivered files at its stated build stage and excludes its own self-hash. If an integrator subsequently adds the top-level report, README or claim ledger, they should regenerate the manifest before distribution. Do not change reviewed lane source files to make their old receipt hashes appear current.
