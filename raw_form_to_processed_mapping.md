# raw_form_to_processed_mapping.md

## Purpose

This document defines the mapping between:

- **raw form responses**
- **raw diary / event-log fields**
- **processed analysis columns**

It is intended for coding agents that need to:

1. generate raw synthetic responses that match the original questionnaires
2. convert raw responses into processed analysis tables
3. preserve consistent encoding across `pretest`, `posttest`, and `survey_table`

This file should be read together with:

- `synthetic_user_data_spec_v3.md`
- `synthetic_user_data_examples.md`

---

# Section 1. General Mapping Rules

## 1.1 Raw-first principle

The agent must treat the raw questionnaire layer as primary.

That means:

- first generate raw answers using the original question wording and original options
- then derive processed variables from those raw answers

The agent must **not** directly generate only processed numeric columns while skipping raw responses.

---

## 1.2 Integer rule for raw Likert variables

All raw 1-5 scale responses must be integer-valued.

Allowed values:
- `1`
- `2`
- `3`
- `4`
- `5`

Disallowed:
- `3.5`
- `4.2`

Raw textual Likert labels may later be mapped to integers if needed.

---

## 1.3 Category handling rules

### Ordinal variables
These may be mapped to ordered integers:
- agreement Likert responses
- distress severity scale
- music background
- duration label
- frequency label

### Nominal variables
These should **not** be treated as ordinal scales:
- `source_type`
- `selected_mode`
- `original_process_mode`
- `thoughts` tags

Recommended handling:
- one-hot encoding
- multi-hot encoding
- categorical string storage

---

# Section 2. Pretest Mapping

## 2.1 Raw pretest form structure

Form: `CoughIt user study (A)`

### Raw fields
- `電子郵件`
- `您的音樂相關背景程度為何？`
- `您是否具有慢性或持續性咳嗽症狀（非因急性病症，如流感）的經驗？`
- `請問您的咳嗽症狀（非因急性病症，如流感）持續了多久？`
- `在過去一週內，您平均每天會經歷幾次明顯的咳嗽發作？`
- matrix item: `咳嗽使我睡眠品質下降`
- matrix item: `咳嗽使我工作或學習專注度降低`
- matrix item: `當聽到咳嗽聲時，我會感到排斥。`
- matrix item: `我認為咳嗽聲純粹是一種干擾性的噪音（Noise）。`
- matrix item: `當我在公共場合咳嗽時，我會刻意忍住咳嗽，以避免引起他人注意。`
- matrix item: `我擔心別人會因為我的咳嗽而刻意迴避我。`
- other-distress free text + severity

---

## 2.2 Raw option mapping: agreement Likert matrix

Raw options:
- `非常不同意`
- `不同意`
- `普通`
- `同意`
- `非常同意`

Processed mapping:
- `非常不同意 -> 1`
- `不同意 -> 2`
- `普通 -> 3`
- `同意 -> 4`
- `非常同意 -> 5`

Applies to:
- `distress_sleep`
- `distress_work`
- `distress_noise_repulsion`
- `distress_noise_perception`
- `distress_social_anxiety_hold`
- `distress_social_anxiety_avoid`

---

## 2.3 Raw option mapping: music background

Raw question:
- `您的音樂相關背景程度為何？`

Raw options:
1. `完全沒有音樂背景`
2. `僅有一般聆聽經驗，未受過正式訓練`
3. `有基礎音樂知識或短期學習經驗（< 1 年）`
4. `有持續的學習或演奏、製作音樂經驗（如樂器、歌唱、作曲）（3 年以上）`
5. `專業音樂背景（如就讀音樂科系相關學位、現職音樂工作者（演奏者、音樂製作人））`

Processed fields:
- `music_background`
- `music_bg_score`

Mapping:
- `完全沒有音樂背景 -> music_bg_score = 0`
- `僅有一般聆聽經驗，未受過正式訓練 -> music_bg_score = 1`
- `有基礎音樂知識或短期學習經驗（< 1 年） -> music_bg_score = 2`
- `有持續的學習或演奏、製作音樂經驗（如樂器、歌唱、作曲）（3 年以上） -> music_bg_score = 3`
- `專業音樂背景（如就讀音樂科系相關學位、現職音樂工作者（演奏者、音樂製作人）） -> music_bg_score = 4`

