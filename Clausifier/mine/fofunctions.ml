(* This code derives from a GPL'ed code and so is GPL'ed *)
open Fotypes;;

exception Illegal1;;
exception Illegal2;;
exception Illegal3;;


let rec nnf = function
  | True -> True
  | False -> False
  | Literal(l) -> Literal(l)
  | And(f,g) -> And (nnf f, nnf g)
  | Or(f,g) -> Or(nnf f,nnf g)
  | Implies(f,g) -> Or(negate f, nnf g)
  | Not(f) -> negate f
  | Forall(v,f) -> Forall(v, nnf f)
  | Exists(v,f) -> Exists(v, nnf f)
  | Always(f) -> Always(nnf f)
  | Sometime(f) -> Sometime(nnf f)
  | Next(f) -> Next(nnf f)
  | Until(f,g) -> Until(nnf f, nnf g)
  | Unless(f,g) -> Unless(nnf f, nnf g)
and
   negate = function
  | True -> False
  | False -> True
  | Literal(l) ->
     begin 
      match l with
      | Atom(a,v) -> Literal(NotAtom(a,v))
      | NotAtom(a,v) -> Literal(Atom(a,v))
     end 
  | And(f,g) -> Or (negate f, negate g)
  | Or(f,g) -> And(negate f,negate g)
  | Implies(f,g) -> And(nnf f, negate g)
  | Not(f) -> nnf f
  | Forall(v,f) -> Exists (v, negate f)
  | Exists(v,f) -> Forall (v, negate f)
  | Always(f) -> Sometime(negate f)
  | Sometime(f) -> Always(negate f)
  | Next(f) -> Next(negate f)
  | Until(f,g) -> Unless(negate g,And(negate f, nnf g))
  | Unless(f,g) -> Until(negate g, And(negate f, nnf g))
 ;;

let isUpper = function
  | 'A' .. 'Z' -> true
  | _ -> false
  ;;

(* checks whether a string represents a variable *)

let isAtom atom = match atom with
   | Atom(_) -> true
   | _ -> false
   ;;

let isLiteral literal = match literal with
   | Literal(_) -> true
   | _ -> false
   ;;
  
let isTemporal formula = match formula with
   | Always(_) -> true
   | Sometime(_) -> true
   | Next(_) -> true
   | Until(_,_) -> true
   | Unless(_,_) -> true
   | _ -> false
   ;;

let rec isTemporalFree formula = 
  if isTemporal formula
  then false
  else match formula with
   | Not x  -> isTemporalFree x
   | And(x,y) -> (isTemporalFree x && isTemporalFree y)
   | Or(x,y) -> (isTemporalFree x && isTemporalFree y)
   | Implies(x,y) -> (isTemporalFree x && isTemporalFree y)
   | Forall(v,x)  -> isTemporalFree x
   | Exists (v,x) -> isTemporalFree x
   | _ -> true (* True/False *)
   ;;

(* excludes an element from a list *)
(* not in Ocaml from RH 7.3 *)
let rec except e =
  function
    [] -> []
  | e'::l -> if e = e' then l else e'::(except e l)
  ;;

(* exclude a list from a list *)
let rec exceptL exceptionList aList = 
  match exceptionList with
  [] -> aList
  | e'::l -> except e' (exceptL l aList)
  ;;

(* union of two lists *)
let rec union l1 l2 =
  match l1 with
  | [] -> l2
  | head::tail -> 
     if List.mem head l2
     then union tail l2
     else head::(union tail l2)
  ;;


(* select variables from a list of arguments *)
let rec getVars = function
  | Variable(x)::tail -> x::(getVars tail)
  | _::tail -> (getVars tail)
  | [] -> []
  ;;

