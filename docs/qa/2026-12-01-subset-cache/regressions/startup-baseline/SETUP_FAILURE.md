The initial runner invocation failed before creating a test subprocess. This is an interpreter/setup failure, not a product regression or a test failure. The current default `python` lacked PySide6 package metadata. The parent then supplied the existing supported `/workspace/golfhub-perth/.venv/bin/python`; no package was installed or environment switched to bypass a denial.

Command (exit 1; no unittest methods executed):

```sh
python -B /workspace/scratch/golfhub-20261201-subset-merge/regressions/run-startup.py --root /workspace/golfhub-20261201 --output /workspace/scratch/golfhub-20261201-subset-merge/regressions/startup-baseline
```

The runner at this attempt is preserved as [../run-startup.setup-attempt.py](../run-startup.setup-attempt.py). The tool's complete traceback is reproduced below; stdout/stderr had not yet been redirected to a module log because setup failed before the subprocess loop.

```text
Traceback (most recent call last):
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/importlib/metadata/__init__.py", line 397, in from_name
    return next(cls.discover(name=name))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
StopIteration

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "/workspace/scratch/golfhub-20261201-subset-merge/regressions/run-startup.py", line 43, in <module>
    "pyside6": importlib.metadata.version("PySide6"),
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/importlib/metadata/__init__.py", line 889, in version
    return distribution(distribution_name).version
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/importlib/metadata/__init__.py", line 862, in distribution
    return Distribution.from_name(distribution_name)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/importlib/metadata/__init__.py", line 399, in from_name
    raise PackageNotFoundError(name)
importlib.metadata.PackageNotFoundError: No package metadata was found for PySide6
```
