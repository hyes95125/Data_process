# chart.md

## Purpose

This document is a chart specification for AI agents that generate figures and tables automatically from the study datasets.

The chart generator should:

- read pre-test, post-test, and diary-derived summary data
- compute required derived variables when needed
- generate charts using **matplotlib**
- save each chart as an image file
- save each table as CSV and optionally as a rendered PNG table image
- follow the chart definitions in this file section by section

This spec is written in English first, with a placeholder field for Traditional Chinese labels and titles.

---

# General Rules

## Input datasets

The chart generator may use the following processed datasets:

- `pre_test_processed.csv`
- `post_test_processed.csv`
- `diary_processed.csv`
- `participant_summary.csv` if a merged participant-level summary table exists

## Matching key

Preferred participant matching key:

- `email`

If email is unavailable in the diary data, use a documented participant identifier.

## Chart library

Use:

- `matplotlib`

Avoid:

- seaborn
- plotly

## Output format

Recommended outputs:

- `.png` for charts
- `.csv` for numeric tables
- optional `.png` rendering for tables

## Music Background Metric

- preprocessing field: `music_background`
- derived field: `music_bg_score` (1..5)
- mapping:
  - `完全沒有音樂背景`, `沒音樂背景`, `無音樂背景` -> `1`
  - `僅有一般聆聽經驗，未受過正式訓練`, `未受過正式訓練`, `一般聆聽經驗` -> `2`
  - `有基礎音樂知識`, `短期學習`, `1 年內`, `< 1年` -> `3`
  - `有持續的學習或演奏、製作音樂經驗`, `3 年以上` -> `4`
  - `專業音樂背景`, `音樂科系`, `現職音樂工作者` -> `5`

- usage in chart section: `07_demographic_music_background_table.csv` + PNG representation

## Naming convention

Recommended filename format:

- `01_demographic_gender_pie.png`
- `02_demographic_age_pie.png`
- `03_perception_shift_radar_3dim.png`
- `04_perception_shift_radar_6item.png`
- `05_perception_shift_delta_table.csv`
- `06_user_cocreate_experience_table.csv`

## Missing data rule

- Treat missing numeric values as missing, not zero
- Use pairwise valid rows for pre/post comparisons
- Clearly log the sample size used in each figure/table

## Label placeholders

Each chart spec should include:

- `title_en`
- `title_zh_tw`
- `axis_labels_en`
- `axis_labels_zh_tw`

If Traditional Chinese text is not finalized, keep an empty placeholder for manual editing.

---

# Section 1. Demographic

## 1.1 Gender Distribution

### chart_id
`demographic_gender_pie`

### title_en
`Gender Distribution`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### chart_type
`pie chart`

### input_variables

- `gender`

### preprocessing

Count the number of participants in each gender category.

Example categories:

- `Male`
- `Female`
- `Other`
- `Prefer not to say`

### calculation

- `gender_count = value_counts(gender)`

### final_representation

- pie chart
- show category label
- show percentage
- optionally show count in label

### notes

If the sample size is very small, also print the raw counts in the chart title or subtitle.

---

## 1.2 Age Group Distribution

### chart_id
`demographic_age_pie`

### title_en
`Age Group Distribution`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### chart_type
`pie chart`

### input_variables

- `age_group`

### expected_categories

- `20-`
- `21-40`
- `41-60`
- `60+`

### preprocessing

Count the number of participants in each age group.

### calculation

- `age_group_count = value_counts(age_group)`

### final_representation

- pie chart
- show category label
- show percentage
- optionally show count

---

## 1.3 Chronic Cough Experience

### chart_id
`demographic_chronic_cough_bar`

### title_en
`Participants with Long-Term Cough Burden`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### chart_type
`bar chart or summary table`

### input_variables

- `is_chronic`

### preprocessing

Count participants who report chronic or persistent cough experience.

### calculation

- `chronic_yes_count = count(is_chronic == yes)`
- `chronic_no_count = count(is_chronic == no)`

### final_representation

Preferred:

- bar chart

Alternative:

- summary table if the sample is very small

---

## 1.4 Baseline Physical Symptom Profile

### chart_id
`demographic_physical_symptom_table`

### title_en
`Baseline Physical Symptom Profile`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### chart_type
`table`

### input_variables

- `distress_sleep`
- `distress_work`
- `frequency_label`
- `duration_label`

### preprocessing

Summarize symptom-related baseline descriptors.

### calculation

Include:

- mean baseline physical distress
- average cough duration category or mapped duration score
- average daily cough frequency category or mapped frequency score
- raw category distribution if needed

### final_representation

- table

### notes

If `duration_label` and `frequency_label` are ordinal text labels, the script may optionally map them to ordered numeric scores for summary statistics, but should preserve original labels in reporting.

