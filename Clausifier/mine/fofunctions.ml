(* This code derives from a GPL'ed code and so is GPL'ed *)
open Fotypes;;

exception Illegal1;;
exception Illegal2;;
exception Illegal3;;
exception Illegal4;;
exception Illegal5;;
exception Illegal6;;
exception Illegal7;;
exception NonMonodic;;

(******************************************************************)
(*                       DEBUGGING                                *)
(******************************************************************)
(* choose either of the following definitions *)
(*let debug str = print_string (str); print_newline ();;*)
let debug str = ();;


(******************************************************************)
(*                    GENERAL PURPOSE HELPERS                     *)
(******************************************************************)

(* Used in checks whether a string represents a variable *)
let isUpper = function
  | 'A' .. 'Z' -> true
  | _ -> false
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


(* Union of a sequence of lists l1, ..., ln, i.e.                    *)
(*   union l1 (union l2 (... (union ln-1 ln)))                          *)
(* (union is associative, so any bracketing gives the same list): an    *)
(* element of li is kept iff it does not occur in any lj with j > i.    *)
(* Computed with one hash table instead of quadratically many           *)
(* comparisons.                                                         *)
let unionAll parts =
  let total = List.fold_left (fun n l -> n + List.length l) 0 parts in
  if total <= 32 then List.fold_right union parts []
  else begin
    let seen = Hashtbl.create total in
    List.fold_left
      (fun acc l ->
         let kept = List.filter (fun x -> not (Hashtbl.mem seen x)) l in
         List.iter (fun x -> Hashtbl.replace seen x ()) l;
         List.rev_append (List.rev kept) acc)
      [] (List.rev parts)
  end
  ;;

(******************************************************************)
(*                       PRINTING FUNCTIONS                       *)
(******************************************************************)
(* First of all, we define functions used to print all the objects *)
(* that occur in this program. These functions go first to simplify *)
(* debugging.*)

(* a list of variables to string *)
let rec string_of_v_list = function
 | [] -> ""
 | head::[] ->    head
 | head::tail ->  head ^ ", " ^ string_of_v_list tail
 ;;

(* a list of arguments to string *)
let string_of_arg = function
    | Variable(head) -> head
    | Constant(head) -> head
    | Skolem(head,vlist) -> let args = if List.length vlist = 0
                                then "" 
				else "(" ^ string_of_v_list vlist ^ ")" 
                            in head ^ args 

(* Make a string out of a list of strings *)
let rec string_of_a_list = function
    | [] -> ""
    | head::[] -> string_of_arg head
    | head::tail -> string_of_arg head ^ ", " ^ string_of_a_list tail
    ;;

(* Formula to string *)
let rec string_of_formula = function
  | True -> (*debug("sof 1");*) "True"
  | False -> (*debug("sof 2");*) "False"
  | Literal(Atom(a,v)) -> (*debug("sof 3 " ^ a);*) 
     if List.length v = 0 
     then a
     else (a ^ "("^ string_of_a_list v ^")")
  | Literal(NotAtom(a,v)) -> (*debug("sof 4");*)
     if List.length v = 0 
     then "not "^a
     else ("not " ^ a ^ "("^ string_of_a_list v ^")")
  | And(f,g) ->(*debug("sof 5");*) 
     "("^string_of_formula f ^ " & " ^ string_of_formula g^")"
  | Or(f,g) -> (*debug("sof 6");*)
     "("^string_of_formula f ^ " | " ^ string_of_formula g^")"
  | Implies(f,g) -> (*debug("sof 7");*)
    "("^string_of_formula f ^ " => " ^ string_of_formula g^")"
  | Not(f) -> (*debug("sof 8");*) 
    "not (" ^ string_of_formula f^")"
  | Forall(v,f) ->(*debug("sof 9");*)
    "![" ^ string_of_v_list v ^"](" ^ string_of_formula f^")"
  | Exists(v,f) -> (*debug("sof 10");*)
    "?[" ^ string_of_v_list v ^"](" ^ string_of_formula f^")"
  | Always(f) -> (*debug("sof 11");*)
    "always(" ^ string_of_formula f^")"
  | AlwaysP(f) -> (*debug("sof 12");*)
    "alwaysp(" ^ string_of_formula f^")"
  | Sometime(f) -> (*debug("sof 13");*)
    "sometime(" ^ string_of_formula f^")"
  | SometimeP(f) -> (*debug("sof 14");*)
    "sometimep(" ^ string_of_formula f^")"
  | Next(f) -> (*debug("sof 15");*)
    "next(" ^ string_of_formula f^")"
  | Until(f,g) -> (*debug("sof 16");*)
    "("^string_of_formula f ^ " until " ^ string_of_formula g^")"
  | Unless(f,g) -> (*debug("sof 17");*)
    "("^ string_of_formula f ^ " unless " ^ string_of_formula g^")"
  ;;

(* clause to string *)
let rec string_of_clause = function
    | [] -> ""
    | head::[]   -> string_of_formula head
    | head::tail -> string_of_formula head ^ ", " ^ string_of_clause tail
    ;;

(* list of formulas to string *)
let rec string_of_formulas = function
    | [] -> ""
    | head::[]   -> string_of_formula head
    | head::tail -> string_of_formula head ^ ",\n" ^ string_of_formulas tail
    ;;

(* A list of clauses, each one printed as prefix ^ clause ^ suffix and *)
(* separated by ", \n".  Uses a buffer: building the string by          *)
(* repeated ^ copies the tail again and again (quadratic).              *)
let string_of_clauses prefix suffix clauses =
  let b = Buffer.create 4096 in
  List.iteri
    (fun i clause ->
       if i > 0 then Buffer.add_string b ", \n";
       Buffer.add_string b prefix;
       List.iteri
         (fun j lit ->
            if j > 0 then Buffer.add_string b ", ";
            Buffer.add_string b (string_of_formula lit))
         clause;
       Buffer.add_string b suffix)
    clauses;
  Buffer.contents b
  ;;

(* initial clause set to string *)
let string_of_i_clauses clauses = string_of_clauses "or([" "])" clauses;;
(* universal clause set to string *)
let string_of_u_clauses clauses = string_of_clauses "always(or([" "]))" clauses;;
(* step clause set to string *)
let string_of_s_clauses clauses = string_of_clauses "always(or([" "]))" clauses;;
(* eventuality clause set to string *)
let string_of_e_clauses clauses = string_of_clauses "always(or([" "]))" clauses;;


(******************************************************************)
(*              FORMULA STRUCTURAL PROPERTIES                     *)
(******************************************************************)

(* Is a formula atomic? *)
let isAtom atom = match atom with
   | Atom(_) -> true
   | _ -> false
   ;;

(* Is a formula a literal *)
let isLiteral literal = match literal with
   | Literal(_) -> true
   | _ -> false
   ;;

let isTemporalLiteral literal = match literal with
   | Literal(_) -> true
   | Next(Literal(_)) -> true
   | _ -> false
   ;;
  
(* Returns true if a formula is a truth constant, literal, or a disjunction of literals  *)
let rec isDisjunctive form = 
   if (isLiteral form ) then true
   else match form with
   | True -> true
   | False -> true
   | Or(f, g) when ((isDisjunctive f) && (isDisjunctive g))
      -> true
   | Forall(v,x) -> isDisjunctive x
   | Exists(v,x) -> isDisjunctive x
   | _ -> false
   ;;


(* Does the formula start with a temporal operator? *)
let isTemporal formula = match formula with
   | Always(_) -> true
   | AlwaysP(_) -> true
   | Sometime(_) -> true
   | SometimeP(_) -> true
   | Next(_) -> true
   | Until(_,_) -> true
   | Unless(_,_) -> true
   | _ -> false
   ;;

