# Diary CSV Compact Reporting Set

## Purpose

This README defines a compact reporting set for `diary.csv`, with a focus on:

- overall descriptive statistics
- compact reporting variables
- normalized day-by-day source trend variables
- trend-oriented daily source representations for the first 7 diary days
- alignment with pre-test and post-test measures

This format is designed for quick reporting, plotting, and trend inspection.

---

## Source Type Normalization

Normalize `source_type` into the following three categories:

- `solo`
- `friend`
- `cloud`

Use this fixed order for all source vectors:

- `[solo, friend, cloud]`

This ordering must stay consistent across:

- daily count vectors
- daily proportion vectors
- day-to-day delta vectors
- aggregated 7-day source summaries

---

## Music Background Scoring

Normalize `music_background` into a 1–5 numeric score via `music_bg_score`:

- `完全沒有音樂背景`, `沒音樂背景`, `無音樂背景` → `1`
- `僅有一般聆聽經驗，未受過正式訓練`, `未受過正式訓練`, `一般聆聽經驗` → `2`
- `有基礎音樂知識`, `短期學習`, `1 年內`, `< 1年` → `3`
- `有持續的學習或演奏、製作音樂經驗`, `3 年以上` → `4`
- `專業音樂背景`, `音樂科系`, `現職音樂工作者` → `5`

For any numeric text containing `[1-5]`, parse numeric value directly; otherwise, use the same heuristic matching rules used in preprocessing.

---

## Compact Reporting Set

### Basic Summary

- `total_entries`: total number of valid rows
- `unique_dates`: number of distinct diary dates
- `unique_filenames`: number of distinct filenames
- `first_entry_time`: earliest timestamp
- `last_entry_time`: latest timestamp

### Source Usage

- `cloud_usage_count`
- `cloud_usage_rate`
- `friend_usage_count`
- `friend_usage_rate`
- `solo_usage_count`
- `solo_usage_rate`

### Mode Usage

- `trio_mode_count`
- `trio_mode_rate`
- `drum_mode_count`
- `drum_mode_rate`

### Ratings

- `avg_satisfaction`
- `sd_satisfaction`
- `avg_perception_of_others`
- `sd_perception_of_others`

### Sharing

- `shared_count`
- `share_rate`

### Thought Tags

- `tag_attractive_count`
- `tag_attractive_rate`
- `tag_surprising_count`
- `tag_surprising_rate`
- `tag_novel_count`
- `tag_novel_rate`
- `tag_harmonious_count`
- `tag_harmonious_rate`
- `tag_creative_count`
- `tag_creative_rate`
- `tag_abnormal_count`
- `tag_abnormal_rate`
- `most_common_tag`
- `most_common_tag_combination`

### Cloud Social Metrics

- `curiosity_rate`
- `connection_rate`
- `most_common_curious_reason`

---

## Thought Tag Normalization

The diary `thoughts` field should support the following English reporting labels:

- `Attractive`
- `Surprising`
- `Novel`
- `Harmonious`
- `Creative`
- `Abnormal`

### Recommended Mapping

If the questionnaire is bilingual or originally written in Chinese, use a stable normalization rule such as:

- `具吸引力的` -> `Attractive`
- `驚喜的` -> `Surprising`
- `新奇的` -> `Novel`
- `和諧的` -> `Harmonious`
- `富創造力的` -> `Creative`
- `違和的` or `怪誕/違和的` -> `Abnormal`

### Tag Variables

- `tag_attractive_count`
- `tag_surprising_count`
- `tag_novel_count`
- `tag_harmonious_count`
- `tag_creative_count`
- `tag_abnormal_count`

- `tag_attractive_rate`
- `tag_surprising_rate`
- `tag_novel_rate`
- `tag_harmonious_rate`
- `tag_creative_rate`
- `tag_abnormal_rate`

- `most_common_tag`
- `most_common_tag_combination`
- `avg_tags_per_entry`

---

## Day-Based Source Trend Variables (Day 1 to Day 7)

Define `study_day_index` relative to the earliest valid diary date.

- Day 1 = first observed diary date
- Day 2 = second calendar day from the first observed date
- Day 3 = third calendar day from the first observed date
- ...
- Day 7 = seventh calendar day from the first observed date

