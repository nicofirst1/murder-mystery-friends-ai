"""mmd: the deterministic half of the murder-mystery-dinner skill.

Claude is the model. This CLI does everything the original mystery-agents graph did in
code, around the model calls:

  init      create a game folder from a YAML config
  brief     write the exact request the original sent to its LLM for a stage
            (system prompt + request + output schema) to briefs/<stage>.md
  ingest    validate Claude's JSON answer against the stage schema, apply the original's
            post-processing and deterministic checks, and print the NEXT action
  next      print the next action again
  status    progress summary
  check     re-run every deterministic check on the current state
  gate      refuse to package a game with missing or inconsistent parts
  package   build the printable kit (markdown -> PDF -> ZIP)

Control flow (retry budgets, which stage to go back to) follows the original LangGraph
workflow. Derived from mystery-agents (MIT, Juanje Ojeda).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ValidationError

from mmd.agents.a2_world import A2Output, WorldAgent
from mmd.agents.a3_characters import A3Output, CharactersAgent
from mmd.agents.a4_relationships import A4Output, RelationshipsAgent, merge_duplicate_pairs
from mmd.agents.a5_crime import A5Output, CrimeAgent
from mmd.agents.a6_timeline import TimelineAgent
from mmd.agents.a7_4_presence import PRESENCE_ATTEMPTS, PresenceAgent
from mmd.agents.a7_5_personal_timelines import (
    SUSPECTS_PER_CALL,
    PersonalTimelinesAgent,
    SheetsOutput,
    build_timeline,
)
from mmd.agents.a7_killer_selection import PLAN_ATTEMPTS, KillerSelectionAgent
from mmd.agents.a8_content import (
    CluesOutput,
    ContentGenerationAgent,
    GuideOutput,
    SolutionOutput,
)
from mmd.agents.base import BriefCaptured, StructuredOutputError
from mmd.agents.v1_world_validator import V1Output, WorldValidatorAgent
from mmd.agents.v2_game_logic_validator import GameLogicValidatorAgent
from mmd.agents.v3_content_validator import (
    ContentValidatorAgent,
    drop_revealing_questions,
    find_rule_violations,
)
from mmd.models.state import (
    CharacterSpec,
    GameConfig,
    GameState,
    GlobalTimeline,
    KillerSelection,
    MetaInfo,
    PlayerConfig,
    PresenceGrid,
    ValidationIssue,
    ValidationReport,
    WorldValidation,
)
from mmd.packaging import PackagingAgent
from mmd.utils.constants import MIN_CLUES_PER_GAME
from mmd.utils.floor_plan import find_room, floor_plan_problems, normalize_floor_plan, room_names
from mmd.utils.murder_methods import choose_murder_method
from mmd.utils.presence import align_observations, presence_problems
from mmd.utils.timeline_checks import (
    drop_excess_killer_sightings,
    drop_impossible_sightings,
    drop_killer_tells,
    find_plan_problems,
    find_timeline_violations,
    minutes_in,
    place_murder_sounds,
)

REQUIRED_FIELDS = {"language", "country", "epoch", "theme", "host_gender"}
OPTIONAL_FIELDS = (
    "region",
    "custom_epoch_description",
    "custom_theme_description",
    "duration_minutes",
    "difficulty",
    "murder_method",
    "killer_knows_identity",
)

# stage -> (answer model, human description)
ANSWER_MODELS: dict[str, type[BaseModel]] = {
    "world": A2Output,
    "world_review": V1Output,
    "characters": A3Output,
    "relationships": A4Output,
    "crime": A5Output,
    "timeline": GlobalTimeline,
    "killer": KillerSelection,
    "presence": PresenceGrid,
    "sheets": SheetsOutput,
    "clues": CluesOutput,
    "guide": GuideOutput,
    "solution": SolutionOutput,
    "logic_review": ValidationReport,
    "content_review": ValidationReport,
}
CONTENT_PARTS = ("clues", "guide", "solution")
# Stage order, used to clear everything downstream of a redo
ORDER = [
    "world", "world_review", "characters", "relationships", "crime", "timeline", "killer",
    "presence", "sheets", "logic_review", "clues", "guide", "solution", "content_review",
]  # fmt: skip


# --------------------------------------------------------------------------- storage


def _paths(game: Path) -> dict[str, Path]:
    return {
        "state": game / "state.json",
        "progress": game / "progress.json",
        "briefs": game / "briefs",
        "answers": game / "answers",
        "output": game / "output",
    }


def load(game: Path) -> tuple[GameState, dict[str, Any]]:
    p = _paths(game)
    if not p["state"].exists():
        die(f"{game} is not a game folder (run `init` first)", 2)
    state = GameState.model_validate_json(p["state"].read_text(encoding="utf-8"))
    progress = json.loads(p["progress"].read_text(encoding="utf-8"))
    return state, progress


def save(game: Path, state: GameState, progress: dict[str, Any]) -> None:
    p = _paths(game)
    p["state"].write_text(state.model_dump_json(indent=1), encoding="utf-8")
    p["progress"].write_text(json.dumps(progress, indent=1, ensure_ascii=False), encoding="utf-8")


def die(message: str, code: int = 1) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(code)


def say(lines: list[str] | str) -> None:
    print("\n".join(lines) if isinstance(lines, list) else lines)


# --------------------------------------------------------------------------- init


def cmd_init(args: argparse.Namespace) -> None:
    game = Path(args.game)
    if (game / "state.json").exists() and not args.force:
        die(f"{game} already exists (use --force to overwrite)", 2)
    try:
        data = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        die(f"cannot read config: {exc}", 2)
    if not isinstance(data, dict):
        die("config must be a YAML mapping", 2)
    missing = REQUIRED_FIELDS - set(data)
    if missing:
        die(f"missing required fields: {', '.join(sorted(missing))}", 2)
    players = data.get("players", {})
    if not isinstance(players, dict):
        die("'players' must be a mapping with 'male' and 'female'", 2)
    male, female = players.get("male", 3), players.get("female", 3)
    try:
        config = GameConfig(
            **{k: data[k] for k in REQUIRED_FIELDS},
            **{k: data[k] for k in OPTIONAL_FIELDS if k in data},
            players=PlayerConfig(total=male + female, male=male, female=female),
            config_file=str(args.config),
            output_dir=str(game / "output"),
        )
    except ValidationError as exc:
        die(f"invalid config: {exc}", 2)
    state = GameState(meta=MetaInfo(), config=config)
    for sub in ("briefs", "answers", "output"):
        (game / sub).mkdir(parents=True, exist_ok=True)
    progress: dict[str, Any] = {"attempts": {}, "feedback": {}, "next": "brief world", "log": []}
    save(game, state, progress)
    method = choose_murder_method(state)
    say(
        [
            f"Game created in {game}",
            f"  language={config.language} country={config.country} epoch={config.epoch} "
            f"theme={config.theme} difficulty={config.difficulty}",
            f"  suspects={config.players.total} ({male}m/{female}f) + host ({config.host_gender})",
            f"  murder method fixed in code: {method.key} / {method.weapon}",
            "NEXT: brief world",
        ]
    )


# --------------------------------------------------------------------------- brief


def _agent_for(stage: str) -> Any:
    return {
        "world": WorldAgent,
        "world_review": WorldValidatorAgent,
        "characters": CharactersAgent,
        "relationships": RelationshipsAgent,
        "crime": CrimeAgent,
        "timeline": TimelineAgent,
        "killer": KillerSelectionAgent,
        "presence": PresenceAgent,
        "logic_review": GameLogicValidatorAgent,
        "content_review": ContentValidatorAgent,
    }[stage]()


def _capture(stage: str, state: GameState, progress: dict[str, Any], args: Any) -> BriefCaptured:
    """Run the original agent up to its model call and return what it would have sent."""
    try:
        if stage in CONTENT_PARTS:
            agent = ContentGenerationAgent()
            requests = {
                "clues": agent._clues_request,
                "guide": agent._guide_request,
                "solution": agent._solution_request,
            }
            writer = agent.writers[stage]  # type: ignore[index]
            writer.invoke(state, requests[stage](state) + agent._revision(state, stage))  # type: ignore[arg-type]
        elif stage == "sheets":
            agent = PersonalTimelinesAgent()
            chars = _sheet_batch(state, progress, args)
            request = (
                agent._context(state)
                + agent._batch_request(state, state.personal_timelines, chars)
                + agent._slots_request(state, chars)
            )
            if progress.get("fix_source"):
                request += _sheet_fix_note(state, progress, chars)
            agent.invoke(state, request)
        else:
            _agent_for(stage).run(state)
    except BriefCaptured as captured:
        return captured
    die(f"stage {stage!r} did not produce a model request", 2)
    raise AssertionError  # unreachable


def _sheet_batch(state: GameState, progress: dict[str, Any], args: Any) -> list[str]:
    if getattr(args, "chars", None):
        return [c.strip() for c in args.chars.split(",") if c.strip()]
    pending = progress.get("sheet_fix_pending")
    if pending:
        return pending[:SUSPECTS_PER_CALL]
    killer = state.killer_selection.killer_id if state.killer_selection else ""
    ids = sorted((c.id for c in state.characters), key=lambda c: c != killer)  # killer first
    todo = [c for c in ids if c not in state.personal_timelines]
    return todo[:SUSPECTS_PER_CALL]


def _sheet_fix_note(state: GameState, progress: dict[str, Any], chars: list[str]) -> str:
    from mmd.utils.state_helpers import format_personal_timelines

    issues = [i for i in progress.get("fix_issues", [])]
    previous = state.model_copy(
        update={"personal_timelines": {c: state.personal_timelines[c] for c in chars if c in state.personal_timelines}}
    )
    return (
        "\nPREVIOUS VERSION OF THE TIMELINES YOU ARE REWRITING:\n"
        + format_personal_timelines(previous)
        + "\n\nREVIEW OF THAT VERSION - these problems were found in it:\n"
        + "\n".join(f"- {i}" for i in issues)
        + "\nKeep what was fine and change only what fixes these problems.\n"
    )


def cmd_brief(args: argparse.Namespace) -> None:
    game = Path(args.game)
    state, progress = load(game)
    stage = args.stage
    if stage not in ANSWER_MODELS:
        die(f"unknown stage {stage!r}; stages: {', '.join(ANSWER_MODELS)}", 2)
    if stage == "sheets" and args.fix:
        _start_sheet_fix(state, progress, progress.get("fix_source", "checks"))
    captured = _capture(stage, state, progress, args)
    attempt = progress["attempts"].get(stage, 0) + 1
    schema = captured.schema or ANSWER_MODELS[stage]
    suffix = f"_{'-'.join(_sheet_batch(state, progress, args))}" if stage == "sheets" else ""
    out = _paths(game)["briefs"] / f"{stage}{suffix}_attempt{attempt}.md"
    answer = _paths(game)["answers"] / f"{stage}{suffix}.json"
    feedback = progress["feedback"].get(stage, "")
    body = [
        f"# BRIEF: {stage} (attempt {attempt})",
        "",
        "You are the model for this stage. Read the SYSTEM PROMPT and the REQUEST, then answer with",
        "ONE JSON object that matches the OUTPUT SCHEMA (keys in English, text in the game's language).",
        f"Save it to `{answer}` and run:",
        f"`python -m mmd ingest {game} {stage} {answer}`",
        "",
        "## SYSTEM PROMPT",
        captured.system_prompt,
        "",
        "## REQUEST",
        captured.user_message,
    ]
    if feedback:
        body += ["", "## FEEDBACK FROM THE PREVIOUS ATTEMPT", feedback]
    body += ["", "## OUTPUT SCHEMA (JSON Schema)", "```json", json.dumps(schema.model_json_schema(), ensure_ascii=False), "```", ""]
    out.write_text("\n".join(body), encoding="utf-8")
    save(game, state, progress)
    say([f"BRIEF written: {out}", f"ANSWER to: {answer}", f"THEN: python -m mmd ingest {game} {stage} {answer}"])


# --------------------------------------------------------------------------- ingest


def _strip_fences(text: str) -> str:
    text = text.strip()
    match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, flags=re.S)
    return match.group(1) if match else text


def _clear_downstream(state: GameState, progress: dict[str, Any], stage: str) -> None:
    """Forget everything produced after `stage` (a redo of an earlier stage invalidates it)."""
    after = ORDER[ORDER.index(stage) + 1 :]
    if "killer" in after:
        state.killer_selection = None
    if "presence" in after:
        state.presence = None
    if "sheets" in after:
        state.personal_timelines = {}
    if "clues" in after:
        state.clues = []
        state.costume_additions = {}
    if "guide" in after:
        state.host_guide = None
        state.killer_brief_narrative = None
    if "content_review" in after:
        state.content_validation = None
        state.content_retry_count = 0
    for name in after:
        progress["attempts"].pop(name, None)
        progress["feedback"].pop(name, None)
    for key in ("presence_best", "fix_source", "fix_issues", "sheet_fix_pending", "sheets_checked_once", "parts_queue"):
        progress.pop(key, None)


def _feedback(progress: dict[str, Any], stage: str, header: str, problems: list[str]) -> None:
    progress["feedback"][stage] = header + "\n" + "\n".join(f"- {p}" for p in problems)


def _issue_lines(issues: list[ValidationIssue]) -> list[str]:
    return [f"{i.type} [{i.fix_in}] {i.related_ids}: {i.description}" for i in issues]


def _timeline_issues(report: ValidationReport | None) -> list[ValidationIssue]:
    if not report or report.is_consistent:
        return []
    return [i for i in report.issues if i.fix_in == "timelines"]


def _start_sheet_fix(state: GameState, progress: dict[str, Any], source: str) -> None:
    """Pick the suspects whose sheets a review flagged, as the original's revise() did."""
    if source == "logic":
        issues = _timeline_issues(state.validation)
    elif source == "content":
        issues = _timeline_issues(state.content_validation)
    else:
        issues = find_timeline_violations(state)
    flagged = sorted({c for i in issues for c in i.related_ids if c in state.personal_timelines})
    progress["fix_source"] = source
    progress["fix_issues"] = [i.description for i in issues]
    progress["sheet_fix_pending"] = flagged
    progress["sheets_fix_issues_all"] = _issue_lines(issues)


