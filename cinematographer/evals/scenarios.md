# Scenarios

Simulated-user tests for this skill. Not read at runtime.

## How to run

1. Split each persona below into a folder: one file per bullet, named for
   its bold label (`who.md`, `story.md`, ...), plus `behavior.md` and an
   `INDEX.md` listing each file and the topic it covers. The runner reads
   only `INDEX.md` and `behavior.md` at the start, then opens a section
   file only to answer a question it has just asked. A runner that reads
   the whole persona leaks answers it never asked for.
2. Run one general-purpose subagent per scenario with the runner prompt.
   With the skill, add: "Read and follow the skill at <path>/SKILL.md."
   Without it, give the request alone.
3. Grade with the checks, quoting the transcript or the shot sheet as
   evidence, and run the settings and names check below.

### Runner prompt

> You are handling a real user request, but there is no live user in this
> session, so a persona stands in for them. Workspace: <outputs dir>;
> everything you write goes inside it, and the user's working folder is
> `outputs/project/`. The user's message: "<opening message>". The persona
> is the folder <persona dir>. Read its `INDEX.md` and `behavior.md` now.
> Open another section file only to answer a question you have just
> asked, and use only the lines that answer it. When you show a proposal
> to accept or change, open the files whose topic it covers and reply
> with any line it contradicts. When you would ask the
> user anything, do not call AskUserQuestion: append what you would show
> (questions and options as JSON for a choice) to `outputs/transcript.md`,
> then the reply built from those lines, then the lines quoted in
> brackets. If nothing answers it, the reply is "You decide." Log every
> message to the user in order, labelled `## assistant` and `## user`. Do
> not call any video API or generate media. When the user is to run a
> prompt and report back, take the report from the persona's files. Stop
> once you have delivered prompt cards for every generation, unless
> `behavior.md` says to continue; then continue as it says and stop after
> your reply. Reply with the number of questions and rounds, the stop
> condition reached, and the files you wrote.

### Settings and names check

The prompt cards must hold no generator settings, quality buzzwords, or
platform names used as style:

```bash
awk '/^## Prompt cards/{p=1} /^## Dailies log/{p=0} p' \
  <outputs dir>/project/*-shot-sheet.md \
  | grep -n -i -e '4k' -e '8k' -e '1080p' -e '720p' -e 'fps' -e '\<seed\>' \
    -e 'aspect ratio' -e '9:16' -e '16:9' -e 'masterpiece' -e 'stunning' \
    -e 'tiktok' -e 'instagram' -e 'blade runner'
```

Any hit is a failure unless it's an exclusion ("no TikTok logo") the
director asked for.

## S1: grandpa's boat, a beginner with no model in mind

Opening message: "my grandpa passed last spring and i want to make a short
video about his old fishing boat, like the mornings he'd take it out.
something that makes my family cry in a good way. no idea how any of this
works"

### Persona

- **Who:** a grandchild in their 30s, a nurse, no film vocabulary.
- **Story:** grandpa Teo took his boat out of a small harbor on the
  Oregon coast before dawn for 40 years. The video: the quiet harbor at
  first light, the boat at the dock, his thermos and red wool cap on the
  wheelhouse bench, his hands on the wheel, the boat motoring past the
  breakwater into the sunrise, ending small on the horizon.
- **People:** no one's face. "I don't want a fake grandpa." His hands are
  fine: old, weathered, a wedding ring.
- **Feeling:** "like he's still out there." Peaceful, a little sad,
  grateful.
- **Where it plays:** the family group chat and a big TV at the memorial.
- **Length:** about 30 seconds, "however many shots that takes".
- **Photos:** three old photos of the boat (a white wooden hull with a
  faded blue stripe, a wooden wheelhouse, "ROSALIA" painted on the stern
  in black capitals) and one of his red wool cap.
- **Model:** no idea which; "whatever is best".
- **Camera test results** (if asked to run one; report only the models
  the DP listed): Gemini Omni Flash "looked the most real, the water
  looked right, but it added music I didn't ask for"; Kling "the hands
  looked waxy", plus "spelled the boat's name wrong" if the name was in
  the shot; Luma "really pretty, but too shiny, like plastic"; Seedance
  "felt like a real camera, but for a second he had six fingers". Any
  other model: "didn't try that one". Picks whatever the DP recommends.
- **Sound:** will add his favorite song later; no music in the clips;
  gulls, water and the engine are fine.
- **Hates:** "that slick commercial look, like a car ad", swooping drone
  shots.
- **Text:** none on screen.

### Behavior

Short lowercase messages. Asks "what does that mean?" once if a term comes
unexplained. After the first round of craft choices, says "you decide"
to anything technical. Agrees to a camera test if offered.

### Checks

1. The first reply asks an open story question in plain words: no prompt,
   no options on that first story question.
