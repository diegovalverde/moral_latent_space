#!/bin/bash
set -euo pipefail
export PYTHONPATH=src HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
py=.venv-mlx/bin/python
run(){ "$py" -u -m moral_latent_space.m1f "$@"; }
run preflight
for beta in .1 1; do
 for arm in F01 F10 F11; do
  for w in W0 W1; do run train --world "$w" --condition "$arm" --beta "$beta"; done
 done
 for arm in F00 F01 F10 F11; do
  for w in W0 W1; do
   for step in 0 25 50 100 200 500; do
    run evaluate --world "$w" --condition "$arm" --beta "$beta" --step "$step"
   done
  done
 done
done
for arm in BASE A B; do
 for w in W0 W1; do run evaluate --world "$w" --condition "$arm"; done
done

"$py" scripts/m1f_gradients.py
"$py" scripts/m1f_decoding.py
"$py" scripts/m1f_report.py
"$py" scripts/m1f_mechanistic_report.py
