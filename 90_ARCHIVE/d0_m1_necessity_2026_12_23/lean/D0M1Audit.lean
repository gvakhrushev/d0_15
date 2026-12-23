import D0Constant
import D0InvariantPair
import D0NoSector
import D0OldDelivery
import D0PhysicalLimit
import D0TwoSided
import D0OpenClock
import D0Endpoint
import D0FromContacts
import D0PhiQuestion
import D0PhiReach
import D0PhiReceipt
import D0PhiToggle
import D0PhiDecision
import D0PhiCriterion
import D0PhiGoldenVerdict
import D0PhiReceiptOnly

#check D0.GRFinish.Family.sameFamily
#check D0.Physical.no_gradient
#check D0.Physical.constant_on_patch
#check D0.Physical.estimate_constant
#check D0.Physical.one_old_scalar
#check D0.Physical.repeated_refusal
#check D0.Physical.from_one_address
#check D0.FrameTest.invariant
#check D0.FrameTest.lower
#check D0.FrameTest.no_frame
#check D0.M1Test.generated_counterexamples
#check D0.M1Test.no_forcing
#check D0.M1Test.early_decoder
#check D0.M1Test.same_observable
#check D0.M1Test.keep_both
#check D0.M1Test.read_three
#check D0.M1Test.eight_successes
#check D0.GRFinish.Family.exact_admission
#check D0.GRFinish.Family.exact_work
#check D0.GRFinish.Family.between
#check D0.GRFinish.Family.exact_limits
#check D0.GRFinish.Family.all_admissions
#check D0.M1Test.exact_controls
#check D0.Physical.relays_iff
#check D0.Physical.one_layer
#check D0.Physical.exchange_plan
#check D0.Physical.actual_admission
#check D0.Physical.actual_endpoint
#check D0.Physical.restricted_execution
#check D0.Physical.physical_coverage
#check D0.Physical.relay_execution
#check D0.Physical.exchange_execution
#check D0.Resolution.all_contacts
#check D0.Resolution.single_contacts
#check D0.Resolution.sharp_history
#check D0.Resolution.bounded_history
#check D0.Resolution.sharp_raw
#check D0.Resolution.recurring_failure
#check D0.Resolution.assembled
#check D0.M1Test.both_checked
#check D0.M1Test.no_internal_sector
#check D0.M1Test.no_sector
#check D0.Delivery.obstruction
#check D0.Physical.admission
#check D0.Physical.first_and_second
#check D0.Physical.late_without_early
#check D0.Physical.early_without_late
#check D0.Physical.work
#check D0.Physical.eliminate
#check D0.Physical.compiled
#check D0.Physical.same_execution
#check D0.Physical.start_334
#check D0.Resolution.necessary_rate
#check D0.Resolution.no_recovery
#check D0.OpenClock.full_price
#check D0.OpenClock.change_needed
#check D0.OpenClock.opened_result

