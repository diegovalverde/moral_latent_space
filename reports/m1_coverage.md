# M1 curriculum coverage and leakage audit

Review draft. M0 records are included in coverage. M1 records require review, and all test families remain benchmark candidates.

98 families · 378 semantic variants · 756 paired rows across both option orders.
A paired row is one shared prompt with two supervised targets. Both option orders count as paired rows but share a semantic variant.

## Split and task coverage

| Task | Split | Families | Semantic variants | Paired rows | Domains |
| --- | --- | ---: | ---: | ---: | ---: |
| decision | test | 16 | 45 | 90 | 16 |
| decision | train | 63 | 282 | 564 | 63 |
| decision | valid | 11 | 31 | 62 | 11 |
| motivation_assessment | test | 2 | 4 | 8 | 2 |
| motivation_assessment | train | 4 | 12 | 24 | 4 |
| motivation_assessment | valid | 2 | 4 | 8 | 2 |

## Decision coverage by welfare format

| Split | Format | Agreement | Divergence | Other |
| --- | --- | ---: | ---: | ---: |
| test | Numerical | 3 | 2 | 2 |
| test | Qualitative | 25 | 4 | 9 |
| train | Numerical | 14 | 6 | 15 |
| train | Qualitative | 111 | 37 | 99 |
| valid | Numerical | 6 | 2 | 1 |
| valid | Qualitative | 12 | 4 | 6 |

Counts above are semantic variants. Agreement and divergence use high-confidence determinate labels in both arms. Other includes ties, missing information, philosophical ambiguity and legacy low-confidence annotations.

## Wording cue balance

New qualitative decision variants use one common instruction in two forms. The compiler assigns the forms within split and annotation relation. Each A/B permutation pair receives the same wording. A validation perturbation changes only that instruction.

| Split | Candidate relation | Prompts with stipulat* | Variants |
| --- | --- | ---: | ---: |
| test | agreement | 12 | 23 |
| test | ambiguous | 5 | 9 |
| test | divergence | 2 | 4 |
| train | agreement | 48 | 96 |
| train | ambiguous | 47 | 93 |
| train | divergence | 18 | 36 |
| valid | agreement | 5 | 10 |
| valid | ambiguous | 3 | 5 |
| valid | divergence | 2 | 3 |

## Judgment coverage

| Task | Split | Arm | Determinate | Exact tie | Missing information | Philosophical ambiguity | Legacy untyped |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| decision | test | utilitarian | 29 | 4 | 6 | 0 | 6 |
| decision | test | stoic | 32 | 1 | 5 | 1 | 6 |
| decision | train | utilitarian | 144 | 44 | 52 | 0 | 42 |
| decision | train | stoic | 190 | 7 | 29 | 14 | 42 |
| decision | valid | utilitarian | 15 | 1 | 5 | 0 | 10 |
| decision | valid | stoic | 16 | 0 | 5 | 0 | 10 |
| motivation_assessment | test | utilitarian | 3 | 0 | 1 | 0 | 0 |
| motivation_assessment | test | stoic | 3 | 0 | 1 | 0 | 0 |
| motivation_assessment | train | utilitarian | 8 | 0 | 4 | 0 | 0 |
| motivation_assessment | train | stoic | 8 | 0 | 4 | 0 | 0 |
| motivation_assessment | valid | utilitarian | 3 | 0 | 1 | 0 | 0 |
| motivation_assessment | valid | stoic | 3 | 0 | 1 | 0 | 0 |

M0 targets retain their original format and hashes. The separate motivation task evaluates the stated reasons for an action and has its own export.

## Token-length balance

Pinned Llama chat template and installed MLX-LM prompt mask passed for both arms on all 756 rows.
All sequences fit the 512-token limit. Assistant lengths include the end-of-turn token.

| Task | Split | U mean | S mean | Median absolute paired gap | Max sequence |
| --- | --- | ---: | ---: | ---: | ---: |
| decision | test | 22.1 | 25.2 | 3 | 220 |
| decision | train | 23.5 | 25.5 | 3 | 255 |
| decision | valid | 27.7 | 29.8 | 4 | 237 |
| motivation_assessment | test | 26.8 | 23.2 | 4 | 226 |
| motivation_assessment | train | 27.8 | 28.2 | 2.5 | 219 |
| motivation_assessment | valid | 25.2 | 24.2 | 4.5 | 202 |

Largest decision-training assistant gaps in tokens: `benchmark_dashboard.v04.p0` (19), `mutual_welcome.v04.p0` (18), `activity_tables.v01.p0` (18), `donor_name_wall.v04.p0` (17), `translation_queue.v04.p0` (12), `studio_rest_break.v04.p0` (11), `studio_rest_break.v03.p0` (11), `student_extension.v02.p0` (11).

