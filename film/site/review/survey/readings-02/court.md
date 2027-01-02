# How much of the Mercato courtyard could be seen?

**The aerial cannot settle the planting.** A vertical tip at the centre would clear the rim at about **5.9 m** above the floor. A 6 m tip clears it by less than half a pixel. An indistinct crown in the shadow is a poor test of absence. The number of palms, the bed and the paving in April 1938 remain unknown.

## The opening

Use the registered [aerial](../../../archive/aerial.jpg) I0047 with `bench.picture` and the fixed `air-1940` camera. The date comes from the catalogue. Use [the model record](../../../../../research/record/market.csv) for a 12.70 m clear opening, floor at +1.93 m, column circle radius 9.52 m and near rim 8.39 m above the floor. The cap in the bare mesh reaches about +10.35 m. Centre E 2732.0 N −3843.2. The camera is 329.89 m away in plan.

Project the two circular discs at 0.25° intervals with the shared `project_points`. The projected floor inside the column centres has **no overlap** with the clear opening. At the cap their closest edges are 14.95 px apart. Even a 6.55 m opening radius with a lower rim at 8.23 m leaves a 13.05 px gap. This tests the view through the roof.

[Six vertical tests](court-height.csv) measure when a point rising from each location first enters the projected opening. The last two columns test a wider, lower rim and a narrower, higher one at the written margins. They exclude camera and plant-shape uncertainty.

| Position | First clears cap | What it means |
|---|---:|---|
| Centre | 5.94 m | The recorded rim without the small cap gives 5.91 m |
| Trunk .003 | 6.29 m | The town trial uses 3.6 m |
| Trunk .004 | 7.33 m | The town trial uses 4.3 m |
| Six metres farther from camera | 3.60 m | A crown spreading to this side could show sooner |
| Six metres nearer camera | 8.28 m | A high near-side tree could stay hidden |

Trunk positions use the centres of the horizontal boxes in [the inventory](../../../../../research/record/objects/market-model.csv). Its older tree assets also include .005. [The planting routine](../../../../../pipeline/vision/town.py) selects .003 and .004. Do not read a historical count or height from these objects.

## Could the gate show the floor?

The east gate is the one to check separately. A projected box around the folded leaves can overlap the projected floor. On the actual registered print the dark passage begins **below** it. Across [20 neighbouring columns](court-gate.csv), x 985 to 1004, take the first grey level under 85 from rows 242–265. The first dark rows are 3.49–7.69 pixels below the projected bottom of the floor disc. The smallest gap is 3.26 pixels at a threshold of 100 and 4.03 at 70. This is a photographic check on a shadow, not a survey of the lintel. No floor detail is identifiable there.

## What else survives

The [drawings and texts](court-text.md) put a tree label **outside** the west wall. The polished aggregate belongs to the sellers’ counters. The two palms in another description are on Lipsi. A later architectural description calls this a garden without saying when it was planted. The [photographic review](court-photo.md) finds a crown in a photograph captioned 2002. No view checked here dates a planting to before 1943. The best next sources are the acceptance papers and accounts for the market and a full view through an open gate.

[The two south-east prints](dials.md) also show why an apparent extra view can be misleading. Count their shared exposure once.
