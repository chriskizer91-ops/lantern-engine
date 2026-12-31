# everything for the still 03_woods, from nothing. Each step can be run again on its own.
#   sh all.sh           scans → bark → parts → the wood → the sun's shadows → 40 pictures → mist and look → out/03_woods.png
# Only the last step decides the look (half a minute):   python3 mist.py y 03_woods [thick=.0105 sun=60 …]
cd /home/user/lantern-engine/one_drop/scenes/woods; Q="python3 ../../heavy.py"
for s in fern_02 shrub_01 shrub_04 celandine_01 weed_plant_02 shrub_sorrel_01 moss_01 rock_moss_set_01 rock_moss_set_02 dead_tree_trunk_02 tree_stump_01 bark_debris_01;do python3 ../../fetch.py scan $s 2k;done
for s in fir_sapling_medium pachira_aquatica_01 nettle_plant grass_medium_02 dry_branches_medium_01;do python3 ../../fetch.py scan $s 1k;done
python3 ../../fetch.py sky whipple_creek_regional_park_04 2k
python3 tex.py; $Q 1.5 1 -- python3 tower_view.py 28; $Q 2 2 -- python3 barks.py; $Q 2 1 -- python3 parts.py; BLEND=woods_y.blend $Q 2 1 -- python3 build.py
bash final.sh; N=4 bash final.sh 36; python3 mist.py y 03_woods