For trend analysis, the recommended representation is **not** a one-hot label vector such as `[1, 0, 0]` as the primary variable. Instead, use:

1. **daily source count vectors**
2. **daily source proportion vectors**
3. **day-to-day delta proportion vectors**

This is more appropriate when there may be **multiple entries on the same day**.

---

## Daily Source Representation

### 1. Daily Source Count Vector

For each day, compute:

- `day_k_source_count = [solo_count, friend_count, cloud_count]`

Examples:

- if Day 1 has 2 solo, 1 friend, and 3 cloud entries  
  then `day_one_source_count = [2, 1, 3]`

This is the recommended raw daily representation.

### 2. Daily Source Proportion Vector

Normalize daily counts by the total number of entries on that day:

- `day_k_source_prop = [solo_prop, friend_prop, cloud_prop]`

Example:

- if `day_one_source_count = [2, 1, 3]`
- total entries on Day 1 = 6

then:

- `day_one_source_prop = [0.33, 0.17, 0.50]`

This is the recommended normalized daily representation.

### 3. Daily Dominant Source

For each day, also compute:

- `day_k_dominant_source`

Allowed values:

- `solo`
- `friend`
- `cloud`
- `none` (if there is no entry on that day)

This gives a simplified daily label while preserving the detailed daily vectors.

### 4. Optional Daily First Source

If you want to preserve within-day temporal order, also compute:

- `day_k_first_source`

This is optional and should not replace the count/proportion representation.

---

## Why This Representation Is Recommended

If multiple entries occur on the same day, a single label like:

- `day_one_source = friend`

throws away too much information.

For example, if one day contains:

- 1 solo entry
- 1 friend entry
- 2 cloud entries

then using only one label hides the mixed composition of that day.

The count/proportion approach preserves:

- activity volume
- source composition
- source preference shift across days

---

## Daily Source Variables for Day 1 to Day 7

### Daily Count Variables

- `day_one_source_count`
- `day_two_source_count`
- `day_three_source_count`
- `day_four_source_count`
- `day_five_source_count`
- `day_six_source_count`
- `day_seven_source_count`

Each is a 3-element vector in the order:

- `[solo_count, friend_count, cloud_count]`

### Daily Proportion Variables

- `day_one_source_prop`
- `day_two_source_prop`
- `day_three_source_prop`
- `day_four_source_prop`
- `day_five_source_prop`
- `day_six_source_prop`
- `day_seven_source_prop`

Each is a 3-element vector in the order:

- `[solo_prop, friend_prop, cloud_prop]`

### Daily Dominant Source Variables

- `day_one_dominant_source`
- `day_two_dominant_source`
- `day_three_dominant_source`
- `day_four_dominant_source`
- `day_five_dominant_source`
- `day_six_dominant_source`
- `day_seven_dominant_source`

### Optional First-Entry Source Variables

- `day_one_first_source`
- `day_two_first_source`
- `day_three_first_source`
- `day_four_first_source`
- `day_five_first_source`
- `day_six_first_source`
- `day_seven_first_source`

---

## Day-to-Day Trend Variables

To capture trend, compute day-to-day differences using the **daily proportion vectors**.

### Delta Rule

- `delta_day_two_source_prop = day_two_source_prop - day_one_source_prop`
- `delta_day_three_source_prop = day_three_source_prop - day_two_source_prop`
- ...
- `delta_day_seven_source_prop = day_seven_source_prop - day_six_source_prop`

Each delta is also a 3-element vector in the order:

- `[delta_solo, delta_friend, delta_cloud]`

This is the recommended trend representation.

### Interpretation

Example:

- `day_one_source_prop = [0.50, 0.25, 0.25]`
- `day_two_source_prop = [0.25, 0.25, 0.50]`

Then:

- `delta_day_two_source_prop = [-0.25, 0.00, +0.25]`

Interpretation:

- solo decreased
- friend stayed stable
- cloud increased

This is more interpretable than arbitrary vectors such as `[7, 5, 1]` unless those numbers are explicitly defined as counts.

---

## Recommended Daily Trend Summary Table

