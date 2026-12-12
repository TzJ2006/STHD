#!/bin/bash
#SBATCH -A yizhanglab
#SBATCH -p common,scavenger
#SBATCH -c 4
#SBATCH --mem=32G
#SBATCH -t 00:30:00
#SBATCH -o quality/compare_%j.log
set -eu
export PYTHONPATH="$PWD" OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
/hpc/group/yizhanglab/zt81/condaenv/quest/bin/python quality/compare.py "$@"
