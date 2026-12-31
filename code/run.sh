#!/bin/bash
# The whole test, in order. Needs: pip install -r requirements.txt, RUN=<an empty folder outside git>, MUJOCO_GL=egl. About 4 hours on 4 processor cores, no graphics card.
set -e; cd "$(dirname "$0")"; export MUJOCO_GL=${MUJOCO_GL:-egl}; P=${PYTHON:-python}
case $1 in
recordings) OMP_NUM_THREADS=1 $P gen.py train 9000 1; OMP_NUM_THREADS=1 $P gen.py val 400 2;;
models) for s in 1 2 3; do OMP_NUM_THREADS=4 N1=5000 $P world.py eye $s; for k in 0 1 2; do OMP_NUM_THREADS=1 N2=18000 $P world.py roll $s $k & done; wait; done;;
pairs) export OMP_NUM_THREADS=1; $P cases.py old 100 40 51 1; $P cases.py write 80 20 52 1;;                      # held-back recordings, and the new real runs that confirm the rule
write) $P round.py write;;                                                                                      # then commit rules.json
round1) export OMP_NUM_THREADS=1; $P cases.py test 80 32 53 20 simulator; $P round.py test;;
round2a) export OMP_NUM_THREADS=1; $P cases.py broken 48 30 54 20; $P round.py broken; $P cases.py outside 48 30 55 20; $P round.py outside
  for s in 1 2 3; do OMP_NUM_THREADS=4 $P tune.py $s 24 56; $P cases.py tuned_s$s 24 40 $((56 + s)) 20; done; $P round.py tuned;;
round2b) $P twintrial.py test;;                                                                                 # needs TWINTRIAL=<folder with metadata.jsonl and results/ of the data set>
verdict) $P round.py verdict;;
esac