(* True, if the formula does not contain temporal operators *)
let rec isTemporalFree formula = 
  (*debug ("isTemporalFree " ^ (string_of_formula formula));*)
  if isTemporal formula
  then ( (*(debug "isTempralFree: returning False1");*) false)
  else match formula with
   | Not x  -> isTemporalFree x
   | And(x,y) -> (isTemporalFree x && isTemporalFree y)
   | Or(x,y) -> (isTemporalFree x && isTemporalFree y)
   | Implies(x,y) -> (isTemporalFree x && isTemporalFree y)
   | Forall(v,x)  -> isTemporalFree x
   | Exists (v,x) -> isTemporalFree x
   | _ -> (*(debug "isTempralFree: returning True");*) true (* True/False *)
   ;;

(******************************************************************)
(*              EXTRACT AND TRANSFORM SUB-ELEMNTS                 *)
(******************************************************************)

(* select variables from a list of arguments *)
let rec getVars = function
  | Variable(x)::tail -> x::(getVars tail)
  | _::tail -> (getVars tail)
  | [] -> []
  ;;

(* select variables from a list of arguments *)
let rec getConsts = function
  | Constant(x)::tail -> x::(getConsts tail)
  | _::tail -> (getConsts tail)
  | [] -> []
  ;;

(* free variables of a formula *)
let rec process formula fn  = 
  match formula with
  | (True | False) -> []
  | Literal(Atom(_,v)) -> (fn v)
  | Literal(NotAtom(_,v)) -> (fn v)
  | And(f,g) -> union (process f fn) (process g fn)
  | Or(f,g) -> union (process f fn) (process g fn)
  | Implies(f,g) -> union (process f fn) (process g fn)
  | Not(f) -> (process f fn)
  | Forall(v, f) -> exceptL v (process f fn)
  | Exists(v, f) -> exceptL v (process f fn)
  | Always(f) -> process f fn
  | Sometime(f) -> process f fn
  | AlwaysP(f) -> process f fn
  | SometimeP(f) -> process f fn
  | Next(f) -> process f fn
  | Until(f, g) -> union (process f fn) (process g fn)
  | Unless(f, g) -> union (process f fn) (process g fn)
  ;;

let freeVars formula = process formula getVars;;
let constsOf formula = process formula getConsts;;

(* Variable to argument transformation *)
let var2arg = function
   x -> Variable(x);;

let rec  varl2argl = function
   | x::tail -> (var2arg x)::(varl2argl tail)
   | [] -> []
   ;;

(* Returns the list of all atoms occuring in the formula *)
let rec getAtoms formula  = 
  match formula with
  | (True | False) -> []
  | Literal(Atom(a,v)) -> [Literal(Atom(a,v))]
  | Literal(NotAtom(a,v)) -> [Literal(Atom(a,v))]
  | And(f,g) -> union (getAtoms f) (getAtoms g)
  | Or(f,g) -> union (getAtoms f) (getAtoms g)
  | Implies(f,g) -> union (getAtoms f) (getAtoms g)
  | Not(f) -> (getAtoms f)
  | Forall(v, f) -> (getAtoms f)
  | Exists(v, f) -> (getAtoms f)
  | Always(f) -> (getAtoms f)
  | Sometime(f) -> (getAtoms f)
  | AlwaysP(f) -> (getAtoms f)
  | SometimeP(f) -> (getAtoms f)
  | Next(f) -> (getAtoms f)
  | Until(f, g) -> union (getAtoms f) (getAtoms g)
  | Unless(f, g) -> union (getAtoms f) (getAtoms g)
  ;;


(******************************************************************)
(*              NEGATION NORMAL FORM TRANSFORMATIONS              *)
(******************************************************************)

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
  | AlwaysP(f) -> AlwaysP(nnf f)
  | SometimeP(f) -> SometimeP(nnf f)
  | Next(f) -> Next(nnf f)
  | Until(f,g) -> Until(nnf f, nnf g)
  | Unless(f,g) -> Unless(nnf f, nnf g)
and
   negate form = match form with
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
  | AlwaysP(f) -> SometimeP(negate f)
  | SometimeP(f) -> AlwaysP(negate f)
  | Next(f) -> Next(negate f)
  | Until(f,g) -> Unless(negate g,And(negate f, negate g))
  | Unless(f,g) -> Until(negate g, And(negate f, negate g))
 ;;