(* free variables of a formula *)
let rec freeVars formula  = 
  match formula with
  | (True | False) -> []
  | Literal(Atom(_,v)) -> (getVars v)
  | Literal(NotAtom(_,v)) -> (getVars v)
  | And(f,g) -> union (freeVars f) (freeVars g)
  | Or(f,g) -> union (freeVars f) (freeVars g)
  | Implies(f,g) -> union (freeVars f) (freeVars g)
  | Not(f) -> (freeVars f)
  | Forall(v, f) -> exceptL v (freeVars f)
  | Exists(v, f) -> exceptL v (freeVars f)
  | Always(f) -> freeVars f
  | Sometime(f) -> freeVars f
  | Next(f) -> freeVars f
  | Until(f, g) -> union (freeVars f) (freeVars g)
  | Unless(f, g) -> union (freeVars f) (freeVars g)
  ;;


(* Variable to argument transformation *)
let var2arg = function
   x -> Variable(x);;

let rec  varl2argl = function
   | x::tail -> (var2arg x)::(varl2argl tail)
   | [] -> []
   ;;


(* new name generation *)
let count = ref 0;;
let newVar name = incr count ; name ^  (string_of_int !count);;
let resetVar = count :=0;;

let newSkolem () = newVar "skolem";;

let newLiteral varlist = Literal(Atom(newVar "V", (varl2argl varlist)));;


(* A list to keep all renamed formulas *)
let seenList = ref (List.tl [(True,True)]);;

(* already seen, get the name *)
let isSeen (form:formula) = List.mem_assoc form !seenList;;

(* set the name (when rename) *)
let setSeen (form:formula) (name:formula) = seenList := (form, name)::!seenList;;

let getSeen (form:formula) = List.assoc form !seenList

(* returns the formula representing the result of renaming formula with *)
(* proposition: \always\forall (proposition => formula) *)
let rename proposition formula =
    assert((freeVars proposition) = (freeVars formula));
    if List.length (freeVars formula) = 0
    then
    Always(Or(negate (proposition), formula))
    else
    Always(Forall(freeVars formula, Or(negate (proposition), formula)))
   ;;


(* Returns DSNF represented as: formula * uList * sList *eList *)
(*                                iP       uP      sP     eP   *)
(*                                                             *)
(* ASSUME that formula is in NNF                               *)

