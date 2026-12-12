#!/bin/bash
#SBATCH -A yizhanglab
#SBATCH -p common,scavenger
#SBATCH -c 32
#SBATCH --mem=220G
#SBATCH -t 01:00:00
#SBATCH -J sthd_quality
#SBATCH -o quality/slide_%j.log
# Full colon cancer VisiumHD slide (P2): split -> train -> combine
cd /hpc/group/yizhanglab/zt81/STHD
export NUMBA_NUM_THREADS=32 OMP_NUM_THREADS=32 PYTHONWARNINGS=ignore PYTHONUNBUFFERED=1
PY=/hpc/group/yizhanglab/zt81/condaenv/quest/bin/python
D=/hpc/group/yizhanglab/shared/10x_HD_human_colon_cancer_20240325
REF=/hpc/group/yizhanglab/DATA/zs144/STHD_testdata/crc_average_expr_genenorm_lambda_98ct_4618gs.txt
set -euo pipefail
export PYTHONPATH="$PWD" OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
OUT=/work/zt81/STHD_quality_$SLURM_JOB_ID
echo "$OUT"
hostname
t0=$SECONDS
test ! -e "$OUT"
$PY -m STHD.patchify --spatial_path $D/square_002um/ --counts_data filtered_feature_bc_matrix.h5 \
  --full_res_image_path $D/Visium_HD_Human_Colon_Cancer_tissue_image.btf --load_type original \
  --dx 6000 --dy 6000 --scale_factor 0.07973422 --refile $REF --save_path $OUT --mode split | grep -v "^python3 -m STHD.train" || exit 1
echo "[stage] split done: $((SECONDS-t0)) s, $(ls $OUT/patches | wc -l) patches"; t1=$SECONDS
$PY -m STHD.train --refile $REF "$@" --patch_list $OUT/patches/* | grep -v -E "^[0-9]+ [0-9.-]+ " || exit 1
echo "[stage] train done: $((SECONDS-t1)) s"; t2=$SECONDS
$PY -m STHD.patchify --refile $REF --save_path $OUT --mode combine || exit 1
echo "[stage] combine done: $((SECONDS-t2)) s; total $((SECONDS-t0)) s"
ls -la $OUT/all_region
