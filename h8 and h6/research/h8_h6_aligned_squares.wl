(* h8 and h6 of Rao and Rosenfeld: eigenstructure, the involution sigma, and aligned abelian squares
   in g(h^omega) for 3-row matrices Mg.  V. Keränen, 30 November 2026; computations with Claude Code. *)

h8 = {"a"->"h","b"->"g","c"->"f","d"->"e","e"->"hc","f"->"ac","g"->"db","h"->"eb"};
h6 = {"a"->"ace","b"->"adf","c"->"bdf","d"->"bdc","e"->"afe","f"->"bce"};
letterMatrix[h_, al_] := Table[StringCount[c /. h, r], {r, al}, {c, al}];

al8 = CharacterRange["a","h"]; M8 = letterMatrix[h8, al8];
Factor[CharacteristicPolynomial[M8, x]]   (* (x^4-x^3-x^2+x-1)(x^4+x^3-x^2-x+1) *)
SortBy[N[Eigenvalues[M8]], -Abs[#] &]

(* the involution sigma = (a d)(b c)(e h)(f g) commutes with h8 *)
sigma = {"a"->"d","d"->"a","b"->"c","c"->"b","e"->"h","h"->"e","f"->"g","g"->"f"};
AllTrue[al8, StringReplace[StringReplace[#, sigma], h8] === StringReplace[StringReplace[#, h8], sigma] &]

(* fixed point of h8^2 starting with e, and of h6 starting with a *)
w8 = StringTake[Nest[StringReplace[StringReplace[#, h8], h8] &, "e", 12], 6000];
al6 = CharacterRange["a","f"]; M6 = letterMatrix[h6, al6];
w6 = StringTake[Nest[StringReplace[#, h6] &, "a", 9], 15000];

prefixParikh[w_, al_] := Prepend[Accumulate[UnitVector[Length[al], #] & /@ (AssociationThread[al -> Range[Length[al]]] /@ Characters[w])], ConstantArray[0, Length[al]]];
P8 = prefixParikh[w8, al8]; P6 = prefixParikh[w6, al6];

(* all aligned abelian squares {i, j, k, period} with Q(i) + Q(k) = 2 Q(j), Q = Mg . psi(prefix) *)
alignedSquares[P_, Mg_, n_] := Module[{Q = P[[1 ;; n + 1]] . Transpose[Mg], B = 10^6, code, tab, res = {}},
  code = Q . {B^2, B, 1}; tab = AssociationThread[code -> Range[0, n]];
  Do[With[{ks = Lookup[tab, 2 code[[j + 1]] - code[[1 ;; j]], -1]},
     Do[If[ks[[i]] > j, AppendTo[res, {i - 1, j, ks[[i]], Total[Q[[j + 1]] - Q[[i]]]}]],
       {i, Flatten@Position[ks, _?(# > j &)]}]], {j, 1, n - 1}];
  res];

(* example of section 4 *)
Mg = {{4, 2, 2, 1, 2, 4, 2, 1}, {3, 3, 3, 4, 4, 2, 3, 1}, {3, 1, 4, 2, 4, 2, 4, 1}};
MaximalBy[alignedSquares[P8, Mg, 3000], Last]       (* {{199, 1298, 2412, 8283}} *)

(* dimension of E_e intersected with ker Mg *)
expandingBasis[M_] := Module[{v, e}, {v, e} = Eigensystem[N[M, 30]]; Transpose[Pick[e, Abs[v], _?(# > 1 &)]]];
kernelMeet[M_, Mg_] := Length[NullSpace[N[Mg, 30] . expandingBasis[M], Tolerance -> 10^-20]];
kernelMeet[M8, Mg]                                  (* 1: never 0 for h8 *)

g3 = {"a"->"bbbaabaaac","b"->"bccacccbcc","c"->"ccccbbbcbc","d"->"ccccccccaa","e"->"bbbbbcabaa","f"->"aaaaaaabaa"};
Mg3 = Table[StringCount[c /. g3, r], {r, {"a","b","c"}}, {c, al6}];
{kernelMeet[M6, Mg3], alignedSquares[P6, Mg3, 4000]}  (* {0, {}} *)
