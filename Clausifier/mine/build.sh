#/bin/bash

ocamlc -c fotypes.mli
ocamllex folex.mll
ocamlyacc foyacc.mly
ocamlc -c foyacc.mli
ocamlc -c folex.ml
ocamlc -c foyacc.ml
ocamlc -c main.ml

ocamlc -o test folex.cmo foyacc.cmo main.cmo

