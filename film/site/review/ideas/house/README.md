# The twentieth building

[Walk the three plans](index.html) · [Why a building](../../briefs/art-direction.md) · [Where the journey begins](../../where/index.html)

**Try the crossing first.** Come up the lane and stop where the roof runs out. You can take in the two corners in one glance. The hospital lies to the left, the room where people are eating to the right, the island straight ahead. Someone who came about one building can cross the square again from memory.

These are three proposals for the way through the site. All dimensions are invented for the exercise, grade E, **found**. They describe no actual room or road on Leros. Nothing here substitutes for the measured walk through town in Unreal.

## 01 · [The court](index.html#1)

Enter under 2.42 m of clear height. A strip of sun lies across the floor. In the middle there is a moment when all the walls come into view. The market is the square. Come for the film and the people running from the screen to the street lead you right back here.

Put the chart in the entrance, the history in the inner walk and the nineteen addresses on the outside of the ring. Reserve one opening opposite the visitor for films, with thirteen island journeys beyond it. The low outer room on the left holds the hospital and the years after the war. The future opens for supper in the middle. It should be possible to watch the whole history and to sit down at the same table for a second time.

**My objection.** The four openings are easy to confuse. The circular roof quotes the building we are trying to reveal. I would put this one aside even though I like the moment when the shadow lets go of the floor.

## 02 · [The bend](index.html#2)

The square is at the far end, beside the stair. A small piece of the next shop is visible in the frame of the first. Keep the glass close. Give the thirteen island journeys the open side. Give the shops, flats and public buildings nineteen doorways along the other. At the bridge let the street close overhead. War breaks into a morning of ordinary business. Put the cinema, the hospital and the films under and beside it. Keep the market out of sight until the last bend opens onto tomorrow.

**My objection.** The pull of the next window is very good for a film. Once past the hospital the visitor has to turn all the way back to find it. Keep a direct address for every room, including the difficult years. A visitor who has to use the address book has told us something about the plan.

## 03 · [The crossing](index.html#3)

The narrow lane from the landing tells the short story of how this harbour came to matter. Give it the chart between the dark mouth of the porch and the light at its far end. The square at the crossing has two unequal corners. Across the opening beyond them lie thirteen destinations on Leros. All nineteen buildings belong on the transverse walk.

Start left with the hospital, war, confinement, care and testimony. Turn right towards the cinema and shops. You hear a chair move under the second low ceiling before the market court appears. The films can be entered from either side of the cinema. At the table give the visitor a way to see the repair that would make this evening possible and a way back to the landing.

**My objection.** A visitor could take only the sunny arm. The account at the crossing has to carry enough of the history to make the two halves inseparable. Keep the two paths equal in width. There must be no triumphal procession down a single axis.

## What I would keep

From the [page study](../page/index.html) keep the quiet reader, addresses one can send to somebody else, full photographs, captions and the chart. Give up the three covers, the sequence of competing introductions and the obligation to follow one long chapter order. From the present page keep the island, archive and building records and the ability to return to the same place. A film should return its viewer to the threshold where they entered it.

The following is my conjecture. The [office brief](../../../../../pipeline/vision/standards/art-direction.md) describes a widening square, a wayfinding drum and a shopfront that draws us round a bend. I would give **Petracco the crossing** for the legibility of the whole plan and **Bernabiti the bend** for what happens to the body passing one opening after another. I suspect both would discard the literal ring. The strongest objection to my choice is the ease with which the crossing might turn into a ceremonial approach. Antigravity’s archival reading and a stranger trying to find the hospital should challenge this judgement.

## Test conditions

Choose a plan, then press **Walk**. Press Space to pause or resume, the arrows to advance or retreat, or select a numbered stop. Click the ground plan or the unfolded section to change position. Dark shapes stand on the ground. Pale shapes are overhead. The small wedge gives the direction of sight. Each plan, section and view comes from [the same solids and route](plans.js). Only the principal walk has been modelled. The proposed destinations are uses for the adjoining spaces. They have no finished interiors or collection links yet.

| Test | Court | Bend | Crossing |
| --- | ---: | ---: | ---: |
| Length of the walk | 41.29 m | 39.75 m | 38.28 m |
| Lowest ceiling along it | 2.42 m | 2.54 m | 2.48 m |
| First daylight target | Ground inside the ring | Next reveal on the outer edge | Opening between the corners |
| Part held in shade | Entrance and gallery | Under the bridge | The two porches |

**Light for all three.** Use the same hypothetical clear afternoon. The sun is 48° above the horizon towards the lower left of the plan. Direct sun reaches the ground and faces that can see it. Shade uses a constant grey approximation to sky light. No fittings or night layer are proposed in the grey test. The ceiling underside stays dark. The [software view](daylight.js) uses a parallel shadow map, a perspective camera at 1.62 m and a walking speed of 1.28 m/s. There is no exposure or illuminance claim. Moving views are rendered at lower resolution. The shadows and curves can show sampling edges.

Run `node check.cjs` in this folder. The checks begin with a known path and rectangle. They sample the route at 401 positions with four lateral probes, test the overhead clearances and reject a route with no daylight break. These are geometric checks on a concept. They do not establish accessibility or performance on a physical telephone.
