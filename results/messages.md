# Measurement 1: message interpretation

Ten invented chat messages, interpreted by Jev in one call with four questions each, compared with the hand-set answer key.

| Message | is_absence | type (p) | expected type | right | shift (p) | expected shift | right | urgency | expected urgency | right |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M01 | 0.97 | absence_planned (0.97) | absence_planned | yes | 2026-12-11_ostermalm_closing (1.00) | 2026-12-11_ostermalm_closing | yes | within_days | within_days | yes |
| M02 | 0.62 | swap (1.00) | swap | yes | 2026-12-15_sodermalm_closing (1.00) | 2026-12-15_sodermalm_closing | yes | within_days | within_a_week | no |
| M03 | 0.03 | operations (1.00) | operations | yes | - (0.74) | - | yes | today | today | yes |
| M04 | 0.02 | operations (1.00) | operations | yes | 2026-12-11_sodermalm_closing (0.65) | - | no | today | none | no |
| M05 | 0.98 | absence_urgent (1.00) | absence_urgent | yes | 2026-12-13_sodermalm_opening (1.00) | 2026-12-13_sodermalm_opening | yes | today | today | yes |
| M06 | 0.02 | wants_more_hours (1.00) | wants_more_hours | yes | - (1.00) | - | yes | none | none | yes |
| M07 | 0.08 | late (0.99) | late | yes | 2026-12-13_sodermalm_closing (0.95) | 2026-12-13_sodermalm_closing | yes | today | within_days | no |
| M08 | 0.02 | operations (1.00) | operations | yes | - (0.99) | - | yes | today | today | yes |
| M09 | 0.19 | unclear_possible_absence (0.94) | unclear_possible_absence | yes | 2026-12-13_kungsholmen_closing (0.99) | 2026-12-13_kungsholmen_closing | yes | within_days | today | no |
| M10 | 0.02 | other (1.00) | other | yes | 2026-12-12_sodermalm_closing (0.98) | - | no | none | none | yes |

## Summary

- Right type: 10 of 10 (AC-3.2 needs at least 8).
- Right shift: 5 of 5 messages that concern a shift (AC-3.3 needs at least 4 of 5).
- is_absence below 0.5 for M03, M04, M08 and M10: 4 of 4 (AC-3.4 needs 4).
- Right urgency: 6 of 10 (not an acceptance criterion).

Ten messages are a sanity check, not proof. The sample is too small to tune against or to draw conclusions from.

## Adjustments to the questions

- None.