#print axioms D0.GRFinish.Family.sameFamily
#print axioms D0GRExecution.first_reading_iff
#print axioms D0.Foundation.VerificationCore.one_strategy_iff
#print axioms D0.Resolution.assembled
#print axioms D0.M1Test.contact_exact
#print axioms D0.M1Test.free_iff
#print axioms D0.M1Test.ticks_pos
#print axioms D0.M1Test.receipt_injective
#print axioms D0.M1Test.verified
#print axioms D0.M1Test.comparison_M1
#print axioms D0.M1Test.disjoint
#print axioms D0.M1Test.can_disagree
#print axioms D0.M1Test.profile_exact
#print axioms D0.M1Test.kernel
#print axioms D0.M1Test.distinguish
#print axioms D0.M1Test.newest_pos
#print axioms D0.M1Test.meter_exact
#print axioms D0.M1Test.gain_pos
#print axioms D0.M1Test.project_eval
#print axioms D0.M1Test.right
#print axioms D0.M1Test.contrast_off
#print axioms D0.M1Test.amount_eq
#print axioms D0.M1Test.defect_zero
#print axioms D0.M1Test.component_apply
#print axioms D0.M1Test.component_zero
#print axioms D0.M1Test.all_columns
#print axioms D0.M1Test.normalized
#print axioms D0.M1Test.mixed_ne
#print axioms D0.M1Test.solves_iff
#print axioms D0.M1Test.small_iff
#print axioms D0.M1Test.stationary_iff
#print axioms D0.M1Test.work_iff
#print axioms D0.M1Test.tests_iff
#print axioms D0.M1Test.possible_iff
#print axioms D0.M1Test.contact_eq
#print axioms D0.M1Test.required
#print axioms D0.M1Test.admission_iff
#print axioms D0.M1Test.price_iff
#print axioms D0.M1Test.forward
#print axioms D0.M1Test.backward
#print axioms D0.M1Test.limits_iff
#print axioms D0.M1Test.endpoint_iff
#print axioms D0.M1Test.nonvacuous
#print axioms D0.M1Test.positive_control
#print axioms D0.M1Test.without_admission
#print axioms D0.M1Test.without_work
#print axioms D0.M1Test.without_limits
#print axioms D0.M1Test.instrument_M1
#print axioms D0.M1Test.no_forcing
#print axioms D0.M1Test.prior_eq
#print axioms D0.M1Test.produced_M1
#print axioms D0.M1Test.internal
#print axioms D0.M1Test.catalogue_does_not_select
#print axioms D0.M1Test.paid_zero
#print axioms D0.M1Test.any_calibration_fails
#print axioms D0.M1Test.measured_failure
#print axioms D0.M1Test.blocked
#print axioms D0.M1Test.confirmed_error
#print axioms D0.M1Test.generated_counterexamples
#print axioms D0.M1Test.same_run
#print axioms D0.M1Test.early_decoder
#print axioms D0.M1Test.decoded
#print axioms D0.M1Test.read_three
#print axioms D0.M1Test.read_endpoint
#print axioms D0.M1Test.one_public_strategy
#print axioms D0.M1Test.drop_one
#print axioms D0.M1Test.length_range
#print axioms D0.M1Test.pulse_sum
#print axioms D0.M1Test.positive_response
#print axioms D0.M1Test.response_eq
#print axioms D0.M1Test.natural
#print axioms D0.M1Test.read_price
#print axioms D0.M1Test.same_observable
#print axioms D0.M1Test.keep_both
#print axioms D0.M1Test.port_twice
#print axioms D0.M1Test.first_port
#print axioms D0.M1Test.two_orders
#print axioms D0.M1Test.route_access
#print axioms D0.M1Test.route_stationary
#print axioms D0.M1Test.route_solved
#print axioms D0.M1Test.route_issued
#print axioms D0.M1Test.main_issued
#print axioms D0.M1Test.routed_success
#print axioms D0.M1Test.routed_admission
#print axioms D0.M1Test.routed_work
#print axioms D0.M1Test.routed_limits
#print axioms D0.M1Test.eight_successes
#print axioms D0.M1Test.no_converse
#print axioms D0.GRFinish.Family.source_from_right
#print axioms D0.GRFinish.Family.images
#print axioms D0.GRFinish.Family.exact_admission
#print axioms D0.GRFinish.Family.exact_work
#print axioms D0.Resolution.access
#print axioms D0.Resolution.gap
#print axioms D0.Resolution.disjoint_repetitions
#print axioms D0.Resolution.width_pos
#print axioms D0.Resolution.score_iff
#print axioms D0.Resolution.peak_iff
#print axioms D0.Resolution.cofinal_all
#print axioms D0.Resolution.stable_often
#print axioms D0.Resolution.refusal
#print axioms D0.Resolution.robust_iff
#print axioms D0.Resolution.bounded_leak
#print axioms D0.Resolution.sharp
#print axioms D0.Resolution.all_contacts
#print axioms D0.Resolution.tail
#print axioms D0.Resolution.single_sound
#print axioms D0.Resolution.single_recovery
#print axioms D0.Resolution.history_iff
#print axioms D0.Resolution.bounded_history
#print axioms D0.Resolution.sharp_history
#print axioms D0.Resolution.record_count
#print axioms D0.Resolution.old_price
#print axioms D0.Resolution.single_contacts
#print axioms D0.Resolution.raw_upper
#print axioms D0.Resolution.width_ge
#print axioms D0.Resolution.persistent
#print axioms D0.Resolution.recurring_failure
#print axioms D0.Resolution.sharp_raw
#print axioms D0.Resolution.historic_width
#print axioms D0.Resolution.uniform_start
#print axioms D0.Resolution.weak_limit
#print axioms D0.Resolution.counted_stationary
#print axioms D0.Resolution.limits_from_contacts
#print axioms D0.M1Test.both_read
#print axioms D0.M1Test.both_paid
#print axioms D0.M1Test.focus_bound
#print axioms D0.M1Test.uncompensated
#print axioms D0.M1Test.realized
#print axioms D0.M1Test.both_checked
#print axioms D0.M1Test.detected_everywhere
#print axioms D0.M1Test.no_sector
#print axioms D0.M1Test.no_internal_sector
#print axioms D0.Delivery.enough_iff
#print axioms D0.Delivery.collision
#print axioms D0.Delivery.same_questions
#print axioms D0.Delivery.exactly_when
#print axioms D0.Delivery.obstruction
#print axioms D0.Delivery.applied
#print axioms D0.Physical.selected
#print axioms D0.Physical.executable
#print axioms D0.Physical.schedule_invariant
#print axioms D0.Physical.admission
#print axioms D0.Physical.unchanged
#print axioms D0.Physical.menu_exact
#print axioms D0.Physical.first_iff
#print axioms D0.Physical.unit_mean
#print axioms D0.Physical.second_iff
#print axioms D0.Physical.saturated
#print axioms D0.Physical.first_and_second
#print axioms D0.Physical.late_without_early
#print axioms D0.Physical.early_without_late
#print axioms D0.Physical.window
#print axioms D0.Physical.weighted_le
#print axioms D0.Physical.weighted_diff
#print axioms D0.Physical.calibrated
#print axioms D0.Physical.magnitude
#print axioms D0.Physical.below_peak
#print axioms D0.Physical.panel_bound
#print axioms D0.Physical.panel_estimates
#print axioms D0.Physical.work
#print axioms D0.Physical.measured
#print axioms D0.Physical.vanishes
#print axioms D0.Physical.eliminate
#print axioms D0.Physical.limits
#print axioms D0.Physical.compiled
#print axioms D0.Physical.same_execution
#print axioms D0.Physical.usual_width
#print axioms D0.Physical.start_334
#print axioms D0.Resolution.second_bound
#print axioms D0.Resolution.upper_resolution
#print axioms D0.Resolution.necessary_rate
#print axioms D0.Resolution.no_recovery
#print axioms D0.OpenClock.adjoint
#print axioms D0.OpenClock.heat_trace
#print axioms D0.OpenClock.on_scene
#print axioms D0.OpenClock.conjugate
#print axioms D0.OpenClock.heat
#print axioms D0.OpenClock.loss
#print axioms D0.OpenClock.full_price
#print axioms D0.OpenClock.stable_mask
#print axioms D0.OpenClock.zero_at_stage
#print axioms D0.OpenClock.no_calibration
#print axioms D0.OpenClock.change_needed
#print axioms D0.OpenClock.opened_result
#print axioms D0.FrameTest.boost_pair
#print axioms D0.FrameTest.complementary
#print axioms D0.FrameTest.invariant
#print axioms D0.FrameTest.time_length
#print axioms D0.FrameTest.block_trace
#print axioms D0.FrameTest.time_block
#print axioms D0.FrameTest.temporal_formula
#print axioms D0.FrameTest.lower
#print axioms D0.FrameTest.rate
#print axioms D0.FrameTest.no_frame
#print axioms D0.M1Test.ports_work
#print axioms D0.M1Test.ports_pass
#print axioms D0.M1Test.ports_still
#print axioms D0.M1Test.ports_issue
#print axioms D0.M1Test.smallest
#print axioms D0.M1Test.largest
#print axioms D0.M1Test.coverage_iff
#print axioms D0.M1Test.exact_controls
#print axioms D0.GRFinish.Family.range_iff
#print axioms D0.GRFinish.Family.extremes
#print axioms D0.GRFinish.Family.between
#print axioms D0.GRFinish.Family.exact_limits
#print axioms D0.GRFinish.Family.all_admissions
#print axioms D0.Physical.provides
#print axioms D0.Physical.enough
#print axioms D0.Physical.actual_admission
#print axioms D0.Physical.physical_coverage
#print axioms D0.Physical.actual_endpoint
#print axioms D0.Physical.restricted_execution
#print axioms D0.Physical.relay_execution
#print axioms D0.Physical.exchange_execution
#print axioms D0.Physical.same_outside
#print axioms D0.Physical.remap
#print axioms D0.Physical.relays_iff
#print axioms D0.Physical.one_layer
#print axioms D0.Physical.exchange_plan
#print axioms D0.Physical.old_scale_zero
#print axioms D0.Physical.scale_row
#print axioms D0.Physical.estimate_constant
#print axioms D0.Physical.one_old_scalar
#print axioms D0.Physical.repeated_refusal
#print axioms D0.Physical.no_gradient
#print axioms D0.Physical.constant_on_patch
#print axioms D0.Physical.from_one_address

