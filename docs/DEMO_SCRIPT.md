# Demo script

Six moments, about three minutes. Start the server offline, so the demo needs no key and no network:

```
DEMO_OFFLINE=1 python -m app.server
```

Open http://127.0.0.1:5000 and switch on Presentation for the projector. The page opens on the Overview tab: the three cafes over the next three days, shifts filled and Jev's sick risk per cafe and day. During the demo, Sunday at Söder goes from 2 of 2 to 1 of 2 when Erik's case opens and back to 2 of 2 when Mona is booked.

The short way: press Start Demo on the Live Demo tab. The story plays on its own in about two minutes, at two wall seconds per demo minute, from Friday chatter to Mona's booking, with Karin approving after 25 minutes. Chat lines come at least eight seconds apart, so the room can read each one. The System Log tab has its own Start Demo at one second per demo minute, for watching what the system does in the background. The demo ends with a block on the Store Manager card: Mona has the shift, and no other shift needs attention. The six moments below are the same story by hand, which lets you stop and talk at each step. The Insert Example button types the selected person's next line, so the text matches the saved Jev answers exactly. If you type something else offline, the system logs a red row saying Jev could not be asked.

## 1. The sick note

Press Reset. Pick Erik, barista. Press Insert Example, then Send. The line is:

```
Hi Karin, woke up with a fever and a sore throat 🤒 won't be able to open tomorrow, sorry!! Hope someone can cover
```

Open the System Log tab and point at three rows:

- Jev read the message as an urgent absence about Sunday 2026-12-13 08:30-13:30, the opening shift at Tre Koppar Söder, with its probability.
- The rules took 15 employees down to five candidates. Each excluded person has a row with the rule ids, for example Tilde falls away on R5 and R6.
- The five were ranked, and the proposal went to Karin with a deadline 30 minutes away.

Back on Live Demo, the Store Manager card shows the proposal, the ranking and the countdown.

## 2. The store manager does nothing

Press Start Clock. One wall second is one demo minute. Say: Karin is on the floor and does not look at her phone. The countdown runs out in 30 seconds.

## 3. The system asks the three best candidates

At 08:40 the questions go out to Mona, Hanna and Amir. Show the three chat messages and the log row. Karin, the store manager, is not asked, she is the last resort.

## 4. Tilde says yes, and is stopped

Pick Tilde, barista. Insert Example, Send. The line is:

```
I can do it
```

The log shows the only red row of the demo: rules checked for Tilde, R5 and R6 broken, booking blocked. She is under 18 and has never opened Söder. Tilde gets a polite no in the chat. Say: Jev read her reply, but the rules decided. No text model can book a shift.

## 5. Mona says yes, and is booked

Pick Mona, barista. Insert Example, Send. The line is:

```
Yes, I'll take it
```

The rules pass, the shift is booked, Mona is thanked, Hanna and Amir are told the shift is filled, and Karin gets a notice. The metric in the header reads 30: minutes from the message to the first question.

Why Mona. Under the candidates table the card shows what Jev read for each person: the wish note, earlier shifts at the cafe and travel time. Mona's note asks for more hours, and nothing in it speaks against a Sunday opening, so Jev gives her a high wants-more probability and the top fit level. She has opened at Söder before, so the rule engine lets the booking through. Hanna wants more hours but not early mornings, which lowers her fit. Amir is content with his hours. Tilde would fit a weekend but has never opened at Söder, so her yes is blocked by R5 and R6. Jev gives the numbers; code weighs them, ranks, and checks the rules.

Optional, if there is time. Amir: `Sorry, can't this time` is read as a no. Hanna: `Maybe, I'll get back to you` gets a follow-up asking for a yes or no.

## 6. The data model

Open the Data Model tab and select Case. The highlighted lines show how a message becomes a booking: a Case is opened by a Message, is about a Shift, is owned by a store manager, has ranked Candidates, sends Offers, and every booking attempt is a RuleCheck. Solid boxes are JSON files in `data/`, dashed boxes are created while the demo runs.