def _prune(state: GameState) -> list[str]:
    """Enforce in code what rewrites kept getting wrong (the original's _prune_sheets)."""
    notes = []
    if unplaced := align_observations(state):
        notes.append(f"removed sightings the presence grid rules out from: {', '.join(unplaced)}")
    if moved := place_murder_sounds(state):
        notes.append(f"placed the murder's sound where and when it is heard for: {', '.join(moved)}")
    if unseen := drop_impossible_sightings(state):
        notes.append(f"removed sightings the floor plan rules out from: {', '.join(unseen)}")
    if drop_killer_tells(state):
        notes.append("removed sentences that told the unaware killer they hide something")
    if trimmed := drop_excess_killer_sightings(state):
        notes.append(f"removed killer sightings beyond the limit from: {', '.join(trimmed)}")
    return notes


def _check_times(label: str, times: list[str]) -> list[str]:
    return [f"{label}: '{t}' is not an HH:MM time" for t in times if not minutes_in(t)]


def _next_after_content_parts(state: GameState, progress: dict[str, Any]) -> str:
    queue = progress.get("parts_queue") or []
    return f"brief {queue[0]}" if queue else "brief content_review"


def ingest_stage(stage: str, state: GameState, progress: dict[str, Any], raw: str, args: Any) -> tuple[list[str], str]:
    """Apply one answer. Returns (problems to show, next action)."""
    model = ANSWER_MODELS[stage]
    cfg = state.config
    try:
        if stage == "presence":
            answer = PresenceGrid.model_validate_json(raw)
        else:
            answer = model.model_validate_json(raw)
    except ValidationError as exc:
        lines = [f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in exc.errors()[:25]]
        die("the answer does not match the schema:\n  " + "\n  ".join(lines), 1)
        raise

    if stage == "world":
        epoch_desc = cfg.custom_epoch_description or cfg.epoch
        state.world = normalize_floor_plan(answer.world.model_copy(update={"epoch": epoch_desc}))
        return floor_plan_problems(state.world), "brief world_review"

    if stage == "world_review":
        if not state.world:
            die("ingest `world` first", 1)
        plan_problems = floor_plan_problems(state.world)
        state.world_validation = WorldValidation(
            is_coherent=answer.is_coherent and not plan_problems,
            issues=[*answer.issues, *plan_problems],
            suggestions=answer.suggestions,
        )
        state.world_retry_count += 1
        report = state.world_validation
        if report.is_coherent:
            state.world_retry_count = 0
            return [], "brief characters"
        if state.world_retry_count < state.max_world_retries:
            _clear_downstream(state, progress, "world")
            progress["attempts"].pop("world_review", None)
            return report.issues, "brief world   (redo: the request now carries the review's issues)"
        return report.issues, "brief characters   (retries exhausted: continuing with the last world)"

    if stage == "characters":
        chars: list[CharacterSpec] = answer.characters
        problems = []
        if len(chars) != cfg.players.total:
            problems.append(f"expected {cfg.players.total} suspects, got {len(chars)}")
        for gender, wanted in (("male", cfg.players.male), ("female", cfg.players.female)):
            got = sum(1 for c in chars if c.gender == gender)
            if got != wanted:
                problems.append(f"expected {wanted} {gender} suspects, got {got}")
        ids = [c.id for c in chars]
        if len(set(ids)) != len(ids):
            problems.append("character ids are not unique")
        if problems:
            die("fix the characters and ingest again:\n  " + "\n  ".join(problems), 1)
        state.characters = chars
        return [], "brief relationships"

    if stage == "relationships":
        ids = {c.id for c in state.characters}
        bad = [r.id for r in answer.relationships if r.from_character_id not in ids or r.to_character_id not in ids]
        if bad:
            die(f"relationships reference unknown character ids: {bad}", 1)
        state.relationships = merge_duplicate_pairs(answer.relationships)
        ties = {c.id: 0 for c in state.characters}
        for r in state.relationships:
            ties[r.from_character_id] += 1
            ties[r.to_character_id] += 1
        thin = [c for c, n in ties.items() if n < 2]
        return ([f"suspects with fewer than 2 ties: {thin}"] if thin else []), "brief crime"

    if stage == "crime":
        crime = answer.crime
        method = choose_murder_method(state)
        crime.murder_method.type = method.option.type
        suspect_ids = {c.id for c in state.characters}
        crime.means_access = [a for a in crime.means_access if a.character_id in suspect_ids]
        if state.world:
            host = state.world.host
            crime.victim = crime.victim.model_copy(
                update={"name": host.name, "age": host.age, "gender": cfg.host_gender, "role_in_setting": host.role_in_setting}
            )
            scene = find_room(state, crime.crime_scene.room_id)
            if scene:
                crime.crime_scene.room_id = scene
        problems = _check_times("time_of_death_approx", [crime.time_of_death_approx])
        if crime.crime_scene.room_id not in room_names(state):
            problems.append(f"crime scene '{crime.crime_scene.room_id}' is not a floor plan room: {room_names(state)}")
        if len(crime.means_access) < 3:
            problems.append(f"only {len(crime.means_access)} suspects with means access (need at least 3)")
        state.crime = crime
        return problems, "brief timeline"

    if stage == "timeline":
        for block in answer.time_blocks:
            for event in block.events:
                if event.room_id:
                    event.room_id = find_room(state, event.room_id) or event.room_id
        answer.murder_event.room = find_room(state, answer.murder_event.room) or answer.murder_event.room
        problems = _check_times("murder_event.time", [answer.murder_event.time, answer.murder_event.discovered_at])
        rooms = set(room_names(state))
        for block in answer.time_blocks:
            for event in block.events:
                if event.room_id and event.room_id not in rooms:
                    problems.append(f"event {event.id} room '{event.room_id}' is not a floor plan room")
        if answer.murder_event.room not in rooms:
            problems.append(f"murder room '{answer.murder_event.room}' is not a floor plan room")
        state.timeline_global = answer
        return problems, "brief killer"

    if stage == "killer":
        try:
            selection = KillerSelectionAgent()._checked_selection(state, answer)
        except StructuredOutputError as exc:
            die(f"invalid killer plan: {exc}", 1)
            raise
        state.killer_selection = selection
        problems = find_plan_problems(state)
        n = progress["attempts"].get("killer", 0) + 1
        if problems and n < PLAN_ATTEMPTS:
            _feedback(progress, "killer", "YOUR PREVIOUS PLAN HAD THESE PROBLEMS. Fix them:", problems)
            return problems, f"brief killer   (attempt {n + 1}/{PLAN_ATTEMPTS})"
        progress["feedback"].pop("killer", None)
        _clear_downstream(state, progress, "killer")
        return problems, "brief presence"

    if stage == "presence":
        try:
            grid = PresenceAgent()._checked(state, answer)
        except StructuredOutputError as exc:
            die(f"invalid presence grid: {exc}", 1)
            raise
        state.presence = grid
        problems = presence_problems(state)
        n = progress["attempts"].get("presence", 0) + 1
        best = progress.get("presence_best")
        if best is None or len(problems) < best["n"]:
            progress["presence_best"] = {"n": len(problems), "grid": grid.model_dump_json()}
        if problems and n < PRESENCE_ATTEMPTS:
            _feedback(progress, "presence", "YOUR PREVIOUS GRID HAD THESE PROBLEMS. Fix them and keep the rest:", problems)
            return problems, f"brief presence   (attempt {n + 1}/{PRESENCE_ATTEMPTS})"
        state.presence = PresenceGrid.model_validate_json(progress["presence_best"]["grid"])
        progress["feedback"].pop("presence", None)
        problems = presence_problems(state)
        _clear_downstream(state, progress, "presence")
        return problems, "brief sheets"

    if stage == "sheets":
        suspect_ids = {c.id for c in state.characters}
        written = []
        for sheet in answer.sheets:
            if sheet.character_id not in suspect_ids or not sheet.slots:
                continue
            timeline = build_timeline(state, sheet)
            if timeline:
                state.personal_timelines[sheet.character_id] = timeline
                written.append(sheet.character_id)
        if not written:
            die("no usable sheet in the answer (unknown character ids, no slots, or no presence entry)", 1)
        pending = progress.get("sheet_fix_pending")
        if pending is not None and progress.get("fix_source"):
            progress["sheet_fix_pending"] = [c for c in pending if c not in written]
            if progress["sheet_fix_pending"]:
                return [], "brief sheets   (more flagged suspects to rewrite)"
        else:
            missing = [c.id for c in state.characters if c.id not in state.personal_timelines]
            if missing:
                return [], f"brief sheets   (still missing: {', '.join(missing)})"
        notes = _prune(state)
        source = progress.pop("fix_source", None)
        progress.pop("sheet_fix_pending", None)
        progress.pop("fix_issues", None)
        issues = find_timeline_violations(state)
        lines = [f"[code] {n}" for n in notes] + _issue_lines(issues)
        if source is None and issues and not progress.get("sheets_checked_once"):
            progress["sheets_checked_once"] = True
            progress["fix_source"] = "checks"
            return lines, "brief sheets --fix   (code found problems in the sheets; rewrite the flagged suspects once)"
        if source == "content":
            return lines, _next_after_content_parts(state, progress)
        return lines, "brief logic_review"

    if stage in CONTENT_PARTS:
        agent = ContentGenerationAgent()
        agent._store(state, stage, answer)  # type: ignore[arg-type]
        problems: list[str] = []
        ids = {c.id for c in state.characters}
        if stage == "clues":
            clue_ids = [c.id for c in state.clues]
            if len(set(clue_ids)) != len(clue_ids):
                problems.append("clue ids are not unique")
            for clue in state.clues:
                for ref in [*clue.incriminates, *clue.exonerates]:
                    if ref not in ids:
                        problems.append(f"clue {clue.id} references unknown suspect id {ref}")
            if len(state.clues) < max(MIN_CLUES_PER_GAME, len(state.characters)):
                problems.append(f"{len(state.clues)} clues; need at least {max(MIN_CLUES_PER_GAME, len(state.characters))}")
        if stage == "solution":
            for removed in drop_revealing_questions(state):
                problems.append(f"[code] removed a guiding question that points at the answer: {removed}")
            detective = state.host_guide.host_act2_detective_role if state.host_guide else None
            if detective:
                missing = {c.id for c in state.clues} - {e.clue_id for e in detective.clues_to_reveal}
                if missing:
                    problems.append(f"no clue note for: {sorted(missing)}")
        if stage in CONTENT_PARTS and stage == "clues" and problems:
            die("fix the clues and ingest again:\n  " + "\n  ".join(problems), 1)
        queue = progress.get("parts_queue") or list(CONTENT_PARTS)
        queue = [p for p in queue if p != stage]
        progress["parts_queue"] = queue
        return problems, _next_after_content_parts(state, progress)

    if stage == "logic_review":
        state.validation = answer
        state.retry_count += 1
        if answer.is_consistent:
            state.retry_count = 0
            return [], "brief clues"
        issues = _issue_lines(answer.issues)
        if state.retry_count < state.max_retries:
            if _timeline_issues(answer):
                progress["fix_source"] = "logic"
                return issues, "brief sheets --fix   (rewrite flagged suspects, then brief logic_review again)"
            _clear_downstream(state, progress, "timeline")
            progress["attempts"].pop("logic_review", None)
            return issues, "brief timeline   (redo from the shared timeline; the request carries the issues)"
        return issues, "brief clues   (retries exhausted: continuing with the last version)"

    if stage == "content_review":
        rule_issues = find_rule_violations(state)
        report = answer
        if rule_issues:
            report = answer.model_copy(update={"is_consistent": False, "issues": [*answer.issues, *rule_issues]})
        state.content_validation = report
        state.content_retry_count += 1
        if report.is_consistent:
            state.content_retry_count = 0
            return [], "gate"
        issues = _issue_lines(report.issues)
        if state.content_retry_count > state.max_content_retries:
            return issues, "gate   (retries exhausted: packaging the last version, issues will be listed)"
        parts = list(ContentGenerationAgent._parts_to_write(state))
        progress["parts_queue"] = parts
        if _timeline_issues(report):
            progress["fix_source"] = "content"
            return issues, "brief sheets --fix   (rewrite flagged suspects, then rewrite " + ", ".join(parts) + ")"
        return issues, f"brief {parts[0]}   (revise: rewrite {', '.join(parts)} in order)"

    die(f"no handler for stage {stage}", 2)
    raise AssertionError


