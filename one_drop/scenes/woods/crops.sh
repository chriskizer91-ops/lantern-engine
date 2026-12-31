cd /home/user/lantern-engine/one_drop/scenes/woods; export NOSUN=1 NOBUILD=1; rm -rf ../../data/woods/pass_c
for c in "$@"; do CROP=$c sh try.sh c 1920 804 ${N:-8} ${SPP:-4}; done
