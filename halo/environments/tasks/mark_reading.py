"""The own-memory mark-reading episode as an RL environment: one hidden routing rule and a run of orders, each answer
followed by a user turn with its true mark and the next order. The grade is the share of orders answered right."""

from typing import Any

from halo.data.mark_reading.episode import draw_episode, draw_route, feedback_turn
from halo.data.mark_reading.gate import answered_route
from halo.data.mark_reading.items import NAMES, episode_opening
from halo.environments.environment_base import EnvironmentBase
from halo.environments.episodes.episode_keys import COMPLETED_KEY, CONTEXT_KEY, EPISODE_SLICES_KEY, LAST_TURN_KEY
from halo.environments.episodes.episode_scoring import EpisodeGrade
from halo.environments.episodes.messages import Message, StepOutcome, Trajectory, task_prompt
from halo.inference.response import ENGINE_CUT_FINISH_REASONS

_RIGHT_KEY = "right"


class MarkReadingEpisodeEnvironment(EnvironmentBase):
    """``context["episode"]`` is the spec a ``prepare_mark_reading.py --training episode`` row carries, from which the
    episode is drawn again. Each answer is the route its last box names; one that names none is marked wrong."""

    # Twelve orders and two recovered turns.
    DEFAULT_MAX_TURNS = 14

    LENGTH_CUTOFF_NUDGE = "Your reply was cut off before it named a route. Reply with only the boxed route."
    EMPTY_TURN_NUDGE = "Your reply was empty. Reply with only the boxed route."

    def _reset_single(self, prompt: str | list[dict[str, str]], context: dict[str, Any] | None = None) -> Trajectory:
        spec = (context or {}).get("episode")
        if spec is None:
            raise ValueError(
                "mark_reading_episode reads each episode from the row's 'episode' column: add it to context_fields "
                "and write the rows with prepare_mark_reading.py --training episode"
            )
        episode = draw_episode(spec)
        if len(episode.attempts) > self.max_turns:
            raise ValueError(
                f"an episode of {len(episode.attempts)} orders cannot finish within max_turns={self.max_turns}: raise "
                "max_turns to the orders plus the recovered turns allowed"
            )
        if task_prompt(prompt) != episode_opening(episode, names=NAMES["default"]):
            raise ValueError(f"the prompt of episode {episode.item_id} is not the opening its spec draws: {spec}")
        return self._init_trajectory(
            prompt, context, extra_info={_RIGHT_KEY: [], EPISODE_SLICES_KEY: {"tier": episode.rule.tier}}
        )

    def _step_single(self, trajectory: Trajectory, action: str, context: dict[str, Any] | None = None) -> StepOutcome:
        ctx = context or {}
        last_turn = bool(ctx.get(LAST_TURN_KEY))
        if ctx.get("finish_reason") in ENGINE_CUT_FINISH_REASONS:
            return self._recover_length_cutoff(trajectory, last_turn=last_turn)
        if not action.strip():
            return self._recover_empty_turn(trajectory, last_turn=last_turn)
        names = NAMES["default"]
        episode = draw_episode(trajectory.info[CONTEXT_KEY]["episode"])
        right = trajectory.info[_RIGHT_KEY]
        turn = len(right)
        answered = draw_route(answered_route(action, names.routes), names)
        right.append(answered == episode.rule.route(episode.attempts[turn].order))
        if len(right) == len(episode.attempts):
            trajectory.info[COMPLETED_KEY] = True
            return StepOutcome(trajectory=trajectory, reward=0.0, done=True, truncated=False, info={})
        trajectory.add_message(Message.user(feedback_turn(episode, turn, answered, names=names)))
        return StepOutcome(trajectory=trajectory, reward=0.0, done=False, truncated=False, info={})

    def _grade_episode(self, trajectory: Trajectory, context: dict[str, Any] | None = None) -> EpisodeGrade:
        """An order the episode never reached, cut short past ``max_turns``, counts as wrong."""
        orders = len(draw_episode(trajectory.info[CONTEXT_KEY]["episode"]).attempts)
        return EpisodeGrade(sum(trajectory.info[_RIGHT_KEY]) / orders)

    def rollout_metrics(self, trajectory: Trajectory) -> dict[str, float]:
        """Adds the share right in each half of the orders, which shows whether the marks are read as they arrive."""
        metrics = super().rollout_metrics(trajectory)
        orders = len(draw_episode(trajectory.info[CONTEXT_KEY]["episode"]).attempts)
        right = trajectory.info[_RIGHT_KEY] + [False] * (orders - len(trajectory.info[_RIGHT_KEY]))
        half = orders // 2
        metrics["outcome/right_first_half"] = sum(right[:half]) / half
        metrics["outcome/right_second_half"] = sum(right[half:]) / (orders - half)
        return metrics