(******************************************************************)
(*               SIMPLIFICATION OF THE FORMULA IN NNF             *)
(******************************************************************)
(* The simplifier is a set of local rewrite rules (elementarySimplify)  *)
(* that is applied to the whole formula again and again until nothing   *)
(* changes.  Many rules only move a sub-formula one step (e.g. the      *)
(* "normalisation" rules sort a conjunction/disjunction chain by        *)
(* swapping neighbours), so a formula of size n can need O(n) passes.   *)
(*                                                                      *)
(* The original implementation made every pass cost far more than O(n): *)
(*  - debug "..." ^ string_of_formula f was evaluated at every node       *)
(*    even though debug is a no-op (OCaml is strict), which is           *)
(*    O(|f| * depth) string copying per node;                            *)
(*  - every guard "p = negate q" built the whole negation of q;          *)
(*  - equality tests and the fixpoint test compared whole trees;         *)
(*  - every pass re-simplified all the sub-formulas that had already     *)
(*    reached their normal form.                                         *)
(*                                                                      *)
(* The implementation below computes exactly the same sequence of        *)
(* formulas (and therefore exactly the same result) but works on         *)
(* hash-consed formulas:                                                 *)
(*  - structurally equal formulas are physically equal, so "p = q" and   *)
(*    the fixpoint test are O(1);                                        *)
(*  - elementarySimplify is a pure function, so its result is memoised   *)
(*    in each node: in every pass only the parts of the formula that     *)
(*    changed in the previous pass are visited again;                     *)
(*  - "p = negate q" is decided by a structural walk that does not build *)
(*    the negation and stops at the first mismatch;                      *)
(*  - the ordering used by the normalisation rules is a re-implementation *)
(*    of OCaml's polymorphic comparison on the formula type, so the       *)
(*    rules make the same decisions as before.                            *)
(* The original simplifier is kept as simplifyReference (option -sref)    *)
(* so the two can be compared on new inputs.                              *)

(* ---------- Reference implementation (the original rules) ---------- *)

(* Ordering on formulas (used in simplifications) *)
let myLess (f:formula) (g:formula) =  match (f,g) with
    | (Literal(Atom(a1, vlist1)),Literal(Atom(a2, vlist2))) ->
         Atom(a1, vlist1) < Atom(a2, vlist2)
    | (Literal(Atom(a1, vlist1)),Literal(NotAtom(a2, vlist2))) ->
         Atom(a1, vlist1) < Atom(a2, vlist2)
    | (Literal(NotAtom(a1, vlist1)),Literal(Atom(a2, vlist2))) ->
         Atom(a1, vlist1) < Atom(a2, vlist2)
    | (Literal(NotAtom(a1, vlist1)),Literal(NotAtom(a2, vlist2))) ->
         Atom(a1, vlist1) < Atom(a2, vlist2)
    | (f,g) -> f < g
    ;;

(* Apply one simplification step *)
let rec elementarySimplify form =
match form with
    (* Jenssen simplifications *)
    | Not(False) -> True
    | Not(True)   -> False
    | Next(False) -> False
    | Next(True)  -> True
    | Sometime(False) -> False
    | Sometime(True) -> True
    | Always(False) -> False
    | Always(True) -> True
    | Forall(_, True) -> True
    | Forall(_, False) -> False
    | Exists(_, True) -> True
    | Exists(_, False) -> False
    (*| Sometime(Next(f)) -> Next(Sometime(f)) -- same number of clauses*)
    | Sometime(Sometime(f)) -> Sometime(elementarySimplify f)
    | Sometime(Always(Sometime(f))) -> Always(Sometime(elementarySimplify f))
    | Sometime(Until(f,g)) -> Sometime(elementarySimplify g)
    (*| Always(Next(f)) -> Next(Always(f)) -- same number of clauses *)
    | Always(Always(f)) -> Always(elementarySimplify f)
    | Always(Sometime(Always(f))) -> Sometime(Always(elementarySimplify f))
     (*changed from Until to Unless!!!*)
    | Always(Unless(f,g)) ->
 	    Always(Or((elementarySimplify f), (elementarySimplify g)))
    (* *)
    | Until(False, f) -> elementarySimplify f
    | Until(f, False) -> False
    | Until(True, f) -> Sometime(elementarySimplify f)
    | Until(f, True) -> True
    | Until(Next(f), Next(g)) ->
 	    Next(Until((elementarySimplify f), (elementarySimplify g))) (* one clause gained *)
    | Until(f, Sometime(g)) -> Sometime(elementarySimplify g)
    | Until(p, q) when ((isTemporalLiteral p )&& (isTemporalLiteral q) && (p=(negate q))) ->
	    Sometime(elementarySimplify q)
    | Until(f,g) when f=g -> elementarySimplify f
    | Unless(False, f) -> elementarySimplify f
    | Unless(f, False) -> Always(elementarySimplify f)
    | Unless(True, f) -> True
    | Unless(f, True) -> True
    | Unless(Next(f), Next(g)) ->
 	    Next(Unless((elementarySimplify f), (elementarySimplify g))) (* one clause gained *)
    | Unless(Always(f), g) ->
 	    Or((Always(elementarySimplify f)), ((elementarySimplify g)))
    | Unless(p, q) when ((isTemporalLiteral p )&& (isTemporalLiteral q) && p=(negate q)) ->
 	    True
    | Unless(f,g) when f=g -> elementarySimplify f
    (* *)
    | And(False, f) -> False
    | And(True, f) -> elementarySimplify f
    | And(f, False) -> False
    | And(f, True) -> elementarySimplify f
    | And(Next(f), Next(g)) ->
 	    Next(And((elementarySimplify f), (elementarySimplify g))) (* 2 clauses gained *)
    | And(Always(f), Always(g)) ->
 	    Always(And((elementarySimplify f), (elementarySimplify g))) (* 2 clauses gained *)
    | And(p, q) when p=q -> elementarySimplify p
    | And(p, q) when p=(negate q) -> False
    | And(p, q) when q=(negate p) -> False
    | Or(False, f) -> elementarySimplify f
    | Or(True, f) -> True
    | Or(f, False) -> elementarySimplify f
    | Or(f, True) -> True
    | Or(Next(f), Next(g)) ->
 	    Next(Or((elementarySimplify f),(elementarySimplify g))) (* 2 clauses gained *)
    | Or(Sometime(f), Sometime(g)) ->
 	    Sometime(Or((elementarySimplify f), (elementarySimplify g))) (* 2 clauses gained*)
    | Or(p, q) when p=q -> elementarySimplify p
    | Or(p, q) when p=(negate q) -> True
    | Or(p, q) when q=(negate p) -> True
    (* Trying to "normalise" subformulae *)
    | And(f,g) when
        ((match g with And(_,_) -> false | _ -> true )&&
	 (myLess g f))
	-> And(elementarySimplify g, elementarySimplify f)
    | Or(f,g) when
        ((match g with Or(_,_) -> false | _ -> true )&&
	 (myLess g f))
	-> Or(elementarySimplify g, elementarySimplify f)
    | And(And(f,g), h) ->
 	    And(elementarySimplify f, And(elementarySimplify g, elementarySimplify h))
    | Or(Or(f,g), h) ->
 	    Or(elementarySimplify f, Or(elementarySimplify g,elementarySimplify h))
    | And(f, And(g,h)) when (myLess g f) ->
 	    And(elementarySimplify g, And(elementarySimplify f,elementarySimplify h))
    | Or(f, Or(g,h)) when (myLess g f) ->
 	    Or(elementarySimplify g, Or(elementarySimplify f, elementarySimplify h))
    (* *)
    | And(p, And(q,r)) when p=q -> And(elementarySimplify p,elementarySimplify r)
    | And(p, And(q,r)) when p=(negate q) -> False
    | And(p, And(q,r)) when q=(negate p) -> False
    | Or(p, Or(q,r)) when p=q -> Or(elementarySimplify p,elementarySimplify r)
    | Or(p, Or(q,r)) when p=(negate q) -> True
    | Or(p, Or(q,r)) when q=(negate p) -> True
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

(* Apply simplification steps while possible (original algorithm) *)
let simplifyReference (form:formula) (channel:out_channel) (isVerbose:bool) =
   let tmpform = ref form
   and tmpsimp = ref (elementarySimplify form)
   in
   while (!tmpform <> !tmpsimp)
   do
   if (isVerbose=true) then begin
       output_string channel ("simplified to: " ^ string_of_formula !tmpsimp); print_newline () end;
     tmpform := !tmpsimp;
     tmpsimp := elementarySimplify !tmpform
   done ; !tmpform
;;

(* ---------- Hash-consed formulas ---------- *)

(* A node of a hash-consed formula.  Two nodes are structurally equal  *)
(* iff they are physically equal.  [simp] caches elementarySimplify.   *)
(* [simp] is [noSimp] while not yet computed.                          *)
type hnode = { id : int; d : hdesc; mutable simp : hnode }
and hdesc =
  | HTrue
  | HFalse
  | HLit of literal
  | HAnd of hnode * hnode
  | HOr of hnode * hnode
  | HImplies of hnode * hnode
  | HNot of hnode
  | HForall of varlist * hnode
  | HExists of varlist * hnode
  | HAlways of hnode
  | HAlwaysP of hnode
  | HSometime of hnode
  | HSometimeP of hnode
  | HNext of hnode
  | HUntil of hnode * hnode
  | HUnless of hnode * hnode

module HDesc = struct
  type t = hdesc
  (* children are already hash-consed: compare them physically *)
  let equal a b = match a, b with
    | HTrue, HTrue | HFalse, HFalse -> true
    | HLit l1, HLit l2 -> l1 = l2
    | HAnd(a1,b1), HAnd(a2,b2) | HOr(a1,b1), HOr(a2,b2)
    | HImplies(a1,b1), HImplies(a2,b2)
    | HUntil(a1,b1), HUntil(a2,b2) | HUnless(a1,b1), HUnless(a2,b2) ->
        a1 == a2 && b1 == b2
    | HNot a1, HNot a2 | HAlways a1, HAlways a2 | HAlwaysP a1, HAlwaysP a2
    | HSometime a1, HSometime a2 | HSometimeP a1, HSometimeP a2
    | HNext a1, HNext a2 -> a1 == a2
    | HForall(v1,a1), HForall(v2,a2) | HExists(v1,a1), HExists(v2,a2) ->
        a1 == a2 && v1 = v2
    | _ -> false
  let comb k a b = (k * 65599 + a) * 65599 + b
  let hash = function
    | HTrue -> 1
    | HFalse -> 2
    | HLit l -> Hashtbl.hash l
    | HAnd(a,b) -> comb 3 a.id b.id
    | HOr(a,b) -> comb 4 a.id b.id
    | HImplies(a,b) -> comb 5 a.id b.id
    | HNot a -> comb 6 a.id 0
    | HForall(v,a) -> comb 7 (Hashtbl.hash v) a.id
    | HExists(v,a) -> comb 8 (Hashtbl.hash v) a.id
    | HAlways a -> comb 9 a.id 0
    | HAlwaysP a -> comb 10 a.id 0
    | HSometime a -> comb 11 a.id 0
    | HSometimeP a -> comb 12 a.id 0
    | HNext a -> comb 13 a.id 0
    | HUntil(a,b) -> comb 14 a.id b.id
    | HUnless(a,b) -> comb 15 a.id b.id
end

module HTbl = Hashtbl.Make(HDesc)

let rec noSimp = { id = -1; d = HTrue; simp = noSimp }

let hTable : hnode HTbl.t ref = ref (HTbl.create 4096)
let hCounter = ref 0

let mk d =
  match HTbl.find_opt !hTable d with
  | Some n -> n
  | None ->
    incr hCounter;
    let n = { id = !hCounter; d = d; simp = noSimp } in
    HTbl.add !hTable d n; n

let hTrue = mk HTrue
let hFalse = mk HFalse

let rec hOfFormula = function
  | True -> hTrue
  | False -> hFalse
  | Literal l -> mk (HLit l)
  | And(f,g) -> let a = hOfFormula f in mk (HAnd(a, hOfFormula g))
  | Or(f,g) -> let a = hOfFormula f in mk (HOr(a, hOfFormula g))
  | Implies(f,g) -> let a = hOfFormula f in mk (HImplies(a, hOfFormula g))
  | Not f -> mk (HNot (hOfFormula f))
  | Forall(v,f) -> mk (HForall(v, hOfFormula f))
  | Exists(v,f) -> mk (HExists(v, hOfFormula f))
  | Always f -> mk (HAlways (hOfFormula f))
  | AlwaysP f -> mk (HAlwaysP (hOfFormula f))
  | Sometime f -> mk (HSometime (hOfFormula f))
  | SometimeP f -> mk (HSometimeP (hOfFormula f))
  | Next f -> mk (HNext (hOfFormula f))
  | Until(f,g) -> let a = hOfFormula f in mk (HUntil(a, hOfFormula g))
  | Unless(f,g) -> let a = hOfFormula f in mk (HUnless(a, hOfFormula g))

(* Back to the ordinary representation; shared nodes stay shared. *)
let hToFormula n =
  let memo = Hashtbl.create 1024 in
  let rec conv n =
    match Hashtbl.find_opt memo n.id with
    | Some f -> f
    | None ->
      let f = match n.d with
        | HTrue -> True
        | HFalse -> False
        | HLit l -> Literal l
        | HAnd(a,b) -> let x = conv a in And(x, conv b)
        | HOr(a,b) -> let x = conv a in Or(x, conv b)
        | HImplies(a,b) -> let x = conv a in Implies(x, conv b)
        | HNot a -> Not (conv a)
        | HForall(v,a) -> Forall(v, conv a)
        | HExists(v,a) -> Exists(v, conv a)
        | HAlways a -> Always (conv a)
        | HAlwaysP a -> AlwaysP (conv a)
        | HSometime a -> Sometime (conv a)
        | HSometimeP a -> SometimeP (conv a)
        | HNext a -> Next (conv a)
        | HUntil(a,b) -> let x = conv a in Until(x, conv b)
        | HUnless(a,b) -> let x = conv a in Unless(x, conv b)
      in Hashtbl.add memo n.id f; f
  in conv n

(* Exactly OCaml's polymorphic compare on the corresponding [formula]s: *)
(* constant constructors (True < False) come before all others, which   *)
(* are ordered by constructor (declaration order) and then fieldwise.   *)
let hTag = function
  | HTrue | HFalse -> -1
  | HLit _ -> 0 | HAnd _ -> 1 | HOr _ -> 2 | HImplies _ -> 3 | HNot _ -> 4
  | HForall _ -> 5 | HExists _ -> 6 | HAlways _ -> 7 | HAlwaysP _ -> 8
  | HSometime _ -> 9 | HSometimeP _ -> 10 | HNext _ -> 11 | HUntil _ -> 12
  | HUnless _ -> 13

(* Specialised versions of the polymorphic compare on arguments and   *)
(* literals (same results, much faster than the generic compare).     *)
let rec compareStrings l1 l2 = match l1, l2 with
  | [], [] -> 0
  | [], _ -> -1
  | _, [] -> 1
  | x::xs, y::ys -> let c = String.compare x y in
                    if c <> 0 then c else compareStrings xs ys

let compareArg a b = match a, b with
  | Variable x, Variable y | Constant x, Constant y -> String.compare x y
  | Skolem(x,vx), Skolem(y,vy) ->
      let c = String.compare x y in if c <> 0 then c else compareStrings vx vy
  | Variable _, _ -> -1
  | _, Variable _ -> 1
  | Constant _, _ -> -1
  | _, Constant _ -> 1

let rec compareArgs l1 l2 = match l1, l2 with
  | [], [] -> 0
  | [], _ -> -1
  | _, [] -> 1
  | x::xs, y::ys -> let c = compareArg x y in
                    if c <> 0 then c else compareArgs xs ys

let compareLiteral l1 l2 = match l1, l2 with
  | Atom(a1,v1), Atom(a2,v2) | NotAtom(a1,v1), NotAtom(a2,v2) ->
      let c = String.compare a1 a2 in if c <> 0 then c else compareArgs v1 v2
  | Atom _, NotAtom _ -> -1
  | NotAtom _, Atom _ -> 1

let rec hCompare a b =
  if a == b then 0 else
  match a.d, b.d with
  | HTrue, _ -> -1          (* b is not True: a and b differ *)
  | _, HTrue -> 1
  | HFalse, _ -> -1
  | _, HFalse -> 1
  | da, db ->
    let ta = hTag da and tb = hTag db in
    if ta <> tb then compare ta tb else
    match da, db with
    | HLit l1, HLit l2 -> compareLiteral l1 l2
    | HAnd(a1,b1), HAnd(a2,b2) | HOr(a1,b1), HOr(a2,b2)
    | HImplies(a1,b1), HImplies(a2,b2)
    | HUntil(a1,b1), HUntil(a2,b2) | HUnless(a1,b1), HUnless(a2,b2) ->
        let c = hCompare a1 a2 in if c <> 0 then c else hCompare b1 b2
    | HNot a1, HNot a2 | HAlways a1, HAlways a2 | HAlwaysP a1, HAlwaysP a2
    | HSometime a1, HSometime a2 | HSometimeP a1, HSometimeP a2
    | HNext a1, HNext a2 -> hCompare a1 a2
    | HForall(v1,a1), HForall(v2,a2) | HExists(v1,a1), HExists(v2,a2) ->
        let c = compareStrings v1 v2 in if c <> 0 then c else hCompare a1 a2
    | _ -> assert false

(* myLess on hash-consed formulas *)
let hLess f g = match f.d, g.d with
  | HLit (Atom(a1,v1) | NotAtom(a1,v1)), HLit (Atom(a2,v2) | NotAtom(a2,v2)) ->
      (* = Atom(a1, v1) < Atom(a2, v2) *)
      let c = String.compare a1 a2 in
      c < 0 || (c = 0 && compareArgs v1 v2 < 0)
  | _ -> hCompare f g < 0

let hIsTemporalLiteral n = match n.d with
  | HLit _ | HNext { d = HLit _; _ } -> true
  | _ -> false

let hNnf n = hOfFormula (nnf (hToFormula n))

(* hEqNeg p q  <=>  p = negate q   (without building negate q) *)
let rec hEqNeg p q = match q.d, p.d with
  | HTrue, _ -> p == hFalse
  | HFalse, _ -> p == hTrue
  | HLit (Atom(a,v)), HLit (NotAtom(a',v')) -> a = a' && v = v'
  | HLit (NotAtom(a,v)), HLit (Atom(a',v')) -> a = a' && v = v'
  | HAnd(f,g), HOr(c,d) | HOr(f,g), HAnd(c,d) -> hEqNeg c f && hEqNeg d g
  | HImplies(f,g), HAnd(c,d) -> c == hNnf f && hEqNeg d g
  | HNot f, _ -> p == hNnf f
  | HForall(v,f), HExists(v',c) | HExists(v,f), HForall(v',c) ->
      v = v' && hEqNeg c f
  | HAlways f, HSometime c | HSometime f, HAlways c
  | HAlwaysP f, HSometimeP c | HSometimeP f, HAlwaysP c
  | HNext f, HNext c -> hEqNeg c f
  | HUntil(f,g), HUnless(a, { d = HAnd(b,c); _ })
  | HUnless(f,g), HUntil(a, { d = HAnd(b,c); _ }) ->
      hEqNeg a g && hEqNeg b f && hEqNeg c g
  | _ -> false

let mkAnd a b = mk (HAnd(a,b))
let mkOr a b = mk (HOr(a,b))

let isHAnd n = match n.d with HAnd _ -> true | _ -> false
let isHOr n = match n.d with HOr _ -> true | _ -> false

(* ---------- Fast mode (option -sfast) ---------- *)
(* The normalisation rules above sort an And/Or chain by one adjacent   *)
(* swap per pass, so a chain of n elements needs about n passes.  In    *)
(* fast mode a chain is normalised in a single step instead:            *)
(*  - nested chains of the same connective are flattened;               *)
(*  - units (True in And, False in Or) are dropped, and an absorbing    *)
(*    element (False in And, True in Or) or a complementary pair        *)
(*    (p and negate p) makes the whole chain absorbing;                 *)
(*  - duplicates are removed;                                           *)
(*  - all Always elements of an And chain (Sometime elements of an Or  *)
(*    chain) are merged into one, and so are the Next elements at the   *)
(*    end of the sorted chain; the original rules merge such elements   *)
(*    when they meet at the end of a chain;                             *)
(*  - the elements are sorted by myLess and rebuilt as a right-nested   *)
(*    chain.                                                            *)
(* Every step is an equivalence, so the result is logically equivalent  *)
(* to the input, and it is a fixpoint of the original rules as well;    *)
(* but it may differ from what the original rules produce, because      *)
(* those rules fire on intermediate, partially sorted chains.           *)
let fastSimplification = ref false

(* hNegate n == p  <=>  hEqNeg p n, i.e. p = negate n *)
let negMemo : (int, hnode) Hashtbl.t = Hashtbl.create 1024

let rec hNegate n =
  match Hashtbl.find_opt negMemo n.id with
  | Some m -> m
  | None ->
    let r = match n.d with
      | HTrue -> hFalse
      | HFalse -> hTrue
      | HLit (Atom(a,v)) -> mk (HLit (NotAtom(a,v)))
      | HLit (NotAtom(a,v)) -> mk (HLit (Atom(a,v)))
      | HAnd(f,g) -> let a = hNegate f in mkOr a (hNegate g)
      | HOr(f,g) -> let a = hNegate f in mkAnd a (hNegate g)
      | HImplies(f,g) -> let a = hNnf f in mkAnd a (hNegate g)
      | HNot f -> hNnf f
      | HForall(v,f) -> mk (HExists(v, hNegate f))
      | HExists(v,f) -> mk (HForall(v, hNegate f))
      | HAlways f -> mk (HSometime (hNegate f))
      | HSometime f -> mk (HAlways (hNegate f))
      | HAlwaysP f -> mk (HSometimeP (hNegate f))
      | HSometimeP f -> mk (HAlwaysP (hNegate f))
      | HNext f -> mk (HNext (hNegate f))
      | HUntil(f,g) ->
          let ng = hNegate g in mk (HUnless(ng, mkAnd (hNegate f) ng))
      | HUnless(f,g) ->
          let ng = hNegate g in mk (HUntil(ng, mkAnd (hNegate f) ng))
    in
    Hashtbl.add negMemo n.id r; r

(* total order compatible with hLess (literals: by atom, ignoring sign) *)
let hChainCompare a b =
  if a == b then 0
  else if hLess a b then -1
  else if hLess b a then 1
  else compare a.id b.id    (* p and negate p, literals; never kept together *)

exception Absorbed

(* elementarySimplify on hash-consed formulas, memoised in the node. *)
(* The rules, their order and their guards are those of the reference *)
(* elementarySimplify above; "p = q" becomes "p == q" and              *)
(* "p = negate q" becomes "hEqNeg p q".                                *)
let rec hSimp n =
  if n.simp != noSimp then n.simp
  else begin let r = hSimpStep n in n.simp <- r; r end

and hSimpStep n =
  let es = hSimp in
  match n.d with
    | HAnd _ | HOr _ when !fastSimplification -> hChainStep n
    | HNot { d = HFalse; _ } -> hTrue
    | HNot { d = HTrue; _ } -> hFalse
    | HNext { d = HFalse; _ } -> hFalse
    | HNext { d = HTrue; _ } -> hTrue
    | HSometime { d = HFalse; _ } -> hFalse
    | HSometime { d = HTrue; _ } -> hTrue
    | HAlways { d = HFalse; _ } -> hFalse
    | HAlways { d = HTrue; _ } -> hTrue
    | HForall(_, { d = HTrue; _ }) -> hTrue
    | HForall(_, { d = HFalse; _ }) -> hFalse
    | HExists(_, { d = HTrue; _ }) -> hTrue
    | HExists(_, { d = HFalse; _ }) -> hFalse
    | HSometime { d = HSometime f; _ } -> mk (HSometime (es f))
    | HSometime { d = HAlways { d = HSometime f; _ }; _ } ->
        mk (HAlways (mk (HSometime (es f))))
    | HSometime { d = HUntil(_, g); _ } -> mk (HSometime (es g))
    | HAlways { d = HAlways f; _ } -> mk (HAlways (es f))
    | HAlways { d = HSometime { d = HAlways f; _ }; _ } ->
        mk (HSometime (mk (HAlways (es f))))
    | HAlways { d = HUnless(f,g); _ } -> mk (HAlways (mkOr (es f) (es g)))
    (* *)
    | HUntil({ d = HFalse; _ }, f) -> es f
    | HUntil(_, { d = HFalse; _ }) -> hFalse
    | HUntil({ d = HTrue; _ }, f) -> mk (HSometime (es f))
    | HUntil(_, { d = HTrue; _ }) -> hTrue
    | HUntil({ d = HNext f; _ }, { d = HNext g; _ }) ->
        mk (HNext (mk (HUntil(es f, es g))))
    | HUntil(_, { d = HSometime g; _ }) -> mk (HSometime (es g))
    | HUntil(p, q) when hIsTemporalLiteral p && hIsTemporalLiteral q && hEqNeg p q ->
        mk (HSometime (es q))
    | HUntil(f, g) when f == g -> es f
    | HUnless({ d = HFalse; _ }, f) -> es f
    | HUnless(f, { d = HFalse; _ }) -> mk (HAlways (es f))
    | HUnless({ d = HTrue; _ }, _) -> hTrue
    | HUnless(_, { d = HTrue; _ }) -> hTrue
    | HUnless({ d = HNext f; _ }, { d = HNext g; _ }) ->
        mk (HNext (mk (HUnless(es f, es g))))
    | HUnless({ d = HAlways f; _ }, g) -> mkOr (mk (HAlways (es f))) (es g)
    | HUnless(p, q) when hIsTemporalLiteral p && hIsTemporalLiteral q && hEqNeg p q ->
        hTrue
    | HUnless(f, g) when f == g -> es f
    (* *)
    | HAnd({ d = HFalse; _ }, _) -> hFalse
    | HAnd({ d = HTrue; _ }, f) -> es f
    | HAnd(_, { d = HFalse; _ }) -> hFalse
    | HAnd(f, { d = HTrue; _ }) -> es f
    | HAnd({ d = HNext f; _ }, { d = HNext g; _ }) -> mk (HNext (mkAnd (es f) (es g)))
    | HAnd({ d = HAlways f; _ }, { d = HAlways g; _ }) ->
        mk (HAlways (mkAnd (es f) (es g)))
    | HAnd(p, q) when p == q -> es p
    | HAnd(p, q) when hEqNeg p q -> hFalse
    | HAnd(p, q) when hEqNeg q p -> hFalse
    | HOr({ d = HFalse; _ }, f) -> es f
    | HOr({ d = HTrue; _ }, _) -> hTrue
    | HOr(f, { d = HFalse; _ }) -> es f
    | HOr(_, { d = HTrue; _ }) -> hTrue
    | HOr({ d = HNext f; _ }, { d = HNext g; _ }) -> mk (HNext (mkOr (es f) (es g)))
    | HOr({ d = HSometime f; _ }, { d = HSometime g; _ }) ->
        mk (HSometime (mkOr (es f) (es g)))
    | HOr(p, q) when p == q -> es p
    | HOr(p, q) when hEqNeg p q -> hTrue
    | HOr(p, q) when hEqNeg q p -> hTrue
    (* Trying to "normalise" subformulae *)
    | HAnd(f, g) when not (isHAnd g) && hLess g f -> mkAnd (es g) (es f)
    | HOr(f, g) when not (isHOr g) && hLess g f -> mkOr (es g) (es f)
    | HAnd({ d = HAnd(f,g); _ }, h) -> mkAnd (es f) (mkAnd (es g) (es h))
    | HOr({ d = HOr(f,g); _ }, h) -> mkOr (es f) (mkOr (es g) (es h))
    | HAnd(f, { d = HAnd(g,h); _ }) when hLess g f -> mkAnd (es g) (mkAnd (es f) (es h))
    | HOr(f, { d = HOr(g,h); _ }) when hLess g f -> mkOr (es g) (mkOr (es f) (es h))
    (* *)
    | HAnd(p, { d = HAnd(q,r); _ }) when p == q -> mkAnd (es p) (es r)
    | HAnd(p, { d = HAnd(q,_); _ }) when hEqNeg p q -> hFalse
    | HAnd(p, { d = HAnd(q,_); _ }) when hEqNeg q p -> hFalse
    | HOr(p, { d = HOr(q,r); _ }) when p == q -> mkOr (es p) (es r)
    | HOr(p, { d = HOr(q,_); _ }) when hEqNeg p q -> hTrue
    | HOr(p, { d = HOr(q,_); _ }) when hEqNeg q p -> hTrue
    (* none of the above worked: go inside *)
    | HAnd(f, g) -> mkAnd (es f) (es g)
    | HOr(f, g) -> mkOr (es f) (es g)
    | HImplies(f, g) -> mk (HImplies(es f, es g))
    | HNot f -> mk (HNot (es f))
    | HForall(v, f) -> mk (HForall(v, es f))
    | HExists(v, f) -> mk (HExists(v, es f))
    | HAlways f -> mk (HAlways (es f))
    | HSometime f -> mk (HSometime (es f))
    | HNext f -> mk (HNext (es f))
    | HUntil(f, g) -> mk (HUntil(es f, es g))
    | HUnless(f, g) -> mk (HUnless(es f, es g))
    (* True, False, literals, alwaysp, sometimep *)
    | HTrue | HFalse | HLit _ | HAlwaysP _ | HSometimeP _ -> n

(* One fast-mode step on an And or Or node (see above). *)
and hChainStep n =
  let isAnd = isHAnd n in
  let unit, absorbing = if isAnd then hTrue, hFalse else hFalse, hTrue in
  let mkConn = if isAnd then mkAnd else mkOr in
  (* flatten the chain, simplifying each element by one step; an element *)
  (* may simplify to a chain of the same connective, so flatten again    *)
  let rec flat x acc = match x.d with
    | HAnd(a,b) when isAnd -> flat a (flat b acc)
    | HOr(a,b) when not isAnd -> flat a (flat b acc)
    | _ -> x :: acc in
  let rec flatS x acc = match x.d with
    | HAnd(a,b) when isAnd -> flatS a (flatS b acc)
    | HOr(a,b) when not isAnd -> flatS a (flatS b acc)
    | _ -> flat (hSimp x) acc in
  try
    let elems = flatS n [] in
    let seen = Hashtbl.create 64 in
    let elems = List.filter (fun x ->
        if x == absorbing then raise Absorbed;
        if x == unit || Hashtbl.mem seen x.id then false
        else begin Hashtbl.add seen x.id (); true end) elems in
    List.iter (fun x ->
        if Hashtbl.mem seen (hNegate x).id then raise Absorbed) elems;
    let rebuild = function
      | [] -> unit
      | x :: xs -> let rec go x = function
                     | [] -> x
                     | y :: ys -> mkConn x (go y ys) in go x xs in
    (* Merge all Always elements of an And chain (Sometime elements of  *)
    (* an Or chain) into one, as the original rules mostly end up doing. *)
    let temps, others = List.partition (fun x -> match x.d with
        | HAlways _ -> isAnd | HSometime _ -> not isAnd | _ -> false) elems in
    let elems = match temps with
      | _ :: _ :: _ ->
        let body = rebuild (List.map (fun x -> match x.d with
            | HAlways a | HSometime a -> a | _ -> assert false)
            (List.sort hChainCompare temps)) in
        mk (if isAnd then HAlways body else HSometime body) :: others
      | _ -> elems in
    (* Merge Next elements only at the end of the sorted chain, as the  *)
    (* original rules do: merging others can lose the sharing that      *)
    (* renaming exploits when the same Next subformula occurs elsewhere. *)
    let sorted = List.rev (List.sort hChainCompare elems) in   (* last first *)
    let isNext x = match x.d with HNext _ -> true | _ -> false in
    let elems = match sorted with
      | x :: y :: _ when isNext x && isNext y ->
        let rec split acc = function
          | z :: zs when isNext z -> split (z :: acc) zs
          | rest -> acc, rest in
        let tail, rest = split [] sorted in
        let body = rebuild (List.map (fun z -> match z.d with
            | HNext a -> a | _ -> assert false) tail) in
        List.sort hChainCompare (mk (HNext body) :: rest)
      | _ -> List.rev sorted in
    rebuild elems
  with Absorbed -> absorbing

let hChildren n = match n.d with
  | HTrue | HFalse | HLit _ -> []
  | HNot a | HForall(_,a) | HExists(_,a) | HAlways a | HAlwaysP a
  | HSometime a | HSometimeP a | HNext a -> [a]
  | HAnd(a,b) | HOr(a,b) | HImplies(a,b) | HUntil(a,b) | HUnless(a,b) -> [a; b]

(* Every pass creates new nodes and most nodes of the previous formula  *)
(* become garbage, but the hash-consing table keeps them alive.  Keep   *)
(* only the nodes of the current formula [root] (and True/False), and   *)
(* forget the memoised results that point to dropped nodes.  Dropped    *)
(* nodes are unreachable, so they can never be compared with new ones.  *)
let hCompact root =
  let live = HTbl.create (2 * HTbl.length !hTable / 8 + 1024) in
  let rec mark n =
    if not (HTbl.mem live n.d) then begin
      HTbl.add live n.d n;
      List.iter mark (hChildren n)
    end in
  Hashtbl.reset negMemo;
  mark hTrue; mark hFalse; mark root;
  HTbl.iter
    (fun _ n ->
       if n.simp != noSimp then
         match HTbl.find_opt live n.simp.d with
         | Some m when m == n.simp -> ()
         | _ -> n.simp <- noSimp)
    live;
  hTable := live

(* Apply simplification steps while possible *)
let simplify (form:formula) (channel:out_channel) (isVerbose:bool) =
   let cur = ref (hOfFormula form) in
   let next = ref (hSimp !cur) in
   let liveSize = ref (HTbl.length !hTable) in
   while !cur != !next do
     if isVerbose then begin
       output_string channel ("simplified to: " ^ string_of_formula (hToFormula !next));
       print_newline ()
     end;
     cur := !next;
     if HTbl.length !hTable > 4 * !liveSize + 100000 then begin
       hCompact !cur;
       liveSize := HTbl.length !hTable
     end;
     next := hSimp !cur
   done;
   let result = hToFormula !cur in
   (* the nodes are no longer needed *)
   Hashtbl.reset negMemo;
   hTable := HTbl.create 4096;
   HTbl.add !hTable HTrue hTrue;
   HTbl.add !hTable HFalse hFalse;
   result
;;

(******************************************************************)
(*                    NEW NAMES GENERATION                        *)
(******************************************************************)
let count = ref 0;;
(*let newNamesList = ref [];;*)
let newVar name = incr count ; name ^  (string_of_int !count);;
let resetVar = count :=0;;

let newSkolem () = newVar "skolem";;

let newLiteral varlist = 
    let tmpLit = Literal(Atom(newVar "NVV", (varl2argl varlist)))
  in (*newNamesList:=tmpLit::(!newNamesList);*) tmpLit 
  ;;

(******************************************************************)
(*                    SMART RENAMING                              *)
(******************************************************************)
(* The following functions are used to prevent the same subformulae *)
(* To be named differently *)
(* A list to keep all renamed formulas *)
(* (a hash table: Hashtbl.find returns the most recent binding, as     *)
(* List.assoc did on the list used before)                             *)
let seenTable : (formula, formula) Hashtbl.t = Hashtbl.create 1024;;

(* already seen, get the name *)
let isSeen (form:formula) = Hashtbl.mem seenTable form;;

(* set the name (when rename) *)
let setSeen (form:formula) (name:formula) = Hashtbl.add seenTable form name;;

let getSeen (form:formula) = Hashtbl.find seenTable form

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


(******************************************************************)
(*              DSNF TRANSFORMATIONS                              *)
(******************************************************************)

(* this reference controls how fo formulas are processed: if false, 
then by de Morgan laws, by renaming else*)
let useFOrenaming = ref false;;

(*
(* Transformation to CNF by renaming *)
(* form is supposed to be in NNF *)
let rec foToCNFbyRenaming form =
  (*print_string ("FOrenaming " ^ (string_of_formula form) ^ "\n\n"); flush stdout;*)
  if (isSeen form)
  then (getSeen form,[],[],[])
  else
  if isDisjunctive form
  then
    (form,[],[],[])
  else
  match form with
    | And(f, g) -> 
      let (iP1, uP1, sP1, eP1) = foToCNFbyRenaming f
      and (iP2, uP2, sP2, eP2) = foToCNFbyRenaming g
      in
       (And(iP1, iP2), (union uP1 uP2), [], [] )
    | Or(f, g) when ((isLiteral f) || (isLiteral g)) ->
      let (iP1, uP1, sP1, eP1) = foToCNFbyRenaming f
      and (iP2, uP2, sP2, eP2) = foToCNFbyRenaming g
      in
       (Or(iP1, iP2), (union uP1 uP2), [], [])
    | Or(f, g) (* both are non-litarls *) ->
       let newP = newLiteral (freeVars f)
       and (iP1, uP1, sP1, eP1) = foToCNFbyRenaming f
       in setSeen iP1 newP ;
       let (iP2, uP2, sP2, eP2) = foToCNFbyRenaming g
       in
       (Or(newP, iP2), 
         (rename newP iP1)::(union uP1 uP2),
	 [], [])
    | Forall(v,y) ->
        let (iP,uP,sP,eP) = foToCNFbyRenaming y 
        in (Forall(v, iP), uP,sP,eP)
    | Exists(v,y) -> 
        let (iP,uP,sP,eP) = foToCNFbyRenaming y 
        in (Exists(v, iP), uP,sP,eP)
    | _ -> raise Illegal6
    ;;

(* Choose how to proceed a fo-formula *)
let fodsnfselect form = 
  if not !useFOrenaming 
  then (form,[],[],[]) (* will be transformed to CNF by de Morgan rules *)
  else 
    foToCNFbyRenaming form (* do transformation by renaming*)
  ;;*)

(* Returns DSNF represented as: formula * uList * sList *eList *)
(*                                iP       uP      sP     eP   *)
(*                                                             *)
(* ASSUME that formula is in NNF                               *)
let rec dsnfWrap form = 
    match form with
     | f when (isTemporalFree f) -> (f, [], [], [])
     | And(x,y) -> dsnfWrapAnd x y
     | Always (f) when (isTemporalFree f) -> 
        (True, [f], [], [])

(* a special treatment for step clauses in the input *)
     | Always(Or(lhs,rhs)) when 
          ((isTemporalLiteral lhs) && (isTemporalLiteral rhs)) -> 
                 (True, [], [Always(Or(lhs,rhs))], [])
     | Always(Forall(_, (Or(lhs,rhs)))) when 
          ((isTemporalLiteral lhs) && (isTemporalLiteral rhs)) -> 
                 (True, [], [Always(Or(lhs,rhs))], [])

(* else use the standard transformations *)
     | _ -> dsnf form

(* dsnfWrap (And(x,y)) for a form that is not temporal free.  The        *)
(* original code was                                                     *)
(*    let r1 = dsnfWrap x and r2 = dsnfWrap y in                         *)
(*    (And(iP1, iP2), union uP1 uP2, union sP1 sP2, union eP1 eP2)       *)
(* On a long right-nested conjunction this re-checks isTemporalFree of   *)
(* every suffix and unions every small list with the growing list of     *)
(* the remaining conjuncts: quadratic.  Here the right spine of the      *)
(* conjunction is processed in one go, making the same calls in the same *)
(* order, and the lists are combined with unionAll (union is             *)
(* associative, so the result is the same).                              *)
and dsnfWrapAnd x y =
    let rec spine f acc = match f with
      | And(a,b) -> spine b (a::acc)
      | _ -> (List.rev acc, f) in
    let (elems, last) = spine y [x] in
    (* suffixFree.(i) = isTemporalFree of the conjunction starting at i *)
    let n = List.length elems in
    let elemsA = Array.of_list elems in
    let suffixFree = Array.make (n + 1) (isTemporalFree last) in
    for i = n - 1 downto 0 do
      suffixFree.(i) <- isTemporalFree elemsA.(i) && suffixFree.(i+1)
    done;
    (* elemsA.(0) .. elemsA.(k-1) are processed by the And case; the    *)
    (* conjunction starting at k is processed by dsnfWrap as a whole.   *)
    let rec firstFree i = if i >= n || suffixFree.(i) then i else firstFree (i+1) in
    let k = firstFree 1 in
    let rec rest i = if i >= n then last else And(elemsA.(i), rest (i+1)) in
    let parts = ref [] in
    for i = 0 to k - 1 do parts := dsnfWrap elemsA.(i) :: !parts done;
    parts := dsnfWrap (if k >= n then last else rest k) :: !parts;
    combineAnd (List.rev !parts)

(* (iP1,uP1,sP1,eP1) ... (iPn,uPn,sPn,ePn) to                            *)
(* (And(iP1, And(... iPn)), union uP1 (union ... uPn), ...)              *)
and combineWith mkConn parts =
    let rec iP = function
      | [(i,_,_,_)] -> i
      | (i,_,_,_)::tl -> mkConn i (iP tl)
      | [] -> assert false in
    (iP parts,
     unionAll (List.map (fun (_,u,_,_) -> u) parts),
     unionAll (List.map (fun (_,_,s,_) -> s) parts),
     unionAll (List.map (fun (_,_,_,e) -> e) parts))

and combineAnd parts = combineWith (fun a b -> And(a,b)) parts
and combineOr parts = combineWith (fun a b -> Or(a,b)) parts

(* the And case of dsnf, processing the right spine in one go          *)
(* (see dsnfWrapAnd): the conjunct y is processed by the And case iff  *)
(* it is a conjunction that has not been seen (a conjunction is never  *)
(* disjunctive).  isSeen is tested after the left conjuncts have been  *)
(* processed, as before.                                               *)
and dsnfAnd x y =
    let rec go x y acc =
      let r = dsnf x in
      match y with
      | And(x',y') when not (isSeen y) -> go x' y' (r::acc)
      | _ -> List.rev (dsnf y :: r :: acc) in
    combineAnd (go x y [])

(* the same for the Or case without renaming *)
and dsnfOr f g =
    let rec go f g acc =
      let r = dsnf f in
      match g with
      | Or(f',g') when not (isSeen g) && not (isDisjunctive g)
                   && ((not !useFOrenaming) || (isLiteral f') || (isLiteral g')) ->
          go f' g' (r::acc)
      | _ -> List.rev (dsnf g :: r :: acc) in
    combineOr (go f g [])

and dsnf form =
  (*  if isTemporalFree form *)
  (*  then fodsnfselect form *)
  (*  else                   *)
    if (isSeen form)
    then (getSeen form,[],[],[])
    else
    if isDisjunctive form (* it is also temporal free in this case *)
    then
      (form,[],[],[])
    else
    match form with
     (* booleans go first *)
     | Not x  -> 
         let (iP,uP,sP,eP) = dsnf x 
         in (Not(iP), uP,sP,eP)
     | And(x,y) -> dsnfAnd x y
  (*   | Or(x,y) -> 
         let (iP1, uP1,sP1,eP1) = dsnf x 
         and (iP2, uP2,sP2,eP2) = dsnf y 
         in (Or(iP1, iP2), union uP1 uP2, union sP1 sP2, union eP1 eP2)*)
      | Or(f, g) when ((not !useFOrenaming) || (isLiteral f) || (isLiteral g)) ->
        dsnfOr f g
      | Or(f, g) when (!useFOrenaming) (* both are non-litarls & useFOrenaming *) ->
         let newP = newLiteral (freeVars f)
         and (iP1, uP1, sP1, eP1) = dsnf f
         in setSeen iP1 newP ;
         let (iP2, uP2, sP2, eP2) = dsnf g
         in
         (Or(newP, iP2), 
           (rename newP iP1)::(union uP1 uP2), (union sP1 sP2), (union eP1 eP2))
     | Implies(x,y) -> 
         raise Illegal7
         (*let (iP1, uP1,sP1,eP1) = dsnf x 
         and (iP2, uP2,sP2,eP2) = dsnf y 
         in (Implies(iP1, iP2), union uP1 uP2, union sP1 sP2, union eP1 eP2)*)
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
         and newQ = 
           ( 
             if (isLiteral f) then f
              else (newLiteral (freeVars f))
           )
          and (iP,uP,sP,eP) = dsnf f  
         in setSeen (Next (f)) newP ;
         (newP, 
           (if (isLiteral f) then uP else
            (rename newQ iP)::uP),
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
  	    and (iP2,uP2,sP2,eP2) = dsnf (f)
  	 in (iP, 
  	 (rename newP iP2)::(uP@uP2),
  	 sP@sP2, eP@eP2)
         else if not (isLiteral g)
         then
           let newQ = newLiteral (freeVars (Until(f,g)))
  	 in let (iP,uP,sP,eP) = dsnf (Until(f, newQ))
  	    and (iP2,uP2,sP2,eP2) = dsnf (g)
  	 in (iP, 
  	 (rename newQ iP2)::(uP@uP2),
  	 sP@sP2, eP@eP2)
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
  	     (rename newQ (Next(Or(f, g))))::
  	     (rename newQ (Next(Or(newQ, g))))::[]
  	   ) @ (union sP1 sP2),
  	   (rename newP (Sometime g))::(union eP1 eP2)
  	 )
     | Unless(f,g) ->  (* same as until but without the eventuality. cut-n-paste *)
         if not (isLiteral f)
         then 
           let newP = newLiteral (freeVars (Unless(f,g)))
  	 in let (iP,uP,sP,eP) = dsnf (Unless(newP, g))
  	    and (iP2,uP2,sP2,eP2) = dsnf (f)
  	 in (iP, 
  	 (rename newP iP2)::(uP@uP2),
  	 sP@sP2,eP@eP2)
         else if not (isLiteral g)
         then
           let newQ = newLiteral (freeVars (Unless(f,g)))
  	 in let (iP,uP,sP,eP) = dsnf (Unless(f, newQ))
  	    and (iP2,uP2,sP2,eP2) = dsnf (g)
  	 in (iP, 
  	 (rename newQ iP2)::(uP@uP2),
  	 sP@sP2,eP@eP2)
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
  	     (rename newQ (Next(Or(f, g))))::
  	     (rename newQ (Next(Or(newQ, g))))::[]
  	   ) @(union sP1 sP2),
  	   (union eP1 eP2)
  	 )
         | _ -> raise Illegal1