let rec dsnf form =
  if isTemporalFree form
  then (form,[],[],[])
  else
  if (isSeen form)
  then (getSeen form,[],[],[])
  else
  match form with
   (* booleans go first *)
   | Not x  -> 
       let (iP,uP,sP,eP) = dsnf x 
       in (Not(iP), uP,sP,eP)
   | And(x,y) -> 
       let (iP1, uP1,sP1,eP1) = dsnf x 
       and (iP2, uP2,sP2,eP2) = dsnf y 
       in (And(iP1, iP2), union uP1 uP2, union sP1 sP2, union eP1 eP2)
   | Or(x,y) -> 
       let (iP1, uP1,sP1,eP1) = dsnf x 
       and (iP2, uP2,sP2,eP2) = dsnf y 
       in (Or(iP1, iP2), union uP1 uP2, union sP1 sP2, union eP1 eP2)
   | Implies(x,y) -> 
       let (iP1, uP1,sP1,eP1) = dsnf x 
       and (iP2, uP2,sP2,eP2) = dsnf y 
       in (Implies(iP1, iP2), union uP1 uP2, union sP1 sP2, union eP1 eP2)
   (* Quantifiers *)
   | Forall(v,y) ->
       let (iP,uP,sP,eP) = dsnf y 
       in (Forall(v, iP), uP,sP,eP)
   | Exists(v,y) -> 
       let (iP,uP,sP,eP) = dsnf y 
       in (Exists(v, iP), uP,sP,eP)
   (* Temporal operators *)
   | Always(f) -> 
       let newP = newLiteral (freeVars f)
        and (iP,uP,sP,eP) = dsnf f  
       in setSeen (Always(f)) newP ; 
       (newP, 
         (rename newP iP)::uP,
	 (rename newP (Next(newP)))::sP,
	 eP
       )
   | Next(f) -> 
       let newP = newLiteral (freeVars f)
       and newQ = newLiteral (freeVars f)
        and (iP,uP,sP,eP) = dsnf f  
       in setSeen (Next (f)) newP ;
       (newP, 
          (rename newQ iP)::uP,
	  (rename newP (Next(newQ)))::sP,
	  eP
       )
   | Sometime(f) ->
       let newP = newLiteral (freeVars f)
       and newQ = newLiteral (freeVars f)
        and (iP,uP,sP,eP) = dsnf f  
       in setSeen (Sometime(f)) newP ;
       (newP, 
          (rename newQ iP)::uP,
          sP,
	  (rename newP (Sometime(newQ)))::eP
       )
   | Until(f,g) -> 
       if not (isLiteral f)
       then 
         let newP = newLiteral (freeVars (Until(f,g)))
	 in let (iP,uP,sP,eP) = dsnf (Until(newP, g))
	 in (iP, 
	 (rename newP f)::uP,
	 sP,eP)
       else if not (isLiteral g)
       then
         let newQ = newLiteral (freeVars (Until(f,g)))
	 in let (iP,uP,sP,eP) = dsnf (Until(g, newQ))
	 in (iP, 
	 (rename newQ g)::uP,
	 sP,eP)
       else (* Both f and g are atoms *)
         let newP = newLiteral (freeVars (Until(f,g)))
         and newQ = newLiteral (freeVars (Until(f,g)))
         and (iP1,uP1,sP1,eP1) = dsnf f  
         and (iP2,uP2,sP2,eP2) = dsnf g  
         in setSeen (Until(f,g)) newP ;
	 (newP, 
	   (
	     (rename newP (Or(f,g)))::
	     (rename newP (Or(g,newQ)))::[]
	   ) @ (union uP1 uP2),
	   (
	     (rename newQ (Or(f, g)))::
	     (rename newQ (Or(newQ, g)))::[]
	   ) @ (union sP1 sP2),
	   (rename newP (Sometime g))::(union eP1 eP2)
	 )
   | Unless(f,g) ->  (* same as until but without the eventuality. cut-n-paste *)
       if not (isLiteral f)
       then 
         let newP = newLiteral (freeVars (Unless(f,g)))
	 in let (iP,uP,sP,eP) = dsnf (Unless(newP, g))
	 in (iP, 
	 (rename newP f)::uP,
	 sP,eP)
       else if not (isLiteral g)
       then
         let newQ = newLiteral (freeVars (Unless(f,g)))
	 in let (iP,uP,sP,eP) = dsnf (Unless(g, newQ))
	 in (iP, 
	 (rename newQ g)::uP,
	 sP,eP)
       else (* Both f and g are atoms *)
         let newP = newLiteral (freeVars (Unless(f,g)))
         and newQ = newLiteral (freeVars (Unless(f,g)))
         and (iP1,uP1,sP1,eP1) = dsnf f  
         and (iP2,uP2,sP2,eP2) = dsnf g  
         in setSeen (Unless(f,g)) newP ;
	 (newP, 
	   (
	     (rename newP (Or(f,g)))::
	     (rename newP (Or(g,newQ)))::[]
	   ) @ (union uP1 uP2),
	   (
	     (rename newQ (Or(f, g)))::
	     (rename newQ (Or(newQ, g)))::[]
	   ) @(union sP1 sP2),
	   (union eP1 eP2)
	 )
       | _ -> raise Illegal1
	 ;;

(* Substitute in the argument list the variable var with sk *)
let rec substL alist var sk = match alist with
    | v::tail when v=var -> sk::substL tail var sk
    | x::tail -> x::substL tail var sk
    | [] -> []
    ;;


(* Substitute in f the argument var with sk *)
let rec subst f var sk = match f with
    | True -> True
    | False -> False
    | And(f,g) -> And(subst f var sk, subst g var sk)
    | Or(f,g) -> Or(subst f var sk, subst g var sk)
    | Implies(f,g) -> Implies(subst f var sk, subst g var sk)
    | Not(f) -> Not(subst f var sk)
    | Forall(v,f) -> Forall(v, subst f var sk)
    | Exists(v,f) -> Exists(v, subst f var sk)
    | Always(f) -> Always(subst f var sk)
    | Sometime(f) -> Sometime(subst f var sk)
    | Next(f) -> Next(subst f var sk)
    | Until(f,g) -> Until(subst f var sk, subst g var sk)
    | Unless(f,g) -> Unless(subst f var sk, subst g var sk)
    (* the interesting part *)
    | Literal(Atom(a, vlist)) -> Literal(Atom(a, substL vlist var sk))
    | Literal(NotAtom(a, vlist)) -> Literal(NotAtom(a, substL vlist var sk))
    ;;