| variable_name | description | type |
|---|---|---|
| `day_one_source_count` | daily count vector for day 1 | list[int] |
| `day_one_source_prop` | daily proportion vector for day 1 | list[float] |
| `day_one_dominant_source` | dominant source on day 1 | categorical |
| `day_one_first_source` | first valid source on day 1 | categorical |
| `day_two_source_count` | daily count vector for day 2 | list[int] |
| `day_two_source_prop` | daily proportion vector for day 2 | list[float] |
| `day_two_dominant_source` | dominant source on day 2 | categorical |
| `day_two_first_source` | first valid source on day 2 | categorical |
| `day_three_source_count` | daily count vector for day 3 | list[int] |
| `day_three_source_prop` | daily proportion vector for day 3 | list[float] |
| `day_three_dominant_source` | dominant source on day 3 | categorical |
| `day_three_first_source` | first valid source on day 3 | categorical |
| `day_four_source_count` | daily count vector for day 4 | list[int] |
| `day_four_source_prop` | daily proportion vector for day 4 | list[float] |
| `day_four_dominant_source` | dominant source on day 4 | categorical |
| `day_four_first_source` | first valid source on day 4 | categorical |
| `day_five_source_count` | daily count vector for day 5 | list[int] |
| `day_five_source_prop` | daily proportion vector for day 5 | list[float] |
| `day_five_dominant_source` | dominant source on day 5 | categorical |
| `day_five_first_source` | first valid source on day 5 | categorical |
| `day_six_source_count` | daily count vector for day 6 | list[int] |
| `day_six_source_prop` | daily proportion vector for day 6 | list[float] |
| `day_six_dominant_source` | dominant source on day 6 | categorical |
| `day_six_first_source` | first valid source on day 6 | categorical |
| `day_seven_source_count` | daily count vector for day 7 | list[int] |
| `day_seven_source_prop` | daily proportion vector for day 7 | list[float] |
| `day_seven_dominant_source` | dominant source on day 7 | categorical |
| `day_seven_first_source` | first valid source on day 7 | categorical |
| `delta_day_two_source_prop` | day 2 minus day 1 proportion change | list[float] |
| `delta_day_three_source_prop` | day 3 minus day 2 proportion change | list[float] |
| `delta_day_four_source_prop` | day 4 minus day 3 proportion change | list[float] |
| `delta_day_five_source_prop` | day 5 minus day 4 proportion change | list[float] |
| `delta_day_six_source_prop` | day 6 minus day 5 proportion change | list[float] |
| `delta_day_seven_source_prop` | day 7 minus day 6 proportion change | list[float] |

---

## Example

### Example Daily Source Sequence

Suppose the observed entries are:

- Day 1: friend, cloud, cloud
- Day 2: no entry
- Day 3: cloud, cloud, cloud
- Day 4: solo, solo, solo, solo
- Day 5: friend, friend, friend, friend, friend, friend, friend
- Day 6: friend, friend, friend, friend, friend, cloud
- Day 7: cloud

### Example Daily Count Vectors

- `day_one_source_count = [0, 1, 2]`
- `day_two_source_count = [0, 0, 0]`
- `day_three_source_count = [0, 0, 3]`
- `day_four_source_count = [4, 0, 0]`
- `day_five_source_count = [0, 7, 0]`
- `day_six_source_count = [0, 5, 1]`
- `day_seven_source_count = [0, 0, 1]`

### Example Daily Proportion Vectors

- `day_one_source_prop = [0.00, 0.33, 0.67]`
- `day_two_source_prop = [0.00, 0.00, 0.00]`
- `day_three_source_prop = [0.00, 0.00, 1.00]`
- `day_four_source_prop = [1.00, 0.00, 0.00]`
- `day_five_source_prop = [0.00, 1.00, 0.00]`
- `day_six_source_prop = [0.00, 0.83, 0.17]`
- `day_seven_source_prop = [0.00, 0.00, 1.00]`

### Example Dominant Source Labels

- `day_one_dominant_source = cloud`
- `day_two_dominant_source = none`
- `day_three_dominant_source = cloud`
- `day_four_dominant_source = solo`
- `day_five_dominant_source = friend`
- `day_six_dominant_source = friend`
- `day_seven_dominant_source = cloud`

### Example Delta Vectors

