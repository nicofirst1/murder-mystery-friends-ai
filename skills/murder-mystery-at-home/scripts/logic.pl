% logic.pl: a two-layer logic check for a murder-mystery-at-home game (SWI-Prolog).
%
% USAGE:   swipl scripts/logic.pl [game.json]
%          With no argument it checks ../assets/example_game.json. Exit code 1 if any check FAILs.
%
% It reads the same game.json as check_game.py, plus three keys of its own:
%   couples   [[slot, slot], ...]   real couples (to spot "cleared only by the partner's word")
%   paths     {path: slot}          each independent path to the killer and whom it points at
%   evidence  [{...}, ...]          every clue, one object each:
%       id       short name                  round   1, 2 or 3: when it comes out
%       by       "public" or the slot who brings it
%       kind     "hard" (record, photo, log, object) or "word" (somebody's statement)
%       forced   true if the envelope says "you must say / show this" (public cards need not)
%       path     the path it belongs to (optional)
%       window   [from, to]: what it tells the table about when the poison/blow went in
%       places   [[slot, room, minute], ...]: puts people somewhere at a time
%       clears   [slot, ...]: clears them some other way (role, motive); use sparingly
%       text     the clue in one line
%   Move a clue to another round by changing its "round" and rerun.
%
% Layer 1, the physical timeline: lanes, doors, killer at the scene, sightings, who could reach the scene.
% Layer 2, deduction per round, using only the evidence out so far: the window, who is still standing
% (the funnel), the paths, remove-one-path and remove-one-item tests, hard evidence vs word, dead clues.
%
% "Solved" means: one suspect left standing, the killer, and at least two paths name them.
% A path names someone when all its items are out, that person is still standing, and every statement
% in it comes from someone already cleared (a suspect's own word only corroborates).

:- if(exists_source(library(json))).
:- use_module(library(json)).
:- else.
:- use_module(library(http/json)).
:- endif.
:- use_module(library(lists)).
:- use_module(library(apply)).
:- use_module(library(aggregate)).

:- initialization(main, main).

:- dynamic script_dir/1, g/2, room/1, door/2, sees/2, lane/4, couple/2, path_target/2,
           ev/6, ev_text/2, win/3, places/4, clears/2, round_now/1, off/1, failed/0.
:- prolog_load_context(directory, D), assertz(script_dir(D)).

main :-
    current_prolog_flag(argv, Argv),
    ( Argv = [File|_] -> true
    ; script_dir(D), atomic_list_concat([D, '/../assets/example_game.json'], File) ),
    load(File),
    layer1,
    layer2,
    ( failed -> format("~nResult: FAIL~n"), halt(1) ; format("~nResult: all checks pass~n") ).

% ----------------------------------------------------------------------------------------------
% Loading game.json into facts
% ----------------------------------------------------------------------------------------------

opt(Dict, Key, Default, Value) :- ( get_dict(Key, Dict, V) -> Value = V ; Value = Default ).

load(File) :-
    setup_call_cleanup(open(File, read, S), json_read_dict(S, G, [value_string_as(atom)]), close(S)),
    forall(member(K, [victim, killer, end, start, window, hidden, witnesses]),
           ( get_dict(K, G, V) -> assertz(g(K, V)) ; true )),
    get_dict(murder, G, M), get_dict(room, M, Scene), get_dict(minute, M, Min),
    assertz(g(scene, Scene)), assertz(g(murder_min, Min)),
    dict_pairs(G.rooms, _, Rooms),
    forall(member(R-Info, Rooms),
           ( assertz(room(R)),
             opt(Info, doors, [], Ds), forall(member(X, Ds), assertz(door(R, X))),
             opt(Info, sees, [], Ss), forall(member(X, Ss), assertz(sees(R, X))) )),
    dict_pairs(G.timeline, _, Lanes),
    forall(( member(P-L, Lanes), member([F, T, Room|_], L) ), assertz(lane(P, F, T, Room))),
    opt(G, couples, [], Cs), forall(member([A, B], Cs), assertz(couple(A, B))),
    opt(G, paths, _{}, Ps), dict_pairs(Ps, _, PL), forall(member(Pa-Who, PL), assertz(path_target(Pa, Who))),
    opt(G, evidence, [], Es), maplist(load_ev, Es).

load_ev(E) :-
    get_dict(id, E, Id), get_dict(round, E, R),
    opt(E, by, public, By), opt(E, kind, hard, K), opt(E, forced, false, Fo), opt(E, path, none, Pa),
    opt(E, text, '', Tx),
    assertz(ev(Id, R, K, By, Fo, Pa)), assertz(ev_text(Id, Tx)),
    ( get_dict(window, E, [A, B]) -> assertz(win(Id, A, B)) ; true ),
    forall(( opt(E, places, [], Pl), member([P, Room, Min], Pl) ), assertz(places(Id, P, Room, Min))),
    forall(( opt(E, clears, [], Cl), member(P, Cl) ), assertz(clears(Id, P))).

% ----------------------------------------------------------------------------------------------
% Helpers
% ----------------------------------------------------------------------------------------------

link(A, B) :- door(A, B) ; door(B, A).
can_see(A, A).
can_see(A, B) :- sees(A, B).

% within(A, B, N): B is at most N doors from A (we assume one door per minute).
within(A, A, _).
within(A, B, N) :- N > 0, link(A, C), N1 is N - 1, within(C, B, N1).

people(L)   :- setof(P, F^T^R^lane(P, F, T, R), L).
suspects(L) :- g(victim, V), people(Ps), exclude(==(V), Ps, L).
suspect(P)  :- suspects(L), member(P, L).
partner(A, B) :- couple(A, B) ; couple(B, A).

room_at(P, M, R) :- lane(P, F, T, R), F =< M, M < T, !.

clock(M, Text) :-
    ( g(start, S) -> true ; S = '00:00' ),
    split_string(S, ":", "", [H, Mi]), number_string(Hn, H), number_string(Mn, Mi),
    Tot is Hn * 60 + Mn + M, Hh is Tot // 60 mod 24, Mm is Tot mod 60,
    format(atom(Text), "~|~`0t~d~2+:~|~`0t~d~2+", [Hh, Mm]).

list_text([], "nobody") :- !.
list_text(L, T) :- atomic_list_concat(L, ', ', T).

ok(Label)          :- format("   ok    ~w~n", [Label]).
fail(Label, Info)  :- format("   FAIL  ~w: ~w~n", [Label, Info]), ( failed -> true ; assertz(failed) ).
warn(Label)        :- format("   warn  ~w~n", [Label]).
note(Label)        :- format("   note  ~w~n", [Label]).
check(Good, Label, Info) :- ( call(Good) -> ok(Label) ; fail(Label, Info) ).

% ----------------------------------------------------------------------------------------------
% LAYER 1: the physical timeline (the truth only the author knows)
% ----------------------------------------------------------------------------------------------

layer1 :-
    format("=== LAYER 1: THE PHYSICAL TIMELINE ===~n"),
    g(end, End), E1 is End - 1, people(Ps),
    findall(P/M, ( member(P, Ps), between(0, E1, M),
                   aggregate_all(count, (lane(P, F, T, _), F =< M, M < T), N), N =\= 1 ), Cov),
    check(Cov == [], 'every lane covers the window exactly once', Cov),
    findall(P/M:A-B, ( lane(P, _, M, A), lane(P, M, _, B), A \== B, \+ link(A, B) ), Walls),
    check(Walls == [], 'every move goes through a door', Walls),
    g(killer, K), g(scene, S), g(murder_min, MM), clock(MM, MC),
    format(atom(KL), 'killer ~w is in the ~w at ~w', [K, S, MC]),
    check(room_at(K, MM, S), KL, 'not there'),
    sightings,
    reach.

% Anyone who can see the killer while the killer is away from their claimed spot, minus planned witnesses.
sightings :-
    g(killer, K), g(victim, V), ( g(witnesses, Wit) -> true ; Wit = [] ), ( g(hidden, Hid) -> true ; Hid = [] ),
    findall(M-W-WR-KR, ( member([A, B], Hid), between(A, B, M), room_at(K, M, KR),
                         suspect(W), W \== K, W \== V, room_at(W, M, WR), can_see(WR, KR) ), All),
    forall(member(M-W-WR-KR, All),
           ( clock(M, C),
             (   member([W, PM], Wit), abs(PM - M) =< 1
             ->  format(atom(T), '~w ~w in the ~w sees ~w in the ~w (planned witness)', [C, W, WR, K, KR]), note(T)
             ;   format(atom(T), '~w ~w in the ~w sees ~w in the ~w', [C, W, WR, K, KR]),
                 fail('unplanned witness: they solve the case alone', T) ) )),
    ( \+ ( member(_-W-_-_, All), \+ (member([W, _], Wit)) ) -> ok('no unplanned witness of the killer') ; true ).

% Who was in the scene, or one door from it, during the true window.
reach :-
    g(window, [A, B]), g(scene, S), g(killer, K), !,
    findall(P, ( suspect(P), P \== K, between(A, B, M), room_at(P, M, S) ), In0), sort(In0, In),
    findall(P, ( suspect(P), P \== K, \+ member(P, In), between(A, B, M), room_at(P, M, R), link(R, S) ), Nr0),
    sort(Nr0, Near),
    clock(A, CA), clock(B, CB), format(atom(L), 'no innocent in the ~w during the window ~w-~w', [S, CA, CB]),
    check(In == [], L, In),
    list_text(Near, NT), format(atom(N), 'one door from the ~w during the window: ~w (evidence must clear them)', [S, NT]),
    note(N).
reach.

% ----------------------------------------------------------------------------------------------
% LAYER 2: deduction from the evidence, round by round
% ----------------------------------------------------------------------------------------------

known(I) :- round_now(R), ev(I, R0, _, _, _, _), R0 =< R, \+ off(I).

with(Round, Off, Goal) :- setup_call_cleanup(set_state(Round, Off), once(Goal), set_state(3, [])).
set_state(Round, Off) :-
    retractall(round_now(_)), assertz(round_now(Round)),
    retractall(off(_)), forall(member(I, Off), assertz(off(I))).

% The window the table can deduce: the overlap of every window clue out so far (else the whole evening).
window(F, T) :-
    g(end, End),
    findall(A-B, ( known(I), win(I, A, B) ), Ws),
    foldl(overlap, Ws, 0-End, F-T).
overlap(A-B, F0-T0, F-T) :- F is max(A, F0), T is min(B, T0).

% Item I puts P too far from the scene to be there at minute M.
prevents(I, P, M) :-
    known(I), places(I, P, Room, T), g(scene, S), D is abs(M - T), \+ once(within(Room, S, D)).
opportunity(P) :- window(F, T), between(F, T, M), \+ prevents(_, P, M), !.

% One item that clears P on its own.
clears_alone(I, P) :- known(I), clears(I, P).
clears_alone(I, P) :- known(I), places(I, P, _, _), window(F, T), forall(between(F, T, M), prevents(I, P, M)).

standing(P) :- suspect(P), opportunity(P), \+ ( known(I), clears(I, P) ).

path_items(Path, Is) :- findall(I, ev(I, _, _, _, _, Path), Is).
names(Path, P) :-
    path_target(Path, P), path_items(Path, Is), Is \== [],
    forall(member(I, Is), known(I)),
    standing(P),
    forall(( member(I, Is), ev(I, _, word, By, _, _), By \== (public) ), \+ standing(By)).
named_paths(L) :- findall(Pa, names(Pa, _), L).

solved :- g(killer, K), findall(P, standing(P), [K]), named_paths(L), length(L, N), N >= 2.

standing_list(R, Off, L) :- with(R, Off, findall(P, standing(P), L)).
solved_text(R, Off, T) :- ( with(R, Off, solved) -> T = yes ; T = no ).

layer2 :-
    format("~n=== LAYER 2: DEDUCTION FROM THE EVIDENCE ===~n"),
    forall(member(R, [1, 2, 3]),
           ( findall(I, ev(I, R, _, _, _, _), Is), list_text(Is, T),
             with(R, [], window(F, To)), clock(F, CF), clock(To, CT),
             format("Round ~w: ~w~n         window so far: ~w-~w~n", [R, T, CF, CT]) )),
    funnel, paths, load_bearing, clearing, dead_clues, envelopes, truth.

% ---------- 1. The funnel ----------

funnel :-
    format("~n-- 1. The funnel: who is still standing after each round~n"),
    suspects(All), length(All, NA), Half is (NA + 1) // 2, g(killer, K),
    forall(member(R, [1, 2, 3]),
           ( standing_list(R, [], S), length(S, N), list_text(S, T),
             format("   after round ~w: ~d standing: ~w~n", [R, N, T]) )),
    format("   who is out, and by what:~n"),
    forall(member(P, All),
           ( status(1, P, X1), status(2, P, X2), status(3, P, X3),
             format("   ~w~t~6|R1 ~w~t~30|R2 ~w~t~54|R3 ~w~n", [P, X1, X2, X3]) )),
    standing_list(1, [], S1), standing_list(2, [], S2), length(S1, N1), length(S2, N2),
    format(atom(L1), 'round 1 leaves it wide (at least ~d of ~d standing)', [Half, NA]),
    check(N1 >= Half, L1, S1),
    check(( between(2, 3, N2), memberchk(K, S2) ), 'round 2 narrows to 2-3, the killer among them', S2),
    with(3, [], named_paths(NP)), list_text(NP, NPT),
    format(atom(L3), 'round 3 is solvable (only ~w standing, named by 2+ paths: ~w)', [K, NPT]),
    solved_text(3, [], Sv), check(Sv == yes, L3, 'not solved').

status(R, P, X) :-
    with(R, [], ( standing(P) -> X = standing
                ; clears_alone(I, P) -> format(atom(X), 'out (~w)', [I])
                ; X = 'out (combined)' )).

% ---------- 2. The paths ----------

paths :-
    format("~n-- 2. The paths to the killer (round 3)~n"),
    g(killer, K), findall(Pa, path_target(Pa, _), Paths),
    format("   a) each path alone (the other paths' items removed):~n"),
    forall(member(Pa, Paths),
           ( others_items(Pa, Paths, Off),
             ( with(3, Off, names(Pa, K)) -> T = 'names ' ; T = 'DOES NOT NAME ' ),
             format(atom(L), '~w alone ~w~w', [Pa, T, K]), check(T == 'names ', L, 'incomplete or target cleared') )),
    format("   b) remove one path (all its items): still solved?~n"),
    forall(member(Pa, Paths),
           ( path_items(Pa, Off), solved_text(3, Off, Sv), standing_list(3, Off, S), list_text(S, ST),
             format(atom(L), 'without ~w: solved ~w (standing: ~w)', [Pa, Sv, ST]), check(Sv == yes, L, '') )),
    format("   c) no single clue solves it: rounds 1-2 plus one round-3 item:~n"),
    findall(I, ev(I, 3, _, _, _, _), R3),
    forall(member(I, R3),
           ( exclude(==(I), R3, Off), solved_text(3, Off, Sv),
             format(atom(L), '+ ~w alone: solved ~w', [I, Sv]), check(Sv == no, L, 'one clue solves the case') )).

others_items(Pa, Paths, Off) :-
    findall(I, ( member(O, Paths), O \== Pa, path_items(O, Is), member(I, Is) ), Off).

% ---------- 3. Remove one item: what the solution leans on must be forced ----------

load_bearing :-
    format("~n-- 3. Remove one item: the solution's load-bearing clues must be public or forced~n"),
    findall(I, ( ev(I, _, _, _, _, _), solved_text(3, [I], no) ), LB),
    ( LB == [] -> note('no single item is load-bearing') ; true ),
    forall(member(I, LB),
           ( ev(I, R, _, By, Fo, _),
             format(atom(L), '~w (round ~w, by ~w) is load-bearing', [I, R, By]),
             check(( By == (public) ; Fo == true ), L, 'it is optional: make it "must say / show"') )),
    forall(( ev(I, _, _, By, Fo, Pa), Pa \== none, By \== (public), Fo \== true ),
           ( format(atom(L), 'path item ~w is optional; paths should be forced', [I]), warn(L) )).

% ---------- 4. Cleared by hard evidence or only by word ----------

clearing :-
    format("~n-- 4. How each innocent is cleared (round 3)~n"),
    g(killer, K),
    forall(( suspect(P), P \== K ),
           ( with(3, [], findall(I-Kd-By, ( clears_alone(I, P), ev(I, _, Kd, By, _, _) ), Cs)),
             findall(I, member(I-_-_, Cs), Is), list_text(Is, T),
             (   Cs == [] -> with(3, [], ( standing(P) -> X = 'NOT CLEARED' ; X = 'only by several items together' )),
                 format(atom(L), '~w: ~w', [P, X]), ( X == 'NOT CLEARED' -> fail(L, '') ; note(L) )
             ;   memberchk(_-hard-_, Cs) -> format(atom(L), '~w: by hard evidence (~w)', [P, T]), ok(L)
             ;   format(atom(L), '~w: by word only (~w); fine for a witness, else find a record', [P, T]), warn(L) ),
             forall(( member(I-word-By, Cs), partner(P, By) ),
                    ( format(atom(L2), '~w leans on the partner\'s word (~w)', [P, I]), warn(L2) )) )).

% ---------- 5. Dead clues ----------

snapshot(Off, Snap) :-
    findall(R-S-W, ( member(R, [1, 2, 3]), standing_list(R, Off, S), with(R, Off, window(F, T)), W = F-T ), A),
    with(3, Off, findall(P-I, clears_alone(I, P), B0)), sort(B0, B),
    with(3, Off, named_paths(C)),
    Snap = A/B/C.

dead_clues :-
    format("~n-- 5. Dead clues (removing them changes nothing the rules derive)~n"),
    snapshot([], Full),
    findall(I, ( ev(I, _, _, _, _, _), snapshot([I], S), S == Full ), Dead),
    ( Dead == [] -> ok('no dead clues')
    ; forall(member(I, Dead), ( format(atom(L), 'dead clue: ~w (cut it, or give it a job)', [I]), warn(L) )) ).

% ---------- 6. Envelopes and the host card ----------

envelopes :-
    format("~n-- 6. Envelope load (at most ~~3 clues per player per round) and the host card~n"),
    findall(By-R, ( ev(_, R, _, By, _, _), By \== (public) ), Pairs0), sort(Pairs0, Pairs),
    forall(member(By-R, Pairs),
           ( aggregate_all(count, ev(_, R, _, By, _, _), N),
             ( N > 3 -> format(atom(L), '~w holds ~d clues in round ~w', [By, N, R]), warn(L) ; true ) )),
    ( \+ ( member(By-R, Pairs), aggregate_all(count, ev(_, R, _, By, _, _), N), N > 3 )
      -> ok('no envelope holds more than 3 clues') ; true ),
    forall(member(R, [1, 2, 3]),
           ( aggregate_all(count, ev(_, R, _, public, _, _), NP),
             aggregate_all(count, ev(_, R, _, _, true, _), NF),
             format("   host card, round ~w: ~d public card(s), ~d thing(s) players must say or show~n", [R, NP, NF]) )).

% ---------- 7. The evidence matches the true timeline ----------

truth :-
    format("~n-- 7. The evidence matches the true timeline (layer 1)~n"),
    findall(I:P/M, ( places(I, P, R, M), \+ room_at(P, M, R) ), Bad),
    check(Bad == [], 'every placement matches the lanes', Bad),
    g(murder_min, MM), with(3, [], window(F, T)),
    check(between(F, T, MM), 'the deduced window contains the murder minute', F-T).