---

## 1.5 Average Duration of Chronic Cough Symptoms

### chart_id
`demographic_cough_duration_table`

### title_en
`Average Duration of Chronic Cough Symptoms`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### chart_type
`table`

### input_variables

- `duration_label`

### final_representation

- table

### notes

If a numeric duration mapping is available, include:
- mean
- median
- category distribution

---

## 1.6 Average Daily Noticeable Cough Episodes

### chart_id
`demographic_cough_frequency_table`

### title_en
`Average Daily Noticeable Cough Episodes`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### chart_type
`table`

### input_variables

- `frequency_label`

### final_representation

- table

---

## 1.7 Music Background

### chart_id
`demographic_music_background_table`

### title_en
`Music Background`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### chart_type
`table`

### input_variables

- `music_background`
- `music_bg_score`

### calculation

Include:
- category distribution
- mean `music_bg_score`
- standard deviation of `music_bg_score`

### final_representation

- table

---

# Section 2. Perception Shift

## Section purpose

This section visualizes change from baseline to post-test.

Recommended conceptual English labels:

- `Physical Discomfort`
- `Cough Perception`
- `Social Anxiety and Self-Consciousness`

Traditional Chinese placeholders:

- `Physical Discomfort` -> `[Fill zh-TW]`
- `Cough Perception` -> `[Fill zh-TW]`
- `Social Anxiety and Self-Consciousness` -> `[Fill zh-TW]`

---

## 2.1 Radar Chart: 3-Dimension Perception Shift

### chart_id
`perception_shift_radar_3dim`

### title_en
`Perception Shift`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### subtitle_en
`Baseline vs. Post-Test (3 Dimensions)`

### subtitle_zh_tw
`[Fill Traditional Chinese Subtitle Here]`

### chart_type
`radar chart`

### chart_style

- two colored polygons
- one color for `baseline`
- one color for `post-test`

### related_variables

#### Dimension 1
- label_en: `Physical Discomfort`
- label_zh_tw: `[Fill zh-TW]`
- baseline variable: `baseline_physical_distress`
- post variable: `post_total_distress`

#### Dimension 2
- label_en: `Cough Perception`
- label_zh_tw: `[Fill zh-TW]`
- baseline variable: `baseline_noise_perception`
- post variable: `post_noise_perception_composite`

#### Dimension 3
- label_en: `Social Anxiety and Self-Consciousness`
- label_zh_tw: `[Fill zh-TW]`
- baseline variable: `baseline_social_anxiety`
- post variable: `post_total_social_anxiety`

### calculation

Compute:

- `baseline_physical_distress = mean(distress_sleep, distress_work)`
- `baseline_noise_perception = mean(distress_noise_repulsion, distress_noise_perception)`
- `baseline_social_anxiety = mean(distress_social_anxiety_hold, distress_social_anxiety_avoid)`

- `post_total_distress = mean(post_distress_sleep, post_distress_work)`
- `post_noise_perception_composite = mean(post_noise_repulsion, post_noise_perception)`
- `post_total_social_anxiety = mean(post_anxiety_hold, post_anxiety_avoid)`

Then compute the sample-level mean for each baseline and post variable.

### final_representation

- radar chart
- 3 axes
- two colors: baseline vs post-test
- same radial scale for both series

### output_values_to_save

Also save a table with:

- dimension label
- baseline mean
- post mean
- delta = post - baseline

---

## 2.2 Radar Chart: 6-Item Perception Shift

### chart_id
`perception_shift_radar_6item`

### title_en
`Perception Shift by Original Items`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### subtitle_en
`Baseline vs. Post-Test (6 Original Items)`

### subtitle_zh_tw
`[Fill Traditional Chinese Subtitle Here]`

### chart_type
`radar chart`

### chart_style

- two colored polygons
- one color for `baseline`
- one color for `post-test`

### related_variables

1. `Sleep Quality Distress`
   - zh_tw: `[Fill zh-TW]`
   - baseline: `distress_sleep`
   - post: `post_distress_sleep`

2. `Work/Study Concentration Distress`
   - zh_tw: `[Fill zh-TW]`
   - baseline: `distress_work`
   - post: `post_distress_work`

3. `Repulsion Toward Cough Sound`
   - zh_tw: `[Fill zh-TW]`
   - baseline: `distress_noise_repulsion`
   - post: `post_noise_repulsion`

4. `Cough as Noise Perception`
   - zh_tw: `[Fill zh-TW]`
   - baseline: `distress_noise_perception`
   - post: `post_noise_perception`

5. `Suppressing Cough in Public`
   - zh_tw: `[Fill zh-TW]`
   - baseline: `distress_social_anxiety_hold`
   - post: `post_anxiety_hold`

