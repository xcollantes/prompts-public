# Winning Decks: What the Best Silicon Valley Pitches Actually Do

Detail behind SKILL.md. Read this before Step 6, before writing
deck-content.json, and again whenever you are choosing slide order or
deciding what to cut.

Everything here comes from decks that closed real rounds and from
published investor research. When a rule here conflicts with a generic
presentation instinct, this file wins.

## The Sequoia framework: ten sections, ten questions

Sequoia Capital's pitch outline is the closest thing to a standard the
industry has. Airbnb, Brex, and Allbirds all raised on decks shaped by
it. Each section exists to answer one investor question. A slide that
does not answer its question is decoration.

| Section         | The question it must answer                          |
| --------------- | ---------------------------------------------------- |
| Company purpose | What is this, in one declarative sentence?           |
| Problem         | Whose pain is this, and how are they coping today?   |
| Solution        | Why does your way make the pain go away?             |
| Why now         | What changed in the world that makes this possible?  |
| Market size     | If everything works, how big can this get?           |
| Competition     | Who else is after this, and why do you win?          |
| Product         | What does it actually look like in use?              |
| Business model  | Who pays, how much, and how does money flow?         |
| Team            | Why are these the people who will pull this off?     |
| Financials, ask | What do you need, and what will it buy?              |

**Why now is the section founders skip and investors miss most.** A big
market is not enough. Sequoia wants the reason this market is ready to
move at this moment. Uber pointed at smartphone adoption curves. Airbnb
pointed at the 2008 recession pushing travelers toward cheaper stays and
homeowners toward extra income. Give the deck its version of that.

## Y Combinator seed guidance

YC's seed deck advice, from Aaron Harris's seed template and Kevin
Hale's deck design talks, compresses to a few hard rules:

- **Legible, simple, obvious.** Every slide readable from across the
  room, one idea per slide, understandable without narration. If a
  slide needs the founder talking to make sense, it fails as a sent
  deck, and most decks are read cold in an inbox.
- **A deck should leave 5 to 7 memorable ideas, not 30 facts.** Decide
  which 5 to 7 before writing a single slide. Everything else is
  supporting material or cut.
- **Seed decks earn no length.** Most seed companies do not have enough
  history to fill a long deck honestly. Padding reads as muddle, and
  muddle reads as a muddled founder.
- The Harris seed skeleton, when in doubt: Problem, Solution, Traction,
  Revenue or Business Model, Market and Growth, Team.

## Kawasaki's 10/20/30, mapped to this skill

Guy Kawasaki's rule: 10 slides, 20 minutes, 30 point minimum font. This
skill enforces it as floors, with a little seed-stage slack on count:

- **13 slides is the hard cap.** 10 to 12 is the target.
- **Headlines at 28pt equivalent or larger, body at 18pt or larger.**
  In the HTML deck that means body text no smaller than 24px at 1280
  wide. If text must shrink to fit, the slide has too much text.
- 20 minutes of talk track, which at 10 to 12 slides is under two
  minutes a slide. The `notes` field carries the talk track.

## What DocSend's research says investors actually do

DocSend instruments thousands of real fundraising decks. The numbers to
design against:

- **About 3.5 minutes per deck, roughly 19 seconds per slide.** The
  deck is skimmed, not studied. Front-load the story; a great slide 11
  saves nothing.
- **Product slides get the most attention, around 77 seconds.** The
  product slide must carry real weight: what it looks like, what the
  user does with it. This is why the `visual` placeholder exists.
- **Team slides hold attention around 46 seconds** at early stage.
  Credentials must be specific: "built pricing at Instacart," not
  "experienced operator."
- **Business model slides draw about 48% more scrutiny than average,
  and traction about 25% more.** These two slides get the most hostile
  read in the deck. Every number on them must be defensible, tagged,
  and consistent with the business plan.

## Teardowns: three decks worth copying from

**Airbnb, 2009. Raised $600K from Sequoia. Problem-led.** Ten slides.
Purpose in one line: "Book rooms with locals, rather than hotels."
Problem stated in three short bullets, market math on a single slide,
no traction slide because there was little traction to show. The lesson:
with no numbers, the problem and the wedge carry the deck, and brevity
reads as confidence.

**Uber (UberCab), 2008. Raised $1.25M. Scenario-honest.** Showed a
best case and a worst case for market size side by side instead of one
inflated number. The lesson: investors discount every rosy number they
see; showing the conservative case yourself buys credibility that a big
TAM alone cannot.

**Buffer, 2011. Raised $500K. Traction-led.** Put the numbers right
behind the title slide because the numbers were the headline: revenue,
users, growth, all real. The lesson: lead with the strongest card in
the hand, not with the section a template puts first.

## The sequencing rule

**One slide order does not fit every founder.** Order the deck around
the strongest asset, which Step 2 of SKILL.md captures as the lead
card answer. Start from the classic order and apply the row that
matches:

| Lead card       | Reorder                                                |
| --------------- | ------------------------------------------------------ |
| Traction        | Traction slide immediately after the title, Buffer     |
|                 | style. The numbers are the hook; everything after      |
|                 | explains how they happened.                            |
| Team pedigree   | Team right after Problem. "These people, this          |
|                 | problem" is the story.                                 |
| Product or demo | Product directly after Solution, with a `visual`       |
|                 | placeholder for a real screenshot. Let the product     |
|                 | make the argument.                                     |
| Market timing   | Why Now promoted to slide 3, as a `statement` slide.   |
|                 | The insight is the asset; state it early and plainly.  |
| Not sure        | Classic order: purpose, problem, solution, why now,    |
|                 | market, product, competition, model, traction, team,   |
|                 | ask.                                                   |

The ask is always the last slide, whatever the order. Investors expect
the deck to end with what is being raised and what it buys.

## What to cut when the deck runs long

Cut in this order, and say what was cut when handing off:

1. The standalone why-now `statement` slide, folding its point into the
   problem or market slide's `notes`.
2. The traction slide, when traction is thin. A weak traction slide is
   worse than none; thin numbers go in the business plan instead.
3. The financial snapshot table. Seed investors read projections in the
   plan, not the deck.

Never cut: purpose, problem, solution, product, market, team, ask.
