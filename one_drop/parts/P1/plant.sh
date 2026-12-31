cd /home/user/lantern-engine/one_drop; export PYTHONPATH=parts/P1
P=$(python3 -c "import keytimes as k;print(','.join(map(str,k.PLANT[1:])))")
python3 heavy.py 5 2 -- python3 parts/P1/plantkeys.py keys 0 w=1152 spp=36
for i in 1 2 3 4;do python3 heavy.py 5 2 -- python3 parts/P1/plantkeys.py keys $P w=1056 spp=16 minutes=9 mode=drop | grep "KEY\|there\|up"; done