- `delta_day_two_source_prop = [0.00, -0.33, -0.67]`
- `delta_day_three_source_prop = [0.00, 0.00, +1.00]`
- `delta_day_four_source_prop = [+1.00, 0.00, -1.00]`
- `delta_day_five_source_prop = [-1.00, +1.00, 0.00]`
- `delta_day_six_source_prop = [0.00, -0.17, +0.17]`
- `delta_day_seven_source_prop = [0.00, -0.83, +0.83]`

This structure makes it easy to:

- inspect day-by-day behavioral trends
- visualize source switching over time
- compare mixed-source daily participation
- aggregate source trends across participants

---

## Rule for Multiple Entries on the Same Day

If there are multiple entries on the same day, **do not collapse the day to a single category first**.

Instead, use this rule:

1. compute the daily source count vector
2. compute the daily source proportion vector
3. compute the daily dominant source
4. optionally keep the first valid source of that day

This is the preferred default.

### Tie Rule for Dominant Source

If two source types have the same highest daily count, choose one consistent rule.

Recommended order:

1. `cloud`
2. `friend`
3. `solo`

Or alternatively:

- mark as `mixed_tie`

Choose one rule and document it explicitly.

---

## Aggregated 7-Day Trend Variables

These summary variables are recommended for compact reporting.

- `overall_source_count_7d`: summed 7-day count vector
- `overall_source_prop_7d`: normalized 7-day source proportion vector
- `solo_days_count_7d`: number of days where solo entries occurred
- `friend_days_count_7d`: number of days where friend entries occurred
- `cloud_days_count_7d`: number of days where cloud entries occurred
- `none_days_count_7d`: number of days with no entries
- `active_days_with_entries`: number of days from day 1 to day 7 with at least one entry
- `first_active_source`: first non-`none` source within days 1 to 7
- `last_active_source`: last non-`none` source within days 1 to 7
- `dominant_source_7d`: most frequent source across the 7-day window
- `source_switch_count_within_7_days`: number of dominant-source changes across active days
- `cloud_trend_slope_7d`: slope of daily cloud proportion across days 1 to 7
- `friend_trend_slope_7d`: slope of daily friend proportion across days 1 to 7
- `solo_trend_slope_7d`: slope of daily solo proportion across days 1 to 7

---

## Pre-Test Measures

The pre-test dataframe captures participants' baseline condition before using the system.

### Core Pre-Test Fields

- `email`
- `music_background`
- `music_background`
- `is_chronic`
- `duration_label`
- `frequency_label`

### Baseline Distress Items

- `distress_sleep`
- `distress_work`
- `distress_noise_repulsion`
- `distress_noise_perception`
- `distress_social_anxiety_hold`
- `distress_social_anxiety_avoid`

### Derived Pre-Test Scores

- `baseline_physical_distress` = mean of `distress_sleep` and `distress_work`
- `baseline_noise_perception` = mean of `distress_noise_repulsion` and `distress_noise_perception`
- `baseline_social_anxiety` = mean of `distress_social_anxiety_hold` and `distress_social_anxiety_avoid`

---

## Post-Test Measures

The post-test dataframe captures participants' experience after using the system.

### Post-Test Symptom / Perception Change Fields

- `post_distress_sleep`
- `post_distress_work`
- `post_noise_repulsion`
- `post_noise_perception`
- `post_anxiety_hold`
- `post_anxiety_avoid`
- `post_other_distress_score`

### Post-Test Qualitative Fields

- `qual_psych_change`
- `qual_freq_gap_analysis`
- `qual_wanted_features`

### Post-Test UX / Co-Creation Fields

- `ux_social_presence`
- `ux_agency`
- `ux_curiosity`
- `ux_exploration`
- `ctrl_desire_score`

### Derived Post-Test Scores

- `post_total_distress` = mean of `post_distress_sleep` and `post_distress_work`
- `post_total_social_anxiety` = mean of `post_anxiety_hold` and `post_anxiety_avoid`

---

## Alignment Between Diary Logs and Pre-/Post-Test Measures

The diary log and pre-/post-test forms measure related but distinct constructs.

### Social Presence / Perceived Interaction

Use:

- **post-test**: `ux_social_presence`
- **diary proxy**: cloud/friend usage frequency, `curiosity_rate`, `connection_rate`, and day-based source trends

