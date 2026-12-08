# Cap Table Math: Seed-Stage Equity, Done Simply and Checked

Detail behind SKILL.md. Read this at Step 4, before writing the Equity
and Cap Table section of the plan. This is illustrative modeling for a
pitch, not legal or tax advice, and the plan says so in one line.

The seed-stage simplification that makes this tractable: **a priced
round and a post-money SAFE round reduce to the same arithmetic.**
Ownership sold = money in / post-money valuation. Model everything
that way and say so.

## Inputs to collect

All of these come from Stage 4 of the interview:

- **Founder split**: percentages of the founder pool per founder,
  summing to 100.
- **Existing SAFEs or angels**: a list of {amount, post-money cap}.
  A discount-only or pre-money SAFE is modeled at its cap as if
  post-money, with the assumption stated in the plan. That overstates
  its dilution slightly, which is the conservative direction.
- **ESOP target**: option pool as a percent of the post-round company.
  10% is the common default, 15% when the hiring plan is heavy.
- **The round**: amount raised, plus one of post-money valuation or
  target dilution. Any two of {amount, post-money, dilution} give the
  third: dilution = amount / post-money.

If the founder deferred the valuation to comparables, resolve it after
Step 3 research, present the comps, and confirm the number before
computing anything here.

## The computation

Work in percentages of the fully diluted post-round company:

1. New investors: `new = round_amount / post_money x 100`
2. Each SAFE i: `safe_i = amount_i / cap_i x 100`
3. ESOP: the target percent, taken at face value. **The pool is
   created pre-money, so it dilutes founders and prior SAFE holders,
   not the new money.** State this in the plan; VCs assume it, and a
   founder who does not know it looks unprepared.
4. Founders as a class: `founders = 100 - new - sum(safes) - esop`
5. Each founder: `founders x their split`

**Run the arithmetic with python3, never in your head, whenever there
is more than one SAFE.** One slip in a cap table costs more founder
credibility than any other error in the room:

```bash
python3 -c "
new = 1_500_000 / 10_000_000 * 100
safes = [200_000 / 4_000_000 * 100, 300_000 / 6_000_000 * 100]
esop = 10.0
founders = 100 - new - sum(safes) - esop
print(new, safes, founders, founders + new + sum(safes) + esop)
"
```

## Checks, in order

1. **founders <= 0 is an input error, not a result.** The caps and the
   round are inconsistent. Go back to the user, show the arithmetic,
   and fix the inputs. Never fudge a row to force a fit.
2. **Both columns must sum to 100.0.** Pre-round and post-round each
   total exactly 100.0 after rounding to one decimal. If rounding
   drifts the total, adjust the largest holder's rounding, and only
   the rounding.
3. **Founders below 60% after a seed round earns a warning**, in the
   Equity section and again in the handoff critique. It is a flag
   investors push on: too little founder ownership this early reads as
   a motivation risk for the next two rounds of dilution.

## Worked example

Two founders split 60/40. Existing SAFEs: $200K at a $4M post-money
cap, $300K at a $6M cap. ESOP target 10%. Raising $1.5M at a $10M
post-money cap.

- new = 1,500,000 / 10,000,000 = 15.0%
- SAFE 1 = 200,000 / 4,000,000 = 5.0%
- SAFE 2 = 300,000 / 6,000,000 = 5.0%
- ESOP = 10.0%
- founders = 100 - 15 - 5 - 5 - 10 = 65.0%, so founder A = 39.0%,
  founder B = 26.0%
- Check: 39 + 26 + 5 + 5 + 10 + 15 = 100.0. Founders hold 65%, above
  the 60% line, no warning.

## What the Equity section shows

Two tables plus the math, in this order.

Current (pre-round). SAFEs have not converted, so they appear as
outstanding convertibles below the table, not as rows:

| Holder    | Ownership |
| --------- | --------- |
| Founder A | 60.0%     |
| Founder B | 40.0%     |
| Total     | 100.0%    |

Outstanding convertibles: $200K SAFE ($4M cap), $300K SAFE ($6M cap).

Pro-forma (post-round, fully diluted, all SAFEs converted at cap):

| Holder        | Pre-round % | Post-round % | Change      |
| ------------- | ----------- | ------------ | ----------- |
| Founder A     | 60.0        | 39.0         | -21.0 pts   |
| Founder B     | 40.0        | 26.0         | -14.0 pts   |
| SAFE holders  | conv. note  | 10.0         | converted   |
| ESOP          | 0.0         | 10.0         | new pool    |
| New investors | 0.0         | 15.0         | this round  |
| Total         | 100.0       | 100.0        |             |

Below the table, show the math inline in one line each: post-money,
new money, dilution = new money / post-money. Then the founder-class
summary: "Founders go from 100% to 65%, a 35% relative dilution."

Price per share appears only when a share count exists. When the
founder has none, either omit it for a pure SAFE round, or footnote
the standard modeling default of 10,000,000 fully diluted shares and
derive from there.

## Assumptions to state, verbatim shape

End the Equity section with three lines:

- All SAFEs modeled as post-money SAFEs converting at their caps.
- ESOP created pre-money; it dilutes existing holders, not this round.
- Share count {{REAL_OR_DEFAULT_10M_FOOTNOTE}}; percentages are fully
  diluted.