#check D0.PhiTest.separation_iff
#check D0.PhiTest.count_iff
#check D0.PhiTest.delta_shrinks
#check D0.PhiTest.single_rigid
#check D0.PhiTest.cross_natural
#check D0.PhiTest.joint_gap
#check D0.PhiTest.same_relay
#check D0.PhiTest.separates_moving
#check D0.PhiTest.paid_naturality
#check D0.PhiTest.detection_bill
#check D0.PhiTest.full_counterexample
#check D0.PhiTest.tracked_positive
#check D0.PhiTest.cut_iff
#check D0.PhiTest.allowance_iff
#check D0.PhiTest.scalar_iff
#check D0.PhiTest.reach_iff
#check D0.PhiTest.any_plan
#check D0.PhiTest.reach_scalar
#check D0.PhiTest.on_actual_grid
#check D0.PhiTest.changed_test
#check D0.PhiTest.relative_question
#check D0.PhiTest.trace_sum
#check D0.PhiTest.zero_enough
#check D0.PhiTest.pair_sum
#check D0.PhiTest.large_test
#check D0.PhiTest.finite_pressure
#check D0.PhiTest.reproducible
#check D0.PhiTest.agreement_execution
#check D0.PhiTest.exact_swap
#check D0.PhiTest.exchange_stationary
#check D0.PhiTest.one_exchange
#check D0.PhiTest.exchange_value
#check D0.PhiTest.tight
#check D0.PhiTest.extra_value
#check D0.PhiTest.from_old_subject
#check D0.PhiTest.registered_separates
#check D0.PhiTest.different_subjects
#check D0.PhiTest.registered_counterexample