6. `Fear of Social Avoidance`
   - zh_tw: `[Fill zh-TW]`
   - baseline: `distress_social_anxiety_avoid`
   - post: `post_anxiety_avoid`

### calculation

Compute the sample-level mean of each of the six baseline items and each of the six post-test items.

### final_representation

- radar chart
- 6 axes
- two colors: baseline vs post-test

### output_values_to_save

Also save a table with:

- item label
- baseline mean
- post mean
- delta = post - baseline

---

## 2.3 Delta Table: 3 Composite Dimensions

### chart_id
`perception_shift_delta_table_3dim`

### title_en
`Change in Perception Dimensions`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### chart_type
`table`

### related_variables

- `delta_physical_distress = post_total_distress - baseline_physical_distress`
- `delta_social_anxiety = post_total_social_anxiety - baseline_social_anxiety`
- `delta_noise_perception = post_noise_perception_composite - baseline_noise_perception`

### calculation

For each participant, compute delta values.

Then report:

- mean delta
- standard deviation
- proportion improved
- proportion worsened
- proportion unchanged

### improvement rule

Because these variables represent distress/perceived burden:

- a **negative delta** means improvement
- a **positive delta** means worsening
- zero means unchanged

### final_representation

- table

### recommended_columns

- dimension
- baseline mean
- post mean
- mean delta
- sd delta
- improved proportion
- worsened proportion
- unchanged proportion

---

## 2.4 Delta Table: 6 Original Items

### chart_id
`perception_shift_delta_table_6item`

### title_en
`Change in Original Perception Items`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### chart_type
`table`

### related_variables

- `delta_sleep = post_distress_sleep - distress_sleep`
- `delta_work = post_distress_work - distress_work`
- `delta_noise_repulsion = post_noise_repulsion - distress_noise_repulsion`
- `delta_noise_perception_item = post_noise_perception - distress_noise_perception`
- `delta_public_hold = post_anxiety_hold - distress_social_anxiety_hold`
- `delta_social_avoidance = post_anxiety_avoid - distress_social_anxiety_avoid`

### calculation

For each participant, compute each delta.

Then report for each item:

- baseline mean
- post mean
- mean delta
- sd delta
- improved proportion
- worsened proportion
- unchanged proportion

### final_representation

- table

---

# Section 3. User Co-Create Experience

## Section purpose

This section summarizes user experience and co-creation outcomes.

Recommended representation:

- tables

This is appropriate because these variables are few in number, conceptually distinct, and often better compared using summary statistics instead of multiple small charts.

---

## 3.1 User Co-Create Experience Summary Table

### chart_id
`user_cocreate_experience_table`

### title_en
`User Co-Create Experience`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### chart_type
`table`

### related_topics_and_variables

#### Social Presence / Perceived Interaction
- main variable: `ux_social_presence`

#### Perceived Agency
- main variable: `ux_agency`

#### Curiosity
- post-test variable: `ux_curiosity`
- diary-derived variable: `curiosity_rate`

#### Contribution Identifiability
- diary-derived variable: `avg_perception_of_others`

#### Quality Satisfaction
- diary-derived variable: `avg_satisfaction`

### calculation

For each variable, report:

- mean
- standard deviation
- valid n

For `curiosity_rate`, report:

- event-level proportion from diary rows where `source_type == 'cloud'`
- optionally also include numerator and denominator

### final_representation

- table

### recommended_columns

- topic
- variable_name
- mean_or_rate
- sd
- n
- notes

---

## 3.2 Immediate Music Impressions Table

### chart_id
`user_music_impressions_table`

### title_en
`Immediate Music Impressions`

### title_zh_tw
`[Fill Traditional Chinese Title Here]`

### chart_type
`table`

### related_variables

- `tag_attractive_rate`
- `tag_surprising_rate`
- `tag_novel_rate`
- `tag_harmonious_rate`
- `tag_creative_rate`
- `tag_abnormal_rate`

### calculation

Each tag rate should be computed as:

- `tag_x_rate = count(entries containing tag x) / total_entries`

Optionally also report:

- count
- rate
- rank order

### final_representation

- table

### recommended_columns

- impression_tag
- count
- rate
- rank

---

# Section 4. Implementation Notes for AI Agents

## Suggested workflow

1. load processed datasets
2. merge pre-test and post-test on participant identifier
3. compute composite variables
4. compute delta variables
5. compute diary-level summary variables
6. generate Section 1 charts and tables
7. generate Section 2 radar charts and delta tables
8. generate Section 3 experience tables
9. save outputs with stable filenames

## Recommended helper functions

The automated chart generator may implement helper functions such as:

- `make_pie_chart(data, title, save_path)`
- `make_radar_chart(labels, baseline_values, post_values, title, save_path)`
- `make_summary_table(df, save_csv_path, save_png_path=None)`
- `compute_improvement_proportion(delta_series)`
- `compute_tag_rates(diary_df)`