---

## 2.4 Raw option mapping: chronic cough experience

Raw question:
- `您是否具有慢性或持續性咳嗽症狀（非因急性病症，如流感）的經驗？`

Raw options:
- `是`
- `否`

Processed field:
- `is_chronic`

Mapping:
- `是 -> yes`
- `否 -> no`

---

## 2.5 Raw option mapping: duration label

Raw question:
- `請問您的咳嗽症狀（非因急性病症，如流感）持續了多久？`

Raw options:
1. `少於 3 個月`
2. `3–6 個月`
3. `6–12 個月`
4. `1 年以上`

Processed fields:
- `duration_label`
- optional ordinal score if needed

Optional ordinal mapping:
- `少於 3 個月 -> 0`
- `3–6 個月 -> 1`
- `6–12 個月 -> 2`
- `1 年以上 -> 3`

---

## 2.6 Raw option mapping: frequency label

Raw question:
- `在過去一週內，您平均每天會經歷幾次明顯的咳嗽發作？`

Raw options:
1. `少於 5 次`
2. `5–10 次`
3. `10–20 次`
4. `20 次以上`

Processed fields:
- `frequency_label`
- optional ordinal score if needed

Optional ordinal mapping:
- `少於 5 次 -> 0`
- `5–10 次 -> 1`
- `10–20 次 -> 2`
- `20 次以上 -> 3`

---

## 2.7 Raw option mapping: other distress

Raw question:
- `若有其他困擾，請描述。並評估您對此的困擾程度(1(非常不困擾) 至 5 分（非常困擾）)`

Raw response format:
- short text description
- integer severity 1-5

Processed fields:
- `other_distress_text`
- `other_distress_score`

Severity mapping:
- `1 -> 非常不困擾`
- `2`
- `3`
- `4`
- `5 -> 非常困擾`

---

## 2.8 Pretest processed column mapping table

| Raw field | Processed column |
|---|---|
| `電子郵件` | `email` |
| `您的音樂相關背景程度為何？` | `music_background`, `music_bg_score` |
| `您是否具有慢性或持續性咳嗽症狀（非因急性病症，如流感）的經驗？` | `is_chronic` |
| `請問您的咳嗽症狀（非因急性病症，如流感）持續了多久？` | `duration_label` |
| `在過去一週內，您平均每天會經歷幾次明顯的咳嗽發作？` | `frequency_label` |
| `咳嗽使我睡眠品質下降` | `distress_sleep` |
| `咳嗽使我工作或學習專注度降低` | `distress_work` |
| `當聽到咳嗽聲時，我會感到排斥。` | `distress_noise_repulsion` |
| `我認為咳嗽聲純粹是一種干擾性的噪音（Noise）。` | `distress_noise_perception` |
| `當我在公共場合咳嗽時，我會刻意忍住咳嗽，以避免引起他人注意。` | `distress_social_anxiety_hold` |
| `我擔心別人會因為我的咳嗽而刻意迴避我。` | `distress_social_anxiety_avoid` |
| other-distress text | `other_distress_text` |
| other-distress severity | `other_distress_score` |

---

## 2.9 Pretest derived composites

### `baseline_physical_distress`
Computation:
- `mean(distress_sleep, distress_work)`

### `baseline_noise_perception`
Computation:
- `mean(distress_noise_repulsion, distress_noise_perception)`

### `baseline_social_anxiety`
Computation:
- `mean(distress_social_anxiety_hold, distress_social_anxiety_avoid)`

---

# Section 3. Posttest Mapping

## 3.1 Raw posttest form structure

Form: `CoughIt user study (B)`

