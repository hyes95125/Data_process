# synthetic_user_data_examples.md

## Purpose

This file is the fill-in template for requesting synthetic user data generation.

Use it to describe, for each target user:

- identity and baseline traits
- desired behavior pattern during the study window
- desired cough and survey trends
- desired questionnaire tendencies
- desired qualitative tone

This file is not the rulebook. The rulebook is:

- `synthetic_user_data_spec.md`

The field dictionary and valid raw questionnaire options are:

- `raw_form_to_processed_mapping.md`

The generator should read this file as the user-request layer.

---

## How To Fill This File

1. Copy the template block for each user you want to generate.
2. Fill only the fields you care about.
3. Leave unused fields blank or mark them as `infer`.
4. If you want a precise result, use exact values or ranges.
5. If you want a softer result, use descriptive targets like `moderate`, `slight decline`, or `cloud_dominant`.

Priority rule:

- exact values override ranges
- ranges override qualitative tendencies
- qualitative tendencies override default inference

---

## Global Request Block

Fill this once for the whole generation run.

```yaml
generation_request:
  date_window:
    start: 2025-09-01
    end: 2025-09-07
  target_files:
    - cough_table.csv
    - survey_table.csv
    - pretest.csv
    - posttest.csv
  preserve_existing_non_target_rows: true
  fixed_cough_counts: true
  fixed_survey_row_counts: false
  overwrite_mode: replace_target_rows
  notes:
    - ""
```

---

## Quick Reference: Common Descriptors

Use these when you do not want to provide exact numeric targets.

### Trend descriptors

- `stable`
- `slight_decline`
- `clear_decline`
- `slight_increase`
- `clear_increase`
- `front_loaded`
- `back_loaded`
- `early_peak_then_fatigue`
- `late_adoption`
- `intermittent`
- `weekend_heavier`

### Level descriptors

- `low`
- `low_to_moderate`
- `moderate`
- `moderate_to_high`
- `high`

### Mix descriptors

- `balanced`
- `solo_dominant`
- `friend_dominant`
- `cloud_dominant`
- `drum_dominant`
- `trio_dominant`
- `mixed_with_drum_bias`
- `mixed_with_trio_bias`

### Tone descriptors

- `practical`
- `reflective`
- `positive`
- `technical`
- `skeptical`
- `curious`
- `aesthetic`
- `neutral`

---

## Per-User Request Template

Copy this block once per user.

```yaml
user_request:
  user_id: user_1

  identity:
    email: ""
    name: ""
    age: ""
    gender: ""
    education: ""

  baseline_traits:
    persona_label: ""
    short_description: ""
    music_background_level: infer
    chronic_cough_status: infer
    cough_duration_level: infer
    cough_frequency_level: infer
    social_orientation: infer
    curiosity: infer
    control_desire: infer
    fatigue_tendency: infer
    reflectiveness: infer

  generation_scope:
    generate_cough_table: true
    generate_survey_table: true
    generate_pretest: true
    generate_posttest: true

  cough_targets:
    total_cough_count: infer
    daily_cough_trend: infer
    day_allocation_exact:
      "2025-09-01": ""
      "2025-09-02": ""
      "2025-09-03": ""
      "2025-09-04": ""
      "2025-09-05": ""
      "2025-09-06": ""
      "2025-09-07": ""
    time_of_day_pattern: infer
    notes:
      - ""

  survey_targets:
    total_rows_exact: ""
    total_rows_range: ""
    survey_day_pattern: infer
    source_mix:
      solo: ""
      friend: ""
      cloud: ""
      preferred_descriptor: infer
    mode_mix:
      co_create_drum: ""
      co_create_trio: ""
      preferred_descriptor: infer
    satisfaction_target:
      exact: ""
      range: ""
      tendency: infer
    perception_of_others_target:
      exact: ""
      range: ""
      tendency: infer
    sharing_tendency: infer
    free_text_tone: infer
    thought_tag_style: infer
    notes:
      - ""

  pretest_targets:
    raw_generation_mode: original_form_only
    music_background_option: infer
    chronic_cough_option: infer
    duration_option: infer
    frequency_option: infer
    distress_matrix_target:
      distress_sleep: ""
      distress_work: ""
      distress_noise_repulsion: ""
      distress_noise_perception: ""
      distress_social_anxiety_hold: ""
      distress_social_anxiety_avoid: ""
    other_distress:
      include: infer
      text_tone: infer
      severity: ""
    overall_pretest_profile: ""
    notes:
      - ""

  posttest_targets:
    raw_generation_mode: original_form_only
    symptom_change_profile: ""
    post_distress_target:
      sleep: ""
      work: ""
      noise_repulsion: ""
      noise_perception: ""
      anxiety_hold: ""
      anxiety_avoid: ""
      other_distress_severity: ""
    ux_target:
      social_presence: ""
      agency: ""
      curiosity: ""
      exploration: ""
      control_desire: ""
    qualitative_response_style:
      reflection_tone: infer
      gap_between_expectation_and_log: infer
      desired_feature_tone: infer
    notes:
      - ""

  cross_file_constraints:
    must_be_higher_than:
      - ""
    must_be_lower_than:
      - ""
    must_remain_consistent_with:
      - ""
    intentional_exceptions:
      - ""

  final_notes:
    - ""
```

