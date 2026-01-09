# Mesh Geometry Survey

This project surveys Python libraries (Trimesh, Open3D, LibIGL, PyMeshLab) for loading 3D meshes and computing geometric quantities (Area, Volume).

## Environment Setup
This project is managed using `uv`.

1. Install uv:
   `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` (Windows)
   `curl -LsSf https://astral.sh/uv/install.sh | sh` (Mac/Linux)

2. Sync dependencies:
   ```bash
   uv sync
