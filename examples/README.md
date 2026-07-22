# Generated demo artifacts

`demo-output.json` and `benchmark-card.generated.md` are committed outputs created by the repository's own CLI. Regenerate them from the repository root:

```bash
python -m gx10_lab demo --output examples/demo-output.json
python -m gx10_lab benchmark-card --output examples/benchmark-card.generated.md
```

The outputs intentionally carry a simulated-mock notice. They are not measured GPU, network, or production results.
