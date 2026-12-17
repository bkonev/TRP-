cd ~/trp-linux/rw; R=~/trp-linux/root/usr; export PATH=$R/bin:$PATH CMAKE_PREFIX_PATH=$R
grep -rn "typedef.*clauseid_t" ov_with/src/src/stl_tim/*.h
rm -rf ov_packed; cp -r ov_with ov_packed; cd ov_packed/src; rm -rf build
python3 - <<'P'
p="src/stl_tim/clause.h"; s=open(p).read()
s=s.replace("        int mySelected; // index of the selected literal, or -1\n","",1).replace("        clauseid_t myId;\n","        clauseid_t myId;\n        int mySelected; // index of the selected literal, or -1\n",1)
s=s.replace("myId(get_unused_id()), myInfo(info), mySelected(-1)","myId(get_unused_id()), mySelected(-1), myInfo(info)",1); open(p,"w").write(s)
P
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release >/dev/null; cmake --build build -j6 2>&1 | egrep "error:|warning:|Built target trp"; cp bin/trp++ ../../trp_ov_packed; cd ../..
SZ=1 ./trp_ov_packed ../bench/snf/anzu/genbuf/genbuf_c/spec_c_1.snf 2>&1 | egrep "sizeof|generated resolvents"
sed "s/'with'/'packed'/g; s/with\/without/packed\/without/" ovbench.py > ovbench2.py; setsid nohup python3 ovbench2.py > ov2.out 2>&1 < /dev/null &
sleep 1
