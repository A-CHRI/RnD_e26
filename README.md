# RnD_e26
Research and Development in Electrical and Computer Engineering

= Frontend
For the frontend we use [bun](https://bun.sh/). We use this to handle packages, and running the project.

To run the frontend, simply install [bun](https://bun.sh/) and run
```bash
bun install
```

Once all packages have been install, run the local development environment wih
```bash
bun dev
```

= Backend
The frontend uses [uv](https://docs.astral.sh/uv/) for dependency management, and as a runtime. Install uv on linux using
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then sync your environment with
```bash
uv sync
```

Run the backend using
```bash
uv run fastapi dev
```