def cmd_ingest(args: argparse.Namespace) -> None:
    game = Path(args.game)
    state, progress = load(game)
    stage = args.stage
    if stage not in ANSWER_MODELS:
        die(f"unknown stage {stage!r}; stages: {', '.join(ANSWER_MODELS)}", 2)
    raw = _strip_fences(Path(args.answer).read_text(encoding="utf-8"))
    problems, nxt = ingest_stage(stage, state, progress, raw, args)
    progress["attempts"][stage] = progress["attempts"].get(stage, 0) + 1
    progress["next"] = nxt
    progress["log"].append({"stage": stage, "problems": len(problems), "next": nxt})
    save(game, state, progress)
    say([f"INGESTED {stage} (attempt {progress['attempts'][stage]})"])
    if problems:
        say(["PROBLEMS FOUND BY CODE:", *[f"  - {p}" for p in problems]])
    say([f"NEXT: {nxt}"])


# --------------------------------------------------------------------------- status / check / gate


def cmd_next(args: argparse.Namespace) -> None:
    _, progress = load(Path(args.game))
    say(f"NEXT: {progress['next']}")


def cmd_status(args: argparse.Namespace) -> None:
    state, progress = load(Path(args.game))
    have = {
        "world": bool(state.world),
        "characters": len(state.characters),
        "crime": bool(state.crime),
        "timeline": bool(state.timeline_global),
        "killer": bool(state.killer_selection),
        "presence": bool(state.presence),
        "sheets": f"{len(state.personal_timelines)}/{len(state.characters)}",
        "clues": len(state.clues),
        "host_guide": bool(state.host_guide),
        "logic_review": None if not state.validation else state.validation.is_consistent,
        "content_review": None if not state.content_validation else state.content_validation.is_consistent,
    }
    say([f"  {k}: {v}" for k, v in have.items()] + [f"attempts: {progress['attempts']}", f"NEXT: {progress['next']}"])