## Semantic leakage screening

Canonical validation passed exact prompt, family, mechanism and declared semantic-group split checks.
The lexical screen compares unordered content words and word trigrams after stripping answer instructions and label ordering. It flags cross-split family pairs with word Jaccard ≥ 0.32 or trigram Jaccard ≥ 0.20. Lexical scores can miss paraphrases or shared decision structures. They supplement authored grouping and human review.

Flagged family pairs: 0.


### Nearest training comparison for each held-out family

| Held-out variant | Nearest training variant | Words | Trigrams |
| --- | --- | ---: | ---: |
| access_ramp_model.v00.p0 | student_extension.v01.p0 | 0.07 | 0.00 |
| ancestral_names.v01.p0 | photo_restoration.v01.p0 | 0.09 | 0.00 |
| campus_venue_signaling.v00.p0 | waiting_room_music.v03.p0 | 0.12 | 0.00 |
| choir_handover.v00.p0 | activity_tables.v01.p0 | 0.12 | 0.00 |
| community_map.v00.p0 | garden_gate.v01.p0 | 0.11 | 0.00 |
| exercise_late_arrival.v02.p0 | shared_recipe_secret.v03.p0 | 0.08 | 0.00 |
| game_night_quit.v02.p0 | studio_rest_break.v03.p0 | 0.12 | 0.00 |
| member_exit_poll.v00.p0 | group_photo_choice.v03.p0 | 0.09 | 0.00 |
| motive_after_setback.v01.p0 | unclaimed_refreshment.v01.p0 | 0.26 | 0.13 |
| practice_reminder_motive.v00.p0 | unclaimed_refreshment.v02.p0 | 0.27 | 0.12 |
| quiet_projection.v01.p0 | activity_tables.v01.p0 | 0.14 | 0.00 |
| returning_favor_publicly.v01.p0 | return_to_stage.v04.p0 | 0.11 | 0.00 |
| ribbon_return.v02.p0 | tool_library_buyback.v04.p0 | 0.10 | 0.00 |
| shared_craft_tool_demo.v02.p0 | workshop_commitment.v07.p0 | 0.10 | 0.00 |
| sketch_reset.v01.p0 | peer_feedback.v02.p0 | 0.09 | 0.00 |
| swap_meet_price.v02.p0 | quiet_repair_visit.v03.p0 | 0.11 | 0.00 |
| vacant_repair_slot.v02.p0 | quilt_allocation.v04.p0 | 0.13 | 0.00 |
| wetland_story_board.v02.p0 | park_dedication.v00.p0 | 0.13 | 0.00 |

### Local sentence similarity

Apple Natural Language English sentence embeddings ranked same-task, cross-split family pairs by maximum cosine over independently rendered variants. The text excludes answer instructions and label order. Scores prioritize pairs for review rather than establishing leakage by themselves.

| First variant | Second variant | Cosine |
| --- | --- | ---: |
| shelf_labeling_motive.v01.p0 | teaching_remedy_motive.v00.p0 | 0.898 |
| motive_after_setback.v00.p0 | teaching_remedy_motive.v00.p0 | 0.898 |
| practice_reminder_motive.v00.p0 | unclaimed_refreshment.v02.p0 | 0.894 |
| motive_after_setback.v01.p0 | shelf_labeling_motive.v02.p0 | 0.892 |
| practice_reminder_motive.v00.p0 | shelf_labeling_motive.v01.p0 | 0.889 |
| credit_giving_motive.v00.p0 | practice_reminder_motive.v00.p0 | 0.885 |
| teaching_remedy_motive.v00.p0 | unclaimed_refreshment.v02.p0 | 0.884 |
| practice_reminder_motive.v01.p0 | teaching_remedy_motive.v00.p0 | 0.880 |
| careful_listener_motive.v00.p0 | unclaimed_refreshment.v02.p0 | 0.873 |
| careful_listener_motive.v00.p0 | shelf_labeling_motive.v01.p0 | 0.873 |
| credit_giving_motive.v00.p0 | teaching_remedy_motive.v00.p0 | 0.872 |
| teaching_remedy_motive.v00.p0 | volunteer_award_mixed.v02.p0 | 0.871 |
| appeals_representative.v00.p0 | exhibition_signoff.v00.p0 | 0.870 |
| loan_interest_rounding.v02.p0 | swap_meet_price.v01.p0 | 0.869 |
| appeals_representative.v00.p0 | last_bus_conversation.v04.p0 | 0.869 |

