(* This code derives from a GPL'ed code and so is GPL'ed *)


open Fotypes;;
open Fofunctions;;


let verbose = ref false;;
let useSimplification = ref false;;
let filename = ref "";;
let inx = ref stdin;;
let outx = ref stdout;;

(*let resetVerbose = verbose := false;;*)

let setInFilename name = inx := open_in name;;
let setOutFilename name = outx := open_out name;;

let args_spec = ("-v", Arg.Set verbose, "Be verbose (print intermediate transformations).")::
                ("-s", Arg.Set useSimplification, "Use simplifications.")::
                ("-i", Arg.String setInFilename, 
		  "Specify the input file. If not given, stdin is used.")::
                ("-o", Arg.String setOutFilename, 
		  "Specify the output file. If not given, stdout is used.")::
		[];;

let usage_spec = "Usage: translate [-v] [-s] [-i infile] [-o outfile]";;

let anonfun astring = Arg.usage args_spec usage_spec; exit 0;;

(* main function *)
let _ =
  try
    Arg.parse args_spec anonfun usage_spec ;
    let lexbuf = Lexing.from_channel !inx in
      let result = Foyacc.start Folex.lexer lexbuf in
        if !verbose=true then begin
	   output_string !outx ("Input: " ^ string_of_formula result^"\n")
	   end;
        let inNNF = nnf result in
        if !verbose then begin
	  output_string !outx "In NNF: ";
          output_string !outx (string_of_formula inNNF^"\n"); 
	end;
	let simplified = 
	if !useSimplification then
	  simplify inNNF !outx !verbose
	else inNNF
        in
	let (iP,uP,sP,eP) = dsnf simplified in
        if !verbose then begin
	output_string !outx "iP = {";
        output_string !outx ((string_of_formula iP)^"}\n");
	output_string !outx "uP = {";
        output_string !outx ((string_of_formulas uP)^"}\n");
	output_string !outx "sP = {";
        output_string !outx ((string_of_formulas sP)^"}\n");
	output_string !outx "eP = {";
        output_string !outx ((string_of_formulas eP)^"}\n");
	end;
	(* Skolemization *)
	let skolemisedIP = eliminateQ iP 
	and skolemisedUP = eliminateQl uP
	and skolemisedSP = eliminateQl sP
	and skolemisedEP = eliminateQl eP
	in
	let cnfedIP = cnf skolemisedIP
	and cnfedUP = cnfl skolemisedUP
	in 
	let clausesIP = clausify cnfedIP 
	and clausesUP = clausifyl cnfedUP 
	and clausesSP = clausifyl skolemisedSP
	and clausesEP = clausifyl skolemisedEP in
	let preamble = "and([\n" 
	and ending = "]).\n" in
	let printed = ref true in
	(* translate into strings *)
	let icstringAux = string_of_i_clauses clausesIP 
	and ucstringAux = string_of_u_clauses clausesUP 
	and scstringAux = string_of_s_clauses clausesSP 
	and ecstringAux = string_of_e_clauses clausesEP in
	(* Add commas depending on whether the next string is empty *)
	let icstring = if String.length ucstringAux = 0 then icstringAux
	                                                else icstringAux ^",\n"
	and ucstring = if String.length scstringAux = 0 then ucstringAux
	                                                else ucstringAux ^",\n"
	and scstring = if String.length ecstringAux = 0 then scstringAux
	                                                else scstringAux ^",\n"
        (* no comma after ucstring *)
	and ecstring = ecstringAux  in
	(* Collect strings *)
	let resultStr = preamble^icstring^ucstring^scstring^ecstring^ending^"\n" in
	output_string !outx (resultStr); if !outx != stdout then close_out !outx
  with Parsing.Parse_error -> print_endline ("Parse error line " ^ 
     string_of_int (!Folex.currentLine) ^ " characters " ^
     string_of_int (!Folex.posmin) ^ "-" ^ string_of_int (!Folex.posmax))
     | Sys_error astring ->  print_endline (astring);;