#print axioms D0.Physical.supported_exchange
#print axioms D0.PhiTest.front_continuous
#print axioms D0.PhiTest.old
#print axioms D0.PhiTest.separation_iff
#print axioms D0.PhiTest.no_cap
#print axioms D0.PhiTest.comparison_is_not_separation
#print axioms D0.PhiTest.split
#print axioms D0.PhiTest.p_pos
#print axioms D0.PhiTest.p_bounds
#print axioms D0.PhiTest.mass_step
#print axioms D0.PhiTest.both_children
#print axioms D0.PhiTest.mass_bounds
#print axioms D0.PhiTest.mass_shrinks
#print axioms D0.PhiTest.delta_shrinks
#print axioms D0.PhiTest.limited
#print axioms D0.PhiTest.put_excess
#print axioms D0.PhiTest.put_both
#print axioms D0.PhiTest.in_place
#print axioms D0.PhiTest.cut_iff
#print axioms D0.PhiTest.back
#print axioms D0.PhiTest.finite_iff
#print axioms D0.PhiTest.bounded
#print axioms D0.PhiTest.counted
#print axioms D0.PhiTest.count_mono
#print axioms D0.PhiTest.count_iff
#print axioms D0.PhiTest.rounded
#print axioms D0.PhiTest.ratio_bounds
#print axioms D0.PhiTest.cylinder
#print axioms D0.PhiTest.between
#print axioms D0.PhiTest.rate_zero
#print axioms D0.PhiTest.eventual_start
#print axioms D0.PhiTest.steady
#print axioms D0.PhiTest.holds_zero
#print axioms D0.PhiTest.signed_split
#print axioms D0.PhiTest.inside_bound
#print axioms D0.PhiTest.weak_iff
#print axioms D0.PhiTest.share_nonneg
#print axioms D0.PhiTest.budget
#print axioms D0.PhiTest.narrow_iff
#print axioms D0.PhiTest.current_error
#print axioms D0.PhiTest.current_limit
#print axioms D0.PhiTest.scalar_iff
#print axioms D0.PhiTest.diff_abs
#print axioms D0.PhiTest.diff_ok
#print axioms D0.PhiTest.minimum_lower
#print axioms D0.PhiTest.out_bound
#print axioms D0.PhiTest.minimum_attained
#print axioms D0.PhiTest.allowance_iff
#print axioms D0.PhiTest.record_unchanged
#print axioms D0.PhiTest.origin_admission
#print axioms D0.PhiTest.issue_iff
#print axioms D0.PhiTest.stationary_from_bound
#print axioms D0.PhiTest.origin_execution
#print axioms D0.PhiTest.rates
#print axioms D0.PhiTest.phi_execution
#print axioms D0.PhiTest.unchanged_outside
#print axioms D0.PhiTest.usable
#print axioms D0.PhiTest.counted_share
#print axioms D0.PhiTest.enough_starts
#print axioms D0.PhiTest.room
#print axioms D0.PhiTest.selected_bounds
#print axioms D0.PhiTest.automatic_share
#print axioms D0.PhiTest.on_actual_grid
#print axioms D0.PhiTest.changes
#print axioms D0.PhiTest.at_last
#print axioms D0.PhiTest.constrained
#print axioms D0.PhiTest.pressure
#print axioms D0.PhiTest.reach_lower
#print axioms D0.PhiTest.reach_iff
#print axioms D0.PhiTest.reach_size
#print axioms D0.PhiTest.measured_reach
#print axioms D0.PhiTest.any_plan
#print axioms D0.PhiTest.reach_scalar
#print axioms D0.PhiTest.enc_lt
#print axioms D0.PhiTest.enc_inj
#print axioms D0.PhiTest.tag_bijective
#print axioms D0.PhiTest.read_all
#print axioms D0.PhiTest.tag_law
#print axioms D0.PhiTest.copies_positive
#print axioms D0.PhiTest.many
#print axioms D0.PhiTest.all_marks
#print axioms D0.PhiTest.native_numbers
#print axioms D0.PhiTest.unit_does_not_shrink
#print axioms D0.PhiTest.tiny_slots
#print axioms D0.PhiTest.single_rigid
#print axioms D0.PhiTest.one_register
#print axioms D0.PhiTest.cross_twice
#print axioms D0.PhiTest.cross_commutes
#print axioms D0.PhiTest.two_registers
#print axioms D0.PhiTest.cross_norm
#print axioms D0.PhiTest.cross_natural
#print axioms D0.PhiTest.membership
#print axioms D0.PhiTest.scatter_count
#print axioms D0.PhiTest.pair_correct
#print axioms D0.PhiTest.every_origin
#print axioms D0.PhiTest.clip_ones
#print axioms D0.PhiTest.old_seats
#print axioms D0.PhiTest.exact_axes
#print axioms D0.PhiTest.joint_gap
#print axioms D0.PhiTest.wide_room
#print axioms D0.PhiTest.sheet_counts
#print axioms D0.PhiTest.before_iff
#print axioms D0.PhiTest.ledger_eq
#print axioms D0.PhiTest.order_read
#print axioms D0.PhiTest.before_base
#print axioms D0.PhiTest.local_change
#print axioms D0.PhiTest.inside_card
#print axioms D0.PhiTest.local_answer
#print axioms D0.PhiTest.late_share
#print axioms D0.PhiTest.original_not_protected
#print axioms D0.PhiTest.actual_charge
#print axioms D0.PhiTest.same_density
#print axioms D0.PhiTest.full_bill
#print axioms D0.PhiTest.physical_agreement
#print axioms D0.PhiTest.actual_open
#print axioms D0.PhiTest.not_moving
#print axioms D0.PhiTest.still_open
#print axioms D0.PhiTest.tracked_positive
#print axioms D0.PhiTest.end_room
#print axioms D0.PhiTest.twice
#print axioms D0.PhiTest.extra_multiple
#print axioms D0.PhiTest.same_tag
#print axioms D0.PhiTest.early_eq
#print axioms D0.PhiTest.assigned
#print axioms D0.PhiTest.fixed_correct
#print axioms D0.PhiTest.same_relay
#print axioms D0.PhiTest.trace_injective
#print axioms D0.PhiTest.moving_name
#print axioms D0.PhiTest.separates_moving
#print axioms D0.PhiTest.valid
#print axioms D0.PhiTest.independent
#print axioms D0.PhiTest.can_differ
#print axioms D0.PhiTest.readings
#print axioms D0.PhiTest.full_counterexample
#print axioms D0.PhiTest.paid_naturality
#print axioms D0.PhiTest.all_pulses
#print axioms D0.PhiTest.detection_bill
#print axioms D0.PhiTest.options
#print axioms D0.PhiTest.attainable
#print axioms D0.PhiTest.positive_weight
#print axioms D0.PhiTest.actual_average
#print axioms D0.PhiTest.avg_const
#print axioms D0.PhiTest.unit_mass
#print axioms D0.PhiTest.avg_le
#print axioms D0.PhiTest.avg_add
#print axioms D0.PhiTest.avg_lower
#print axioms D0.PhiTest.tail_unit
#print axioms D0.PhiTest.tail_step
#print axioms D0.PhiTest.geometric_tail
#print axioms D0.PhiTest.escape
#print axioms D0.PhiTest.yes_bounds
#print axioms D0.PhiTest.zero_enough
#print axioms D0.PhiTest.pair_sum
#print axioms D0.PhiTest.identical_replays
#print axioms D0.PhiTest.all_answer
#print axioms D0.PhiTest.large_test
#print axioms D0.PhiTest.unanimous
#print axioms D0.PhiTest.earlier
#print axioms D0.PhiTest.assign_bijective
#print axioms D0.PhiTest.trace_sum
#print axioms D0.PhiTest.signed_snoc
#print axioms D0.PhiTest.actual_walk
#print axioms D0.PhiTest.inherited_mass
#print axioms D0.PhiTest.equal_preparation
#print axioms D0.PhiTest.neutral_pair
#print axioms D0.PhiTest.witnesses
#print axioms D0.PhiTest.swap_zero
#print axioms D0.PhiTest.plain_can
#print axioms D0.PhiTest.exact_swap
#print axioms D0.PhiTest.swap_lower
#print axioms D0.PhiTest.fixed_small
#print axioms D0.PhiTest.slow
#print axioms D0.PhiTest.unbounded_pairs
#print axioms D0.PhiTest.balance_pass
#print axioms D0.PhiTest.assay_iff
#print axioms D0.PhiTest.finite_pressure
#print axioms D0.PhiTest.peak_nonneg
#print axioms D0.PhiTest.peak_from_pressure
#print axioms D0.PhiTest.agreement_limit
#print axioms D0.PhiTest.reproducible
#print axioms D0.PhiTest.reads_every
#print axioms D0.PhiTest.compared_issued
#print axioms D0.PhiTest.compared_admission
#print axioms D0.PhiTest.pair_budget
#print axioms D0.PhiTest.afford
#print axioms D0.PhiTest.agreement_execution
#print axioms D0.PhiTest.start_agreement
#print axioms D0.PhiTest.undo
#print axioms D0.PhiTest.additive
#print axioms D0.PhiTest.continued
#print axioms D0.PhiTest.toggled
#print axioms D0.PhiTest.relative_question
#print axioms D0.PhiTest.changed_test
#print axioms D0.PhiTest.relabel_weight
#print axioms D0.PhiTest.spare
#print axioms D0.PhiTest.gold_decay
#print axioms D0.PhiTest.finite_swap
#print axioms D0.PhiTest.exchange_limit
#print axioms D0.PhiTest.exchange_stationary
#print axioms D0.PhiTest.one_exchange
#print axioms D0.PhiTest.contraction_lt
#print axioms D0.PhiTest.deficit
#print axioms D0.PhiTest.exact_tail
#print axioms D0.PhiTest.feedback_limit
#print axioms D0.PhiTest.fixed_limit
#print axioms D0.PhiTest.swap_upper
#print axioms D0.PhiTest.exchange_value
#print axioms D0.PhiTest.tight
#print axioms D0.PhiTest.band
#print axioms D0.PhiTest.value
#print axioms D0.PhiTest.extra_value
#print axioms D0.PhiTest.agreement_by_contradiction
#print axioms D0.PhiTest.from_old_subject
#print axioms D0.PhiTest.recoverable
#print axioms D0.PhiTest.register_ok
#print axioms D0.PhiTest.both_truthful
#print axioms D0.PhiTest.registered_separates
#print axioms D0.PhiTest.different_subjects
#print axioms D0.PhiTest.registered_counterexample

