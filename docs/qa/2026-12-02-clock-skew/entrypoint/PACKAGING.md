# Raw run packaging

Complete case directories, original logs, JSON and screenshots are preserved byte-for-byte in [first baseline ZIP](baseline/raw-artifacts.zip), [definitive baseline ZIP](baseline-final/raw-artifacts.zip) and [repaired ZIP](repaired/raw-artifacts.zip). Extract a ZIP into its containing run directory to reproduce the complete original layout described in the delegated report. Summary JSON and selected before/after images are also directly browsable. [Member hashes](../raw-artifact-packaging.json) verify every archived file against the untouched scratch source.

The frozen current and v1 harness scripts are preserved as `run-entrypoint.py.gz` and `run-entrypoint.v1.py.gz`; decompress before rerunning. Their recorded raw SHA256 values remain unchanged. The final staged whitespace check passes after this evidence-only packaging correction.
