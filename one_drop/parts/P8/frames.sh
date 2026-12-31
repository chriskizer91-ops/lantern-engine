# sh frames.sh FROM TO [again] : the frames between two moments, two at a time, through the queue
cd /home/user/lantern-engine/one_drop/parts/P8; export OPENCV_FOR_THREADS_NUM=1
python3 ../../heavy.py ${GB:-3.6} 2 -- sh -c "OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 python3 -u run.py 0/2 $1:$2 $3 & OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 python3 -u run.py 1/2 $1:$2 $3; wait"