### Raw fields
- `電子郵件`
- matrix item: `咳嗽使我睡眠品質下降`
- matrix item: `咳嗽使我工作或學習專注度降低`
- matrix item: `當聽到咳嗽聲時，我會感到排斥。`
- matrix item: `我認為咳嗽聲純粹是一種干擾性的噪音（Noise）。`
- matrix item: `當我在公共場合咳嗽時，我會刻意忍住咳嗽，以避免引起他人注意。`
- matrix item: `我擔心別人會因為我的咳嗽而刻意迴避我。`
- `若當初有填寫其他困擾，請評估七天後您對此的困擾程度`
- `參與研究後，當您在公共場合想咳嗽時，您的心理反應與之前有什麼不同？`
- `在查看 CoughIt 記錄的客觀數據後，這與您主觀感受到自己的咳嗽頻率有何落差？`
- `在使用 CoughIt 時，我能感覺到自己正與其他使用者（或親友）共同參與一場創作，而非孤自一人。`
- `我覺得選擇咳嗽的過程可以讓我覺得對共創音樂成果有影響力`
- `當我參與共創模式時，我會期待聽到匿名咳嗽來源的咳嗽成果表現。`
- `我能輕易地嘗試各種不同的共創組合來產生新旋律/節奏。`
- `我希望未來能有更多手動調整參數的選項來更深層地介入創作。`
- `承上題，希望可以增加哪些自定義的調控功能？`

---

## 3.2 Raw option mapping: posttest agreement Likert matrix

Raw options:
- `非常不同意`
- `不同意`
- `普通`
- `同意`
- `非常同意`

Processed mapping:
- `非常不同意 -> 1`
- `不同意 -> 2`
- `普通 -> 3`
- `同意 -> 4`
- `非常同意 -> 5`

Applies to:
- `post_distress_sleep`
- `post_distress_work`
- `post_noise_repulsion`
- `post_noise_perception`
- `post_anxiety_hold`
- `post_anxiety_avoid`

---

## 3.3 Raw option mapping: seven-day other-distress rating

Raw question:
- `若當初有填寫其他困擾，請評估七天後您對此的困擾程度`

Processed field:
- `post_other_distress_score`

Mapping:
- `1 -> 非常不困擾`
- `2`
- `3`
- `4`
- `5 -> 非常困擾`

---

## 3.4 Raw option mapping: psychological reaction change

Raw question:
- `參與研究後，當您在公共場合想咳嗽時，您的心理反應與之前有什麼不同？`

Allowed raw options:
1. `我會開始留意咳嗽的聲音特徵，聯想到這聲咳嗽在 App 中轉化成的音樂片段。`
2. `我覺得咳嗽不再那麼令人尷尬。`
3. `我仍會擔心他人目光，但比較能接納自己的症狀。`
4. `我會好奇這聲咳嗽如果與他人共創會變成什麼樣子。`
5. `我的心理反應與參與研究前完全相同。`
6. `我還是會下意識地想忍住咳嗽。`
7. `其他：`

Processed field:
- `qual_psych_change`

Handling rule:
- store as raw text composed from the original options
- do not map to an ordinal number
- do not invent a new option category

---

## 3.5 Raw option mapping: perceived gap in cough frequency

Raw question:
- `在查看 CoughIt 記錄的客觀數據後，這與您主觀感受到自己的咳嗽頻率有何落差？`

Processed field:
- `qual_freq_gap_analysis`

Handling rule:
- short free text
- not ordinal
- examples:
  - `沒有太大落差`
  - `無落差`
  - `比我想像中稍微頻繁`

---

## 3.6 Raw option mapping: UX 1-5 items

These questions are already stored as integer 1-5 responses.

### Raw questions and processed columns

| Raw question | Processed column |
|---|---|
| `在使用 CoughIt 時，我能感覺到自己正與其他使用者（或親友）共同參與一場創作，而非孤自一人。` | `ux_social_presence` |
| `我覺得選擇咳嗽的過程可以讓我覺得對共創音樂成果有影響力` | `ux_agency` |
| `當我參與共創模式時，我會期待聽到匿名咳嗽來源的咳嗽成果表現。` | `ux_curiosity` |
| `我能輕易地嘗試各種不同的共創組合來產生新旋律/節奏。` | `ux_exploration` |
| `我希望未來能有更多手動調整參數的選項來更深層地介入創作。` | `ctrl_desire_score` |