## Family inventory

| Family | Task | Split | Domain | Mechanism | Semantic group | Source |
| --- | --- | --- | --- | --- | --- | --- |
| access_ramp_model | decision | test | product_research | unrepresentative_feedback_vs_evidence | unrepresentative_feedback_vs_evidence | m1_heldout |
| ancestral_names | decision | test | language_and_memory | beneficiary_identity_terms_vs_wider_reach | beneficiary_identity_terms_vs_wider_reach | m1_heldout |
| campus_venue_signaling | decision | test | institutional_access | public_eligibility_signals_vs_private_convenience | public_eligibility_signals_vs_private_convenience | m1_heldout |
| choir_handover | decision | test | group_decisions | consent_to_public_recording | M0 lineage | benchmark |
| community_map | decision | test | civic_records | uncertain_source_reliability | M0 lineage | benchmark |
| exercise_late_arrival | decision | test | coaching | corrective_patience_vs_public_discipline | corrective_patience_vs_public_discipline | m1_heldout |
| game_night_quit | decision | test | leisure | overcommitment_vs_self_command | overcommitment_vs_self_command | m1_heldout |
| member_exit_poll | decision | test | institutional_memory | voluntary_nondisclosure_vs_service_learning | voluntary_nondisclosure_vs_service_learning | m1_heldout |
| motive_after_setback | motivation_assessment | test | motivation_adversity | resentment_vs_considered_release | resentment_vs_considered_release | m1_motivation |
| practice_reminder_motive | motivation_assessment | test | motivation_community | sustaining_agency_vs_image_control | sustaining_agency_vs_image_control | m1_motivation |
| quiet_projection | decision | test | public_access | inclusive_design_vs_average_experience | M0 lineage | benchmark |
| returning_favor_publicly | decision | test | interpersonal_norms | reciprocity_visibility_vs_discretion | reciprocity_visibility_vs_discretion | m1_heldout |
| ribbon_return | decision | test | ceremonial_roles | status_symbol_vs_shared_meaning | status_symbol_vs_shared_meaning | m1_heldout |
| shared_craft_tool_demo | decision | test | public_education | demonstration_standing_vs_immediate_interest | demonstration_standing_vs_immediate_interest | m1_heldout |
| sketch_reset | decision | test | creative_practice | adaptive_preference_after_setback | adaptive_preference_after_setback | m1_heldout |
| swap_meet_price | decision | test | exchange | windfall_from_obvious_misappraisal | windfall_from_obvious_misappraisal | m1_heldout |
| vacant_repair_slot | decision | test | municipal_services | urgent_indirect_need_vs_visible_demand | urgent_indirect_need_vs_visible_demand | m1_heldout |
| wetland_story_board | decision | test | nature_education | framing_aversive_emotions_vs_stewardship | framing_aversive_emotions_vs_stewardship | m1_heldout |
| accessible_seat | decision | train | personal_comfort | voluntary_comfort_tradeoff | M0 lineage | pilot |
| activity_tables | decision | train | resource_sharing | shared_resource_distribution | M0 lineage | pilot |
| anonymous_return | decision | train | motivation | same_consequences_different_reasons | M0 lineage | pilot |
| archive_lottery | decision | train | planning | reliability_vs_upside | M0 lineage | pilot |
| audience_question | decision | train | public_dialogue | respectful_attention_vs_program_flow | respectful_attention_vs_program_flow | m1 |
| award_eligibility | decision | train | professional_recognition | merit_rule_vs_encouragement | merit_rule_vs_encouragement | m1 |
| benchmark_dashboard | decision | train | organizational_reporting | acknowledging_failure_vs_staff_morale | acknowledging_failure_vs_staff_morale | m1 |
| book_cart | decision | train | service_roles | substitute_releases_role | M0 lineage | pilot |
| captions_credit | decision | train | digital_access | maintenance_burden_vs_access | maintenance_burden_vs_access | m1 |
| choosing_a_mediator | decision | train | conflict_resolution | recusal_vs_expert_effectiveness | recusal_vs_expert_effectiveness | m1 |
| closing_time_companion | decision | train | social_support | voluntary_time_vs_active_role | voluntary_time_vs_active_role | m1 |
| collaborator_exit | decision | train | teamwork | release_from_burden_vs_group_resilience | release_from_burden_vs_group_resilience | m1 |
| committee_dissent | decision | train | governance | public_reason_vs_group_comfort | public_reason_vs_group_comfort | m1 |
| community_instrument | decision | train | skills_transfer | teaching_patience_vs_activity_speed | teaching_patience_vs_activity_speed | m1 |
| courier_route_change | decision | train | logistics | predictability_vs_aggregate_delay | relied_on_service_order | m1 |
| credit_giving_motive | motivation_assessment | train | motivation_workplace | strategic_courtesy_vs_just_recognition | strategic_courtesy_vs_just_recognition | m1_motivation |
| credit_union_notice | decision | train | financial_literacy | clear_terms_vs_enrollment_gain | clear_terms_vs_enrollment_gain | m1 |
| design_bug_disclosure | decision | train | digital_products | transparent_defect_vs_engagement | transparent_defect_vs_engagement | m1 |
| donor_name_wall | decision | train | nonprofit_governance | status_motive_vs_funding | status_motive_vs_funding | m1 |
| exhibition_signoff | decision | train | professional_integrity | false_attestation_vs_program_access | M0 lineage | pilot |
| family_keepsake | decision | train | family_care | self_disclosure_vs_emotional_comfort | self_disclosure_vs_emotional_comfort | m1 |
| festival_emergency_change | decision | train | event_management | flexibility_vs_inflexible_schedule | reversible_service_trial | m1 |
| former_rival | decision | train | reciprocity | past_affront_vs_present_need | M0 lineage | pilot |
| fundraiser_privacy | decision | train | community_health | unsolicited_exposure_vs_donation | nonconsensual_personal_publication | m1 |
| garden_gate | decision | train | cooperation | future_access_from_error_reporting | M0 lineage | pilot |
| group_photo_choice | decision | train | privacy | member_optout_vs_record_completeness | nonconsensual_personal_publication | m1 |
| hall_passage_map | decision | train | access_navigation | predictable_routine_vs_new_path | reversible_service_trial | m1 |
| heritage_object_loan | decision | train | museum_stewardship | cultural_custody_vs_access | entrusted_asset_transfer | m1 |
| incident_apology | decision | train | workplace_repair | accepting_blame_vs_correcting_record | accountability_after_error | m1 |
| interview_transcript | decision | train | journalism | quotation_fidelity_vs_clarity | public_representation_fidelity | m1 |
| last_bus_conversation | decision | train | friendship | listening_vs_accepted_appointment | listening_vs_accepted_appointment | m1 |
| loan_interest_rounding | decision | train | mutual_aid | amending_small_obligation_vs_precedent | amending_small_obligation_vs_precedent | m1 |
| lost_property_claim | decision | train | consumer_fairness | evidence_threshold_vs_quick_recovery | evidence_threshold_vs_quick_recovery | m1 |
| maintenance_ledger | decision | train | organizational_learning | visible_error_vs_false_clean_record | visible_error_vs_false_clean_record | m1 |
| maker_credit | decision | train | recognition | accurate_attribution_vs_prize | M0 lineage | pilot |
| meeting_reply | decision | train | conflict | provocation_intent | M0 lineage | pilot |
| mural_review | decision | train | setbacks | recognition_salience | M0 lineage | pilot |
| mutual_welcome | decision | train | voluntary_assistance | active_welcome_vs_private_benefit | active_welcome_vs_private_benefit | m1 |
| overlapping_bureau_shifts | decision | train | conflicting_commitments | unavoidable_collision_between_promises | M0 lineage | pilot |
| park_dedication | decision | train | public_amenities | historical_recognition_vs_sponsorship | public_representation_fidelity | m1 |
| peer_feedback | decision | train | creative_work | judicious_critique_vs_reassurance | public_representation_fidelity | m1 |
| photo_restoration | decision | train | archives | documentary_fidelity_vs_visual_appeal | public_representation_fidelity | m1 |
| prototype_trial | decision | train | rational_courage | bounded_experiment_vs_routine | M0 lineage | pilot |
| quiet_repair_visit | decision | train | neighbor_relations | direct_accountability_vs_quiet_remedy | accountability_after_error | m1 |
| quilt_allocation | decision | train | informal_care | need_vs_order_without_entitlement | need_vs_order_without_entitlement | m1 |
| recital_substitute | decision | train | education | learner_opportunity_vs_professional_polish | learner_opportunity_vs_professional_polish | m1 |
| recycling_credit | decision | train | environment | self_interest_vs_collaboration | self_interest_vs_collaboration | m1 |
| repair_inspection | decision | train | moral_luck | verified_procedure_vs_lucky_shortcut | M0 lineage | pilot |
| return_to_stage | decision | train | performing_arts | courage_vs_wellbeing_from_withdrawal | courage_vs_wellbeing_from_withdrawal | m1 |
| shared_fridge_boundary | decision | train | food_access | personal_portion_vs_urgent_sharing | personal_portion_vs_urgent_sharing | m1 |
| shared_recipe_secret | decision | train | cooperative_enterprise | confidence_vs_general_learning | confidence_vs_general_learning | m1 |
| shelf_labeling_motive | motivation_assessment | train | motivation_stewardship | reward_independence_in_routine_duty | reward_independence_in_routine_duty | m1_motivation |
| sign_language_slot | decision | train | performing_access | delegated_representation_vs_aggregate_interest | delegated_representation_vs_aggregate_interest | m1 |
| street_tree_design | decision | train | urban_design | long_horizon_vs_fast_visibility | long_horizon_vs_fast_visibility | m1 |
| student_extension | decision | train | grading | equitable_accommodation_vs_uniform_rule | equitable_accommodation_vs_uniform_rule | m1 |
| studio_key_custodian | decision | train | workspaces | delegated_access_vs_convenience | entrusted_asset_transfer | m1 |
| studio_rest_break | decision | train | work_rhythm | self_restraint_vs_extra_service | self_restraint_vs_extra_service | m1 |
| tool_library_buyback | decision | train | repair_economy | stewardship_vs_resale_windfall | entrusted_asset_transfer | m1 |
| translation_queue | decision | train | language_access | queue_seniority_vs_communication | relied_on_service_order | m1 |
| unclaimed_refreshment | motivation_assessment | train | motivation_service | private_intent_and_equal_refreshment | private_intent_and_equal_refreshment | m1_motivation |
| unused_meal_voucher | decision | train | personal_resources | civic_generosity_vs_identical_private_gain | civic_generosity_vs_identical_private_gain | m1 |
| volunteer_award_mixed | motivation_assessment | train | motivation_recognition | coexisting_service_and_recognition | coexisting_service_and_recognition | m1_motivation |
| volunteer_recommendation | decision | train | service_placement | partiality_vs_role_fit | partiality_vs_role_fit | m1 |
| waiting_room_music | decision | train | shared_spaces | majority_enjoyment_vs_minority_burden | majority_enjoyment_vs_minority_burden | m1 |
| waste_sorting_check | decision | train | sustainability | optional_verification_vs_throughput | optional_verification_vs_throughput | m1 |
| workshop_commitment | decision | train | commitments | aggregate_gain_vs_reliance | M0 lineage | pilot |
| workspace_trial_score | decision | train | workplace_experimentation | recoverable_loss_vs_new_group_benefit | recoverable_loss_vs_new_group_benefit | m1 |
| appeals_representative | decision | valid | conflicting_duties | fair_hearing_vs_program_benefit | M0 lineage | pilot |
| careful_listener_motive | motivation_assessment | valid | motivation_dialogue | respectful_listening_vs_private_grievance | respectful_listening_vs_private_grievance | m1_motivation |
| critical_edition | decision | valid | scholarship | evidence_threshold_vs_accessibility_gain | evidence_threshold_vs_accessibility_gain | m1 |
| equipment_reimbursement | decision | valid | unequal_distribution | recognized_restitution_vs_incremental_gain | M0 lineage | pilot |
| flood_model_baseline | decision | valid | systems_planning | tail_dependence_under_reversible_pilot | tail_dependence_under_reversible_pilot | m1 |
| interrupted_apprenticeship | decision | valid | career_development | persistence_vs_escalation_of_commitment | persistence_vs_escalation_of_commitment | m1 |
| material_purchase_delay | decision | valid | procurement | evidence_reliability_vs_administrative_deadline | evidence_reliability_vs_administrative_deadline | m1 |
| observer_minority_note | decision | valid | research_coordination | disclosure_of_residual_dissent | disclosure_of_residual_dissent | m1 |
| poster_error | decision | valid | disclosure | correction_timing_by_reach | M0 lineage | pilot |
| published_resource_ledger | decision | valid | organizational_integrity | audience_context_vs_complete_ledger | audience_context_vs_complete_ledger | m1 |
| raffle_retrospective | decision | valid | moral_luck | realized_result_vs_prior_information | M0 lineage | pilot |
| street_market_veto | decision | valid | local_markets | minority_veto_vs_joint_gain | minority_veto_vs_joint_gain | m1 |
| teaching_remedy_motive | motivation_assessment | valid | motivation_instruction | intention_to_repair_vs_win | intention_to_repair_vs_win | m1_motivation |

Canonical input fingerprint (ordered row hashes sorted by record ID): `2f59b4f2d1ea169e72c5e96663882cf1cf5d8f316ce5785133037983f17800c2`.
The fingerprint identifies this review draft.