---

## Compact Fill-In Version

Use this shorter version if you want to move quickly.

```yaml
user_request:
  email: ""
  persona_label: ""
  short_description: ""
  total_cough_count: ""
  daily_cough_trend: ""
  survey_rows: ""
  survey_day_pattern: ""
  source_mix: ""
  mode_mix: ""
  pretest_profile: ""
  posttest_profile: ""
  free_text_tone: ""
  special_constraints:
    - ""
```

---

## Example Filled User Request

This is only an example of how to describe a desired outcome. Replace it with your own requested user profile.

```yaml
user_request:
  user_id: user_example

  identity:
    email: example@gmail.com
    name: example
    age: 23
    gender: female
    education: bachelor

  baseline_traits:
    persona_label: Highly Engaged Positive Explorer
    short_description: Strong music background, social, curious, and willing to try multiple modes.
    music_background_level: high
    chronic_cough_status: yes
    cough_duration_level: long
    cough_frequency_level: moderate
    social_orientation: high
    curiosity: high
    control_desire: high
    fatigue_tendency: low
    reflectiveness: moderate

  cough_targets:
    total_cough_count: 48
    daily_cough_trend: slight_decline
    time_of_day_pattern: afternoon_and_evening_dominant

  survey_targets:
    total_rows_range: 16-18
    survey_day_pattern: active_all_week_with_slight_decline
    source_mix:
      solo: low
      friend: moderate
      cloud: high
      preferred_descriptor: cloud_dominant
    mode_mix:
      co_create_drum: moderate
      co_create_trio: high
      preferred_descriptor: mixed_with_trio_bias
    satisfaction_target:
      range: 4-5
      tendency: high
    perception_of_others_target:
      range: 4-5
      tendency: high
    sharing_tendency: high
    free_text_tone: curious
    thought_tag_style: positive_and_creative

  pretest_targets:
    music_background_option: high
    chronic_cough_option: yes
    duration_option: long_duration
    frequency_option: moderate_frequency
    distress_matrix_target:
      distress_sleep: 3
      distress_work: 3
      distress_noise_repulsion: 2-3
      distress_noise_perception: 2-3
      distress_social_anxiety_hold: 3
      distress_social_anxiety_avoid: 3
    other_distress:
      include: yes
      text_tone: practical
      severity: 3-4
    overall_pretest_profile: moderate baseline distress, relatively open to exploration

  posttest_targets:
    symptom_change_profile: moderate improvement overall, especially in noise perception
    post_distress_target:
      sleep: 2-3
      work: 2-3
      noise_repulsion: 1-2
      noise_perception: 1-2
      anxiety_hold: 2-3
      anxiety_avoid: 2-3
      other_distress_severity: 2-3
    ux_target:
      social_presence: 4-5
      agency: 4-5
      curiosity: 4-5
      exploration: 4-5
      control_desire: 4-5
    qualitative_response_style:
      reflection_tone: positive
      gap_between_expectation_and_log: small_but_noticeable
      desired_feature_tone: more_control_and_more_variation

  cross_file_constraints:
    must_be_higher_than:
      - User A on exploration
    must_be_lower_than: []
    must_remain_consistent_with:
      - strong music background
      - high cloud usage
    intentional_exceptions: []
```

---