Suggested interpretation:

- `ux_social_presence` is the primary self-report construct score
- diary source trends provide behavioral support for repeated social engagement

### Perceived Agency

Use:

- **post-test**: `ux_agency`
- **diary proxy**: mode switching, repeated participation, and exploration-related patterns

Suggested interpretation:

- `ux_agency` is the primary construct score
- diary patterns indicate whether participants actively manipulated or explored co-creation

### Curiosity

Use:

- **post-test**: `ux_curiosity`
- **diary behavioral proxy**: `curiosity_rate`
- **diary reason detail**: `most_common_curious_reason`, `curious_other_text_examples`

Suggested interpretation:

- post-test captures reflective curiosity
- diary captures event-level curiosity during actual cloud co-creation

### Contribution Identifiability

Use:

- **diary**: `avg_perception_of_others`
- **diary by mode**: `avg_perception_trio`, `avg_perception_drum`
- **diary by source**: `avg_perception_cloud`, `avg_perception_friend`, `avg_perception_solo`

Suggested label:

- **Contribution Identifiability** = average `perception_of_others`

### Quality Satisfaction

Use:

- **diary**: `avg_satisfaction`
- **diary by mode**: `avg_satisfaction_trio`, `avg_satisfaction_drum`
- **diary by source**: `avg_satisfaction_cloud`, `avg_satisfaction_friend`, `avg_satisfaction_solo`

Suggested label:

- **Quality Satisfaction** = average `satisfaction`

### Immediate Music Impressions

Use diary tag frequencies from `thoughts`.

Recommended English reporting labels:

- `Attractive`
- `Surprising`
- `Novel`
- `Harmonious`
- `Creative`
- `Abnormal`

---

## Recommended Compact Cross-Instrument Reporting Set

For a compact paper/report summary, combine diary and post-test metrics as follows.

### Diary-Based Compact Metrics

- `total_entries`
- `cloud_usage_rate`
- `friend_usage_rate`
- `solo_usage_rate`
- `trio_mode_rate`
- `drum_mode_rate`
- `avg_satisfaction`
- `avg_perception_of_others`
- `share_rate`
- `tag_attractive_rate`
- `tag_surprising_rate`
- `tag_novel_rate`
- `tag_harmonious_rate`
- `tag_creative_rate`
- `tag_abnormal_rate`
- `curiosity_rate`
- `connection_rate`
- `day_one_source_count` to `day_seven_source_count`
- `day_one_source_prop` to `day_seven_source_prop`
- `day_one_dominant_source` to `day_seven_dominant_source`
- `delta_day_two_source_prop` to `delta_day_seven_source_prop`
- `source_switch_count_within_7_days`
- `dominant_source_7d`

### Post-Test Compact Metrics

- `ux_social_presence`
- `ux_agency`
- `ux_curiosity`
- `ux_exploration`
- `ctrl_desire_score`
- `post_total_distress`
- `post_total_social_anxiety`

### Pre/Post Change Metrics

If participant-level matching is available by email or anonymous ID, also compute:

- `delta_physical_distress` = `post_total_distress - baseline_physical_distress`
- `delta_social_anxiety` = `post_total_social_anxiety - baseline_social_anxiety`
- `delta_noise_perception` = mean of post noise items minus `baseline_noise_perception`

---

## Suggested Mapping to Your Reported Constructs

- **Social Presence / Perceived Interaction**  
  Main variable: `ux_social_presence`

- **Perceived Agency**  
  Main variable: `ux_agency`

- **Curiosity**  
  Main variables: `ux_curiosity`, `curiosity_rate`

- **Contribution Identifiability**  
  Main variable: `avg_perception_of_others`

- **Quality Satisfaction**  
  Main variable: `avg_satisfaction`

- **Immediate Music Impressions**  
  Main variables:  
  `tag_attractive_rate`, `tag_surprising_rate`, `tag_novel_rate`, `tag_harmonious_rate`, `tag_creative_rate`, `tag_abnormal_rate`

---

## Recommended Minimal Export for Trend Analysis

For a concise export table, keep these fields:

- `total_entries`
- `cloud_usage_rate`
- `friend_usage_rate`
- `solo_usage_rate`
- `trio_mode_rate`
- `drum_mode_rate`
- `avg_satisfaction`
- `avg_perception_of_others`
- `share_rate`
- `tag_attractive_rate`
- `tag_surprising_rate`
- `tag_novel_rate`
- `tag_harmonious_rate`
- `tag_creative_rate`
- `tag_abnormal_rate`
- `curiosity_rate`
- `connection_rate`
- `day_one_source_count`
- `day_two_source_count`
- `day_three_source_count`
- `day_four_source_count`
- `day_five_source_count`
- `day_six_source_count`
- `day_seven_source_count`
- `day_one_source_prop`
- `day_two_source_prop`
- `day_three_source_prop`
- `day_four_source_prop`
- `day_five_source_prop`
- `day_six_source_prop`
- `day_seven_source_prop`
- `day_one_dominant_source`
- `day_two_dominant_source`
- `day_three_dominant_source`
- `day_four_dominant_source`
- `day_five_dominant_source`
- `day_six_dominant_source`
- `day_seven_dominant_source`
- `delta_day_two_source_prop`
- `delta_day_three_source_prop`
- `delta_day_four_source_prop`
- `delta_day_five_source_prop`
- `delta_day_six_source_prop`
- `delta_day_seven_source_prop`
- `source_switch_count_within_7_days`
- `dominant_source_7d`

---

## Notes

- Treat missing ratings as missing values, not zero.
- Treat `source_detail` as parsed JSON only for `cloud` and `friend` rows.
- Preserve multiline `share_details` when reading the CSV.
- Remove or flag old-survey rows before final reporting.
- Keep source normalization consistent across all analyses.
- Pre-/post-test and diary data should use the same participant identifier when cross-instrument analysis is needed.
- If `Surprising` and `Harmonious` are intended final tags, they should also be added explicitly to the diary survey and preprocessing pipeline.


---

## Project File Structure

This section documents the intended data organization and preprocessing flow based on the current project sketch.

### Directory Structure

```text
data_process/
├── media/
│   └── <user>/
│       ├── user.csv
│       ├── survey_table.csv
│       ├── cough_audio/
│           └── cough_table.csv
├── pretest.csv
├── posttest.csv
├── main.csv
└── diary.csv
```

### File Roles

#### `media/<user>/user.csv`
Stores user-level information.

Suggested contents:
- participant identifier
- basic user profile
- account or registration metadata
- other user-level static attributes

Suggested role:
- input file for participant metadata
- source file for building user-level summary tables

#### `media/<user>/survey_table.csv`
Stores survey/event-log style records generated during app use.

Suggested role:
- should be **preprocessed**
- each valid survey record should be transformed into a normalized diary-format row
- each processed row should be **appended to `diary.csv`**

Suggested interpretation from the sketch:
- one survey/event record becomes one appended row in `diary.csv`

#### `media/<user>/cough_audio/`
Stores raw cough audio files for that user.

Suggested contents:
- individual cough recordings
- generated or uploaded cough audio segments
- source audio used for later counting or analysis

Suggested role:
- raw media storage only
- not directly used as a chart/report table
- may be referenced during preprocessing

#### `media/<user>/cough_audio.csv`
Stores timestamped cough-event information derived from the user's cough audio or detection pipeline.

Suggested contents:
- timestamps
- cough counts
- cough event metadata
- optional session linkage

Suggested interpretation from the sketch:
- used to count the number of coughs for one user
- used to summarize cough frequency or time-based cough behavior

Suggested role:
- event-level cough log
- preprocessing source for cough count features
- possible source for building `main.csv`

---

## Output Tables

### `pretest.csv`
Stores pre-test questionnaire responses.

Suggested role:
- baseline participant table
- used to compute:
  - `baseline_physical_distress`
  - `baseline_noise_perception`
  - `baseline_social_anxiety`
  - music background summaries
  - chronic cough descriptors

### `posttest.csv`
Stores post-test questionnaire responses.

Suggested role:
- post-intervention participant table
- used to compute:
  - `post_total_distress`
  - `post_total_social_anxiety`
  - UX variables such as:
    - `ux_social_presence`
    - `ux_agency`
    - `ux_curiosity`
    - `ux_exploration`

### `main.csv`
Stores participant-level merged summary data.

