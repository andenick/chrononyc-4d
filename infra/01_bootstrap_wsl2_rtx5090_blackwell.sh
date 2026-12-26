#!/usr/bin/env bash
# =============================================================================
# 01_bootstrap_wsl2_rtx5090_blackwell.sh
# Target: hamtaro WSL2 Ubuntu 24.04 | NVIDIA RTX 5090 (32GB GDDR7, sm_120)
# Usage:  bash 01_bootstrap_wsl2_rtx5090_blackwell.sh
# =============================================================================
set -euo pipefail

echo "[1/7] Checking WSL2 NVIDIA GPU passthrough..."
nvidia-smi

echo "[2/7] Ensuring official NVIDIA CUDA 12.9 repo (avoiding Ubuntu apt CUDA 12.0 sm_120 failure)..."
if ! command -v nvcc >/dev/null 2>&1 || ! nvcc --version | grep -qE "release 12\.[89]|release 13"; then
  wget -q https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2404/x86_64/cuda-keyring_1.1-1_all.deb -O /tmp/cuda-keyring.deb
  sudo dpkg -i /tmp/cuda-keyring.deb
  sudo apt-get update
  sudo apt-get install -y cuda-toolkit-12-9 build-essential cmake ninja-build git jq curl unzip
fi

export PATH="/usr/local/cuda-12.9/bin:${PATH}"
export LD_LIBRARY_PATH="/usr/local/cuda-12.9/lib64:${LD_LIBRARY_PATH:-}"
export TORCH_CUDA_ARCH_LIST="12.0"
export CMAKE_CUDA_ARCHITECTURES="120"

echo "[3/7] Installing GIS, PROJ vertical datum grid (GEOID18), DuckDB & Tippecanoe prerequisites..."
sudo apt-get install -y gdal-bin libgdal-dev proj-bin proj-data libproj-dev libsqlite3-dev zlib1g-dev
PROJ_DIR="$(projinfo --searchpaths | head -n 1 | tr -d '\r')"
if [ -d "${PROJ_DIR}" ] && [ ! -f "${PROJ_DIR}/us_noaa_g2018u0.tif" ]; then
  echo "Downloading NOAA GEOID18 vertical datum grid into ${PROJ_DIR}..."
  sudo curl -fsSL https://cdn.proj.org/us_noaa_g2018u0.tif -o "${PROJ_DIR}/us_noaa_g2018u0.tif"
fi

echo "Verifying compound 3D datum shift EPSG:2263+6360 -> EPSG:4978..."
echo "992500 184200 200" | PROJ_NETWORK=ON cs2cs -f "%.4f" EPSG:2263+6360 EPSG:4978

echo "[4/7] Creating isolated Python 3.12 venv for ChronoNYC 4D..."
CHRONO_ROOT="${HOME}/chrononyc_4d_env"
mkdir -p "${CHRONO_ROOT}"
python3 -m venv "${CHRONO_ROOT}/.venv"
source "${CHRONO_ROOT}/.venv/bin/activate"
pip install --upgrade pip wheel setuptools

echo "[5/7] Installing PyTorch >= 2.7.0+cu128 for RTX 5090 Blackwell (sm_120)..."
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
python3 - << 'PY'
import torch
cap = torch.cuda.get_device_capability()
print(f"Verified PyTorch {torch.__version__} | Device: {torch.cuda.get_device_name(0)} | Capability: {cap}")
assert cap == (12, 0), f"Expected Blackwell (12, 0), got {cap}"
PY

echo "[6/7] Installing Green-Tier Commercial-Clean 4D CV & GIS Python Stack..."
# Note: Use standalone gsplat >= 1.5.3 (avoid nerfstudio==1.1.5 which pins pre-Blackwell gsplat==1.4.0)
pip install \
  duckdb \
  pyproj \
  shapely \
  geopandas \
  rasterio \
  cjio \
  pmtiles \
  pycolmap \
  "gsplat>=1.5.3" \
  "segment-geospatial[samgeo2]" \
  "git+https://github.com/cvg/LightGlue.git" \
  "git+https://github.com/cvg/Hierarchical-Localization.git" \
  "git+https://github.com/cvg/GeoCalib.git"

echo "[7/7] Workspace directory tree ready. Remember to map raw >64MB archives to D:\Arcanum / 20TB G-DRIVE."
echo "Bootstrap complete!"
