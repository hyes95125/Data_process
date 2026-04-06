# synthetic_user_data_spec.md

## Purpose

This document defines the contract for generating synthetic raw user-study data.

It is intended for coding agents that need to generate or modify:

- `cough_table.csv`
- `survey_table.csv`
- `pretest.csv`
- `posttest.csv`

This spec must be used together with:

- `raw_form_to_processed_mapping.md`
- `synthetic_user_data_examples.md`

The mapping file is the source of truth for:

- original questionnaire wording
- original options
- raw data types
- raw-to-processed derivation rules

Core rule:

- generate raw data first
- derive processed values second
- do not generate processed-only questionnaire outputs unless explicitly requested

---

## How To Use This Spec

The generator should treat this file as the rulebook and `synthetic_user_data_examples.md` as the filled-in request form.

Workflow:

1. Read `raw_form_to_processed_mapping.md` to understand valid raw fields and options.
2. Read `synthetic_user_data_examples.md` to get the requested users, personas, trends, and desired outcomes.
3. Generate raw synthetic data that follows both the mapping and the requested persona/trend instructions.
4. If processed outputs are needed, derive them from the raw data.

---

## Generator Inputs

### Required inputs

- `users`: one or more user profiles to generate
- `date_window`: start date and end date
- `target_files`: which of the four supported files should be generated or modified

### Optional inputs

- `preserve_existing_non_target_rows`: `true` or `false`
- `fixed_cough_counts`: `true` or `false`
- `fixed_survey_row_counts`: `true` or `false`
- `random_seed`
- `overwrite_mode`: `replace_target_rows`, `append_target_rows`, or `full_regenerate`
- `year_override`

### Recommended defaults

- `preserve_existing_non_target_rows: true`
- `fixed_cough_counts: true`
- `overwrite_mode: replace_target_rows`

---

## Global Rules

1. Use only raw options that exist in `raw_form_to_processed_mapping.md`.
2. Do not invent new categorical labels for questionnaire or diary fields.
3. All raw 1-5 scale values must be integers.
4. Keep each user internally consistent across all generated files.
5. Keep timestamps inside the requested date window unless the caller explicitly requests otherwise.
6. If a file already contains non-target users, preserve them unless the caller requests full regeneration.
7. If there is a conflict between this file and the mapping file for questionnaire options or field types, follow the mapping file.
8. If there is a conflict between this file and `synthetic_user_data_examples.md` about desired outcomes, follow the examples file for that specific generation run.

---

## Raw-First Rule

For `pretest.csv` and `posttest.csv`:

- first choose valid raw answers using the original form wording and original options
- then derive any processed columns from those raw answers

Do not:

- directly write only processed numeric scores
- skip the raw categorical answers that the original form requires
- use interpolated values like `3.5` for raw Likert items

---

## Supported File Types

## 1. `cough_table.csv`

This file represents cough events.

The generator may control:

- total row count
- day-by-day allocation
- time-of-day pattern
- event density by day
- filename and timestamp consistency

Hard rules:

- if `fixed_cough_counts` is true, total cough count must stay fixed for that user
- cough timestamps must stay within the requested date window
- if filenames encode timestamps, filenames must remain consistent with generated timestamps
- if the caller says to rewrite only rows already present in `cough_table.csv`, do not absorb unmatched extra files into the synthetic count

---

## 2. `survey_table.csv`

This file represents diary or usage submissions.

The generator may control:

- number of survey rows
- day distribution
- source mix
- mode mix
- satisfaction and social-perception distributions
- sharing behavior
- text tone and thought tags

Hard rules:

- use only valid diary field categories already used by the project
- keep day-level behavior believable for the chosen persona
- free text should be short, coherent, and persona-consistent
- `source_type`, `selected_mode`, and related categorical fields are nominal, not ordinal

---

## 3. `pretest.csv`

This file must be generated from the original pretest form structure defined in `raw_form_to_processed_mapping.md`.

The generator must:

- use the exact original field meanings
- use only valid original options
- choose raw responses that fit the persona baseline

Typical persona-linked controls:

- music background
- chronic cough status
- duration label
- frequency label
- baseline distress pattern
- other distress text and severity

---

## 4. `posttest.csv`

This file must be generated from the original posttest form structure defined in `raw_form_to_processed_mapping.md`.

