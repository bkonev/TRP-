(* This code derives from a GPL'ed code and so is GPL'ed *)


open Fotypes;;

type Illegal;;


let rec nnf formula = match formula with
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
   negate formula = match formula with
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
let isVariable str = (isUpper (str.[0]))
   ;;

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

(* not in Ocaml from RH 7.3 *)
let rec except e =
  function
    [] -> []
  | e'::l -> if e = e' then l else e'::(except e l)
  ;;

(* exclude a list from list *)
let rec exceptL exceptionList aList = 
  match exceptionList with
  [] -> aList
  | e'::l -> except e' (exceptL l aList)
  ;;

let rec union l1 l2 =
  match l1 with
  | [] -> l2
  | head::tail -> 
     if List.mem head l2
     then union tail l2
     else head::(union tail l2)
  ;;

(* free variables of a formula *)
let rec freeVars formula  = 
  match formula with
  | (True | False) -> []
  | Literal(Atom(_,v)) -> v
  | Literal(NotAtom(_,v)) -> v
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


(* new names *)
let count = ref 0;;
let newVar name = incr count ; name ^ "_" ^ (string_of_int !count);;
let resetVar = count :=0;;

let newLiteral varlist = Literal(Atom(newVar "V", varlist));;

let rename proposition formula =
    assert((freeVars proposition) = (freeVars formula));
    Always(Forall(freeVars formula, Or(negate (proposition), formula)))
   ;;


(* Returns DSNF represented as: formula * uList * sList *eList *)
(*                                iP       uP      sP     eP   *)
(*                                                             *)
(* ASSUME that formula is in NNF                               *)

let rec dsnf formula =
  if isTemporalFree formula
  then (formula,[],[],[])
  else
  match formula with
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
   | Forall(v,y) ->
       let (iP,uP,sP,eP) = dsnf y 
       in (Forall(v, iP), uP,sP,eP)
   | Exists(v,y) -> 
       let (iP,uP,sP,eP) = dsnf y 
       in (Exists(v, iP), uP,sP,eP)
   | Always(f) -> 
       let newP = newLiteral (freeVars f)
        and (iP,uP,sP,eP) = dsnf f  
       in (newP, 
         (rename newP iP)::uP,
	 (rename newP (Next(newP)))::sP,
	 eP
       )
   | Next(f) -> 
       let newP = newLiteral (freeVars f)
       and newQ = newLiteral (freeVars f)
        and (iP,uP,sP,eP) = dsnf f  
       in (newP, 
          (rename newQ iP)::uP,
	  (rename newP (Next(newQ)))::sP,
	  eP
       )
   | Sometime(f) ->
       let newP = newLiteral (freeVars f)
       and newQ = newLiteral (freeVars f)
        and (iP,uP,sP,eP) = dsnf f  
       in (newP, 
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
         in (newP, 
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
   | Unless(f,g) ->  (* same as until but without the eventuality *)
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
         in (newP, 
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
	 ;;

let rec string_of_list = function
 | [] -> ""
 | head::tail -> head ^ string_of_list tail
 ;;

let rec string_of_formula = function
  | True -> "True"
  | False -> "False"
  | Literal(Atom(a,v)) -> 
     if List.length v = 0 
     then a
     else (a ^ "("^ string_of_list v ^")")
  | Literal(NotAtom(a,v)) -> 
     if List.length v = 0 
     then "~"^a
     else ("~" ^ a ^ "("^ string_of_list v ^")")
  | And(f,g) -> 
     "("^string_of_formula f ^ " & " ^ string_of_formula g^")"
  | Or(f,g) -> 
     "("^string_of_formula f ^ " | " ^ string_of_formula g^")"
  | Implies(f,g) -> 
    "("^string_of_formula f ^ " => " ^ string_of_formula g^")"
  | Not(f) ->  
    "not (" ^ string_of_formula f^")"
  | Forall(v,f) ->
    "!" ^ string_of_list v ^"(" ^ string_of_formula f^")"
  | Exists(v,f) ->
    "?" ^ string_of_list v ^"(" ^ string_of_formula f^")"
  | Always(f) ->
    "G(" ^ string_of_formula f^")"
  | Sometime(f) ->
    "F(" ^ string_of_formula f^")"
  | Next(f) ->
    "X(" ^ string_of_formula f^")"
  | Until(f,g) ->
    "("^string_of_formula f ^ " U " ^ string_of_formula g^")"
  | Unless(f,g) ->
    "("^ string_of_formula f ^ " W " ^ string_of_formula g^")"
  ;;


let rec toList = function
  | True -> [True]
  | False -> [False]
  | Literal(l) -> [Literal(l)]
  | And(f,g) -> AndL((toList f)::(toList g))
  | Or(f,g) -> OrL((toList f)::(toList g))
  | _ -> raise Illegal; (* Return any nonsence *) []
  ;;
   
let rec preCNF = function
  | 

let a = Atom("P",["x"]);;
let l = Literal(a);;
let m = negate l;;
let f = Implies(Next(l),Sometime(And(l, m)));;

(*let v = newVar "V";;
let w = newVar "V";;
let b = Atom(w,["x"]);;

nnf f;;
nnf l;;
negate f;;
negate l;;
negate m;;

isTemporalFree(f);;
isTemporal(f);;
isTemporalFree(Sometime(f));;
dsnf f;;
*)
let g = nnf f;;
let (iP,uP,sP,eP) = dsnf g;;
string_of_formula f;;
string_of_formula iP;;
List.map string_of_formula uP;;

(*freeVars (Literal(b));;
freeVars (Forall (["x"], Literal(b)));;*)

let _ =
  try
    let lexbuf = Lexing.from_channel stdin in
      let result = Foyacc.start Folex.lexer lexbuf in
        print_string (string_of_formula (nnf result)); print_newline(); flush stdout
  with Parsing.Parse_error -> print_endline ("Parse error line " ^ 
     string_of_int (!Folex.currentLine) ^ " characters " ^
     string_of_int (!Folex.posmin) ^ "-" ^ string_of_int (!Folex.posmax))

