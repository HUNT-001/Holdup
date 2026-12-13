# Holdup report

## Fix before sending (6)

### C3 CONTRADICTED: Bakery owners will pay $199 per month per shop.
- Evidence (interview_owner.md): "I could justify $40 a month. At $199 I would just keep using my notebook."
- Why: The owner indicates $199 is unaffordable, contradicting the claim of willingness to pay that amount.
- Suggested fix: Revise pricing expectations based on customer willingness to pay.
- Ask next: What monthly price would you consider reasonable for a demand‑forecasting tool?

### C4 CONTRADICTED: 40 bakeries are paying customers today.
- Evidence (pilot_metrics.csv): "paying customers,3"
- Why: The pilot data shows only 3 paying customers, not 40.
- Suggested fix: Update the paying‑customer count to reflect actual numbers.
- Ask next: How many bakeries are currently paying for your service?

### C5 CONTRADICTED: Our pilot cut waste by 50% in the first month.
- Evidence (pilot_metrics.csv): "waste before pilot,11%
waste after pilot,9%"
- Why: Waste reduction is 2 percentage points (~18%), far short of a 50% cut.
- Suggested fix: Report the actual waste reduction percentage achieved in the pilot.
- Ask next: What was the percentage change in waste during your pilot?

### C6 CONTRADICTED: Setup takes 10 minutes and needs no staff training.
- Evidence (interview_owner.md): "It took my manager most of a week to get the sales export working."
- Why: Setup required a week, not 10 minutes and no training.
- Suggested fix: Adjust the setup time claim to match observed implementation duration.
- Ask next: How long did it take to set up the forecasting system in your bakery?

### C2 UNSUPPORTED: There are 200,000 independent bakeries in our launch market.
- Evidence (pitch_deck.md): "There are 200,000 independent bakeries in our launch market."
- Why: No external data provided to verify the market size.
- Suggested fix: Provide an independent market research source for the number of bakeries.
- Ask next: How many independent bakeries exist in your target region according to industry reports?

### C7 UNSUPPORTED: No other tool forecasts demand for small bakeries.
- Evidence (pitch_deck.md): "No other tool forecasts demand for small bakeries."
- Why: No external evidence is provided to confirm the absence of competitors.
- Suggested fix: Provide market research showing lack of competing tools.
- Ask next: Are you aware of any other demand‑forecasting solutions for small bakeries?

## Rejected by founder (2)

### C1 CONTRADICTED: Independent bakeries throw away 30% of what they bake every day.
- Evidence (interview_owner.md): "We throw out maybe 8 to 10 percent on a normal day, more after holidays."
- Why: The interview states waste is 8‑10%, not 30%.
- Suggested fix: Adjust waste estimate to reflect 8‑10% daily waste.
- Ask next: What is the typical percentage of baked goods you discard each day?

### C8 UNSUPPORTED: We are raising $600,000 to reach 500 shops in 18 months.
- Evidence (pitch_deck.md): "We are raising $600,000 to reach 500 shops in 18 months."
- Why: No external verification of the fundraising amount or target timeline is given.
- Suggested fix: Include a term sheet or investor commitment to substantiate the raise.
- Ask next: What is the current status of your fundraising round and the milestones tied to it?

## Run log

- Model: openai/gpt-oss-120b (groq)
- Calls: 2; tokens in/out: 1111/1248
- Model time: 3.3 s
- Findings not yet reviewed: 0
- Session time, upload to export: 1.9 min
