# a fresh copy of the flower builder's plant, dew, drop, woods and code, so that nothing changes under a running picture
cd /home/user/lantern-engine/one_drop; S=data/moth/snap; rm -rf $S/maps $S/code; mkdir -p $S/maps $S/code
cp -p data/flower/plant.pkl data/flower/dew.pkl data/flower/drop_raw.npz data/flower/off.json $S/ && cp -p data/flower/maps/*.png data/flower/maps/*.exr data/flower/maps/*.pkl $S/maps/ && cp -p scenes/flower/*.py $S/code/ && rm -f $S/maps/world_try*.exr && du -sh $S
