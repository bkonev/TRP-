type varlist = string list
type atom = string
type literal = Atom of atom * varlist | NotAtom of atom * varlist ;;

type formula =  True                                 (* constants *)
              | False
	      | Literal of literal                   (* a literal *)
	      | And of formula * formula             (* Booleans *)
	      | Or  of formula * formula
	      | Implies  of formula * formula
	      | Not  of formula 
	      | Forall of varlist * formula              (* Quantification*)
	      | Exists of varlist * formula
	      | Always of formula                    (* Temporal operators*)
	      | Sometime of formula
	      | Next of formula
	      | Until of formula * formula
	      | Unless of formula * formula

type disjunct = True
              | False
	      | Or of literal list

type cnf = True
         | False 
	 | And of disjunct list

type formulaList = True
		 | False 
		 | Literal of literal
		 | And of formulaList list
		 | Or of formulaList list