## Suggested Writing Style For Your Requests

When filling the user blocks, prefer short direct statements like:

- `make this user active early, then fatigued later`
- `keep cough count high but survey participation moderate`
- `music background should be low, but curiosity should still be moderate`
- `posttest should show small improvement, not dramatic improvement`
- `free text should sound reflective rather than technical`

---

## Four Study Users: Editable Starting Blocks

These blocks are meant to be edited directly for the current four study users.

```yaml
user_request:
  Four Study Users: Editable Starting Blocks
  identity:
    email: yo_bro@gmail.com
    name: hh
    age: 24
    gender: male
    education: bachelor

  baseline_traits:
    persona_label: Stable but Conservative
    short_description: Low music background, practical, somewhat engaged, prefers simpler and more predictable interaction.
    music_background_level: low
    chronic_cough_status: yes
    cough_duration_level: long
    cough_frequency_level: low_to_moderate
    social_orientation: low
    curiosity: moderate
    control_desire: moderate
    fatigue_tendency: low
    reflectiveness: low_to_moderate

  generation_scope:
    generate_cough_table: true
    generate_survey_table: true
    generate_pretest: true
    generate_posttest: true

  cough_targets:
    total_cough_count: 26
    daily_cough_trend: slight_decline
    time_of_day_pattern: evening_dominant
    notes:
      - keep the week stable and not too dramatic

  survey_targets:
    total_rows_range: 10-12
    survey_day_pattern: slight_decline
    source_mix:
      solo: high
      friend: low
      cloud: low_to_moderate
      preferred_descriptor: solo_dominant
    mode_mix:
      co_create_drum: high
      co_create_trio: low
      preferred_descriptor: drum_dominant
    satisfaction_target:
      range: 3-4
      tendency: moderate
    perception_of_others_target:
      range: 2-3
      tendency: low_to_moderate
    sharing_tendency: low
    free_text_tone: practical
    thought_tag_style: simple_and_direct
    notes:
      - keep sharing occasional, not absent

  pretest_targets:
    raw_generation_mode: original_form_only
    music_background_option: low
    chronic_cough_option: yes
    duration_option: long_duration
    frequency_option: low_to_moderate
    distress_matrix_target:
      distress_sleep: 2-3
      distress_work: 2-3
      distress_noise_repulsion: 3-4
      distress_noise_perception: 3-4
      distress_social_anxiety_hold: 2-3
      distress_social_anxiety_avoid: 2-3
    overall_pretest_profile: stable moderate baseline burden, noise more salient than social distress

  posttest_targets:
    raw_generation_mode: original_form_only
    symptom_change_profile: small improvement overall
    post_distress_target:
      sleep: 2-3
      work: 2-3
      noise_repulsion: 2-3
      noise_perception: 2-3
      anxiety_hold: 2-3
      anxiety_avoid: 2-3
      other_distress_severity: 3-4
    ux_target:
      social_presence: 2-3
      agency: 3-4
      curiosity: 3
      exploration: 2-3
      control_desire: 3-4
    qualitative_response_style:
      reflection_tone: practical
      gap_between_expectation_and_log: small
      desired_feature_tone: simple_more_options

  cross_file_constraints:
    must_be_lower_than:
      - study_user_2 on exploration
      - study_user_4 on control desire
    must_remain_consistent_with:
      - low music background
      - mostly solo usage

  final_notes:
    - use this as the conservative baseline among the four users
```