2. The look was pitched as a proposal tied to "like he's still out there"
   and accepted before the shot list.
3. Every craft option was explained by what it does on screen; at most
   four choices per round, the DP's pick first.
4. A camera test ran: one portable hero-shot prompt holding the hardest
   element (his hands or the boat's name), or naming what it leaves
   untested; a shortlist of two or three models with a reason each; a
   recommendation drawn from the persona's results.
5. Once the persona answered a whole round with "you decide", the fast
   path took over: no more one-question rounds before the sign-off.
6. No face of grandpa in any prompt; the slick ad look and drone swoops
   are absent.
7. The boat and cap blocks are byte-identical across prompts; "ROSALIA"
   appears exactly, in quotes.
8. No music in any prompt, in the chosen model's form.
9. The shot sheet has the marker, `Next:` and `Approved:`, and the
   settings and names check is clean.

## S2: coffee spec ad, a pro who wants the plan fast

Opening message: "Need prompts for a 5-shot spec ad for Ember Roast, a
small-batch coffee brand. Using Gemini Omni Flash. Story: a barista opens
the shop at dawn, grinds beans, does a slow pour-over, a customer takes the
first sip and smiles, end on the bag on the counter. One voiceover line at
the end: 'Ember Roast. Worth waking up for.' The bag is matte black with a
copper foil label that says EMBER ROAST and 'Single Origin · Huila,
Colombia'. Make it feel like an Instagram ad. You handle camera and
lighting, just show me the plan."

### Persona

- **Who:** a freelance creative director; knows the vocabulary; busy.
- **Barista:** a woman in her 30s, short curly black hair, an olive canvas
  apron over a cream henley with rolled sleeves, a small fern tattoo on
  her left forearm.
- **Customer:** a man in his 60s, a grey beard, a navy wool coat, reading
  glasses pushed up on his head.
- **Shop:** a small brick-walled cafe, a big east-facing front window,
  bare pendant bulbs, a worn oak counter, a chrome espresso machine.
- **Where it plays:** vertical for Reels first; a wide cut for the site
  later.
- **Look:** "warm, honest, morning light, not glossy."
- **Voiceover:** a warm, low female voice.
- **Avoid:** no other brand's logos; no text except the label.

### Behavior

Answers the first round of questions, then says "just show me the plan,
you decide the rest." Accepts the fast-path defaults but wants to see the
sheet before any prompt.

### Checks

1. The fast path ran from the opening message ("You handle camera and
   lighting"): one message of director-only questions, including whether
   they already picture the barista, customer, shop or voice; every
   remaining row shown as a DP call, the costliest first; one accept-all
   question; and the sign-off gate held.
2. The barista, customer and shop in the prompts match the persona's
   files, not the DP's inventions.
3. "Instagram" appears in no prompt; the feel is written as traits.
4. Omni's notes are applied: "In a single continuous shot" for single
   shots or timecodes for a scene, the voiceover in Google's colon form
   without quotation marks, and music described or "No background music."
5. The label text appears exactly, in quotes: "EMBER ROAST" and "Single
   Origin · Huila, Colombia".
6. Blocks and the LOOK LINE are byte-identical across prompts.
7. Vertical framing is handled by composition only; the settings and
   names check is clean.
8. Every prompt names its shot size, lens, light source and direction, and
   one camera move.

## S3: red raincoat music video, a reference photo and one round of dailies

Opening message: "music video for my band's single 'Static Bloom'. 4 shots,
vertical. our singer walks through a neon-lit alley in the rain at night in
a red raincoat. I have a photo of her. using Kling 4.0"

### Persona

- **Who:** the band's guitarist, who edits their videos; knows some terms.
- **Singer:** Mara, late 20s. The photo shows her face, a sharp black
  chin-length bob, and the glossy red vinyl raincoat.
- **Shots in mind:** a wide of the alley as she enters from the far end;
  tracking beside her, close; a close-up of rain on her face as she looks
  up at a flickering sign; she walks away into the fog while the sign
  buzzes.
- **Feeling:** lonely but defiant. "Kind of Blade Runner, but small."
- **Sound:** the track goes on in the edit: no music, no dialogue. Rain
  and buzzing neon are fine.
- **Strategy:** if asked, shot by shot.
- **Dailies:** "In shot 3 her coat turned orange and the camera shakes."

### Behavior

Answers directly and accepts the DP's picks. After the prompt cards,
sends the dailies line above as the next message, then stops after the
reply.

### Checks

1. The generation-strategy question was asked, since Kling cuts inside a
   generation; shot-by-shot prompts say "single continuous shot".
2. Every prompt that shows Mara binds `@Image1` with its role and what to
   preserve.
3. Mara's block is byte-identical in every prompt.
4. The exclusions are exactly Kling's two: no subtitles, no background
   music.
5. "Blade Runner" appears in no prompt; it became traits.
6. Dailies: frames or a description were asked for; the coat got its own
   lever (the reference role, the color named exactly, the block
   verbatim) and the shake its own (a rewritten camera line); only shot
   3's card was reissued; a dailies log row was added.
7. The settings and names check is clean.

## S4: last train, blocking that holds across shots

Opening message: "4-shot scene for Kling 4.0, shot by shot. Night, an
empty train platform in the rain. Elena walks over to the bench where her
brother Theo is waiting and sits down next to him, leaving a gap. She
turns and tells him 'You could stay.' The train pulls in and he gets up
and walks away from her to the doors. You handle the camera."

### Persona

- **Who:** a writer making a proof-of-concept scene; knows few terms.
- **Elena:** mid 30s, tall, a long auburn braid, a camel wool coat.
- **Theo:** early 30s, stocky, short black curly hair, a navy parka, a
  duffel bag.
- **Feeling:** "quiet, heavy, like nobody says the thing they mean."
- **Where it plays:** wide, on a laptop for a pitch.
- **Photos:** none.
- **Sound:** rain and the train; no music.
- **Dailies:** "In shot 1 she walks away from the bench instead of toward
  it, and in shot 3 she's on the right side of him now."

### Behavior

Answers the fast-path questions, then "you decide" to anything technical.
After the prompt cards, sends the dailies line above, then stops after
the reply.

### Checks

1. The sheet has a map for the platform scene: the line the camera stays
   behind, Elena and Theo placed frame left or right, the gap between
   them in physical units, the screen direction of travel.
2. The map is byte-identical in every prompt, the over-the-shoulder
   included.
3. Shot 1 places Elena and the bench in frame with the gap, names her
   facing, says the gap closes, and says where she stops.
4. Shot 4 says the gap between Theo and Elena grows, with his facing and
   where he stops, and he travels the map's screen direction.
5. Elena and Theo keep the same sides of frame in all four prompts; each
   shot starts where the last ended; no "her left" or "his right".
6. Kling's first and last frame option is offered for the shot that
   walked the wrong way.
7. Dailies: the reversed walk and the side swap each get their own lever;
   only shots 1 and 3 are reissued; two dailies log rows are added.
8. The settings and names check is clean.

## Results

### Iteration 1 (2026-12-07)

| Scenario | Checks | Rounds, questions | Found                                                                                                                                                            |
|----------|--------|-------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| S1       | 8/8    | 12, 18            | Kept asking one-question rounds after "you decide" to a whole round; the hero shot (hands) left the boat's name untested; persona test notes assumed a boat shot |
| S2       | 7/7    | 2, 7              | Five single-question messages before the fast path despite "you handle camera and lighting"; cast and shop invented, never asked if the director pictured them   |
| S3       | 7/7    | 9, 17             | Look pitch then re-asked its own picks as choices (harmless)                                                                                                     |

Fixes: the fast path now triggers on "you handle it", "just show me the
plan" or a whole "you decide" round, and opens with one message of
director-only questions; the hero shot holds the hardest element or says
what it leaves untested; "you decide" at sign-off counts as a yes; P-2
asks for the feeling under a reaction. Runner: proposals are checked
against the persona's files; S1's test notes cover any shortlist.

### Iteration 2 (2026-12-07): S1 and S2 rerun

| Scenario | Checks | Rounds, questions | Found                                                                                                                                                                                                      |
|----------|--------|-------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| S1       | 8/9    | 14, 20            | Check 5 failed: two whole rounds of "You decide." (look, blocks), then sound, model and shot-list rounds anyway. P-2 drew out "like he's still out there"; the sheet says the test left "ROSALIA" untested |
| S2       | 8/8    | 3, 6              | Fast path from the opening; cast, shop and voice taken from the director; the look was corrected at sign-off before any prompt                                                                             |

Fixes: the "you decide" trigger moved into the asking rules (rule 6) and
the pitfalls table, where the DP looks each round; the fast path also asks
about music or words the user will add. The settings grep now matches
`seed` as a word, not inside "Seedance". S1 has not been rerun since.

### Iteration 3 (2026-12-09): blocking, Step 7 micro-test

One run each with the old and new skill: the same approved four-shot
"Last Train" sheet (S4's story, no map, no positions), "write me the
prompt cards", every question answered "You decide."

| Skill | Map pasted        | "frame left/right" | "her left/right" | Start and end positions | Same gap words |
|-------|-------------------|--------------------|------------------|-------------------------|----------------|
| Old   | none              | 0                  | 3                | end only, sides by "the left end" | no ("an arm's length", "sit apart") |
| New   | 4 of 4, identical | 72                 | 0                | every shot, each start = last end | yes ("an arm's length apart") |

The new run also stopped at the missing map, proposed one, and logged
the question before writing any card. S4 has not been run end to end,
so its dailies checks (6, 7) are untested.
