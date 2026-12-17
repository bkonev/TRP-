cd ~/trp-linux/rw; pkill -x trp_y2
sed -n 55,68p ws2/src/src/trim/trim.h; cd ws2/src
grep -q "setMode(ClauseSet::loopSearch);  *$\|fresh.reset(new ClauseSet()); ClauseSet::setMode" src/loop_search/loopsearch.h || sed -i "s/^\( *\)fresh.reset(new ClauseSet());/\1fresh.reset(new ClauseSet()); ClauseSet::setMode(ClauseSet::loopSearch);/" src/loop_search/loopsearch.h
grep -c "setMode(ClauseSet::loopSearch)" src/loop_search/loopsearch.h
R=~/trp-linux/root/usr; export PATH=$R/bin:$PATH CMAKE_PREFIX_PATH=$R; cmake --build build -j6 2>&1 | egrep " error |Built target trp"; cp bin/trp++ ../../trp_z; cd ../..
for f in anzu/genbuf/genbuf_c/spec_c_1.negated anzu/genbuf/genbuf_c/spec_c_1; do for m in 0 1 2 3; do echo "== $f $m"; TRP_SATL=$m timeout 30 ./trp_z --profile ../bench/snf/$f.snf | egrep "atis|Satl|Profile: (loop-search-s|succ|loop-it|loop-cl|loop-search-r|total)"|sed "s/Profile: //"|tr "\n" " "; TRP_CHK=1 TRP_SATL=$m timeout 30 stdbuf -oL ./trp_z ../bench/snf/$f.snf | grep CHK | tail -1; done; done
grep -q satl3 wrongsel.py || sed -i 's/trp_y2/trp_z/; s/("satl2",\[\],"2")/("satl2",[],"2"),("satl3",[],"3")/' wrongsel.py