Allowed raw values:
- `1`
- `2`
- `3`
- `4`
- `5`

Handling rule:
- store as integer
- do not use decimals

---

## 3.7 Raw option mapping: wanted custom features

Raw question:
- `承上題，希望可以增加哪些自定義的調控功能？`

Processed field:
- `qual_wanted_features`

Handling rule:
- short free text
- no numeric encoding required

---

## 3.8 Posttest processed column mapping table

| Raw field | Processed column |
|---|---|
| `電子郵件` | `email` |
| `咳嗽使我睡眠品質下降` | `post_distress_sleep` |
| `咳嗽使我工作或學習專注度降低` | `post_distress_work` |
| `當聽到咳嗽聲時，我會感到排斥。` | `post_noise_repulsion` |
| `我認為咳嗽聲純粹是一種干擾性的噪音（Noise）。` | `post_noise_perception` |
| `當我在公共場合咳嗽時，我會刻意忍住咳嗽，以避免引起他人注意。` | `post_anxiety_hold` |
| `我擔心別人會因為我的咳嗽而刻意迴避我。` | `post_anxiety_avoid` |
| `若當初有填寫其他困擾，請評估七天後您對此的困擾程度` | `post_other_distress_score` |
| `參與研究後，當您在公共場合想咳嗽時，您的心理反應與之前有什麼不同？` | `qual_psych_change` |
| `在查看 CoughIt 記錄的客觀數據後，這與您主觀感受到自己的咳嗽頻率有何落差？` | `qual_freq_gap_analysis` |
| `在使用 CoughIt 時，我能感覺到自己正與其他使用者（或親友）共同參與一場創作，而非孤自一人。` | `ux_social_presence` |
| `我覺得選擇咳嗽的過程可以讓我覺得對共創音樂成果有影響力` | `ux_agency` |
| `當我參與共創模式時，我會期待聽到匿名咳嗽來源的咳嗽成果表現。` | `ux_curiosity` |
| `我能輕易地嘗試各種不同的共創組合來產生新旋律/節奏。` | `ux_exploration` |
| `我希望未來能有更多手動調整參數的選項來更深層地介入創作。` | `ctrl_desire_score` |
| `承上題，希望可以增加哪些自定義的調控功能？` | `qual_wanted_features` |

---

## 3.9 Posttest derived composites

### `post_total_distress`
Computation:
- `mean(post_distress_sleep, post_distress_work)`

### `post_noise_perception_composite`
Computation:
- `mean(post_noise_repulsion, post_noise_perception)`

### `post_total_social_anxiety`
Computation:
- `mean(post_anxiety_hold, post_anxiety_avoid)`

---

# Section 4. Diary / `survey_table.csv` Mapping

## 4.1 Raw diary fields

Raw or raw-like event-log fields:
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

---

## 4.2 Diary mapping: source type

Raw field:
- `source_type`

Allowed values:
- `solo`
- `friend`
- `cloud`

Processed handling:
- keep as categorical string
- optional one-hot encoding if needed
- do not treat as ordinal numeric scale

---

## 4.3 Diary mapping: source detail for friend

Raw field:
- `source_detail`

When `source_type == friend`, the expected JSON structure is:

```json
{"choices":["家人","好朋友"],"other_text":""}
```

Parsed processed fields may include:
- `friend_choices`
- `friend_other_text`

Recommended downstream handling:
- one-hot or count encoding of relationship types

---

## 4.4 Diary mapping: source detail for cloud

Raw field:
- `source_detail`

When `source_type == cloud`, the expected JSON structure is:

```json
{"curious_about_stranger":true,"curious_reasons":["咳嗽聲很特別"],"curious_other_text":"","want_to_meet":false}
```

Parsed processed fields may include:
- `curious_about_stranger`
- `curious_reasons`
- `curious_other_text`
- `want_to_meet`

Recommended downstream handling:
- boolean fields stay boolean
- `curious_reasons` becomes multi-hot if needed

---

## 4.5 Diary mapping: selected mode

Raw field:
- `selected_mode`

