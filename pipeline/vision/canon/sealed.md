# Sealed until the last blind survey was in. Opened on 27 December 2026

27 December 2026, 04:56 UTC. The builder's own readings for layers 0 to 3 exist and are held back, so that nobody measures towards them. These are the fingerprints (SHA-256) of the files as they stand today. When they are pushed, anyone can see whether they were changed after the other surveys were read. What is mended in between will be listed here, with its reason.

| File | SHA-256 |
| --- | --- |
| `frame.toml` | `0b564d125e608bfe5523ba01b83b9f4a2a651bcf3a6101f2ba833262e91a4398` |
| `land.toml` | `793ada000d5d678cfba85ee9cc899e3863a068d50129ce7d2c371f75b30bf3c0` |
| `ground.npz` | `fde6ddac23693c419959c3d1c7d75cfe35a328ebc08714b5497010a7217c854e` |
| `edge.toml` | `7a9a8a114fa8d34200d0d558f4731d5301b64108c602382fe11475fc4bff2478` |
| `streets.toml` | `9cefd3011fa5ac54f56e8638ad32be7cd8d05b50306db9b7eb781ab830131ffe` |

## Opened, 27 December 2026, 05:08 UTC

Codex pushed its last blind reading at 05:03 UTC (`7d36dbc`) and Antigravity its survey at 04:52 (`cc71efc`). `ground.npz` and `streets.toml` are byte for byte as sealed. In the other three **no position, height or line has been changed.** What was added:

| File | Added | SHA-256 now |
| --- | --- | --- |
| `frame.toml` | The second satellite of 2021 as a source, with its shift; the state of the layer | `427865cebb74114df2c31a9e40872fcb4e671eca35df2491e231b7de5c6969c1` |
| `land.toml` | How the height of the quay was tested, what spoke against it, and Antigravity's argument from the sewer | `f1038c49fb708b16f295339e39d69e364ddb6d4afd078ea8ffd27746f69fff7b` |
| `edge.toml` | The capture of 2021 as a second root for wall and naval quay; why Antigravity's points were set aside | `5fd9d30c77b1598f0b68d20dbf27a4793a7e31cbb638c206bd6003043aeeb852` |

## The surveys beside one another

| What | Ours, sealed | Codex, blind | Antigravity, blind | Settled by |
| --- | --- | --- | --- | --- |
| Sea wall, place | arcs, `edge.toml` | 0.32 m off at the median (2024), 0.36 m (2021, one common shift taken out) | 3 to 10 m inland | The picture itself: its points lie on the asphalt, the line on the edge. Ours stands |
| Sea wall, form | One smooth curve | One smooth curve | One smooth curve on the plan of 1934 | All three |
| Quay above the water | 0.80 ± 0.3 m | Not known from its two pictures | 1.60 m, taken from our own old model | Two photographs: 0.6 to 1.0 m (1935 or 1936), 0.62 to 0.69 m (1944 to 1949). Ours stands, 1.60 is struck |
| Street levels | Sheet 28 | not read | Sheet 28, alike to 0.2 m | Read alike: one source |
| Hotel, seaward corner of the tower | (2705.5, −3901.0) | its turn only | (2707, −3894) | The picture: its point falls on the roof. Ours stands |
| Cinema, tip of the drum, roof | (2759, −3921.4) | | (2758, −3921.0) | Agreed |
| Cinema against hotel | 96 ± 0.7° | hall 105.8 and 106.3°, hotel 10.7 and 12.4° in 1940: 93 to 96°, ± 2 to 3 | | Agreed; ours is the finer |
| Market, centre | (2732.0, −3843) | | (2731, −3842) | Agreed |
| Customs house, centre | (2873.0, −3936.6) | | (2872, −3942) | The picture: its point lies 5 m south of the middle of the roof. Ours stands |
| Villa A, ground floor | 4.29 m | | 4.59 m; 4.19 m in the thesis | **Open.** The figure on the large print is to be read once more |

## Changed since, 27 December 2026, 05:45 UTC

| File | Changed | SHA-256 now |
| --- | --- | --- |
| `frame.toml` | Seven surveys registered that the places rest on, each with its root and how far it may be out. No position | `46261feee9215c4c76289b4961fcfc6b6b16cd58f400f8883be6f2c5f91d41bc` |
| `edge.toml` | Three short spans of the wall held open after Codex's test. No line moved | `c61f5d6dbdd47d5bf9f506948ca4601411e6022d8946cd9ee5c5b6b0a64e1c9c` |
| `streets.toml` | Which building stands on which block. No line moved | `932355a7f82b80d6d1d7e9fc41aeffb7c2af12f0bfc4ddc15d4327d82daa55de` |
| `places.toml` | Written anew from the measurements. It had been the old table until now | `87261ff4a564c46f29c1a1066f262a34ce6e718cac3628a25367db0751161b8f` |

