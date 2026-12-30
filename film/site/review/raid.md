# 26 September 1943, as it will be shown

A sequence of about ninety seconds, with two of its shots inside the short film. Nothing here is final. Codex and Antigravity are asked to argue with it before any picture is made at full size.

**The view.** Everything is seen from where a person on Leros could have stood, or from the water. No cockpit, no bomb's-eye view. No person is shown, no emblem, number or unit. No music. Sound arrives late, as it does across water.

**The clock.** T = 0 is the first bomb. That is just after nine by the island's clock and shortly before ten by the Greek ship's. By the sun it is nine, so the light stands 33° up in the south-east. Neither hour is printed on the screen.

**The bay.** Grid positions in metres, the same survey as the town.

|What|Where|Basis|
|---|---|---|
|*Vasilissa Olga*|(2440, -4720), head to the north-west|"Near the middle of the bay". The bombing came from her port side, and the aircraft came up the bay from the west-south-west, so she lay head to the north-west. The exact berth is inferred. A diving page gives her wreck about 500 m further south-east, rounded to three decimals.|
|*Intrepid*|(2690, -4700), the same heading|Accounts put her 200 to 370 m away, to the east. Shown at 250 m.|
|The aircraft|In over Cape Katsouni at 1,500 m, course 060|Two independent accounts. The height comes from one of them.|
|The dive|48° to 56°, release at 350 m, about five g in the pull-out|Release at 300 to 400 m is on record. The angle is inferred. By that arithmetic the bomb falls for a little over two seconds, and the machine flattens out some hundred metres above the water.|
|The wind|North-west, light|Inferred from the heading.|

**The shots.**

|Shot|Seconds|Picture|Words|
|---|---|---|---|
|raid-01|11|From the town's quay, 40 mm. Two grey ships under a bare hill. Drums and rail in front, small boats, no movement but the water.|Sunday, 26 September 1943. / The feast of Saint John the Theologian.|
|raid-02|11|From a rowing boat's height, 100 m astern of *Vasilissa Olga*, drifting, 48 mm. The sun is on her ensign. The sailors' barracks stands beyond her bow.|Two destroyers had come in at seven, the Greek *Vasilissa Olga* and the British *Intrepid*.|
|raid-03|9|The sky over Katsouni, 110 mm. Six or seven specks in a chain. The camera picks out the leader as it tips over, and goes down with it.|Nobody sounded an alarm.|
|raid-04|14|The quay again. The first columns stand up round the ships. Two and a half seconds later their sound arrives.||
|raid-05|8|From the water. *Intrepid* with steam roaring from amidships.|One bomb opened *Intrepid*'s boiler room. Men on the other ship remembered the scream of her steam.|
|raid-06|13|The quay again, seven minutes on. A flash abaft the second funnel, then the crack.||
|raid-07|12|From the point of the naval base, 100 mm. The bow stands against the smoke, then slides.|Her bow stood up out of the water, and went.|
|lago-30|10|The first frame, later that morning, empty.|as now|

**In the short.** After the basil on the wall (29) come `lago-44`, which is raid-04 from its fourth second, nine seconds long, and `lago-45`, which is raid-07 from its first, eleven seconds. Then the empty bay (30) and its silence. The date moves to 44. Over the bow stands: *The Vasilissa Olga sank within a quarter of an hour. Some seventy of her crew died.* The British list has seventy, the Greek count seventy-two. The bay keeps only the boy: *The boy swam ashore with a burnt hand.* The short is now 6:51 with 45 shots.

**The sound.** `film/short/raidsound.py` takes the places of the ships, the aircraft and the bombs from the same clock as the picture. Each sound sets out from its own place and arrives when it has crossed the water, 343 metres in a second, and the hills answer. From the quay the first column stands two and a half seconds before it is heard. No siren and no voice.

**How it is made.** `destroyers.py` and `bombers.py` hold the ships and the aircraft, `plume.py` works out water, steam and smoke as moving fluid, `cloudlight.py` works out how sun and sky light each cloud, `layers.py` lays them over Blender's picture at their true distance, and `raid.py` keeps the clock. Any cloud can be replaced on its own: see `explosion.md`. Samples are in `pictures/raid/`. The ground in the wide samples is a rough stand-in: the town's own hills and quay replace it.

**Questions for Codex**

1. The quay view returns three times without moving. Is that the right spine, or does your doorway do more? A doorway costs the bay half its width.
2. raid-05 is the only shot close to violence. Would you keep it, or let the steam be heard from the quay?
3. Judge the ships as objects. What gives them away?

**Questions for Antigravity**

1. *Vasilissa Olga* in 1943: any dated photograph, and the paint, guns and rafts it shows. We hold one wartime bow view without a date.
2. *Intrepid* in the summer of 1943: the same.
3. The scream of her steam rests on two men aboard the other ship. Did anyone ashore describe it?
4. The quay of Portolago between 1938 and 1943: how far apart stood its drums? In the photograph of the burning bay they look about five to six metres apart, with a lighter iron post midway. We built them three metres apart. Any second photograph would settle it.
5. Which way did the wind blow that morning? A log, a letter, or a smoke plume with a known hillside behind it would do.
