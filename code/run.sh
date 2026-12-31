#!/bin/bash
# The whole test, in order. Needs: pip install -r requirements.txt, RUN=<an empty folder outside git>, MUJOCO_GL=egl. About 5 hours on 4 processor cores, no graphics card.
set -e; cd "$(dirname "$0")"; export MUJOCO_GL=${MUJOCO_GL:-egl}; P=${PYTHON:-python}
case $1 in
recordings) OMP_NUM_THREADS=1 $P gen.py train 9000 1; OMP_NUM_THREADS=1 $P gen.py val 400 2;;
models) for s in 1 2 3; do OMP_NUM_THREADS=4 N1=5000 $P world.py eye $s; for k in 0 1 2; do OMP_NUM_THREADS=1 N2=18000 $P world.py roll $s $k & done; wait; done;;
# from here on the plan has to be frozen
pairs) export OMP_NUM_THREADS=1; $P cases.py old 100 40 51 1; $P cases.py write 240 14 52 1;;                     # more runs by the old programs suggest rules, new real runs confirm one
write) $P round.py write;;                                                                                     # then commit rules.json, once
round1) OMP_NUM_THREADS=1 $P cases.py test 160 16 53 20 simulator; $P round.py test;;
round2a) export OMP_NUM_THREADS=1; for q in "outside 96 20 55" "broken 96 20 54" "alike 96 20 60"; do set -- $q; [ -e ../results/$1.json ] && continue; [ -e "$RUN/$1.pkl" ] || $P cases.py $1 $2 $3 $4 20 simulator; $P round.py $1; done
  for s in 1 2 3; do [ -e "$RUN/tuned_s$s.pkl" ] || { OMP_NUM_THREADS=4 $P tune.py $s 48 56; $P cases.py tuned_s$s 48 20 $((56 + s)) 20 simulator; }; done; [ -e ../results/tuned.json ] || $P round.py tuned;;
round2b) $P twintrial.py test;;                                                                                # needs TWINTRIAL=<full path, starting with /, of the folder with metadata.jsonl and results/ of the data set>
verdict) $P round.py verdict;;
esac