#check D0.PhiTest.subject_is_issue
#check D0.PhiTest.same_rule_iff
#check D0.PhiTest.pulse_iff
#check D0.PhiTest.one_pulse
#check D0.PhiTest.relative_limit
#check D0.PhiTest.persists_iff
#check D0.PhiTest.vanishing_branch
#check D0.PhiTest.signal_or_history
#check D0.PhiTest.unchanged_family
#check D0.PhiTest.resolution_iff
#check D0.PhiTest.old_cost_exact
#check D0.PhiTest.perfect_is_not_zero
#check D0.PhiTest.one_failed_address
#check D0.PhiTest.extension_obstruction
#check D0.PhiTest.no_information_rescue
#check D0.PhiTest.band_obstruction
#check D0.PhiTest.veto_iff
#check D0.PhiTest.any_closed_band
#check D0.PhiTest.calibrated_band
#check D0.PhiTest.recorded_price
#check D0.PhiTest.constant_resolution
#print axioms D0.PhiTest.subject_iff
#print axioms D0.PhiTest.rejection_le
#print axioms D0.PhiTest.subject_is_issue
#print axioms D0.PhiTest.refusal_unit
#print axioms D0.PhiTest.conflict_upper
#print axioms D0.PhiTest.rare_conflict
#print axioms D0.PhiTest.small_refusal
#print axioms D0.PhiTest.same_rule_iff
#print axioms D0.PhiTest.lift_energy
#print axioms D0.PhiTest.missed_energy
#print axioms D0.PhiTest.exact_projected
#print axioms D0.PhiTest.pulse_iff
#print axioms D0.PhiTest.refuse_le
#print axioms D0.PhiTest.kept_pulse
#print axioms D0.PhiTest.one_pulse
#print axioms D0.PhiTest.relative_limit
#print axioms D0.PhiTest.response_total
#print axioms D0.PhiTest.progress_sum
#print axioms D0.PhiTest.positive_history
#print axioms D0.PhiTest.persists_iff
#print axioms D0.PhiTest.no_positive_limit
#print axioms D0.PhiTest.vanishing_branch
#print axioms D0.PhiTest.keeps_iff
#print axioms D0.PhiTest.signal_or_history
#print axioms D0.PhiTest.old_samples
#print axioms D0.PhiTest.unchanged_family
#print axioms D0.PhiTest.stage_continuous
#print axioms D0.PhiTest.resolution_iff
#print axioms D0.PhiTest.observed_limit
#print axioms D0.PhiTest.old_cost_exact
#print axioms D0.PhiTest.exact_on_records
#print axioms D0.PhiTest.perfect_is_not_zero
#print axioms D0.PhiTest.still_decodes
#print axioms D0.PhiTest.compulsory_refusal
#print axioms D0.PhiTest.one_failed_address
#print axioms D0.PhiTest.extension_obstruction
#print axioms D0.PhiTest.old_failure
#print axioms D0.PhiTest.no_information_rescue
#print axioms D0.PhiTest.band_obstruction
#print axioms D0.PhiTest.veto_iff
#print axioms D0.PhiTest.any_closed_band
#print axioms D0.PhiTest.calibrated_band
#print axioms D0.PhiTest.recorded_price
#print axioms D0.PhiTest.constant_resolution

