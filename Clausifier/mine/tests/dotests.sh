#!/bin/bash

rm -f *.in
for i in *.tptp
do
BN=$(basename $i .tptp)
echo "../translate -i $i -o $BN.in"
../translate -i $i -o $BN.in
done