def _integrity(state: GameState) -> list[str]:
    """Blocking problems: things the packager or the table cannot work around."""
    errors = []
    ids = {c.id for c in state.characters}
    rooms = set(room_names(state))
    for name, value in (
        ("world", state.world), ("crime", state.crime), ("timeline", state.timeline_global),
        ("killer selection", state.killer_selection), ("presence grid", state.presence),
        ("host guide", state.host_guide),
    ):  # fmt: skip
        if value is None:
            errors.append(f"missing: {name}")
    if state.killer_selection and state.killer_selection.killer_id not in ids:
        errors.append("killer is not a suspect")
    for cid in ids - set(state.personal_timelines):
        errors.append(f"no personal timeline for {cid}")
    if state.timeline_global:
        murder = state.timeline_global.murder_event
        if murder.room not in rooms:
            errors.append(f"murder room '{murder.room}' is not in the floor plan")
    if state.crime and state.crime.crime_scene.room_id not in rooms:
        errors.append(f"crime scene '{state.crime.crime_scene.room_id}' is not in the floor plan")
    if len(state.clues) < MIN_CLUES_PER_GAME:
        errors.append(f"only {len(state.clues)} clues")
    for clue in state.clues:
        for ref in [*clue.incriminates, *clue.exonerates]:
            if ref not in ids:
                errors.append(f"clue {clue.id} references unknown suspect {ref}")
    detective = state.host_guide.host_act2_detective_role if state.host_guide else None
    if state.host_guide and not detective:
        errors.append("host guide has no detective role")
    if detective:
        if not detective.final_solution_script.strip():
            errors.append("no final solution script")
        if {c.id for c in state.clues} - {e.clue_id for e in detective.clues_to_reveal}:
            errors.append("some clues have no note for the host")
    return errors


