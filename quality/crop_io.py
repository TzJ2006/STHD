"""Supplement exp_speed with warmed file-to-file crop10 measurements."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from types import SimpleNamespace

import reproduce_paper as rp
from STHD import train

with TemporaryDirectory() as directory:
    for filename in ("adata.h5ad.gzip", "fullresimg_path.json"):
        Path(directory, filename).symlink_to(Path(rp.CROP10, filename))
    for rep in range(4):
        for caller in ("adam", "spatial") if rep % 2 == 0 else ("spatial", "adam"):
            args = SimpleNamespace(
                caller=caller,
                patch_list=[directory],
                refile=rp.REFILE,
                n_iter=50,
                step_size=1,
                beta=0.1,
                entropy=0.0,
                device="cpu",
                ambient=0.0,
                platform_rounds=0,
                epsilon=None,
                filtermask=True,
                filtermask_threshold=51,
                filtermask_nrings=2,
                ref_renorm=False,
                mapcut=0.8,
            )
            start = perf_counter()
            train.main(args)
            print("crop_io", rep, caller, perf_counter() - start)