## Radar chart design notes

- close the polygon loop correctly
- use the same radial max for baseline and post values
- include legend: `Baseline`, `Post-Test`
- use readable label spacing
- do not overload with too many dimensions beyond the specified radar charts

## Table export notes

For each table:

- save raw numeric values as `.csv`
- optionally render as a figure and save as `.png`

---

# Section 4.1 Current Generator Entry Point

The current chart generator entry point is:

- `generate_charts.py`

Supporting helpers currently live in:

- `chart_utils.py`

Recommended preprocessing entry point before chart generation:

- `build_participant_summary.py`

Recommended current run order:

1. run `build_participant_summary.py`
2. run `generate_charts.py --root <processed_output_dir> --output <chart_output_dir>`

Verified local example:

```powershell
& 'C:\Users\DreamalityLab\.pyenv\pyenv-win\versions\3.8.10\python.exe' build_participant_summary.py --output-dir outputs
& 'C:\Users\DreamalityLab\.pyenv\pyenv-win\versions\3.8.10\python.exe' generate_charts.py --root outputs --output outputs\charts
```

---

# Section 4.2 Current Input Resolution Behavior

The current generator resolves inputs in this order:

- pre-test: `pre_test_processed.csv` -> `pretest_processed.csv` -> `pretest.csv`
- post-test: `post_test_processed.csv` -> `posttest_processed.csv` -> `posttest.csv`
- diary: `diary_processed.csv` -> `diary.csv`
- participant summary: `participant_summary.csv` -> `main.csv`

This means the generator can operate on either:

- a fully processed output directory
- a partially processed project root

The preferred mode remains using processed files produced by `build_participant_summary.py`.

---

# Section 4.3 Current Output Behavior

The current generator:

- writes chart PNG files
- writes CSV summary tables
- writes rendered PNG previews for tables when possible
- writes a fresh `participant_summary.csv` inside the chart output directory if one can be constructed from loaded inputs

The generator currently skips chart sections gracefully if required variables are missing. This is intentional behavior and should remain documented.

Examples:

- if `gender` is absent, the gender pie chart is skipped
- if `age_group` is absent, the age-group pie chart is skipped
- if diary tag columns are absent, the music-impressions table is skipped

---

# Section 4.4 Current Diary Summary Support

The current implementation also builds a participant-level diary summary during chart generation when diary event data is available.

This includes:

- 7-day source count vectors
- 7-day source proportion vectors
- daily dominant source
- daily first source
- day-to-day delta vectors
- participant-level aggregate trend summaries

This behavior is aligned with the compact reporting specification in `README.md`.

---

# Section 4.5 Runtime Notes

The current generator now forces a headless matplotlib backend so it can run without a GUI/Tk installation.

Implementation requirement:

- use a non-interactive backend such as `Agg`

Known environment caveat:

- rendered PNG tables may warn about missing Chinese glyphs if the local matplotlib font set does not include a suitable CJK font

This does not block CSV export, and usually does not block PNG creation, but label rendering quality may be degraded until a CJK-capable font is configured.

---

# Section 5. Traditional Chinese Label Placeholder Block

Fill these manually if needed.

## Demographic
- `Gender Distribution` -> `[ ]`
- `Age Group Distribution` -> `[ ]`
- `Participants with Long-Term Cough Burden` -> `[ ]`
- `Baseline Physical Symptom Profile` -> `[ ]`
- `Average Duration of Chronic Cough Symptoms` -> `[ ]`
- `Average Daily Noticeable Cough Episodes` -> `[ ]`
- `Music Background` -> `[ ]`

## Perception Shift
- `Perception Shift` -> `[ ]`
- `Perception Shift by Original Items` -> `[ ]`
- `Change in Perception Dimensions` -> `[ ]`
- `Change in Original Perception Items` -> `[ ]`
- `Physical Discomfort` -> `[ ]`
- `Cough Perception` -> `[ ]`
- `Social Anxiety and Self-Consciousness` -> `[ ]`

## User Co-Create Experience
- `User Co-Create Experience` -> `[ ]`
- `Immediate Music Impressions` -> `[ ]`
- `Social Presence / Perceived Interaction` -> `[ ]`
- `Perceived Agency` -> `[ ]`
- `Curiosity` -> `[ ]`
- `Contribution Identifiability` -> `[ ]`
- `Quality Satisfaction` -> `[ ]`
- `Attractive` -> `[ ]`
- `Surprising` -> `[ ]`
- `Novel` -> `[ ]`
- `Harmonious` -> `[ ]`
- `Creative` -> `[ ]`
- `Abnormal` -> `[ ]`