def _all_issues(state: GameState) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    if state.world:
        out["floor plan"] = floor_plan_problems(state.world)
    if state.killer_selection:
        out["deduction plan"] = find_plan_problems(state)
    if state.presence:
        out["presence grid"] = presence_problems(state)
    if state.personal_timelines:
        out["personal timelines"] = _issue_lines(find_timeline_violations(state))
    if state.host_guide:
        out["content rules"] = _issue_lines(find_rule_violations(state))
    return {k: v for k, v in out.items() if v}


def cmd_check(args: argparse.Namespace) -> None:
    state, _ = load(Path(args.game))
    issues = _all_issues(state)
    errors = _integrity(state)
    say(["INTEGRITY ERRORS (block packaging):", *[f"  - {e}" for e in errors]] if errors else "integrity: ok")
    if issues:
        for name, lines in issues.items():
            say([f"{name}:", *[f"  - {l}" for l in lines]])
    else:
        say("deterministic checks: no issues")


def cmd_gate(args: argparse.Namespace) -> None:
    game = Path(args.game)
    state, progress = load(game)
    errors = _integrity(state)
    if not state.validation:
        errors.append("logic review (V2) never ran: `brief logic_review` and ingest it")
    if not state.content_validation:
        errors.append("content review (V3) never ran: `brief content_review` and ingest it")
    result = {
        "ok": not errors,
        "errors": errors,
        "unresolved": {
            "logic_review": _issue_lines(state.validation.issues) if state.validation and not state.validation.is_consistent else [],
            "content_review": _issue_lines(state.content_validation.issues) if state.content_validation and not state.content_validation.is_consistent else [],
            "deterministic": _all_issues(state),
        },
    }
    (game / "gate.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    if errors:
        say(["GATE FAILED:", *[f"  - {e}" for e in errors]])
        raise SystemExit(1)
    left = sum(len(v) for v in result["unresolved"].values())
    say([f"GATE PASSED ({left} unresolved issue(s) listed in gate.json)", "NEXT: package"])
    progress["next"] = "package"
    save(game, state, progress)


def cmd_package(args: argparse.Namespace) -> None:
    game = Path(args.game)
    state, progress = load(game)
    gate = game / "gate.json"
    if not args.force and not (gate.exists() and json.loads(gate.read_text())["ok"]):
        die("run `gate` first (it must pass), or use --force", 1)
    state.config.output_dir = str(game / "output")
    PackagingAgent().run(state, output_dir=str(game / "output"))
    save(game, state, progress)
    outputs = sorted(p for p in (game / "output").rglob("*.zip"))
    say([f"PACKAGED: {', '.join(str(p) for p in outputs)}"])


def cmd_schema(args: argparse.Namespace) -> None:
    model = ANSWER_MODELS.get(args.stage)
    if not model:
        die(f"unknown stage {args.stage!r}", 2)
    say(json.dumps(model.model_json_schema(), indent=1, ensure_ascii=False))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="mmd", description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("config"); p.add_argument("game"); p.add_argument("--force", action="store_true"); p.set_defaults(fn=cmd_init)  # noqa: E702
    p = sub.add_parser("brief"); p.add_argument("game"); p.add_argument("stage"); p.add_argument("--chars"); p.add_argument("--fix", action="store_true"); p.set_defaults(fn=cmd_brief)  # noqa: E702
    p = sub.add_parser("ingest"); p.add_argument("game"); p.add_argument("stage"); p.add_argument("answer"); p.set_defaults(fn=cmd_ingest)  # noqa: E702
    for name, fn in (("next", cmd_next), ("status", cmd_status), ("check", cmd_check), ("gate", cmd_gate)):
        p = sub.add_parser(name); p.add_argument("game"); p.set_defaults(fn=fn)  # noqa: E702
    p = sub.add_parser("package"); p.add_argument("game"); p.add_argument("--force", action="store_true"); p.set_defaults(fn=cmd_package)  # noqa: E702
    p = sub.add_parser("schema"); p.add_argument("stage"); p.set_defaults(fn=cmd_schema)  # noqa: E702
    args = parser.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