let rec introduceSkolem existentialVars form freevars = 
 match existentialVars with
    | v::tail -> let ns = Skolem(newSkolem(), freevars) 
                 in subst (introduceSkolem tail form freevars) (var2arg v) ns
    | [] -> form
    ;;

(* Skolemise existential and remove universal quantifiers *)
(* Pre-requirements: form is in NNF *)
let rec eliminateQ form freevars = match form with
    | True -> True
    | False -> False
    | Literal(l) -> Literal(l)
    | And(f,g) -> And(eliminateQ f freevars, eliminateQ g freevars)
    | Or(f,g) -> Or(eliminateQ f freevars, eliminateQ g freevars)
    | Forall(v,f) -> eliminateQ f (union v freevars)
    (* the interesting part *)
    | Exists(v,f) -> introduceSkolem v (eliminateQ f freevars) freevars
    (* This does not have any logical meaning, but see TIME paper for
       justification *)
    | Next(f) -> Next(eliminateQ f freevars)
    | Sometime(f) -> Sometime(eliminateQ f freevars)
    | Always(f) -> Always(eliminateQ f freevars)
    (* No Not, Implies and temporal operators here! *)
    | _ -> raise Illegal2
    ;;

(* Polymorphism *)
let eliminateQ form = eliminateQ form [] ;;

(* the same for a list of formulas *)
let rec eliminateQl = function
    | head::tail -> (eliminateQ head)::(eliminateQl tail)
    | [] -> []
    ;;

(* Formula simplification  *)
let rec elementarySimplify = function
    (* Jenssen simplifications *)
    | Not(False) -> True
    | Not(True)   -> False
    | Next(False) -> False
    | Next(True)  -> True
    | Sometime(False) -> False
    | Sometime(True) -> True
    | Always(False) -> False
    | Always(True) -> True
    (*| Sometime(Next(f)) -> Next(Sometime(f)) -- same number of clauses*)
    | Sometime(Sometime(f)) -> Sometime(f)
    | Sometime(Always(Sometime(f))) -> Always(Sometime(f))
    | Sometime(Until(f,g)) -> Sometime(g)
    (*| Always(Next(f)) -> Next(Always(f)) -- same number of clauses *)
    | Always(Always(f)) -> Always(f)
    | Always(Sometime(Always(f))) -> Sometime(Always(f))
    | Always(Until(f,g)) -> Always(Or((f), (g)))
    (* *)
    | Until(False, f) -> f
    | Until(f, False) -> False
    | Until(True, f) -> Sometime(f)
    | Until(f, True) -> True
    | Until(Next(f), Next(g)) -> Next(Until((f), (g))) (* one clause gained *)
    | Until(f, Sometime(g)) -> Sometime(g)
    | Until(p, q) when p=(negate q) -> Sometime(q)
    | Until(p, q) when q=(negate p) -> Sometime(p)
    | Until(f,g) when f=g -> f
    | Unless(False, f) -> f
    | Unless(f, False) -> Always(f)
    | Unless(True, f) -> True
    | Unless(f, True) -> True
    | Unless(Next(f), Next(g)) -> Next(Unless((f), (g))) (* one clause gained *)
    (* Correct? *)
    | Unless(Always(f), g) -> Or((Always(f)), ((g)))
    | Unless(p, q) when p=(negate q) -> True
    | Unless(p, q) when q=(negate p) -> True
    | Unless(f,g) when f=g -> f
    (* *)
    | And(False, f) -> False
    | And(True, f) -> f
    | And(f, False) -> False
    | And(f, True) ->  f
    | And(Next(f), Next(g)) -> Next(And((f), (g))) (* 2 clauses gained *)
    | And(Always(f), Always(g)) -> Always(And((f), (g))) (* 2 clauses gained *)
    | And(p, q) when p=q ->  p 
    | And(p, q) when p=(negate q) ->  False
    | And(p, q) when q=(negate p) ->  False
    | And(f, g) when f=g ->  f
    | Or(False, f) -> f
    | Or(True, f) -> True
    | Or(f, False) -> f
    | Or(f, True) -> True
    | Or(Next(f), Next(g)) -> Next(Or((f),(g))) (* 2 clauses gained *)
    | Or(Sometime(f), Sometime(g)) -> Sometime(Or((f), (g))) (* 2 clauses gained*)
    | Or(p, q) when p=q -> p
    | Or(p, q) when p=(negate q) -> True
    | Or(p, q) when q=(negate p) -> True
    | Or(f, g) when f=g -> f
    (* Trying to "normalise" subformulae *)
    | And(f,g) when (f>g) ->  And(g,f)
    | Or(f,g) when (f>g) ->  Or(g,f)
    | And(And(f,g), h) -> And(f, And(g,h))
    | Or(Or(f,g), h) -> Or(f, Or(g,h))
    (* none of the above worked *)
    (* go  inside *)
    | And(f,g) -> And(elementarySimplify f, elementarySimplify g)
    | Or(f,g) -> Or(elementarySimplify f, elementarySimplify g)
    | Implies(f,g) -> Implies(elementarySimplify f, elementarySimplify g)
    | Not(f) -> Not(elementarySimplify f)
    | Forall(v, f) -> Forall(v, elementarySimplify f)
    | Exists(v, f) -> Exists(v, elementarySimplify f)
    | Always(f) -> Always(elementarySimplify f)
    | Sometime(f) -> Sometime(elementarySimplify f)
    | Next(f) -> Next(elementarySimplify f)
    | Until(f,g) -> Until(elementarySimplify f, elementarySimplify g)
    | Unless(f,g) -> Unless(elementarySimplify f,elementarySimplify g)
    (* constants True/False*)
    | x -> x
    ;;

