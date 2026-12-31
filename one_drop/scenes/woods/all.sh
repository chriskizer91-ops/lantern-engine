# everything for the still 03_woods, from nothing. Each step can be run again on its own.
#   sh all.sh           scans → bark → parts → the wood → the sun's shadows → 39 pictures → mist and look → out/03_woods.png
# Only the last step decides the look (12 seconds):   python3 mist.py z 03_woods [thick=.0105 sun=60 …]
cd /home/user/lantern-engine/one_drop/scenes/woods; Q="python3 ../../heavy.py"
for s in fern_02 shrub_01 shrub_04 celandine_01 weed_plant_02 shrub_sorrel_01 moss_01 rock_moss_set_01 rock_moss_set_02 dead_tree_trunk_02 tree_stump_01 bark_debris_01;do python3 ../../fetch.py scan $s 2k;done
for s in fir_sapling_medium pachira_aquatica_01 nettle_plant grass_medium_02 dry_branches_medium_01;do python3 ../../fetch.py scan $s 1k;done
python3 ../../fetch.py sky whipple_creek_regional_park_04 2k
python3 tex.py; python3 tower_shape.py; $Q 2 2 -- python3 barks.py; python3 parts.py; $Q 2 1 -- python3 build.py; cp ../../data/woods/woods.blend ../../data/woods/woods_z.blend
bash final.sh; python3 mist.py z 03_woods     # (the still kept here had the hero flower made smaller, to its true size, at the very end: CROP=780,340,1000,500 … shoot.py drew only that corner again)
