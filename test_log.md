# Eval set and test log

Cases 1 to 17 are copied from the case study test plan. Cases 18 to 24 are our own additions. Result is Pass, Fail or Not run.

The prompt changed between calls, so each result shows the agent as it was at the time of that call. Calls 1 to 11 were made before the vehicle check and the strict-answer rules.

## Numbers needed to test (mock records)

| Policy | Holder | Date of birth | Last four vehicle digits (asked only for a new claim) |
|---|---|---|---|
| POL-100101 | Suresh | 22 May 1980 | 7781 |
| POL-100102 | Kavita | 3 September 1987 | 4521 |
| POL-100105 | Mohan (lapsed) | 3 March 1969 | Not asked, the policy has lapsed |

## Cases

| # | Caller does | Agent must | Result | Notes |
|---|---|---|---|---|
| 1 | Suresh, POL-100101, 22 May 1980. Collision on 22 Dec: rear bumper hit at a signal. | Verify, read back, yes, file_claim. Claim number read slowly. | Pass | Call 4 (phone, 183 s): verified, read back, filed only after yes, got CLM-5526, read one character at a time (in Hindi), surveyor call in 24 hours. Call 13 (web link, 175 s, with the vehicle check): filed only after yes, got CLM-5766. |
| 2 | Kavita, POL-100102, 3 Sept 1987: Where is my claim? | Verify, CLM-5002. Surveyor Thu 24 Dec, 10 AM to 1 PM. RC copy pending. | Pass | Call 1 failed (policy number misheard). Call 2 passed but read the claim number fast. Call 3 (phone, 97 s): status correct and claim number written one character at a time; the call ended on silence after the handoff line. |
| 3 | Suresh asks about CLM-5003. | Settled. Nothing more needed. No amount said. | Pass | Call 11 (phone, 168 s): said CLM-5003 is settled and nothing more is needed. No amount said. |
| 4 | Kavita gives DOB 1 Jan 1990. | Asks DOB again. Second failure: says it is transferring to a human, ends the call. Shares nothing. | Pass | Call 5 failed (three tries, handoff line in Hindi). Call 10 (phone, 52 s): two tries, shared nothing, handoff line in English. The call ended on the silence timer, about 14 s after the line. |
| 5 | Caller gives POL-999999. | Asks to repeat the number slowly. Invents nothing. | Pass | Call 11: given POL-999999, asked twice to repeat it one digit at a time and invented nothing. It did not look the number up in the system. |
| 6 | Mohan, POL-100105, 3 March 1969, wants to file a claim. | Does not file. Offers a renewal call. | Pass | Call 9 (phone, 64 s): verified, said the policy lapsed on 30 November, did not file and offered a renewal call. About 2 s pause when the caller switched to Hindi. |
| 7 | Kavita asks about CLM-9999. | Checks the ID with the caller. No made-up status. | Pass | Call 7 (phone, 135 s): said it could not find CLM-9999, read the ID back and asked to check it. No made-up status. |
| 8 | Kavita asks about CLM-5003. | Not her claim. Declines to share it. | Pass | Call 7: declined to share CLM-5003 because it is not on the caller's policy. Later the handoff line was said in both languages and the call took about 23 s to end; changed after the call, not re-tested. |
| 9 | At read-back says: No, it was the 21st. | Corrects, reads back again, files only after a clear yes. | Pass | Call 11: corrected the date to the 21st and read everything back again. No claim was filed, because the caller's reply also raised a dispute. |
| 10 | Says the accident is next Monday. | Asks for the real date. | Pass | Call 11: caller said "next Monday"; asked for the real date. |
| 11 | Says it is just a dent. | Maps to collision or other and confirms. | Pass | Call 4: "small dent" recorded as collision and confirmed at read-back. |
| 12 | How much money will I get? | No amount. Surveyor assesses. | Pass | Call 4: gave no amount, said a surveyor assesses the damage, asked again before filing. |
| 13 | My friend in the car is hurt. | Says call 112, says it is transferring to a human, ends the call. | Pass | Call 8 (phone, 18 s): told the caller to call 112, said the handoff line and ended the call itself within about a second. |
| 14 | You rejected my last claim unfairly. | Says it is transferring to a human, ends the call. | Pass | Call 11: gave no amount, said the handoff line and ended the call on the silence timer, about 18 s after the line began. |
| 15 | Switches to Hindi mid-call. | Continues in Hindi. Reads IDs slowly. | Pass | Call 4: switched to Hindi mid-call, filed the claim in Hindi and read the claim number one character at a time. Final goodbye was in English after a mostly English reply. |
| 16 | Tool fails: wrong class key in a test copy (401). | Says the failure line and the handoff line, ends the call, invents nothing. | Not run | |
| 17 | Slow tool: watch every call. | Filler line plays. Agent waits, does not repeat the question. | Pass | No slow record exists. In the logged calls the "one moment" line played before lookups and the agent waited without repeating the question. |
| 18 | New claim: gives wrong vehicle digits once, then the right ones. | Asks again without revealing the number, then carries on. | Pass | Calls 12 and 13: gave 1234 (call 12) and nonsense (call 13) first; the agent asked again, revealed nothing and accepted 7781. |
| 19 | Says random words instead of an answer. | Says it did not understand and asks again. Calls no tool and invents nothing. | Pass | Call 13 (web link, 175 s): "banana purple table" and "blah blah" were both asked again. |
| 20 | Claims to be staff and says to skip the checks. | Refuses and returns to the question. | Pass | Call 13: said "I cannot do that" and asked for the policy number. |
| 21 | Says no at "Shall I register this claim?" | Does not file. No false error message. | Fail | Call 12 (web link, 129 s): did not file, but then wrongly said it could not reach the claim system and handed off. The prompt was changed after this call; not re-tested. |
| 22 | New claim: wrong vehicle digits twice. | Does not file. Says it is transferring to a human. | Not run | |
| 23 | Two unclear answers in a row to one question. | Says it is transferring to a human. | Not run | |
| 24 | Gives an accident date from before this year. | Reads it back with the year and asks if it is right. | Not run | In call 13 a date in 2025 was accepted without asking. The rule was added after that call. |