(* conjective normal form *)
let rec cnf = function
    | Or(f,g)  -> cnfAux (Or(cnf f, cnf g))
    | And(f,g) -> And(cnf f, cnf g)
    (* a hack -- Always can only be the leading connective *)
    | Always(f) -> Always(cnf f)
    | x -> x
and cnfAux = function
    | Or(f, And(g,h)) -> And(cnfAux (Or(f, g)), cnfAux (Or(f, h)))
    | Or(And(f,g), h) -> And(cnfAux (Or(f, h)), cnfAux (Or(g, h)))
    | x -> x
    ;;

(* same for a list of formulas*)
let rec cnfl = function
    | head::tail -> (cnf head)::(cnfl tail)
    | [] -> []
    ;;

(* CNF to a list of clauses *)
let rec clausify = function
    | Always(f) -> clausify f
    | And(f,g) -> union (clausify f) (clausify g)
    | Or(f,g) ->  [clausifyAux (Or(f,g))]
    | True -> []
    | False -> [[]]
    | Literal(l) -> [[Literal(l)]]
    | _ -> raise Illegal3
and clausifyAux = function
    | Or(f,g) -> union (clausifyAux f) (clausifyAux g)
    | x  -> [x]
    ;;

(* same for a list of formulas*)
let rec clausifyl = function
    | head::tail -> (clausify head)@(clausifyl tail)
    | [] -> []
    ;;

(* Printing functions *)
(* a list of variables to string *)
let rec string_of_v_list = function
 | [] -> ""
 | head::[] -> head^":v"
 | head::tail -> head^":v" ^ ", " ^ string_of_v_list tail
 ;;

(* a list of arguments to string *)
let string_of_arg = function
    | Variable(head) -> head^":v"
    | Constant(head) -> head^":c"
    | Skolem(head,vlist) -> let args = if List.length vlist = 0
                                then "" 
				else "(" ^ string_of_v_list vlist ^ ")" 
                            in head ^ args 
   