The generator must:

- use the exact original field meanings
- use only valid original options
- choose raw responses that fit both the baseline persona and the generated study-week behavior

Typical persona-linked controls:

- perceived symptom change
- social presence
- agency
- curiosity
- exploration
- control desire
- qualitative reflections

---

## Persona Definition Schema

Each user request should be expressible with the following fields.

### Identity

- `email`
- `name`
- `age`
- `gender`
- `education`

### Baseline traits

- `music_background_level`
- `chronic_cough_status`
- `cough_duration_level`
- `cough_frequency_level`
- `social_orientation`
- `curiosity`
- `control_desire`
- `fatigue_tendency`
- `reflectiveness`

### Usage profile

- `total_cough_count`
- `daily_cough_trend`
- `time_of_day_pattern`
- `survey_participation_level`
- `survey_day_pattern`
- `source_mix_target`
- `mode_mix_target`
- `sharing_tendency`

### Questionnaire tendencies

- `pretest_distress_profile`
- `posttest_change_profile`
- `posttest_ux_profile`
- `free_text_tone`

---

## Allowed Trend Descriptors

Use the following standard descriptors unless the caller provides a more precise numeric target.

### Time trends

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

### Engagement levels

- `low`
- `low_to_moderate`
- `moderate`
- `moderate_to_high`
- `high`

### Distribution styles

- `balanced`
- `solo_dominant`
- `friend_dominant`
- `cloud_dominant`
- `drum_dominant`
- `trio_dominant`
- `mixed_with_drum_bias`
- `mixed_with_trio_bias`

---

## Cross-File Consistency Rules

These are default consistency expectations. They may be overridden only if the desired outcome explicitly asks for an intentional exception.

1. Higher music background should usually increase exploration and control preference.
2. Higher social orientation should usually increase `friend` and `cloud` usage, and also raise social-presence-related posttest responses.
3. Higher fatigue tendency should usually reduce later-week survey participation.
4. Higher cough count does not automatically require higher survey participation.
5. Free-text responses should match the actual generated week pattern, not just the persona label.
6. If a user is specified as conservative or low-curiosity, avoid generating extreme exploration patterns.
7. If a user is specified as highly reflective, qualitative fields should be more interpretive and less mechanical.

---

## Trend Control Rules

The examples file may specify desired outcomes in either qualitative or numeric form.

The generator should interpret them in this priority order:

1. explicit value
2. explicit range
3. explicit ranking relative to other users
4. qualitative tendency
5. default persona inference

Examples:

- If the request says `ux_curiosity: 4-5`, sample only within that range.
- If the request says `User B should be higher than User A on exploration`, preserve that ordering.
- If the request says `sharing: occasional`, generate low but non-zero sharing behavior.

---

## Custom Persona And Desired Outcome Form

The examples file should allow the user to fill in:

- who the user is
- what type of behavior they want
- what trend the usage data should follow
- what rough distributions or ranges they want in raw questionnaires
- what qualitative tone they want in text fields

The generator should not require every field to be filled.

If some fields are blank:

- infer from the filled persona fields
- keep the result coherent and conservative
- avoid extreme values unless explicitly requested

---

## Validation Checklist

After generation, validate the following:

1. All questionnaire raw options exist in `raw_form_to_processed_mapping.md`.
2. All raw Likert-style items are integers where required.
3. All dates fall within the requested window.
4. All required user emails match the requested personas.
5. Cross-file contradictions are avoided.
6. Cough totals match requested constraints.
7. Survey row counts match requested constraints or requested trend levels.
8. Free-text fields are coherent, short, and persona-consistent.
9. Processed outputs, if needed, can be derived cleanly from the raw generated data.

---

## Minimal Generation Procedure

For each requested user:

1. read the user request from `synthetic_user_data_examples.md`
2. translate persona instructions into baseline traits and usage targets
3. generate `cough_table.csv` rows if requested
4. generate `survey_table.csv` rows if requested
5. generate raw `pretest.csv` row if requested
6. generate raw `posttest.csv` row if requested
7. run the validation checklist

---

## Notes For Future Extension

This file is designed to support both:

- fixed-user generation for a specific study
- custom persona generation for future synthetic users

If a future version needs stronger structure, the same sections can be converted into YAML or JSON-compatible blocks without changing the underlying logic.
