import D0Constant
import D0InvariantPair
import D0NoSector
import D0OldDelivery
import D0PhysicalLimit
import D0TwoSided
import D0OpenClock
import D0Endpoint
import D0FromContacts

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