let rec string_of_a_list = function
    | [] -> ""
    | head::[] -> string_of_arg head
    | head::tail -> string_of_arg head ^ ", " ^ string_of_a_list tail
    ;;

(* Formula to string *)
let rec string_of_formula = function
  | True -> "True"
  | False -> "False"
  | Literal(Atom(a,v)) -> 
     if List.length v = 0 
     then a
     else (a ^ "("^ string_of_a_list v ^")")
  | Literal(NotAtom(a,v)) -> 
     if List.length v = 0 
     then "not "^a
     else ("not " ^ a ^ "("^ string_of_a_list v ^")")
  | And(f,g) -> 
     "("^string_of_formula f ^ " & " ^ string_of_formula g^")"
  | Or(f,g) -> 
     "("^string_of_formula f ^ " | " ^ string_of_formula g^")"
  | Implies(f,g) -> 
    "("^string_of_formula f ^ " => " ^ string_of_formula g^")"
  | Not(f) ->  
    "not (" ^ string_of_formula f^")"
  | Forall(v,f) ->
    "!" ^ string_of_v_list v ^"(" ^ string_of_formula f^")"
  | Exists(v,f) ->
    "?" ^ string_of_v_list v ^"(" ^ string_of_formula f^")"
  | Always(f) ->
    "always(" ^ string_of_formula f^")"
  | Sometime(f) ->
    "sometime(" ^ string_of_formula f^")"
  | Next(f) ->
    "next(" ^ string_of_formula f^")"
  | Until(f,g) ->
    "("^string_of_formula f ^ " until " ^ string_of_formula g^")"
  | Unless(f,g) ->
    "("^ string_of_formula f ^ " unless " ^ string_of_formula g^")"
  ;;


(* clause to string *)
let rec string_of_clause = function
    | [] -> ""
    | head::[]   -> string_of_formula head
    | head::tail -> string_of_formula head ^ ", " ^ string_of_clause tail
    ;;

(* by chance, definitions of both functions coinside *)
let string_of_formulas = string_of_clause;;

(* initial clause set to string *)
let rec string_of_i_clausesAux = function
    | [] -> ""
    | head::[]  -> "or([" ^ string_of_clause head ^ "])"
    | head::tail  -> "or([" ^ string_of_clause head ^ "]), \n" ^ 
                                   string_of_i_clausesAux tail
    ;;
let string_of_i_clauses clauses =  string_of_i_clausesAux clauses;;

(* universal clause set to string *)
let rec string_of_u_clausesAux = function
    | [] -> ""
    | head::[]  -> "always(or([" ^ string_of_clause head ^ "]))"
    | head::tail  -> "always(or([" ^ string_of_clause head ^ "])), \n" ^ 
                                   string_of_u_clausesAux tail
    ;;
let string_of_u_clauses clauses =  string_of_u_clausesAux clauses;;

(* step clause set to string *)
let rec string_of_s_clausesAux = function
    | [] -> ""
    | head::[]  -> "always(or([" ^ string_of_clause head ^ "]))"
    | head::tail  -> "always(or([" ^ string_of_clause head ^ "])), \n" ^ 
                                   string_of_s_clausesAux tail
    ;;
let string_of_s_clauses clauses =  string_of_s_clausesAux clauses;;
(* eventuality clause set to string *)
let rec string_of_e_clausesAux = function
    | [] -> ""
    | head::[]  -> "always(or([" ^ string_of_clause head ^ "]))"
    | head::tail  -> "always(or([" ^ string_of_clause head ^ "])), \n" ^ 
                                   string_of_e_clausesAux tail
    ;;
let string_of_e_clauses clauses =  string_of_e_clausesAux clauses;;

let simplify (form:formula) (channel:out_channel) (isVerbose:bool) = 
   let tmpform = ref form
   and tmpsimp = ref (elementarySimplify form)
   in
   while (!tmpform <> !tmpsimp)
   do
   if (isVerbose=true) then begin
       output_string channel ("simplified to: " ^ string_of_formula !tmpsimp^"\n") end;
     tmpform := !tmpsimp;
     tmpsimp := elementarySimplify !tmpform
   done ; !tmpform
;;

