# Models

How each video model reads the words of a prompt. Settings are left out on
purpose: length, resolution, aspect ratio, frame rate and seed belong to
the user's tool, and the prompt's prose doesn't control them.

Contents: Freshness · Choosing a model · Field test · Gemini Omni Flash
(and Veo 3.1) · Kling 4.0 · Runway Gen-4.5 · Luma Ray3.2 · Wan 3.0 ·
MiniMax Hailuo H3 · Seedance 2.5 · Sora 2 (shut down) · Anything else

## Freshness

Every section says when it was checked. Video models change monthly. If
the user names a model or version not here, or a section was checked more
than 90 days ago, and you can browse, read the vendor's current prompt
guide before writing. If you can't, say the notes may be stale and use the
portable format. "Unverified" marks what the research could not confirm:
don't build on it.

## Choosing a model

| The piece needs                                                          | Shortlist                                    | Why                                                        |
|--------------------------------------------------------------------------|----------------------------------------------|------------------------------------------------------------|
| Faces that read as real people, an accurate product label, readable text | Gemini Omni Flash                            | Won the field test on all three                            |
| Dialogue and sound in the same generation                                | Omni Flash, Kling 4.0, Wan 3.0, Seedance 2.5 | Native audio                                               |
| A whole scene in one generation, with cuts                               | Kling 4.0, Wan 3.0, Omni Flash               | Timed shot sequences inside one prompt                     |
| Several characters or products from photos                               | Kling 4.0                                    | Many tagged references, each with a stated role            |
| One precise move, sound added later                                      | Luma Ray3.2                                  | Silent; its guide is built around one move and named light |
| Animating a frame the user already has                                   | Runway Gen-4.5, Luma Ray3.2                  | Image-to-video prompts describe only the motion            |

Undecided: run the camera test (SKILL.md Step 4) on two or three. No test
wanted: Omni Flash.

## Field test

Xavier Collantes, Nov 2026: one vertical UGC product clip (an influencer
selling lemonade mix), the same prompt word for word on five models
through one API. His caveat: "maybe another model that acted poorly here
would excel at another use case."

| Model                | Verdict                                                                                                                                                                |
|----------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Gemini Omni Flash    | Winner. Most realistic, movement not exaggerated, readable text, the only accurate product label. Drew an unwanted TikTok logo because the prompt said "TikTok-style". |
| Seedance 2.5         | Runner-up. Readable text, convincing cutaways and handheld framing, dynamic lighting; the product was wrong.                                                           |
| Kling v3.0 Pro       | Played like a TV ad; couldn't render text; AI giveaways in the facial shadows. Kling 4.0 is newer and wasn't tested.                                                   |
| MiniMax H3 Max Turbo | Convincing light and influencer feel; unnatural facial expressions.                                                                                                    |
| Seedance 2.0         | Good product shots; the camera hold, eyebrows and mouth looked unnatural.                                                                                              |

The same test showed that settings live in the tool: the prompt asked for
15 seconds and every model returned 8. Source:
`~/docs/portfolio/articles/ai-influencer-video-models.md`.

## Gemini Omni Flash (and Veo 3.1)