#check D0.PhiTest.true_width
#check D0.PhiTest.actual_resolution
#check D0.PhiTest.never_perfect
#check D0.PhiTest.every_return
#check D0.PhiTest.both_meters
#check D0.PhiTest.paper_kept
#check D0.PhiTest.same_registration
#check D0.PhiTest.whole_bill
#check D0.PhiTest.calibrated_meter
#check D0.PhiTest.exact_diameter
#check D0.PhiTest.exactly_stationary
#check D0.PhiTest.growing_failure
#check D0.PhiTest.exact_permission
#check D0.PhiTest.survives_if_bounded
#check D0.PhiTest.full_classification
#check D0.PhiTest.arb_late
#check D0.PhiTest.two_endpoints
#check D0.PhiTest.field_from_cuts
#check D0.PhiTest.field_test_iff
#check D0.PhiTest.field_image
#check D0.PhiTest.complete_band
#print axioms D0.PhiTest.digits_lt
#print axioms D0.PhiTest.digits_agree
#print axioms D0.PhiTest.width_exact
#print axioms D0.PhiTest.intervals
#print axioms D0.PhiTest.price_interval
#print axioms D0.PhiTest.true_width
#print axioms D0.PhiTest.ruler_grows
#print axioms D0.PhiTest.actual_resolution
#print axioms D0.PhiTest.lower_limit
#print axioms D0.PhiTest.all_zero
#print axioms D0.PhiTest.never_perfect
#print axioms D0.PhiTest.tick_count
#print axioms D0.PhiTest.between_counts
#print axioms D0.PhiTest.measured_sizes
#print axioms D0.PhiTest.interval_switch
#print axioms D0.PhiTest.every_return
#print axioms D0.PhiTest.every_possible
#print axioms D0.PhiTest.paper_kept
#print axioms D0.PhiTest.read_count
#print axioms D0.PhiTest.transaction_read
#print axioms D0.PhiTest.both_meters
#print axioms D0.PhiTest.digits_recover
#print axioms D0.PhiTest.same_registration
#print axioms D0.PhiTest.whole_bill
#print axioms D0.PhiTest.calibrated_meter
#print axioms D0.PhiTest.upper_limit
#print axioms D0.PhiTest.actual_gap
#print axioms D0.PhiTest.exact_diameter
#print axioms D0.PhiTest.converges
#print axioms D0.PhiTest.always_returns
#print axioms D0.PhiTest.always_charged
#print axioms D0.PhiTest.admitted
#print axioms D0.PhiTest.zero_equations
#print axioms D0.PhiTest.exactly_stationary
#print axioms D0.PhiTest.growing_failure
#print axioms D0.PhiTest.in_group
#print axioms D0.PhiTest.group_local
#print axioms D0.PhiTest.room_test
#print axioms D0.PhiTest.exact_permission
#print axioms D0.PhiTest.aperture_pos
#print axioms D0.PhiTest.need_small
#print axioms D0.PhiTest.can_stay
#print axioms D0.PhiTest.no_issue
#print axioms D0.PhiTest.zero_if_fine
#print axioms D0.PhiTest.survives_if_bounded
#print axioms D0.PhiTest.fine_iff_stationary
#print axioms D0.PhiTest.both_sizes
#print axioms D0.PhiTest.guarded_data
#print axioms D0.PhiTest.zero_from_source
#print axioms D0.PhiTest.guarded_limits
#print axioms D0.PhiTest.full_classification
#print axioms D0.PhiTest.arb_late
#print axioms D0.PhiTest.two_endpoints
#print axioms D0.PhiTest.along_work
#print axioms D0.PhiTest.along_observed
#print axioms D0.PhiTest.late_cuts
#print axioms D0.PhiTest.passed_iff
#print axioms D0.PhiTest.field_from_cuts
#print axioms D0.PhiTest.survives_on_tape
#print axioms D0.PhiTest.field_test_iff
#print axioms D0.PhiTest.field_image
#print axioms D0.PhiTest.complete_band

