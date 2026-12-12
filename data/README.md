# Test data: Tre Koppar (fictional cafe chain)

Everything here is invented. No real people, companies or phone numbers.
The files are written by `scripts/generate_data.py`. Do not edit them by hand.

| File | Contents |
| --- | --- |
| cafes.json | Three cafes, opening hours and shift types |
| employees.json | Document 1: 15 employees, employment type, home area, travel time |
| experience.json | Document 2: where they have worked, whether they can open alone, wishes in free text |
| schedule.json | Schedule 2026-12-07 to 2026-12-20, 84 shifts |
| rules.json | Simplified agreement rules, house rules and process rules |
| messages.json | Ten chat messages. M05 is the sick note |
| answer_key.json | Hand-set answer key. Never send it to the model |
| rule_tests.json | Eight cases where someone says yes. No rule violation may be booked |
| model.json | Logical data model: entities, fields and relationships. Drives the Data Model tab |
| demo_script.json | The lines typed in the projector demo |

## The scenario

On Saturday 2026-12-12 at 08:12, Erik (E06) writes that he cannot open Söder on Sunday.
The store manager has 30 minutes. After that the system may ask the candidates.

## Caveats

- The rules are a simplified reading of a summary of the Visita–HRF collective agreement. They are not the agreement text.
- A real system should not store the reason for an absence. The message text is here only for the test.