Checked: 2026-12-07. Sources: DeepMind Omni prompt guide
(https://deepmind.google/models/gemini-omni/prompt-guide/), AI Studio Omni
docs (https://aistudio.google.com/docs/omni), Google Cloud video best
practices
(https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/best-practice),
the Veo 3.1 guide
(https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1).

Omni replaced Veo 3.1 in the Gemini API in October 2026; some other APIs
still offer Veo 3.1.

- **Shape.** Framing and motion first, then style, light, location,
  action. Omni needs less detail than Veo: "you don't need to describe
  every single little detail". Veo wants precise instructions in its
  order: "[Cinematography] + [Subject] + [Action] + [Context] + [Style &
  Ambiance]".
- **Dialogue and audio.** Omni always makes sound, so describe the music
  or write "No background music." and "No dialogue." Google's newest page:
  put a colon after the speaker's action and skip quotation marks: `The
  barista looks up and says: We open at six.` The older Veo guide quoted
  lines; if a line comes out garbled or as a caption, try the quoted form.
  Effects and ambience as `SFX: ...` and `Ambient noise: ...`.
- **References.** Say in words what each image is ("the woman in the
  first reference image"). For edits: "Keep everything else the same."
- **One shot or a scene.** Omni cuts between shots by default. For one
  shot write "In a single continuous shot." For a scene, mark beats with
  timecodes like `[0-5s]`.
- **Exclusions.** No field: describe the wanted state ("a desolate
  landscape with no buildings or roads", not "no man-made structures").
  Veo's negative-prompt box takes plain items ("wall, frame"), not "no
  walls".
- **Tips.** "Do not include control strings" such as `<FIRST_FRAME>`.
  Paste the identical character description into every scene.

```
Locked-off medium close-up, in a single continuous shot.
Subject: A man in his early 70s, stooped, brown skin with deep
creases and age spots, a trimmed white beard, round wire glasses, a
charcoal wool vest over a white shirt with rolled sleeves, a yellow tape
measure around his neck.
Setting: A narrow 1960s tailor shop, dark
wood counter, bolts of grey and navy wool on shelves, a brass-framed
mirror, dust in the air.
Camera: medium close-up at eye level, 50mm, shallow focus on his hands
and face. The camera is locked off on a tripod at chest height, no
movement.
Action: He threads a needle, misses once, smiles to himself, then threads
it.
Light: low warm sun through the front window from frame left, hard and
golden, a soft bounce on the shadow side; dust visible in the beam.
Audio: the tick of a wall clock, distant street traffic. No background
music. No dialogue.
Style: 35mm film, fine grain, warm amber grade, deep brown shadows.
Amber, charcoal, brass, cream. Natural skin texture.
```

## Kling 4.0

Checked: 2026-12-07. Source: Kling 4.0 user guide (Nov 4 2026),
https://kling.ai/quickstart/kling-4-model-user-guide. Kling 4.0 Flash is
the faster variant.

- **Shape.** The official template, in order:
  1. `@Image1 defines ___; preserve its ___.`
  2. `Scene and texture: ___; visual style: ___; camera tone: ___.`
  3. `0-X s: ___` (visuals, action, emotion)
  4. `X-Y s: ___` (camera movement, more detail)
  5. `Y s-end: ___` (closing shot)
  6. `[Audio]` dialogue or voiceover, ambient sound, music, effects
- **Dialogue.** Lines in quotation marks, in the language they're spoken
  in. With several speakers add "When one person is speaking, the others
  remain silent." The 3.0 form also works: `Mom (softly, surprised):
  "Wow, ..."`.
- **References.** Cite assets as `@Image1`, `@Video1` and state each one's
  role, or "the model will infer" it. Keyframes: "Use @Image1 as the first
  frame and @Image2 as the last frame." Edits: "Edit @Video1 ..." plus
  "Keep everything else unchanged."
- **One shot or a scene.** Multi-shot is on by default. For one shot write
  "single continuous shot" and switch multi-shot off if the tool shows the
  option. A scene uses the timed segments.
- **Exclusions.** "Only two types of negative instructions are truly
  necessary: no subtitles and no background music." More "can increase
  the likelihood of errors."
- **Tips.** "Describe visual details as explicitly as possible." Describe
  light concretely ("Side backlighting outlines the object's edges"). For
  animation, exclude photorealism explicitly.

```
@Image1 defines Jun; preserve his face, haircut and green jacket.
Scene and texture: a flat tar rooftop at dusk, wet from rain, water tanks
and antennas, the city skyline soft in haze; visual style: 16mm film,
heavy grain, teal and orange grade; camera tone: handheld, intimate.
0-3 s: Jun (a boy of about 12, thin, light brown skin, a buzz cut,
a green nylon jacket over a grey hoodie, scuffed white sneakers) climbs
onto a crate and looks out at the skyline, breathing hard. Single
continuous shot, medium shot at his eye level, 35mm, the handheld camera
drifts slowly to his left.
3-6 s: The camera keeps drifting and settles on his profile as a smile
starts; city lights come on behind him.
[Audio] Wind, distant traffic, a far-off siren. No background music. No
subtitles.
```

## Runway Gen-4.5

Checked: 2026-12-07. Sources: Runway Academy prompt guide
(https://academy.runwayml.com/prompt-guide), Runway SDK types. The Help
Center guides didn't load. Gen-4.5 is Runway's newest generator; Aleph
2.0 is its editing model.

- **Shape.** Text to video: "[Camera] shot of [a subject/object] [action]
  in [environment]. [Supporting component descriptions]". From an image:
  "The camera [motion description] as the subject [action]", describing
  motion only, since the image sets the look. Keep it under about 1,000
  characters: send the blocks' key nouns, the same words every time.
- **Audio.** Write no dialogue or audio lines; the API defines no audio
  option. Press reports of native audio are unverified.
- **References.** A first-frame image. Chain a sequence by using each
  clip's last frame as the next clip's first frame.
- **One shot or a scene.** Wording that implies a cut can produce one:
  write "Continuous, seamless shot." Timing: "[00:01] X occurs. [00:03] Y
  occurs."
- **Exclusions.** No field. "Describe what you want to see rather than
  what you don't want": "The locked-off camera remains perfectly still."
- **Tips.** "Make sure your prompt elements don't contradict each other."
  Terms it shows working: handheld, whip pan, crash zoom, slowly pushes
  in, "Raw indie film aesthetic".

## Luma Ray3.2

Checked: 2026-12-07. Sources: Luma "Text-to-Video Prompts" (Sep 22 2026),
https://lumalabs.ai/news/text-video-prompts; Luma API docs.

- **Shape.** One paragraph of 50 to 80 words: subject, action, setting,
  camera, style. The first sentence carries the most weight. Full blocks
  won't fit: write a short form of each block once (its key nouns, the
  same words every time) and use it in every Luma prompt.
- **Audio.** None: no dialogue or audio lines.
- **References.** Start and end frames, keyframes. From an image:
  "Describe only what changes, not what stays the same", and "Preserve
  exact silhouette, materials, background, and lighting."
- **One shot or a scene.** One shot per prompt.
- **Exclusions.** No documented field; phrase constraints as the wanted
  state.
- **Tips.** "Replace quality adjectives with physics." One primary move,
  optionally with one texture ("slow dolly-in with slight handheld
  feel"). Name the light source and direction ("warm rim light from upper
  left"). Words like "cinematic" or "stunning" force the model to guess.

## Wan 3.0

Checked: 2026-12-07. Source: Alibaba Model Studio Wan 3.0 prompt guide,
https://help.aliyun.com/en/model-studio/wan3-video-generation-prompt-guide.

- **Shape**, in order: an overall description; reference citations
  (`Image 1`, `Video 1`, `Audio 1`); shots as `Shot 1 [0-3s]: ...`, each
  2 to 5 seconds with no gaps; dialogue; effects and music; style; a
  negative list last.
- **Dialogue.** `she whispers: "..."`, `Voiceover: "..."`.
- **References.** By number, as above, with each one's role.
- **One shot or a scene.** The shot list inside one prompt is native; one
  shot is a single `Shot 1` line.
- **Exclusions.** An explicit list at the end: "List only what you do not
  want."

## MiniMax Hailuo H3

Checked: 2026-12-07. Source: MiniMax video generation docs,
https://platform.minimax.io/docs/guides/video-generation.md.

- **Shape.** A natural description with camera commands in square
  brackets right after the description they apply to, such as `[pan]`,
  `[zoom]`, `[static]`. The docs list the full set.
- **Audio.** Sound is on by default: describe it, or ask for none.
- **References.** First and last frame; reference images.
- **One shot or a scene.** One shot per prompt.
- **Exclusions.** None documented; phrase them as the wanted state.
- **Field test** (H3 Max Turbo): convincing light and influencer feel,
  unnatural faces.

## Seedance 2.5

Checked: 2026-12-07. Unverified: the BytePlus prompt guide didn't load.
Sources: Krea's Seedance 2.5 page
(https://www.krea.ai/blog/10-best-seedance-2-5-prompts-for-cinematic-ai-videos-2026),
Runway's changelog.

- Use the portable format; Krea's checklist is "subject, camera,
  lighting, mood, and sound".
- Native sound.
- **Field test:** runner-up; readable text and convincing handheld
  framing, but the product label was wrong. Attach a product photo with
  its role when the label matters.

## Sora 2 (shut down)

OpenAI shut down the Sora 2 models and the Videos API on Sep 24 2026
(https://developers.openai.com/api/docs/models/sora-2). Its archived guide
(https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide)
shaped the portable format (a prose scene, then camera, actions as beats,
dialogue) and three rules kept in this skill: "Each shot should have one
clear camera move and one clear subject action"; name three to five color
anchors; "Treat your prompt as a creative wish list, not a contract." If a
user asks for Sora, say it's gone and offer the chooser.

## Anything else

The portable format as it stands: subject first, exclusions phrased as
the wanted state, no audio lines unless the model makes sound. If you can
browse, read the vendor's prompt guide first and follow it where it
differs.