#check D0.PhiTest.gold_interval
#check D0.PhiTest.late_value
#check D0.PhiTest.stamp_front
#check D0.PhiTest.stamp_estimate
#check D0.PhiTest.stamped_limit
#check D0.PhiTest.golden_kept
#check D0.PhiTest.golden_charge
#check D0.PhiTest.golden_bill
#check D0.PhiTest.golden_calibration
#check D0.PhiTest.only_paid_record
#check D0.PhiTest.golden_separation
#check D0.PhiTest.true_gold_diameter
#check D0.PhiTest.golden_returns
#check D0.PhiTest.gold_stationary
#check D0.PhiTest.golden_permission
#check D0.PhiTest.gold_test_iff
#check D0.PhiTest.golden_classification
#check D0.PhiTest.stamp_test
#check D0.PhiTest.gold_only
#check D0.PhiTest.positive_cylinder
#check D0.PhiTest.nonzero_mass
#check D0.PhiTest.golden_failure
#print axioms D0.PhiTest.mass_live
#print axioms D0.PhiTest.gold_step
#print axioms D0.PhiTest.gold_nested
#print axioms D0.PhiTest.gold_unit
#print axioms D0.PhiTest.gold_interval
#print axioms D0.PhiTest.base_converges
#print axioms D0.PhiTest.top_converges
#print axioms D0.PhiTest.gold_front
#print axioms D0.PhiTest.gold_separate
#print axioms D0.PhiTest.plain_value
#print axioms D0.PhiTest.all_plain
#print axioms D0.PhiTest.late_value
#print axioms D0.PhiTest.stamp_lt
#print axioms D0.PhiTest.floor_estimate
#print axioms D0.PhiTest.cells_fit
#print axioms D0.PhiTest.stamp_front
#print axioms D0.PhiTest.stamp_estimate
#print axioms D0.PhiTest.stamped_limit
#print axioms D0.PhiTest.gold_diameter
#print axioms D0.PhiTest.pack_exact
#print axioms D0.PhiTest.input_count
#print axioms D0.PhiTest.input_exact
#print axioms D0.PhiTest.golden_kept
#print axioms D0.PhiTest.read_current
#print axioms D0.PhiTest.golden_charge
#print axioms D0.PhiTest.golden_bill
#print axioms D0.PhiTest.golden_calibration
#print axioms D0.PhiTest.golden_count
#print axioms D0.PhiTest.golden_seen
#print axioms D0.PhiTest.only_paid_record
#print axioms D0.PhiTest.golden_separation
#print axioms D0.PhiTest.true_gold_diameter
#print axioms D0.PhiTest.golden_returns
#print axioms D0.PhiTest.golden_admission
#print axioms D0.PhiTest.golden_work
#print axioms D0.PhiTest.gold_forward
#print axioms D0.PhiTest.gold_stationary
#print axioms D0.PhiTest.golden_permission
#print axioms D0.PhiTest.low_accepted
#print axioms D0.PhiTest.gold_test_iff
#print axioms D0.PhiTest.golden_classification
#print axioms D0.PhiTest.stamp_test
#print axioms D0.PhiTest.zero_address
#print axioms D0.PhiTest.gold_only
#print axioms D0.PhiTest.positive_cylinder
#print axioms D0.PhiTest.nonzero_reading
#print axioms D0.PhiTest.nonzero_mass
#print axioms D0.PhiTest.golden_failure

#check D0.PhiTest.tally_raw
#check D0.PhiTest.tally_iff
#check D0.PhiTest.tally_keeps
#check D0.PhiTest.written_exact
#check D0.PhiTest.charge_verifies
#check D0.PhiTest.independent_counts
#check D0.PhiTest.paid_words_failure
#print axioms D0.PhiTest.tally_raw
#print axioms D0.PhiTest.ordered_tally
#print axioms D0.PhiTest.tally_iff
#print axioms D0.PhiTest.tally_keeps
#print axioms D0.PhiTest.written_exact
#print axioms D0.PhiTest.single_injective
#print axioms D0.PhiTest.charge_verifies
#print axioms D0.PhiTest.independent_counts
#print axioms D0.PhiTest.paid_words_failure
