# RnD_e26
Research and Development in Electrical and Computer Engineering

= Project
The project uses [uv](https://docs.astral.sh/uv/) for dependency management, and as a runtime. Install uv on linux using
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then sync your environment with
```bash
uv sync
```

## Running the assembly-line tools

Run `uv run main --help` to see the available options. For example:

```bash
uv run main \
  --target-throughput 0.11 \
  --stage-2-algorithm combination \
  --variance-scale-factor 3 \
  --buffer-capacity 1 \
  --simulate
```

`--buffer-capacity` is the number of completed output batches allowed per
producer-consumer edge. Omit it for unbounded buffers or set it to `0` for
direct handoff. The target item and simulation seed are also command-line
options. Recipe folders and tick conversion use their project defaults. Use
`uv run compare --help` to configure the scaler comparison.