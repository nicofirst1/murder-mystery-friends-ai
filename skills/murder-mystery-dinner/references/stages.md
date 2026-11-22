# Stages in detail

The brief for each stage contains the full prompt; this page only says what each stage must produce and what the code checks.

| Stage | You write | Code does |
|---|---|---|
| world | place, occasion, host, 8-12 room floor plan (`connects_to` direct connections, `can_see` = rooms visible from here) | normalises the floor plan, checks it (every room reachable, every floor of 3+ rooms has two ways out so the secret route is not the only one) |
| world_review | (independent reviewer) coherence with place and epoch | merges with floor-plan problems; redo world up to 2 times |
| characters | exactly N suspects with the requested gender split, unique ids | checks counts, ids |
| relationships | ties, 1 per pair, every suspect in 2+; `type` is one of family, romantic, professional, rivalry, friendship, other; `tension_level` 1-3 | merges duplicate pairs |
| crime | victim fixed to the host; scene is a floor-plan room; `time_of_death_approx` HH:MM; `possible_opportunities` leave `[]` | murder method type is fixed in code by a seeded choice for variety; keeps means-access to real suspects |
| timeline | shared events by time block, murder event (room, time, what is heard where, how found, who finds) | snaps rooms to the floor plan, checks times |
| killer | killer, route, truth narrative, deduction plan (2-4 breaking pieces held by different people or clues, means piece, one red herring per innocent with suspicion and clearing) | `find_plan_problems`: holders, rooms visible from `from_room`, killer holds an observation, up to 3 attempts |
| presence | consecutive slots per suspect, `claimed_room` where they hide something | `presence_problems`: connections, shared events, plan observations, who can see the killer; best of 3 attempts |
| sheets | one text per slot and picks observations by sighting id (S#) | builds timelines from the grid, removes extra sightings, places murder sounds, `find_timeline_violations`; one rewrite pass of flagged suspects |
| logic_review | (independent reviewer) contradictions between sheets, timeline, plan | routes fixes back to sheets or timeline, up to 3 times |
| clues / guide / solution | physical clues (>= max(5, suspects)), host guide and detective role, final solution script | checks suspect ids in clues, clue coverage, removes questions that give the answer |
| content_review | (independent reviewer) fair play and leaks | rule checks (`find_rule_violations`), rewrites only the failing parts, up to 2 times |

Fair-play rules the CLI enforces: no clue names or fits only the killer; the killer's sheet looks like an innocent one; at most the planned witnesses see the killer while they hide.
