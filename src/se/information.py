from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Iterable
from typing import Any
import numpy as np

from .cfg import (
    DIRECT_MESSAGE_INGRESS_SUBJECT_VM_ROLE_NEUTRAL_SCHEMA,
    SimulationConfig,
)
from .env.signal import propagate_signal_field
from .knowledge.epistemic_packet import EpistemicPacketSidecarBatch
from .random_api import RandomContext, Stream, bernoulli, normal, uniform01
from .reductions import stable_segmented_sum, validate_cell_ids


SIGNAL_CARRIER_WIDTH = 3
SIGNAL_RECEIVER_EVENT_SCHEMA = "neutral-direct-signal-event-batch-v1"


def _signal_event_ids(
    run_seed: int,
    tick: int,
    source_ids: np.ndarray,
    receiver_ids: np.ndarray,
) -> np.ndarray:
    """Return deterministic role-neutral keys for one emitted direct signal.

    The full identity remains the tuple ``(run_seed, emit_tick, source_id,
    receiver_id)``.  The uint64 key is a compact join key; it does not consume
    the simulation random stream and never carries semantic meaning.
    """

    source = np.asarray(source_ids, dtype=np.uint64)
    receiver = np.asarray(receiver_ids, dtype=np.uint64)
    if source.shape != receiver.shape:
        raise ValueError("signal event source and receiver ids must align")
    mask = np.uint64(0xFFFFFFFFFFFFFFFF)
    with np.errstate(over="ignore"):
        value = source ^ (receiver * np.uint64(0x9E3779B97F4A7C15))
        value ^= np.uint64((int(run_seed) * 0xD1342543DE82EF95) & int(mask))
        value ^= np.uint64((int(tick) * 0xA24BAED4963EE407) & int(mask))
        value += np.uint64(0x9E3779B97F4A7C15)
        value = (value ^ (value >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        value = (value ^ (value >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        value ^= value >> np.uint64(31)
    return np.where(value == 0, np.uint64(1), value).astype(np.uint64, copy=False)


@dataclass(frozen=True)
class ReceivedSignalEventBatch:
    """Sparse physical receiver events before legacy semantic adaptation.

    ``carrier_values`` are the three historical carrier coordinates after
    physical transport, source noise, receiver detection and receiver noise.
    They are deliberately not named resource/danger/social here.  The legacy
    adapter may still interpret/rotate those coordinates exactly as before,
    while a future structured sensory ingress can consume this batch directly.
    """

    schema: str
    row_count: int
    capacity: int
    event_ids: np.ndarray
    receiver_rows: np.ndarray
    receiver_ids: np.ndarray
    slots: np.ndarray
    source_ids: np.ndarray
    emit_ticks: np.ndarray
    scheduled_receive_ticks: np.ndarray
    receive_tick: int
    carrier_values: np.ndarray
    ages: np.ndarray
    transport_confidences: np.ndarray
    reception_confidences: np.ndarray
    receiver_quality: np.ndarray
    epistemic_packets: EpistemicPacketSidecarBatch | None = None

    def __post_init__(self) -> None:
        if self.schema != SIGNAL_RECEIVER_EVENT_SCHEMA:
            raise ValueError("unsupported signal receiver event schema")
        count = int(np.asarray(self.event_ids).size)
        if self.epistemic_packets is not None:
            object.__setattr__(
                self, "epistemic_packets", self.epistemic_packets.normalized(count)
            )
        vectors = (
            self.receiver_rows,
            self.receiver_ids,
            self.slots,
            self.source_ids,
            self.emit_ticks,
            self.scheduled_receive_ticks,
            self.ages,
            self.transport_confidences,
            self.reception_confidences,
            self.receiver_quality,
        )
        if self.row_count < 0 or self.capacity < 0 or self.receive_tick < 0:
            raise ValueError("signal receiver event dimensions/tick must be non-negative")
        if any(np.asarray(value).shape != (count,) for value in vectors):
            raise ValueError("signal receiver event vectors must have equal length")
        carriers = np.asarray(self.carrier_values)
        if carriers.shape != (count, SIGNAL_CARRIER_WIDTH):
            raise ValueError("signal receiver events require three carrier coordinates")
        rows = np.asarray(self.receiver_rows)
        slots = np.asarray(self.slots)
        events = np.asarray(self.event_ids)
        receivers = np.asarray(self.receiver_ids)
        sources = np.asarray(self.source_ids)
        if count and (
            np.any(events == 0)
            or np.any(receivers == 0)
            or np.any(sources == 0)
            or np.any(rows < 0)
            or np.any(rows >= self.row_count)
            or np.any(slots < 0)
            or np.any(slots >= self.capacity)
            or np.any(rows[1:] < rows[:-1])
            or np.any((rows[1:] == rows[:-1]) & (slots[1:] <= slots[:-1]))
            or np.any(np.asarray(self.scheduled_receive_ticks) < np.asarray(self.emit_ticks))
            or np.any(np.asarray(self.scheduled_receive_ticks) > self.receive_tick)
            or np.any(~np.isfinite(carriers))
            or np.any(carriers < 0.0)
            or np.any(~np.isfinite(self.transport_confidences))
            or np.any(~np.isfinite(self.reception_confidences))
            or np.any(~np.isfinite(self.receiver_quality))
        ):
            raise ValueError("signal receiver events contain invalid canonical values")

    @classmethod
    def empty(cls, row_count: int, capacity: int, receive_tick: int) -> "ReceivedSignalEventBatch":
        return cls(
            schema=SIGNAL_RECEIVER_EVENT_SCHEMA,
            row_count=int(row_count),
            capacity=int(capacity),
            event_ids=np.empty(0, dtype=np.uint64),
            receiver_rows=np.empty(0, dtype=np.int32),
            receiver_ids=np.empty(0, dtype=np.uint64),
            slots=np.empty(0, dtype=np.int32),
            source_ids=np.empty(0, dtype=np.uint64),
            emit_ticks=np.empty(0, dtype=np.int64),
            scheduled_receive_ticks=np.empty(0, dtype=np.int64),
            receive_tick=int(receive_tick),
            carrier_values=np.empty((0, SIGNAL_CARRIER_WIDTH), dtype=np.float32),
            ages=np.empty(0, dtype=np.uint32),
            transport_confidences=np.empty(0, dtype=np.float32),
            reception_confidences=np.empty(0, dtype=np.float32),
            receiver_quality=np.empty(0, dtype=np.float32),
        )

    @property
    def size(self) -> int:
        return int(self.event_ids.size)


@dataclass
class InformationObservation:
    signals: np.ndarray
    signal_mask: np.ndarray
    signal_age: np.ndarray
    messages: np.ndarray
    message_mask: np.ndarray
    message_age: np.ndarray
    message_confidence: np.ndarray
    message_source_id: np.ndarray
    message_corruption: np.ndarray
    partner_energy: np.ndarray
    partner_group_match: np.ndarray
    partner_mask: np.ndarray
    uncertainty: np.ndarray
    # Optional role-neutral three-carrier ingress consumed only by Subject VM.
    # None preserves archived behavior by reusing ``signals`` exactly.
    subject_vm_signals: np.ndarray | None = None
    received_signal_events: ReceivedSignalEventBatch | None = None
    # ENV-D environment-side encoded sensory observation.  This is not
    # consumed by legacy policy or Subject Graph unless a later subject-owned
    # ingress explicitly opts in.
    environment_observation: Any | None = None
    # Stable partner identity is an objective structural sidecar.  It is never
    # converted to a floating neural feature; the opt-in Subject-VM working set
    # uses it only for slot binding, lifecycle validation and provenance.
    partner_entity_id: np.ndarray | None = None


@dataclass(frozen=True)
class SignalEmissionBatch:
    """One ordered emission stream for a single information channel.

    A batch is deliberately channel-local instead of an ``(events, channels)``
    matrix.  A scheduler queues a channel until its explicit delivery tick,
    so sparse or low-frequency channels neither allocate zero-filled columns
    nor cross the host/device boundary before they are due.  Array order is
    the deterministic event order within this channel.
    """

    channel: int
    cell_ids: Any
    strengths: Any
    emitter: str = "unspecified"


@dataclass(frozen=True)
class SignalEmissionPlan:
    """Ordered, backend-neutral signal work for one simulation phase.

    Batches targeting different channels are independent.  Repeated batches
    for one channel retain plan order.  A cadence scheduler may explicitly
    aggregate them into one later delivery batch; that aggregation is model
    semantics rather than an incidental backend optimization.  Future
    schedulers and field backends therefore only need to construct this plan;
    they do not need to know whether execution is CPU or GPU.
    """

    batches: tuple[SignalEmissionBatch, ...]

    def append(self, batch: SignalEmissionBatch) -> "SignalEmissionPlan":
        """Return a plan with one additional ordered channel batch."""
        return SignalEmissionPlan(self.batches + (batch,))

    def extend(self, batches: Iterable[SignalEmissionBatch]) -> "SignalEmissionPlan":
        """Return a plan extended by due batches in deterministic order."""
        return SignalEmissionPlan(self.batches + tuple(batches))


class SignalEmissionScheduler:
    """Queue channel-local emission batches until their declared flush tick.

    Periods describe delivery cadence, not an invisible optimization.  An
    event appended to a channel with period greater than one becomes visible
    only when that channel is drained.  The scheduler retains individual
    batches until a flush.  When several batches target one due channel they
    are concatenated once in arrival order, producing one sparse transfer and
    one strict reduction for that channel.  This aggregation is the explicit
    delivery semantics of a period greater than one.
    """

    def __init__(self, channel_count: int, flush_periods: Iterable[int] | None = None) -> None:
        if channel_count <= 0:
            raise ValueError("channel_count must be positive")
        periods = (1,) * channel_count if flush_periods is None else tuple(flush_periods)
        if len(periods) != channel_count or any(
            not isinstance(period, int) or isinstance(period, bool) or period <= 0
            for period in periods
        ):
            raise ValueError("flush_periods must contain one positive period per channel")
        self.channel_count = channel_count
        self.flush_periods = periods
        self._pending: list[list[SignalEmissionBatch]] = [[] for _ in range(channel_count)]

    @property
    def requires_buffering(self) -> bool:
        """Whether any channel has an explicit delayed delivery cadence."""
        return any(period != 1 for period in self.flush_periods)

    def append(self, plan: SignalEmissionPlan) -> None:
        """Append sparse batches; callers omit channels with no new events."""
        for batch in plan.batches:
            if not 0 <= batch.channel < self.channel_count:
                raise ValueError(f"invalid signal channel {batch.channel}")
            self._pending[batch.channel].append(batch)

    def submit(self, plan: SignalEmissionPlan, tick: int) -> SignalEmissionPlan:
        """Append a plan and return the batches visible at this tick.

        The all-period-one default is a zero-buffer fast path: the semantic
        plan remains explicit, but it does not allocate queue state or add a
        scheduling loop to the legacy per-tick field path.
        """
        if not self.requires_buffering:
            return plan
        self.append(plan)
        return self.drain_due(tick)

    def drain_due(self, tick: int) -> SignalEmissionPlan:
        """Return and clear only channels whose configured delivery tick is due."""
        if tick < 0:
            raise ValueError("tick must be non-negative")
        due: list[SignalEmissionBatch] = []
        for channel, period in enumerate(self.flush_periods):
            if tick % period == 0 and self._pending[channel]:
                pending = self._pending[channel]
                if len(pending) == 1:
                    due.append(pending[0])
                else:
                    due.append(
                        SignalEmissionBatch(
                            channel,
                            np.concatenate([batch.cell_ids for batch in pending]),
                            np.concatenate([batch.strengths for batch in pending]),
                            emitter=f"scheduled-channel-{channel}",
                        )
                    )
                self._pending[channel] = []
        return SignalEmissionPlan(tuple(due))

    def pending_batches(self, channel: int) -> int:
        """Expose queued batch count for diagnostics without exposing buffers."""
        if not 0 <= channel < self.channel_count:
            raise ValueError(f"invalid signal channel {channel}")
        return len(self._pending[channel])


@dataclass(frozen=True)
class PendingMessageBatch:
    """A homogeneous direct-message batch kept until reception.

    Sender and receiver *stable* ids are retained rather than reusable entity
    slots.  Arrays keep the hot queue free of one Python object per emitted
    message.  Batches are bucketed by their shared reception tick at enqueue
    time, so queued data is never repeatedly split on later observations.
    """

    event_ids: np.ndarray
    source_ids: np.ndarray
    receiver_ids: np.ndarray
    payloads: np.ndarray
    confidences: np.ndarray
    emit_tick: int
    receive_tick: int
    epistemic_packets: EpistemicPacketSidecarBatch | None = None


@dataclass(frozen=True)
class DirectMessageObservationPlan:
    """Sparse accepted direct messages in canonical receiver/slot order.

    The CPU queue owns delivery, detection, corruption and capacity
    arbitration.  Consumers that need explicit attention slots may materialize
    the legacy fixed tensor; GPU policies that only consume the semantic mean
    can transfer ``receiver_rows``, ``slots`` and ``payloads`` without active-row padding.
    """

    row_count: int
    capacity: int
    receiver_rows: np.ndarray
    slots: np.ndarray
    payloads: np.ndarray
    ages: np.ndarray
    confidences: np.ndarray
    source_ids: np.ndarray
    corruption: np.ndarray

    def __post_init__(self) -> None:
        count = int(np.asarray(self.receiver_rows).size)
        arrays = (
            self.receiver_rows,
            self.slots,
            self.ages,
            self.confidences,
            self.source_ids,
            self.corruption,
        )
        if self.row_count < 0 or self.capacity < 0:
            raise ValueError("direct-message plan dimensions must be non-negative")
        if any(np.asarray(value).shape != (count,) for value in arrays):
            raise ValueError("direct-message plan vectors must have the same length")
        if np.asarray(self.payloads).shape != (count, InformationSystem.CHANNELS):
            raise ValueError("direct-message payloads must contain one semantic vector per event")
        rows = np.asarray(self.receiver_rows)
        slots = np.asarray(self.slots)
        payloads = np.asarray(self.payloads)
        ages = np.asarray(self.ages)
        confidences = np.asarray(self.confidences)
        source_ids = np.asarray(self.source_ids)
        corruption = np.asarray(self.corruption)
        if (
            not np.issubdtype(rows.dtype, np.integer)
            or not np.issubdtype(slots.dtype, np.integer)
            or not np.issubdtype(payloads.dtype, np.floating)
            or not np.issubdtype(ages.dtype, np.integer)
            or not np.issubdtype(confidences.dtype, np.floating)
            or not np.issubdtype(source_ids.dtype, np.integer)
            or not np.issubdtype(corruption.dtype, np.integer)
        ):
            raise ValueError("direct-message plan arrays use incompatible dtypes")
        if count and (
            np.any(rows < 0)
            or np.any(rows >= self.row_count)
            or np.any(slots < 0)
            or np.any(slots >= self.capacity)
            or np.any(rows[1:] < rows[:-1])
            or np.any((rows[1:] == rows[:-1]) & (slots[1:] <= slots[:-1]))
            or np.any(~np.isfinite(payloads))
            or np.any(payloads < 0.0)
            or np.any(~np.isfinite(confidences))
            or np.any((confidences < 0.0) | (confidences > 1.0))
            or np.any(source_ids <= 0)
            or np.any((corruption != 0) & (corruption != 1))
        ):
            raise ValueError("direct-message events contain invalid canonical values")

    @classmethod
    def empty(cls, row_count: int, capacity: int) -> "DirectMessageObservationPlan":
        return cls(
            row_count=int(row_count),
            capacity=int(capacity),
            receiver_rows=np.empty(0, dtype=np.int32),
            slots=np.empty(0, dtype=np.int32),
            payloads=np.empty((0, InformationSystem.CHANNELS), dtype=np.float32),
            ages=np.empty(0, dtype=np.uint32),
            confidences=np.empty(0, dtype=np.float32),
            source_ids=np.empty(0, dtype=np.uint64),
            corruption=np.empty(0, dtype=np.uint8),
        )

    @property
    def size(self) -> int:
        return int(self.receiver_rows.size)

    @property
    def sparse_nbytes(self) -> int:
        return sum(
            int(np.asarray(value).nbytes)
            for value in (
                self.receiver_rows,
                self.slots,
                self.payloads,
                self.ages,
                self.confidences,
                self.source_ids,
                self.corruption,
            )
        )

    @property
    def semantic_transfer_nbytes(self) -> int:
        """Bytes needed by the current aggregate-only device policy."""
        return int(self.receiver_rows.nbytes + self.slots.nbytes + self.payloads.nbytes)

    @property
    def dense_nbytes(self) -> int:
        per_slot = (
            InformationSystem.CHANNELS * np.dtype(np.float32).itemsize
            + np.dtype(bool).itemsize
            + np.dtype(np.uint32).itemsize
            + np.dtype(np.float32).itemsize
            + np.dtype(np.uint64).itemsize
            + np.dtype(np.uint8).itemsize
        )
        return int(self.row_count * self.capacity * per_slot)

    def materialize(
        self,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Create the strict fixed-slot CPU observation on demand."""
        payload = np.zeros(
            (self.row_count, self.capacity, InformationSystem.CHANNELS), dtype=np.float32
        )
        mask = np.zeros((self.row_count, self.capacity), dtype=bool)
        age = np.zeros((self.row_count, self.capacity), dtype=np.uint32)
        confidence = np.zeros((self.row_count, self.capacity), dtype=np.float32)
        source = np.zeros((self.row_count, self.capacity), dtype=np.uint64)
        corruption = np.zeros((self.row_count, self.capacity), dtype=np.uint8)
        if self.size:
            key = (self.receiver_rows, self.slots)
            payload[key] = self.payloads
            mask[key] = True
            age[key] = self.ages
            confidence[key] = self.confidences
            source[key] = self.source_ids
            corruption[key] = self.corruption
        return payload, mask, age, confidence, source, corruption


class InformationSystem:
    """Three-channel field: resource, danger and social guidance."""

    CHANNELS = SIGNAL_CARRIER_WIDTH

    def __init__(self, cfg: SimulationConfig) -> None:
        self.cfg = cfg
        gx, gy = cfg.world.grid_x, cfg.world.grid_y
        self.field = np.zeros((self.CHANNELS, gy, gx), dtype=np.float32)
        self.source = np.zeros_like(self.field)
        self.age = np.zeros_like(self.field, dtype=np.uint16)
        self.pending_messages: list[PendingMessageBatch] = []

    def propagate(
        self,
        terrain: np.ndarray | None = None,
        signal_openness: np.ndarray | None = None,
    ) -> None:
        self.field = propagate_signal_field(
            self.field,
            self.source,
            decay=self.cfg.environment.signal_decay,
            diffusion=self.cfg.environment.signal_diffusion,
            schema=self.cfg.environment.signal_propagation_schema,
            terrain=terrain,
            terrain_resistance_fraction=(
                self.cfg.environment.signal_terrain_resistance_fraction
            ),
            signal_openness=signal_openness,
            medium_conductance_fraction=(
                self.cfg.environment.signal_medium_conductance_fraction
            ),
            xp=np,
        )
        active = self.field > 1e-6
        self.age = np.where(active, np.minimum(self.age.astype(np.uint32) + 1, 65535), 0).astype(np.uint16)
        self.source.fill(0.0)

    def emit(self, channel: int, cell_ids: np.ndarray, strengths: np.ndarray) -> None:
        if not 0 <= channel < self.CHANNELS:
            raise ValueError(f"invalid signal channel {channel}")
        cells = validate_cell_ids(cell_ids, self.cfg.world.grid_x * self.cfg.world.grid_y)
        values = np.asarray(strengths, dtype=np.float32)
        if values.ndim != 1 or values.shape[0] != cells.shape[0]:
            raise ValueError("strengths must contain one value per cell id")
        flat = self.source[channel].reshape(-1)
        flat += stable_segmented_sum(
            cells,
            values,
            self.cfg.world.grid_x * self.cfg.world.grid_y,
            dtype=np.float32,
        )

    def emit_plan(self, plan: SignalEmissionPlan) -> None:
        """Commit only the due channel batches in their declared order."""
        for batch in plan.batches:
            self.emit(batch.channel, batch.cell_ids, batch.strengths)

    def emit_direct(
        self,
        source_ids: np.ndarray,
        receiver_ids: np.ndarray,
        payloads: np.ndarray,
        confidences: np.ndarray,
        run_seed: int,
        tick: int,
        epistemic_packets: EpistemicPacketSidecarBatch | None = None,
    ) -> int:
        """Queue point-to-point messages with keyed source noise and delay.

        A signal emitted after observation cannot influence a decision in the
        same tick.  A configured zero delay consequently becomes available at
        the next observation boundary, while retaining a channel delay of zero
        in the event data.
        """
        packet_sidecar = (
            None
            if epistemic_packets is None
            else epistemic_packets.normalized(int(np.asarray(source_ids).size))
        )
        if self.cfg.information.direct_message_capacity <= 0 or source_ids.size == 0:
            return 0
        valid = (source_ids != 0) & (receiver_ids != 0) & (source_ids != receiver_ids)
        if not np.any(valid):
            return 0
        source_ids = np.asarray(source_ids[valid], dtype=np.uint64)
        receiver_ids = np.asarray(receiver_ids[valid], dtype=np.uint64)
        if packet_sidecar is not None:
            packet_sidecar = packet_sidecar.subset(valid)
        event_ids = _signal_event_ids(run_seed, tick, source_ids, receiver_ids)
        values = np.asarray(payloads[valid], dtype=np.float64).copy()
        confidence = np.clip(np.asarray(confidences[valid], dtype=np.float64), 0.0, 1.0)
        channel_ctx = RandomContext(run_seed, tick, phase=31, stream=Stream.SIGNAL_CHANNEL)
        for channel in range(self.CHANNELS):
            values[:, channel] += normal(
                channel_ctx,
                source_ids,
                0.0,
                self.cfg.information.source_noise,
                draw_index=100 + channel * 2,
            )
        values = np.maximum(values, 0.0)
        if self.cfg.information.max_signal_delay:
            delay_u = uniform01(channel_ctx, source_ids, draw_index=110)
            delays = np.floor(delay_u * (self.cfg.information.max_signal_delay + 1)).astype(np.int32)
        else:
            delays = np.zeros(source_ids.size, dtype=np.int32)

        # Bucket by receive tick once at emission.  Splitting a mixed-delay
        # batch during every later observation would repeatedly copy the same
        # message arrays until they become due.
        for delay in np.unique(delays):
            selected = delays == delay
            self.pending_messages.append(
                PendingMessageBatch(
                    event_ids=event_ids[selected],
                    source_ids=source_ids[selected],
                    receiver_ids=receiver_ids[selected],
                    payloads=values[selected],
                    confidences=confidence[selected],
                    emit_tick=tick,
                    receive_tick=tick + int(delay),
                    epistemic_packets=(
                        None if packet_sidecar is None else packet_sidecar.subset(selected)
                    ),
                )
            )
        return int(source_ids.size)

    def _receive_direct_events(
        self,
        active: np.ndarray,
        stable_ids: np.ndarray,
        sensor_quality: np.ndarray,
        run_seed: int,
        tick: int,
    ) -> ReceivedSignalEventBatch:
        """Consume due direct messages into a neutral physical event batch.

        This stage owns delivery timing, receiver resolution, detection,
        capacity arbitration and receiver noise.  It intentionally does not
        assign semantic channel meaning or apply the historical classification
        permutation; that remains a legacy adapter concern.
        """

        capacity = self.cfg.information.direct_message_capacity
        empty = ReceivedSignalEventBatch.empty(active.size, capacity, tick)
        if capacity == 0 or not self.pending_messages:
            return empty

        due: list[PendingMessageBatch] = []
        remaining: list[PendingMessageBatch] = []
        for batch in self.pending_messages:
            if batch.receive_tick <= tick:
                due.append(batch)
            else:
                remaining.append(batch)
        self.pending_messages = remaining
        if not due:
            return empty

        event_ids = np.concatenate([batch.event_ids for batch in due])
        source_ids = np.concatenate([batch.source_ids for batch in due])
        receiver_ids = np.concatenate([batch.receiver_ids for batch in due])
        emit_ticks = np.concatenate(
            [np.full(batch.source_ids.size, batch.emit_tick, dtype=np.int64) for batch in due]
        )
        scheduled_receive_ticks = np.concatenate(
            [np.full(batch.source_ids.size, batch.receive_tick, dtype=np.int64) for batch in due]
        )
        payloads = np.concatenate([batch.payloads for batch in due])
        confidences = np.concatenate([batch.confidences for batch in due])
        packet_sidecar = None
        if any(getattr(batch, "epistemic_packets", None) is not None for batch in due):
            packet_parts = [
                (
                    getattr(batch, "epistemic_packets", None)
                    or EpistemicPacketSidecarBatch.empty(int(batch.source_ids.size))
                ).normalized(int(batch.source_ids.size))
                for batch in due
            ]
            packet_sidecar = EpistemicPacketSidecarBatch(
                present=np.concatenate([part.present for part in packet_parts]),
                source_subject_ids=np.concatenate([part.source_subject_ids for part in packet_parts]),
                source_action_event_ids=np.concatenate([part.source_action_event_ids for part in packet_parts]),
                payload_q=np.concatenate([part.payload_q for part in packet_parts], axis=0),
            ).normalized(int(event_ids.size))
        # Preserve the historical attention ordering exactly.  Signal event
        # identity is metadata and must not become a new arbitration owner.
        order = np.lexsort((emit_ticks, source_ids, receiver_ids))
        event_ids = event_ids[order]
        source_ids = source_ids[order]
        receiver_ids = receiver_ids[order]
        emit_ticks = emit_ticks[order]
        scheduled_receive_ticks = scheduled_receive_ticks[order]
        payloads = payloads[order]
        confidences = confidences[order]
        if packet_sidecar is not None:
            packet_sidecar = packet_sidecar.subset(order)

        active_ids = stable_ids[active].astype(np.uint64, copy=False)
        id_order = np.argsort(active_ids, kind="stable")
        sorted_ids = active_ids[id_order]
        location = np.searchsorted(sorted_ids, receiver_ids)
        in_range = location < sorted_ids.size
        safe_location = np.where(in_range, location, 0)
        valid = in_range & (sorted_ids[safe_location] == receiver_ids)
        if not np.any(valid):
            return empty

        rows = id_order[safe_location[valid]].astype(np.int32, copy=False)
        event_ids = event_ids[valid]
        source_ids = source_ids[valid]
        receiver_ids = receiver_ids[valid]
        emit_ticks = emit_ticks[valid]
        scheduled_receive_ticks = scheduled_receive_ticks[valid]
        payloads = payloads[valid]
        confidences = confidences[valid]
        if packet_sidecar is not None:
            packet_sidecar = packet_sidecar.subset(valid)
        quality = np.clip(sensor_quality[active[rows]], 0.05, 2.0).astype(np.float64)
        decode_ctx = RandomContext(run_seed, tick, phase=43, stream=Stream.SIGNAL_DECODING)

        strength = payloads.mean(axis=1)
        strength = strength / (1.0 + strength)
        detected = bernoulli(
            decode_ctx,
            receiver_ids,
            np.clip(
                (1.0 - self.cfg.information.channel_loss)
                * quality
                * (0.2 + 0.8 * strength),
                0.0,
                1.0,
            ),
            draw_index=source_ids & np.uint64(0x7FFFFFFF),
        )

        group_start = np.empty(receiver_ids.size, dtype=bool)
        group_start[0] = True
        group_start[1:] = receiver_ids[1:] != receiver_ids[:-1]
        cumulative = np.cumsum(detected, dtype=np.int32)
        group_base = np.where(group_start, cumulative - detected.astype(np.int32), 0)
        group_base = np.maximum.accumulate(group_base)
        slots = cumulative - group_base - 1
        accepted = detected & (slots < capacity)
        if not np.any(accepted):
            return empty

        rows = rows[accepted]
        slots = slots[accepted].astype(np.int32, copy=False)
        event_ids = event_ids[accepted]
        source_ids = source_ids[accepted]
        receiver_ids = receiver_ids[accepted]
        emit_ticks = emit_ticks[accepted]
        scheduled_receive_ticks = scheduled_receive_ticks[accepted]
        payloads = payloads[accepted]
        confidences = confidences[accepted]
        if packet_sidecar is not None:
            packet_sidecar = packet_sidecar.subset(accepted)
        quality = quality[accepted]

        carriers = payloads.copy()
        draw_base = (source_ids + np.uint64(1)) & np.uint64(0x7FFFFFFF)
        for channel in range(self.CHANNELS):
            carriers[:, channel] += normal(
                decode_ctx,
                receiver_ids,
                0.0,
                self.cfg.information.receiver_noise / quality,
                draw_index=(draw_base + np.uint64(channel * 17)) & np.uint64(0x7FFFFFFF),
            )
        carriers = np.maximum(carriers, 0.0).astype(np.float32)
        ages = np.maximum(tick - emit_ticks, 0).astype(np.uint32)
        reception_confidence = np.clip(
            confidences * quality / (1.0 + self.cfg.information.receiver_noise),
            0.0,
            1.0,
        ).astype(np.float32)

        canonical = np.argsort(rows, kind="stable")
        return ReceivedSignalEventBatch(
            schema=SIGNAL_RECEIVER_EVENT_SCHEMA,
            row_count=active.size,
            capacity=capacity,
            event_ids=event_ids[canonical].astype(np.uint64, copy=False),
            receiver_rows=rows[canonical].astype(np.int32, copy=False),
            receiver_ids=receiver_ids[canonical].astype(np.uint64, copy=False),
            slots=slots[canonical].astype(np.int32, copy=False),
            source_ids=source_ids[canonical].astype(np.uint64, copy=False),
            emit_ticks=emit_ticks[canonical].astype(np.int64, copy=False),
            scheduled_receive_ticks=scheduled_receive_ticks[canonical].astype(np.int64, copy=False),
            receive_tick=int(tick),
            carrier_values=carriers[canonical],
            ages=ages[canonical],
            transport_confidences=confidences[canonical].astype(np.float32, copy=False),
            reception_confidences=reception_confidence[canonical],
            receiver_quality=quality[canonical].astype(np.float32, copy=False),
            epistemic_packets=(
                None if packet_sidecar is None else packet_sidecar.subset(canonical)
            ),
        )

    def _legacy_direct_message_plan(
        self,
        events: ReceivedSignalEventBatch,
        run_seed: int,
        tick: int,
    ) -> DirectMessageObservationPlan:
        """Adapt neutral receiver events to the historical three-channel plan."""

        empty = DirectMessageObservationPlan.empty(events.row_count, events.capacity)
        if not events.size:
            return empty
        decoded = events.carrier_values.copy()
        decode_ctx = RandomContext(run_seed, tick, phase=43, stream=Stream.SIGNAL_DECODING)
        mistaken = bernoulli(
            decode_ctx,
            events.receiver_ids,
            np.clip(
                self.cfg.information.classification_error
                / events.receiver_quality.astype(np.float64),
                0.0,
                1.0,
            ),
            draw_index=(events.source_ids + np.uint64(71)) & np.uint64(0x7FFFFFFF),
        )
        if np.any(mistaken):
            shift = 1 + (events.source_ids[mistaken] % np.uint64(self.CHANNELS - 1)).astype(np.int32)
            columns = (np.arange(self.CHANNELS)[None, :] - shift[:, None]) % self.CHANNELS
            decoded[mistaken] = np.take_along_axis(decoded[mistaken], columns, axis=1)
        return DirectMessageObservationPlan(
            row_count=events.row_count,
            capacity=events.capacity,
            receiver_rows=events.receiver_rows,
            slots=events.slots,
            payloads=decoded.astype(np.float32, copy=False),
            ages=events.ages,
            confidences=events.reception_confidences,
            source_ids=events.source_ids,
            corruption=mistaken.astype(np.uint8),
        )

    def _role_neutral_direct_message_plan(
        self,
        events: ReceivedSignalEventBatch,
    ) -> DirectMessageObservationPlan:
        """Materialize neutral carrier slots without legacy semantic rotation."""

        if not events.size:
            return DirectMessageObservationPlan.empty(events.row_count, events.capacity)
        return DirectMessageObservationPlan(
            row_count=events.row_count,
            capacity=events.capacity,
            receiver_rows=events.receiver_rows,
            slots=events.slots,
            payloads=events.carrier_values.astype(np.float32, copy=False),
            ages=events.ages,
            confidences=events.reception_confidences,
            source_ids=events.source_ids,
            corruption=np.zeros(events.size, dtype=np.uint8),
        )

    def _receive_direct_plan(
        self,
        active: np.ndarray,
        stable_ids: np.ndarray,
        sensor_quality: np.ndarray,
        run_seed: int,
        tick: int,
    ) -> DirectMessageObservationPlan:
        """Backward-compatible legacy plan built from neutral receiver events."""
        events = self._receive_direct_events(
            active, stable_ids, sensor_quality, run_seed, tick
        )
        return self._legacy_direct_message_plan(events, run_seed, tick)

    def _receive_direct(
        self,
        active: np.ndarray,
        stable_ids: np.ndarray,
        sensor_quality: np.ndarray,
        run_seed: int,
        tick: int,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Backward-compatible fixed observation materializer."""
        return self._receive_direct_plan(
            active, stable_ids, sensor_quality, run_seed, tick
        ).materialize()

    def observe(
        self,
        active: np.ndarray,
        stable_ids: np.ndarray,
        cell_ids: np.ndarray,
        partners: np.ndarray,
        energy: np.ndarray,
        group_id: np.ndarray,
        sensor_quality: np.ndarray,
        run_seed: int,
        tick: int,
    ) -> InformationObservation:
        ids = stable_ids[active]
        raw = self.field.reshape(self.CHANNELS, -1)[:, cell_ids].T.astype(np.float64)
        raw_age = self.age.reshape(self.CHANNELS, -1)[:, cell_ids].T.astype(np.float32)
        quality = np.clip(sensor_quality[active], 0.05, 2.0)
        received_signal_events = self._receive_direct_events(
            active, stable_ids, sensor_quality, run_seed, tick
        )
        (
            messages,
            message_mask,
            message_age,
            message_confidence,
            message_source_id,
            message_corruption,
        ) = self._legacy_direct_message_plan(
            received_signal_events, run_seed, tick
        ).materialize()

        detect_ctx = RandomContext(run_seed, tick, phase=40, stream=Stream.SIGNAL_DETECTION)
        strength = raw / (1.0 + raw)
        detection_p = np.clip((1.0 - self.cfg.information.channel_loss) * quality[:, None] * (0.2 + 0.8 * strength), 0.0, 1.0)
        mask = np.empty_like(raw, dtype=bool)
        for channel in range(self.CHANNELS):
            mask[:, channel] = bernoulli(detect_ctx, ids, detection_p[:, channel], draw_index=channel)

        decode_ctx = RandomContext(run_seed, tick, phase=41, stream=Stream.SIGNAL_DECODING)
        noisy = raw.copy()
        for channel in range(self.CHANNELS):
            noise_scale = self.cfg.information.receiver_noise / quality
            noisy[:, channel] += normal(decode_ctx, ids, 0.0, noise_scale, draw_index=channel * 2)
        noisy = np.maximum(noisy, 0.0)

        # Classification mistakes rotate the three semantic channels.
        misclassified = bernoulli(
            decode_ctx,
            ids,
            self.cfg.information.classification_error / quality,
            draw_index=20,
        )
        if np.any(misclassified):
            shift = 1 + (uniform01(decode_ctx, ids, draw_index=21) * 2).astype(np.int32)
            rows = np.flatnonzero(misclassified)
            old = noisy[rows].copy()
            old_mask = mask[rows].copy()
            for row_pos, row in enumerate(rows):
                noisy[row] = np.roll(old[row_pos], int(shift[row]))
                mask[row] = np.roll(old_mask[row_pos], int(shift[row]))

        noisy = np.where(mask, noisy, 0.0)
        # Keep the decoded direct carrier summary explicit.  Archived/default
        # configurations fold it into the semantic resource/danger/social
        # summary exactly as before.  The role-neutral Subject-VM ingress keeps
        # the inherited policy summary field-only and routes direct carriers to
        # the existing signal-0/1/2 graph ports instead.
        role_neutral_ingress = (
            self.cfg.information.direct_message_ingress_schema
            == DIRECT_MESSAGE_INGRESS_SUBJECT_VM_ROLE_NEUTRAL_SCHEMA
        )
        direct_summary = np.zeros_like(noisy, dtype=np.float64)
        if role_neutral_ingress:
            neutral_plan = self._role_neutral_direct_message_plan(received_signal_events)
            neutral_messages, neutral_mask, *_ = neutral_plan.materialize()
            if neutral_messages.shape[1]:
                message_sum = (neutral_messages * neutral_mask[:, :, None]).sum(axis=1)
                message_count = np.maximum(neutral_mask.sum(axis=1, keepdims=True), 1)
                direct_summary = message_sum / message_count
            subject_vm_signals = direct_summary.astype(np.float32)
        else:
            if messages.shape[1]:
                message_sum = (messages * message_mask[:, :, None]).sum(axis=1)
                message_count = np.maximum(message_mask.sum(axis=1, keepdims=True), 1)
                direct_summary = message_sum / message_count
            noisy += direct_summary
            subject_vm_signals = None
        noisy = noisy.astype(np.float32)

        partner_mask = partners >= 0
        safe_partners = np.where(partner_mask, partners, 0)
        actual_partner_energy = energy[safe_partners]
        partner_detect_ctx = RandomContext(run_seed, tick, phase=42, stream=Stream.SIGNAL_CHANNEL)
        for draw in range(partners.shape[1]):
            received = bernoulli(
                partner_detect_ctx,
                ids,
                np.clip((1.0 - self.cfg.information.channel_loss) * quality, 0.0, 1.0),
                draw_index=draw,
            )
            partner_mask[:, draw] &= received
        partner_noise = np.zeros_like(actual_partner_energy, dtype=np.float64)
        for draw in range(partners.shape[1]):
            partner_noise[:, draw] = normal(
                decode_ctx,
                ids,
                0.0,
                self.cfg.information.receiver_noise / quality,
                draw_index=40 + draw * 2,
            )
        perceived_energy = np.maximum(actual_partner_energy + partner_noise, 0.0)
        perceived_energy = np.where(partner_mask, perceived_energy, 0.0).astype(np.float32)
        partner_entity_id = np.where(
            partner_mask, stable_ids[safe_partners], np.uint64(0)
        ).astype(np.uint64, copy=False)
        own_groups = group_id[active, None]
        partner_groups = group_id[safe_partners]
        group_match = (own_groups != 0) & (own_groups == partner_groups) & partner_mask

        partner_missing = (
            1.0 - partner_mask.mean(axis=1)
            if partner_mask.shape[1]
            else np.ones(active.size, dtype=np.float32)
        )
        uncertainty = np.stack(
            [
                1.0 - mask.mean(axis=1),
                np.full(active.size, self.cfg.information.receiver_noise, dtype=np.float32),
                partner_missing,
            ],
            axis=1,
        ).astype(np.float32)
        return InformationObservation(
            signals=noisy,
            signal_mask=mask,
            signal_age=raw_age,
            messages=messages,
            message_mask=message_mask,
            message_age=message_age,
            message_confidence=message_confidence,
            message_source_id=message_source_id,
            message_corruption=message_corruption,
            partner_energy=perceived_energy,
            partner_group_match=group_match.astype(np.float32),
            partner_mask=partner_mask,
            uncertainty=uncertainty,
            subject_vm_signals=subject_vm_signals,
            received_signal_events=received_signal_events,
            partner_entity_id=partner_entity_id,
        )
