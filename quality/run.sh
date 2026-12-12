#!/bin/bash
#SBATCH -A yizhanglab
#SBATCH -p common,scavenger
#SBATCH -c 16
#SBATCH --mem=32G
#SBATCH -t 01:00:00
#SBATCH -o quality/%A_%a.log
set -eu
export PYTHONPATH="$PWD" NUMBA_NUM_THREADS=$SLURM_CPUS_PER_TASK OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONWARNINGS=ignore
export STHD_TESTDATA=/hpc/group/yizhanglab/DATA/zs144/STHD_testdata STHD_SIM_NOTEBOOK=/hpc/group/yizhanglab/shared/STHD_diffusion_simulation_notebook_example/simulation_defusion.ipynb
PY=/hpc/group/yizhanglab/zt81/condaenv/quest/bin/python
if [[ "$1" == "io" ]]; then
    "$PY" -u quality/crop_io.py
else
    "$PY" -u quality/evaluate.py "$@" "$SLURM_ARRAY_TASK_ID"
fi