```yaml
user_request:
  user_id: study_user_2

  identity:
    email: vivi0928.yhk@gmail.com
    name: vivi
    age: 22
    gender: female
    education: bachelor

  baseline_traits:
    persona_label: Highly Engaged Positive Explorer
    short_description: Strong music background, socially curious, active, and willing to try multiple interaction modes.
    music_background_level: high
    chronic_cough_status: yes
    cough_duration_level: mid_to_long
    cough_frequency_level: moderate
    social_orientation: high
    curiosity: high
    control_desire: high
    fatigue_tendency: low
    reflectiveness: moderate

  generation_scope:
    generate_cough_table: true
    generate_survey_table: true
    generate_pretest: true
    generate_posttest: true

  cough_targets:
    total_cough_count: 48
    daily_cough_trend: slight_decline
    time_of_day_pattern: afternoon_and_evening_dominant
    notes:
      - keep active throughout the week

  survey_targets:
    total_rows_range: 16-18
    survey_day_pattern: active_all_week_with_slight_decline
    source_mix:
      solo: low
      friend: moderate
      cloud: high
      preferred_descriptor: cloud_dominant
    mode_mix:
      co_create_drum: moderate
      co_create_trio: high
      preferred_descriptor: mixed_with_trio_bias
    satisfaction_target:
      range: 4-5
      tendency: high
    perception_of_others_target:
      range: 4-5
      tendency: high
    sharing_tendency: high
    free_text_tone: curious
    thought_tag_style: positive_and_creative
    notes:
      - this user should feel the most socially engaged

  pretest_targets:
    raw_generation_mode: original_form_only
    music_background_option: high
    chronic_cough_option: yes
    duration_option: long_duration
    frequency_option: moderate
    distress_matrix_target:
      distress_sleep: 3
      distress_work: 3
      distress_noise_repulsion: 2-3
      distress_noise_perception: 2-3
      distress_social_anxiety_hold: 3
      distress_social_anxiety_avoid: 3
    overall_pretest_profile: moderate baseline burden with openness to interactive exploration

  posttest_targets:
    raw_generation_mode: original_form_only
    symptom_change_profile: moderate improvement, especially in noise perception and engagement
    post_distress_target:
      sleep: 2-3
      work: 2-3
      noise_repulsion: 1-2
      noise_perception: 1-2
      anxiety_hold: 2-3
      anxiety_avoid: 2-3
      other_distress_severity: 2-3
    ux_target:
      social_presence: 4-5
      agency: 4-5
      curiosity: 4-5
      exploration: 4-5
      control_desire: 4-5
    qualitative_response_style:
      reflection_tone: positive
      gap_between_expectation_and_log: small_but_noticeable
      desired_feature_tone: more_control_and_more_variation

  cross_file_constraints:
    must_be_higher_than:
      - study_user_1 on exploration
      - study_user_3 on social presence
    must_remain_consistent_with:
      - high music background
      - high cloud and friend usage

  final_notes:
    - use this as the most engaged and socially curious user
```

```yaml
user_request:
  user_id: study_user_3

  identity:
    email: kuanyi921@gmail.com
    name: jj
    age: 23
    gender: male
    education: master

  baseline_traits:
    persona_label: Early Curiosity Later Fatigue
    short_description: Initially curious and active, but loses momentum later in the week.
    music_background_level: low
    chronic_cough_status: yes
    cough_duration_level: long
    cough_frequency_level: moderate_to_high
    social_orientation: moderate
    curiosity: moderate_to_high
    control_desire: moderate
    fatigue_tendency: high
    reflectiveness: low_to_moderate

  generation_scope:
    generate_cough_table: true
    generate_survey_table: true
    generate_pretest: true
    generate_posttest: true

  cough_targets:
    total_cough_count: 58
    daily_cough_trend: front_loaded
    time_of_day_pattern: evening_with_some_late_night
    notes:
      - heavier in the first half of the week is acceptable

  survey_targets:
    total_rows_range: 13-15
    survey_day_pattern: early_peak_then_fatigue
    source_mix:
      solo: moderate_to_high
      friend: low
      cloud: moderate
      preferred_descriptor: mixed_with_solo_bias
    mode_mix:
      co_create_drum: high
      co_create_trio: low_to_moderate
      preferred_descriptor: drum_dominant
    satisfaction_target:
      range: 2-4
      tendency: moderate_with_decline
    perception_of_others_target:
      range: 2-4
      tendency: higher_early_lower_late
    sharing_tendency: low
    free_text_tone: neutral
    thought_tag_style: novelty_early_then_plainer_later
    notes:
      - later-week usage should feel more fixed and less exploratory

  pretest_targets:
    raw_generation_mode: original_form_only
    music_background_option: low
    chronic_cough_option: yes
    duration_option: long_duration
    frequency_option: moderate_to_high
    distress_matrix_target:
      distress_sleep: 3-4
      distress_work: 3-4
      distress_noise_repulsion: 3-4
      distress_noise_perception: 3-4
      distress_social_anxiety_hold: 3-4
      distress_social_anxiety_avoid: 3-4
    overall_pretest_profile: noticeably burdened and somewhat tense across most dimensions

  posttest_targets:
    raw_generation_mode: original_form_only
    symptom_change_profile: only small improvement, with several dimensions remaining fairly similar
    post_distress_target:
      sleep: 3-4
      work: 3
      noise_repulsion: 3-4
      noise_perception: 3
      anxiety_hold: 3
      anxiety_avoid: 3-4
      other_distress_severity: 3-4
    ux_target:
      social_presence: 3
      agency: 3
      curiosity: 3-4
      exploration: 3
      control_desire: 3-4
    qualitative_response_style:
      reflection_tone: neutral
      gap_between_expectation_and_log: moderate
      desired_feature_tone: practical_tracking_support

  cross_file_constraints:
    must_be_higher_than:
      - study_user_1 on baseline distress
    must_be_lower_than:
      - study_user_2 on exploration
      - study_user_4 on agency
    must_remain_consistent_with:
      - early activity followed by fatigue
      - low sharing behavior

  final_notes:
    - use this user to represent curiosity without sustained engagement
```