;;



(******************************************************************)
(*                 QUANTIFIER ELIMINATION                         *)
(******************************************************************)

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
    | AlwaysP(f) -> AlwaysP(subst f var sk)
    | SometimeP(f) -> SometimeP(subst f var sk)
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
    | _ -> print_string ("trouble = "^(string_of_formula form)) ; flush stdout; raise Illegal2
    ;;

(* Polymorphism *)
let eliminateQ form = eliminateQ form [] ;;

(* the same for a list of formulas *)
let rec eliminateQl = function
    | head::tail -> (eliminateQ head)::(eliminateQl tail)
    | [] -> []
    ;;

(******************************************************************)
(*                 CONJUNCTIVE NORMAL FORM TRANSFORMATION         *)
(******************************************************************)

(* conjective normal form (Using de-Morgan laws) *)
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
(******************************************************************)
(*                 CNF -> LIST OF CLAUSES                         *)
(******************************************************************)
(* CNF to a list of clauses *)
(* The clause lists of the conjuncts are combined by union (exactly as *)
(* "union (clausify f) (clausify g)" did) but in one go: see unionAll. *)
let rec clausifyParts form acc = match form with
    | Always(f) -> clausifyParts f acc
    | And(f,g) -> clausifyParts f (clausifyParts g acc)
    | Or(f,g) ->  [clausifyAux (Or(f,g))] :: acc
    | True -> acc
    | False -> [[]] :: acc
    | Literal(l) -> [[Literal(l)]] :: acc
    | _ -> raise Illegal3
