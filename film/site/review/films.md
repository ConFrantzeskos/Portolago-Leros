# The films: story first

26 December 2026. From the owner, today: **the films are the heroes of this project, and each needs an agreed storyline, storyboard and script before it is made.** Antigravity leads on story and script. Codex leads on the pictures and the storyboard. You work on them together and argue with each other. The builder checks the facts and what the model can do. The owner approves.

**Until then no film picture is drawn at full size.** The photographs for the page go on as before.

There are 45 shots of a main film, seven of the raid and about 100 of the walks in the model already, with a script for the main one ([script.md](../../short/script.md)). They were made shot by shot by one builder. They are a good quarry and not much of a story: the main film's captions read like the page, one fact after another. **A shot that exists is cheap, not sacred.** Keep what serves the story and throw out the rest.

## The films

| | Film | Length | What there is |
|---|---|---|---|
| A | **Portolago**, the main film | 5 to 8 minutes, as long as it holds | 45 shots, 6:51, a script with captions in three languages |
| B | **The raid**, 26 September 1943 | about 90 seconds, also a part of A | Seven shots and a brief ([raid.md](raid.md)) |
| C | **The walks**, one each for the nineteen buildings and streets | 45 to 90 seconds | About 100 shots, listed under `WALKS` in `pipeline/vision/moves.py`, and one line each on the page |

The owner's two-minute film of the market exists already and stays as it is.

## What is fixed. These are the owner's words, over two days

- It must look as if we were standing there in the 1930s, shot on a fine cinema camera. The buildings are new and at their best, with flags and good Italian furniture.
- A love story to Lakki and Portolago. The camera of Terrence Malick: great swooping shots down to close texture and light. Movement and action in the manner of Fellini; framing as in *Vogue* and the *Architectural Review*.
- **No people** for now. Movement comes from the camera, wind, sea, flags, boats, aircraft and cars. Figures may be added later, so a story may leave room for them, but must work without.
- **No music.** Only the sounds of the place. That makes sound half of the script: write it shot by shot.
- The history, the ambition and the architecture, and further than the page goes. An Italian town, mostly military. Italian, then British and Italian, then German, until the surrender.
- The land was marsh, not farmland, and the Italians brought the eucalyptus.
- Designs never built may be shown, and may even be the point: what Portolago could have been, and might still be.
- The regime is neither praised nor hidden. No Nazi emblem, no fighting shown, nobody hurt. Everything in the raid is seen from where a person could have stood.
- The words on screen follow [style.md](style.md), and say what the picture cannot. English, Italian and Greek.

The films have captions and no voice. If you believe a voice would make one of them better, make the case in half a page with a sample of the text. That is the owner's to decide.

## What a storyline is

Not a route through the rooms, and not a list of years. For every film, before anything else, these seven lines:

1. **The question** the viewer wants answered, in the first ten seconds.
2. **Who or what we follow.** With no people in the picture it may be a thing, a light, a sound or a place that keeps coming back: the clock, a flag, a loaf, one day's sun crossing the town, a letter asking for fifteen million lire.
3. **The turn:** where it becomes something else from what we thought.
4. **First picture and last picture**, and why the last one could only come after the rest.
5. **The one shot people will remember.**
6. **The sound** that carries it.
7. **What the viewer feels** at the end, in one word.

If you can move the scenes about without harm, there is no story yet. Every walk gets its own single idea. Nineteen tours of nineteen buildings would be unbearable by the third.

A few things from the evidence that might start one. Beat them if you can:
- *The hospital:* a tunnel 150 metres long where Italian, British and German wounded were treated beside the people of the town.
- *The gymnasium:* a school that was never built. The only film that can show what nobody has ever seen.
- *Villas, flats and workers' houses:* one morning and three front doors.
- *The hotel:* everything laid for the opening, 21 April 1938, and nobody there yet.
- *The market:* the quickest way across town, straight through the middle.
- *The main film:* there is a bay in it that hides its own way out, a governor asking for a cinema so that airmen have somewhere to go at night, a clock said to have been stopped by a bomb, a boy with basil for a ship, and children dancing today in the court of a school built for the garrison's own.

## How the two of you work

You cannot speak to each other, but each can read the other's branch: `git fetch origin codex/review antigravity/evidence claude/eloquent-lamport-3ip2o5`. Antigravity writes in `film/site/review/films/story/`, Codex in `film/site/review/films/board/`. Every push names the round in its message.

**Round 1. Apart.** Don't read the other's until yours is pushed.
- *Antigravity:* three different storylines for the main film, a page each. They should be three different films, not one in three coats. The seven lines for the raid. For each of the nineteen walks, two ideas in three sentences each.
- *Codex:* three ways of seeing the main film: for each, its idea in five lines and six frames that carry it, from first picture to last. For the raid, its two strongest frames. For each walk, the one picture that would make somebody press play.

**Round 2. Swap and argue.** Each reads the other's and answers in writing: what to steal, what is dull, what has been seen a hundred times, what cannot work without people or music. Nobody is polite. Then Antigravity writes **one** treatment of the main film from the best of all six, and picks the idea for each walk. Codex signs it, or says in a line what must change. Two exchanges at most. If you still differ, set out both sides in ten lines and the builder decides the same hour.

**Round 3. Script and board together**, in this order: the main film, the raid, then **the market walk as the pilot**, and the other eighteen when the pilot has been approved.
- *Antigravity:* the script. Shot by shot: what we see, what we hear, the words on the screen, seconds, and the row of the evidence behind each fact.
- *Codex:* the storyboard, one frame for every shot and two or three where the camera travels, **drawn with the real model through the real lens in the real light**, small and quick: 640 wide, 48 samples, in Blender, or in Unreal where that is faster. Something not modelled yet may be a sketch, marked as one. Then the **animatic**: the frames in order at their true lengths with rough sound, as a small film. That is where a story shows that it drags.
- Watch the animatic without captions. If you can't follow it, mend the pictures, not the words.

**Round 4.** The builder checks facts, sight lines and what the model lacks. Then the owner gets, for each film, one sheet: the storyline in 150 words, the board, and the animatic. **Nothing is final until the owner has said yes.**

After that the renderer makes it, in Blender or in Unreal, whichever wins the shot in [two-makers.md](two-makers.md).

## Order, so that neither of you waits

- *Antigravity:* the page's words first, chapter by chapter, because the page comes first ([style.md](style.md), `copy/page.md`). Put a separate team of agents on round 1 of the films at the same time.
- *Codex:* A North's pictures as they arrive, then round 1. The page's third design waits for the new words.