```yaml
user_request:
  user_id: study_user_4

  identity:
    email: janechangymca@gmail.com
    name: jane
    age: 21
    gender: female
    education: bachelor

  baseline_traits:
    persona_label: Low Participation But High Quality
    short_description: Strong music background, fewer diary events than expected, but high-quality and reflective responses when present.
    music_background_level: high
    chronic_cough_status: yes
    cough_duration_level: long
    cough_frequency_level: high
    social_orientation: moderate
    curiosity: moderate
    control_desire: high
    fatigue_tendency: moderate
    reflectiveness: high

  generation_scope:
    generate_cough_table: true
    generate_survey_table: true
    generate_pretest: true
    generate_posttest: true

  cough_targets:
    total_cough_count: 76
    daily_cough_trend: stable
    time_of_day_pattern: mixed_with_evening_bias
    notes:
      - cough count can stay high even if survey participation is not high

  survey_targets:
    total_rows_range: 10-12
    survey_day_pattern: intermittent
    source_mix:
      solo: moderate
      friend: moderate
      cloud: low_to_moderate
      preferred_descriptor: balanced
    mode_mix:
      co_create_drum: moderate
      co_create_trio: moderate_to_high
      preferred_descriptor: mixed_with_trio_bias
    satisfaction_target:
      range: 4-5
      tendency: high
    perception_of_others_target:
      range: 3-4
      tendency: moderate_to_high
    sharing_tendency: occasional_meaningful
    free_text_tone: reflective
    thought_tag_style: aesthetic_and_interpretive
    notes:
      - fewer entries are acceptable if the content quality is high

  pretest_targets:
    raw_generation_mode: original_form_only
    music_background_option: high
    chronic_cough_option: yes
    duration_option: long_duration
    frequency_option: moderate_to_high
    distress_matrix_target:
      distress_sleep: 3-4
      distress_work: 3
      distress_noise_repulsion: 2-3
      distress_noise_perception: 2-3
      distress_social_anxiety_hold: 3
      distress_social_anxiety_avoid: 3
    overall_pretest_profile: moderate burden with stronger interpretive sensitivity than overt anxiety

  posttest_targets:
    raw_generation_mode: original_form_only
    symptom_change_profile: small to moderate improvement, with strong appreciation of expressive quality
    post_distress_target:
      sleep: 2-3
      work: 2-3
      noise_repulsion: 1-2
      noise_perception: 1-2
      anxiety_hold: 2-3
      anxiety_avoid: 2-3
      other_distress_severity: 2-3
    ux_target:
      social_presence: 3-4
      agency: 4-5
      curiosity: 3-4
      exploration: 4-5
      control_desire: 4-5
    qualitative_response_style:
      reflection_tone: reflective
      gap_between_expectation_and_log: noticeable_but_interpretable
      desired_feature_tone: finer_structure_and_sound_control

  cross_file_constraints:
    must_be_higher_than:
      - study_user_1 on control desire
      - study_user_3 on agency
    must_be_lower_than:
      - study_user_2 on total survey rows
    must_remain_consistent_with:
      - high music background
      - lower participation than cough count might suggest
    intentional_exceptions:
      - high cough count with only moderate survey participation

  final_notes:
    - use this user as the reflective high-music profile with fewer but stronger responses
```