and clausifyAux form = unionAll (clausifyAuxParts form [])
and clausifyAuxParts form acc = match form with
    | Next(f) -> clausifyAux2Parts f acc
    | Or(f,g) -> clausifyAuxParts f (clausifyAuxParts g acc)
    | x  -> [x] :: acc
and clausifyAux2Parts form acc = match form with
    | Or(f,g) -> clausifyAux2Parts f (clausifyAux2Parts g acc)
    | x -> [Next(x)] :: acc
    ;;

let clausify form = unionAll (clausifyParts form []);;

(* same for a list of formulas*)
let clausifyl forms = unionAll (List.fold_right clausifyParts forms []);;



(******************************************************************)
(*                 CONSTANT FLOODING (IN ALL SENCES)              *)
(******************************************************************)

(* abuse of skolem. Let's see if it works *)
let hidden var =  Skolem("hidden", [var]) ;;
let const var = Skolem("constant", [var]) ;;

(* Given a step clause of the form P(x) => \next Q(x) returns a list of *)
(* two clauses                                                          *)
(* P(x) => \next Q(hidden(x)) and P(const(x)) => \next Q(const(x)       *)
let foStepClause clause = 
 match clause with
  | Always(Or(lhs,rhs)) ->
   let varlist = freeVars clause
   in 
   (* monodicity check *)
   if List.length varlist > 1 then raise NonMonodic
   else begin
     if List.length varlist = 1 then
     begin
       let varname = List.hd varlist
       in let var = Variable(varname)
       in Always(Or(lhs, (subst rhs var (hidden varname) )))::subst clause var (const varname)::[]
     end
     else [clause]
   end
 | _ -> raise Illegal4
;;

let rec foStepClauses = function
  | [] -> []
  | head::tail -> (foStepClause head)@(foStepClauses tail)
  ;;

let processFOconstant form constantName = 
let cnew = const constantName 
and cold = Constant(constantName)
in 
subst form cold cnew ;;

let rec processFOconstantsAux form constantList = 
match constantList with
    | head::tail ->let newf = (processFOconstant form head) in 
        processFOconstantsAux newf tail
    | [] -> form
    ;;

let processFOconstants form = 
  let clist = constsOf form in
  let newf = processFOconstantsAux form clist
  in newf
   ;;

let rec processFOconstantsl = function
    | head::tail -> (processFOconstants head)::(processFOconstantsl tail)
    | [] -> []

(* Constant flooding *)
let rec flood formList constList = match formList with
    | head::tail -> [head]@(floodAux head constList)@(flood tail constList)
    | [] -> []
and 
    floodAux form constList = match constList with
    | head::tail -> (floodAux2 form head)@(floodAux form tail)
    | [] -> []
and 
    floodAux2 form const = match form with
    | Always(Or(_,_)) ->  []
    | Always(Forall(v, f)) ->  assert (List.length v = 1); [Always(subst f ( var2arg (List.hd v) ) (Constant(const)))]
    | _ -> raise Illegal5
    ;;
