# Changelog

## 0.4.0-experimental.1

The Windows app can suggest anime faces and hands, accept box and lasso selections, and allocate one layer budget across the whole design. The new heat map shows layers per visible pixel. The project saves the area plan for recovery.

Quick start opens locally. The [illustrated guide](desktop.md) covers the controls, GPU and CPU results, and the limits of offline import tests. The source CLI remains CPU-only.

## 0.3.0-experimental.1

The first Windows preview combines a layer generator, transparent preview and optional FH6 import. The repository also provides a standalone CPU command-line tool.

| Feature | Checked offline | Still needs testing |
| --- | --- | --- |
| PNG to vinyl | Replay, alpha boundaries and layer export | Fine details against light and dark paint |
| Pause, resume and timer | Saved progress, recovery checks and elapsed-time behavior | Long projects on different Windows setups |
| CPU and CUDA selection | CPU fallback and startup with a compatible RTX 4070 Ti runtime | Performance on additional compatible systems |
| Import to FH6 | Template budgets, standard shape validation, backend identity, simulated interruption and completion | Import a disposable template, save as a new group and reopen it in the game |

The desktop ZIP includes a signed application and dependency notices. The [GPU comparison](benchmarks/README.md) covers an earlier build and a single illustration.

[Windows instructions](desktop.md)
