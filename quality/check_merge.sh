#!/bin/bash
#SBATCH -A yizhanglab
#SBATCH -p common,scavenger
#SBATCH -c 16
#SBATCH --mem=128G
#SBATCH -t 00:45:00
#SBATCH -o quality/merge_%j.log
set -eu
export PYTHONPATH="$PWD" NUMBA_NUM_THREADS=16 OMP_NUM_THREADS=16 OPENBLAS_NUM_THREADS=1 PYTHONWARNINGS=ignore
PY=/hpc/group/yizhanglab/zt81/condaenv/quest/bin/python
REF=/hpc/group/yizhanglab/DATA/zs144/STHD_testdata/crc_average_expr_genenorm_lambda_98ct_4618gs.txt
SRC=/work/zt81/STHD_quality_$1
OUT=/work/zt81/STHD_quality_merge_$SLURM_JOB_ID
mkdir -p "$OUT/all_region"
ln -s "$SRC/patches" "$OUT/patches"
ln -s "$SRC/all_region/adata.h5ad.gzip" "$SRC/all_region/fullresimg_path.json" "$OUT/all_region/"
"$PY" -m STHD.patchify --refile "$REF" --save_path "$OUT" --mode combine
echo "Combined in $SECONDS seconds"
cmp "$SRC/all_region/_pdata.tsv" "$OUT/all_region/_pdata.tsv"
echo "Identical TSV"