**How the places were found.** Our own roofs were laid on the picture of 2024 by a program that had first found planted shifts (0.3 m at the worst). Then came the witnesses that don't depend on that picture: Microsoft's footprints, the architects' site sheets 28 and 29, the town plan of about 1934 and the photograph of 1940. `places.toml` says for each building which of them speak. Thirteen points are open and `python canon.py` names them.

## Changed since, 27 December 2026, 06:39 UTC

| File | Changed | SHA-256 now |
| --- | --- | --- |
| `frame.toml` | The photograph of 1940 has its new camera; the picture of 2021, the base plan and the plan of 1933 are registered as surveys | `4c8ce0f7ae946553544166e599122fcb002a13540e45a4616a991465d1a4c19b` |
| `streets.toml` | Eight kerbs of the other side of the street added. No older line moved | `7d84323312bdc4fd1b00dfdb035675bc9cf26841b52f2b53f346f82e3ba04191` |
| `places.toml` | Casa del Balilla placed by its own feet in the photograph, flat 9 by all sources together, the officers' club by two plans. Readings of 1940 and 2021 added | `0a7d47d94734b289ced35aca006d9fb6e65fa148937b4e344565bccc5cb1b431` |

## Changed since, 27 December 2026, 07:46 UTC

| File | Changed | SHA-256 now |
| --- | --- | --- |
| `frame.toml` | Five surveys registered: the directions of the walls on the pictures of 2024 and 2021, the square by three readers, the State's survey of the ground of July 2021 | `ae229a9c438588c490b721483ae17079b88d3c0fd8e62a35feae531064591780` |
| `places.toml` | Hospital, town hall, warehouse, church, commander's house, Caserma Regina and flat 9 turned to the direction of their walls. Town hall 0.4 m, warehouse 1.3 m, church 0.9 m from their old places at the point that holds them | `7389f5e01c03d6b65ab9958c3395414de502e43284be61f2b7fa86629cd58dca` |

[How the square was solved](../../../film/site/review/survey/square.md).

## Changed since, 27 December 2026, 09:11 UTC

| File | Changed | SHA-256 now |
| --- | --- | --- |
| `frame.toml` | The photograph of about 1933 has a camera, for confirming only. Two photographs of the square from the ground registered as trials. No position | `b2cbcae1d8575b645bb74c5cc0371fc43246f0b05e9c5965e44030b8ff35a7a6` |
| `land.toml` | What isn't known about the zero is written beside it. The list moved to `about.toml`. No height | `a95b2e803e6d918cf4fe245ed8a8a4bd9e42a427e03a775fcab158f7452adbae` |
| `streets.toml` | Kerbs by the Casa del Balilla, the planted island, the bend east of the bank and both sides of the customs house traced again as straights and arcs. The kerbs north and seaward of the customs house have a second witness each | `164fab55fcd3b53b47522edf6894858f28b7dd937baea285df79f674ea5d656e` |
| `places.toml` | A sentence each about what isn't known of the shelter and the officers' club. No position | `ae51e7496224c50959bd5caae8ad69a67c7bb394289650fd0c5b965ef1cb197f` |
| `about.toml` | New: for each layer the outside test it has passed and what isn't known about it. The seal of a layer covers its entry here | `9610bd36817a25e15f92c2cd2f2a744723f622caa40985b112efc7018c163bb2` |

## Changed since, 27 December 2026, 09:42 UTC

| File | Changed | SHA-256 now |
| --- | --- | --- |
| `ground.npz` | The hill west of the naval base, south of N -4100 and west of E 2300: up to 10 m higher. It had been drawn by the town's even slope and is now the satellite's, less roofs and trees. The terrace of the commander's house in the photograph of 4 November 1935 tests it. With it 29 samples of the seam north of N -4100 moved too, by 0.59 m at the most (Codex); the flat ground didn't | `cd2b838f9cd31fd2bc56cdb154c9acbd83213801356f4a27282bc59a8a22d2fc` |
| `land.toml` | The same, in words, and the file's mark | `f5576d56f797c5ed730a7330cda731942709ceddeebe14612108d599e4da74a3` |
| `about.toml` | How sure the hills are, and the width of the coping, among what isn't known | `2ce2c7fb7375c24718d618db030391a37a59c85426199b70974f644d45046753` |

`town.py` takes the ground from here on the slopes too since this hour. Before, only the flat did, and the slopes were the bare satellite's. Every building's ground, three metres outside its walls, now lies within 0.9 m of its level, except where a terrace wall, a cellar or the hillside makes the step: villa type A, the warehouse, the commander's house, the hospital and its shelter.