Suggested role:
- master participant table
- integrates:
  - pre-test variables
  - post-test variables
  - user metadata
  - possibly cough summary statistics derived from `cough_audio.csv`

Recommended contents:
- one row per participant
- participant identifier
- demographic variables
- baseline variables
- post-test variables
- pre/post delta variables
- optional cough summary descriptors

Recommended examples:
- `email`
- `gender`
- `age_group`
- `music_bg_score`
- `baseline_physical_distress`
- `baseline_noise_perception`
- `baseline_social_anxiety`
- `post_total_distress`
- `post_total_social_anxiety`
- `ux_social_presence`
- `ux_agency`
- `ux_curiosity`
- `delta_physical_distress`
- `delta_social_anxiety`
- `delta_noise_perception`

### `diary.csv`
Stores event-level or session-level diary records.

Suggested role:
- longitudinal diary / event log table
- built primarily from processed `survey_table.csv`
- one row per valid co-creation event or diary entry

Recommended contents:
- `timestamp`
- `filename`
- `source_type`
- `source_detail`
- `selected_mode`
- `satisfaction`
- `perception_of_others`
- `thoughts`
- `has_shared`
- `share_details`
- `original_process_mode`

This is the main source for:
- day-based trend analysis
- source usage statistics
- co-creation mode usage
- sharing behavior
- immediate music impression tags
- curiosity / connection event-level analysis

---

## Recommended Data Flow

```text
media/<user>/user.csv
    -> user metadata
    -> merged into main.csv

media/<user>/survey_table.csv
    -> preprocess
    -> normalize one record into one diary row
    -> append to diary.csv

media/<user>/cough_audio.csv
    -> extract timestamps and cough counts
    -> aggregate user-level cough summary
    -> optional merge into main.csv

pretest.csv
    -> preprocess baseline variables
    -> merge into main.csv

posttest.csv
    -> preprocess post-test variables
    -> merge into main.csv
```

### Summary Logic

- `main.csv` = participant-level master table
- `diary.csv` = event-level / longitudinal diary table

In other words:

- use `main.csv` for:
  - demographics
  - pre/post comparison
  - radar charts
  - participant-level summary tables

- use `diary.csv` for:
  - day-to-day trend analysis
  - source count/proportion analysis
  - sharing behavior
  - co-creation experience event summaries
  - music impression tag rates

---

## Recommended Granularity Rule

### `main.csv`
- one row per participant

### `diary.csv`
- one row per diary event / survey event

### `cough_audio.csv`
- one row per cough event, timestamp, or detection unit

This separation should be kept consistent throughout preprocessing and chart generation.

---

## Recommended AI-Agent Interpretation

If an AI agent is writing preprocessing or chart-generation code, it should interpret the structure as follows:

1. load and preprocess `pretest.csv`
2. load and preprocess `posttest.csv`
3. load user-level data from `media/<user>/user.csv`
4. load cough-event data from `media/<user>/cough_audio.csv`
5. aggregate cough-event features to the participant level
6. merge participant-level data into `main.csv`
7. load and preprocess `media/<user>/survey_table.csv`
8. convert each valid survey record into one normalized diary row
9. append normalized rows into `diary.csv`
10. use `main.csv` for participant-level charts
11. use `diary.csv` for event-level and trend charts

---

## Notes on Ambiguity

The sketch suggests the following intended meanings, but these should be finalized in code comments or a future data schema document:

- whether `cough_audio.csv` is generated automatically or manually exported
- whether `survey_table.csv` already stores one row per event or requires reshaping
- which participant identifier is shared across all files
- whether `main.csv` is rebuilt from scratch each run or incrementally updated
- whether `diary.csv` is append-only or periodically deduplicated

---

## Current Automation Scripts

The current project now has a runnable preprocessing and chart-generation pipeline:

- `pretest_preprocess.py`
- `posttest_preprocess.py`
- `diary_preprocess.py`
- `build_participant_summary.py`
- `generate_charts.py`
- `chart_utils.py`

For backward compatibility, `diary preprocess.py` remains as a legacy filename alongside `diary_preprocess.py`.

---

## Current Processed Outputs

The preprocessing layer now writes these canonical outputs:

- `pre_test_processed.csv`
- `post_test_processed.csv`
- `diary_processed.csv`
- `participant_summary.csv`
- `main.csv`

`main.csv` is currently written as an alias of `participant_summary.csv`.

Recommended build command:

```powershell
& 'C:\Users\DreamalityLab\.pyenv\pyenv-win\versions\3.8.10\python.exe' build_participant_summary.py --output-dir outputs
```

This command:

1. preprocesses `pretest.csv`
2. preprocesses `posttest.csv`
3. preprocesses all `media/<email>/survey_table.csv` files
4. writes the three processed CSVs
5. merges participant-level variables into `participant_summary.csv`

The participant summary build now also reads per-user metadata from:

- `media/<email>/<email>.csv`

This metadata currently supplies additional participant-level fields such as:

- `gender`
- `age`
- `age_group`
- `education`
- `is_smoker`

---

## Current Diary Processed Schema

`diary_processed.csv` is now the normalized event-level table used by the chart generator.

Core fields include:

- `email`
- `timestamp`
- `entry_date`
- `study_day_index`
- `filename`
- `source_type`
- `source_detail`
- `selected_mode`
- `original_process_mode`
- `mode_group`
- `satisfaction`
- `perception_of_others`
- `thoughts`
- `has_shared`
- `share_details`

Parsed social-detail fields include:

- `curious_about_stranger`
- `want_to_meet`
- `curious_reasons`
- `curious_other_text`
- `friend_relation`
- `friend_other_text`

Normalized thought-tag fields include:

- `tag_attractive`
- `tag_surprising`
- `tag_novel`
- `tag_harmonious`
- `tag_creative`
- `tag_abnormal`
- `tag_combination`
- `tag_count`

---

## Current Participant Summary Schema

`participant_summary.csv` is now the main compact analysis table.

It contains:

- user metadata fields from `media/<email>/<email>.csv`
- processed pre-test variables
- processed post-test variables
- diary compact metrics from this README
- day 1 to day 7 source vectors
- day-to-day delta vectors
- pre/post delta variables

The daily vector fields are currently stored as JSON strings in CSV exports, for example:

- `"[0,1,2]"`
- `"[0.0,0.33,0.67]"`

This keeps the CSV portable while preserving ordered vectors.

---

## Current Assumptions

The implemented pipeline currently assumes:

- `email` is the participant join key across pre-test, post-test, and diary data
- per-user metadata is read from `media/<email>/<email>.csv`
- diary input files are located at `media/<email>/survey_table.csv`
- raw pre/post CSV files may need flexible encoding handling
- the first observed diary date defines `study_day_index = 1`
- only days 1 to 7 are summarized into the compact trend variables

---

## Environment Notes

The current verified local interpreter is:

- `C:\Users\DreamalityLab\.pyenv\pyenv-win\versions\3.8.10\python.exe`

Two practical caveats should be treated as part of the current workflow:

- pre-test and post-test raw CSV headers may appear garbled in some shells because of encoding issues, so preprocessing must use explicit flexible encoding handling
- PNG rendering may warn about missing Chinese glyphs if the runtime matplotlib font set does not include a suitable CJK font

---

## Current Chart Readability Rules

The current generator now applies display-oriented shortening and wrapping rules so figures remain readable:

- long table headers are wrapped automatically in PNG table renders
- long table cell text is wrapped and truncated for PNG previews when necessary
- radar-axis labels use shorter display labels than the underlying variable descriptions
- long categorical labels in pie charts are wrapped before rendering
- the underlying CSV variable names are not renamed just to fit a figure

This means:

- CSV outputs preserve the full analysis schema
- PNG outputs may use shorter display labels for readability

---

## Current Demographic Chart Outputs

The generator now targets these demographic pies when the required fields are available:

- `01_demographic_gender_pie.png`
- `03_demographic_chronic_cough_pie.png`
- `07_demographic_music_background_pie.png`
- `08_demographic_smoker_pie.png`

Supporting tables may also be exported as CSV.

Notes:

- `gender` and `is_smoker` currently come from `media/<email>/<email>.csv`
- `music_background` and `is_chronic` currently come from `pretest.csv`
- if a required field is missing in the loaded summary table, the corresponding chart is skipped
