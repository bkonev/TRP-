type var = string list
type atom = string
type literal = Atom of atom * var | NotAtom of atom * var ;;

type formula =  True                                 (* constants *)
              | False
	      | Literal of literal                   (* a literal *)
	      | And of formula * formula             (* Booleans *)
	      | Or  of formula * formula
	      | Implies  of formula * formula
	      | Not  of formula 
	      | Forall of var * formula              (* Quantification*)
	      | Exists of var * formula
	      | Always of formula                    (* Temporal operators*)
	      | Sometime of formula
	      | Next of formula
	      | Until of formula * formula
	      | Unless of formula * formula
