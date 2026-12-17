cd ~/trp-linux/rw; R=~/trp-linux/root/usr; export PATH=$R/bin:$PATH CMAKE_PREFIX_PATH=$R
for v in with without; do rm -rf ov_$v; mkdir ov_$v; cp -r final_main ov_$v/src; cd ov_$v/src; rm -rf build; [ $v = without ] && python3 ../../nosel.py
sed -i 's/int main *(/static const int szc = (printf("", 0), fprintf(stderr, getenv("SZ") ? "sizeof(Clause) %zu\\n" : "", sizeof(PropositionalProver::Clause)), 0);\nint main(/' src/main.cc; sed -i '1i #include <cstdio>\n#include <cstdlib>' src/main.cc
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release >/dev/null; cmake --build build -j2 2>&1 | egrep " error |error:|Built target trp"; cp bin/trp++ ../../trp_ov_$v; cd ../..; done
for v in with without; do SZ=1 ./trp_ov_$v ../bench/snf/anzu/genbuf/genbuf_c/spec_c_1.snf 2>&1 | egrep "sizeof|resolvents"; ls -l trp_ov_$v | awk '{print $5}'; done; which perf valgrind
ps -u $USER -o args | grep "^python3"; cat wrongsel.out