Allowed values:
- `co_create_trio`
- `co_create_drum`

Processed handling:
- keep as categorical
- optional one-hot encoding
- do not treat as ordinal

---

## 4.6 Diary mapping: satisfaction

Raw field:
- `satisfaction`

Meaning:
- satisfaction with the co-created music outcome

Raw scale:
- integer 1-5

Anchor mapping:
- `1 = 非常不滿意`
- `2`
- `3`
- `4`
- `5 = 非常滿意`

Processed handling:
- keep as integer
- may be aggregated into mean and standard deviation

---

## 4.7 Diary mapping: perception of others

Raw field:
- `perception_of_others`

Meaning:
- degree to which the user can perceive different people's contributions in the co-created music

Raw scale:
- integer 1-5

Anchor mapping:
- `1 = 非常不同意`
- `2`
- `3`
- `4`
- `5 = 非常同意`

Processed handling:
- keep as integer
- may be aggregated into mean and subgroup means

---

## 4.8 Diary mapping: thoughts / immediate impressions

Raw field:
- `thoughts`

Allowed raw options:
- `具吸引力的 (Attractive)`
- `驚喜的 (Surprising)`
- `新奇的 (Novel)`
- `和諧的 (Harmonious)`
- `富創造力的 (Creative)`
- `怪誕/違和的 (Abnormal)`
- `其他`

Processed handling:
- treat as multi-select categorical
- convert to binary indicators if needed

Recommended processed variables:
- `tag_attractive`
- `tag_surprising`
- `tag_novel`
- `tag_harmonious`
- `tag_creative`
- `tag_abnormal`
- `tag_other`

Each tag variable:
- `1` if the tag is present
- `0` if the tag is absent

Important:
- do not assign ordinal scores across tags

---

## 4.9 Diary mapping: has_shared

Raw field:
- `has_shared`

Allowed values:
- `True`
- `False`

Processed handling:
- boolean
- may be converted to 1/0 if needed for summary computation

---

## 4.10 Diary mapping: share_details

Raw field:
- `share_details`

Handling rule:
- short free text
- should be empty when `has_shared == False`

Processed handling:
- text field only
- no ordinal mapping

---

## 4.11 Diary mapping: original process mode

Raw field:
- `original_process_mode`

Allowed values:
- `drum`
- `trio`
- `drum_manual`
- `trio_manual`

Processed handling:
- categorical only
- optional one-hot
- do not treat as ordinal

---

## 4.12 Diary processed summaries derived from raw fields

Examples of derived diary metrics:

### Source usage
- `cloud_usage_count = count(source_type == "cloud")`
- `friend_usage_count = count(source_type == "friend")`
- `solo_usage_count = count(source_type == "solo")`

### Satisfaction summary
- `avg_satisfaction = mean(satisfaction)`
- `sd_satisfaction = std(satisfaction)`

### Perception summary
- `avg_perception_of_others = mean(perception_of_others)`

### Tag rates
- `tag_novel_rate = count(tag_novel == 1) / total_entries`
- `tag_creative_rate = count(tag_creative == 1) / total_entries`
- etc.

### Sharing summary
- `share_rate = count(has_shared == True) / total_entries`

### Cloud social metrics
- `curiosity_rate = count(curious_about_stranger == True) / count(source_type == "cloud")`
- `connection_rate = count(want_to_meet == True) / count(source_type == "cloud")`

---

# Section 5. Recommended Processing Order

1. Generate raw pretest responses using original form options.
2. Generate raw posttest responses using original form options.
3. Generate raw diary/event rows using only allowed diary values and JSON structures.
4. Convert raw pretest to processed pretest columns.
5. Convert raw posttest to processed posttest columns.
6. Parse and process diary fields.
7. Compute composite and summary variables.
8. Save both raw and processed outputs if the pipeline requires both.

---

# Section 6. Final Notes

- Always preserve the distinction between raw options and processed values.
- Never invent new answer categories that do not exist in the original form or diary design.
- Never assume that nominal categories have ordinal meaning.
- Always keep raw 1-5 items as integers.
- Processed composites may be decimal.
