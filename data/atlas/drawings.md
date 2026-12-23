# Reading the back of a building

The three arches of the Casa del Balilla look west. The most useful photograph we have of the place looks west too. Consequently it misses all three arches and tells us how the building ended at the back.

[Compare the views online](https://confrantzeskos.github.io/Portolago-Leros/drawings.html) · [Open the drawing studies](../../blender/Portolago_Drawings.blend) · [Open the four sites](../../blender/Portolago_Lost_Sites.blend) · [Repeat the tests](../../pipeline/atlas/#rebuild-the-companion-scenes)

## Seven studies, nine views

The numbers belong to cameras. D2 turns round D1 and D9 turns round D3. The intervening spaces in the drawing scene are for display. Use [drawings.json](drawings.json) for frame numbers, mesh counts and the extent of each model along its own axes. These measurements include projecting details. The cameras frame each subject separately, so apparent size on the page is a poor guide to comparative scale.

The following page numbers are printed pages in [Simona Martinoli and Eliana Perotti, *Architettura coloniale italiana nel Dodecaneso 1912–1943*, 1999](https://www.byterfly.eu/islandora/object/librib%3A405510). The links open the corresponding PDF leaves, 26 pages further on. The reproductions preserve evidence of designs. Dates, attribution and execution require separate checks.

| Views | Drawing or photograph | What the model keeps, and where the evidence runs out |
| --- | --- | --- |
| [D1](../../docs/study-D1.jpg) and [D2](../../docs/study-D2.jpg) | [Ginnasio, pp. 256–257](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=282), 1938, attributed to Armando Bernabiti | The 28.50 m straight dimension stops at the stair return. The rounded refectory projects a further 3.40 m. Three classrooms measure 7 × 5 m each. The pergola fits between the rear curves. The upper gallery is inferred from the elevations. The secondary school occupied rooms above the market. This proposal remained on paper. The elementary school is atlas 18. |
| [D3](../../docs/study-D3.jpg) and [D9](../../docs/study-D9.jpg) | [Casa del Balilla, p. 232](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=258), Bernabiti, 1933 | Three equal arches, a stair through the side, a curved window and the tall corner of a probable gymnasium. The perspective supplies no scale. The 1.02 m plinth, 4.70 m bay spacing and 8.60 m hall height are working assumptions. The two broad rear lights, smaller paired openings and change of depth follow a reading of photographs. The glazing pattern, lettering and hidden returns remain conjectural. |
| [D4](../../docs/study-D4.jpg) and [D5](../../docs/study-D5.jpg) | [Lepida, pp. 228–229](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=254), attributed to Florestano di Fausto, 1923 | The officers’ house has three low arches and a continuous balcony. The command building has five arches, a recessed stair and three separate balconies. The reduced plans need approximately twice the conversion factor of the elevations. The studies use a nominal 0.05 m per elevation pixel on a 1,378-pixel-wide page. Roofs and rear finishes are estimates. Neither design is placed at the [later seaplane station](https://www.aial.gr/convegno-80th-battle-of-leros/). Both schemes were unexecuted. |
| [D6](../../docs/study-D6.jpg) and [D7](../../docs/study-D7.jpg) | [Temenia cemetery, pp. 248–249](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=274), attributed to Rodolfo Petracco, 1936 | The former Catholic cemetery had an avenue linking the gate and the chapel. The gate has a room on each side. The chapel section gives a vault radius of 2.50 m. Each study has its own level base. We omit the avenue, slope, most of the enclosure and later changes made to the chapel. Ironwork, stone courses and altar fittings are simplified. |
| [D8](../../docs/study-D8.jpg) | [Palazzina, Leros Island](https://lerosisland.gr/en/listings/palazzina/), [undated photograph](https://lerosisland.gr/wp-content/uploads/2017/05/eritalia-leros12.jpg) | A single elevation with a middle door, shutters, rounded returns and three thin rails. The lower frontage is partly obscured. The guide reports another two four-flat buildings on Navarchos Ioannidis Street in 1940. The photograph alone cannot assign this balcony to either one. |

## Four possible sites

The [point layer](lost-sites.geojson) uses WGS 84 longitude and latitude, in that order. The table gives Blender X and Y in metres east and north of E 484248.950103, N 4113389.371344 in WGS 84 / UTM zone 35N (EPSG:32635). Zero height is a level drawing surface. Dashed circles mark the areas we would examine first. Their radii reflect a judgement about the evidence, with no statistical coverage or claim to a property boundary. The overlay puts several dates on a modern street plan.

| Key | X, Y | Search radius | Basis of placement |
| --- | ---: | ---: | --- |
| X4 | 2476, −4029 | 30 m | Memorial, park and circular landing |
| 22W | 2669, −3915 | 17 m | Surviving civic block, town plan and distant aerial view |
| T | 2782, −3846 | 25 m | Reported site of the National Bank branch opposite the market |
| D3 | 2877, −3905 | 18 m | Town plan symbol 59 and two visible ends of the rear elevation |

### X4 · Villa Apostolidi

[The catalogue, p. 252](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=278) places the naval officers’ club at the present memorial to the destroyer *Vasilissa Olga*. [Exploring Greece](https://www.exploring-greece.gr/el/show/53005/%3Attd/MNIMIO-ADITORPILIKU-VASSILISSA-OLGA) supplies a visitor pin inside [Ploutarchos Plessas Park](https://www.openstreetmap.org/way/736881888). [Kogiopoulos, p. 235](https://www.hippocratesfoundationlibrary.gr/files/books/selides_apo_ti_neoteri_istoria_tis_lerou.pdf#page=235) puts the memorial on the left on the way to Patella. The curved memorial to the fighters of Leros at the central roundabout is a different monument.

[Αθέατη Λέρος](https://atheatileros.com/italike-leskhe-axiomatikon) describes the circular landing in front of the club, the destruction of the house in 1943 and an adjoining hall with five arched doors intended for dances and recreation. The catalogue records a proposed extension after 1933 and suggests its purpose. The model follows the drawing. The local account supports construction of a hall, though its precise correspondence to that drawing remains open. The pivot sits at the centre of the three-storey house. A trial rotation of 128° points the loggia end towards the landing.

### 22W · The seaward wing

Read the [Municipio entry](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=287) alongside the [aerial reprinted from *Rodi* (1946), p. 90](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=291) and the [AIAL account, p. 10](https://www.gd15.it/wp-content/uploads/2023/06/80.of_.leros_.battle_opuscolo-ITA.3.pdf#page=10). The loss concerns the Casa Littoria wing of a larger complex. Atlas 22 retains the round corner. The overlay adds a trial 17 × 19.8 m block, two storeys high, with an arcade on the square and a balcony on the return. Bay counts, the joint to the surviving fabric and the angle of 11° need checking. The balcony to the right of the palm comes from the street photograph on p. 261, published in *Rodi* (1946), p. 93. The aerial on p. 265 is another printing of the same exposure discussed below. The wing is at its far edge. Its projected position is particularly sensitive to the points chosen below.

### T · Tobacco warehouse

[Leros Island](https://lerosisland.gr/en/listings/istorikos-tourismos/) places the 1935 T.E.M.I. warehouse opposite the market at the National Bank site and dates the bombing to 1943. [AIAL](https://www.gd15.it/wp-content/uploads/2023/06/80.of_.leros_.battle_opuscolo-ITA.3.pdf#page=10) records subsequent demolition. The [bank marker in OpenStreetMap](https://www.openstreetmap.org/node/4307338189) and [Exploring Greece](https://www.exploring-greece.gr/el/show/53023/:ttd/ETHNIKI-TRAPESA) are about 17 m apart. The ring covers both. We have left the site empty. A measured plan or a legible view showing the old frontage against a surviving neighbour would justify drawing more.

### D3 · Casa del Balilla

The Fascist youth organisation’s building underwent alterations in 1939. Martinoli and Perotti record demolition and replacement by a bank after the transfer of the Dodecanese to Greece. The reference to a bank by itself could easily put two buildings on the same plot. The town plan places this one beside the customs house. A [second view of the rear in the municipal album, p. 223](https://www.hippocratesfoundationlibrary.gr/files/books/selides_apo_ti_neoteri_istoria_tis_lerou.pdf#page=223), helps check the stepped mass. Its date remains open.

The aerial gives an estimated 19.84 m between the two rear ground points. The drawing scene has about 31.4 m across the stepped rear, measured along local X. The overlay uses a trial uniform scale of 0.65, giving about 20.4 m across that axis. The west entrance faces local −Y before a rotation of −101.5°. All placement angles are counterclockwise about Z from the original model axes. Scaling all three dimensions together preserves the proportions while leaving the actual height unresolved.

## Repeating the comparison

The [manual observations](controls.json) are sufficient to rerun the calculations. To reconsider a pick, use pixels right and down from the top left. For the two cropped plans, add the stated offset to recover the corresponding full-page pixel. Keep a record of the page renderer and dimensions if you remeasure.

* **Aerial.** Use the embedded 743 × 500 photograph in [D. K. Aslanidi, p. 74, fig. 6.6](https://dspace.lib.ntua.gr/xmlui/bitstream/handle/123456789/7998/aslanidid_purgospita.pdf?sequence=1#page=74). The caption dates it to 1938 and credits M. A. Isychos, *Το Πανόραμα της Λέρου* (1989), p. 154. Use the photographic image alone. Its page margins and caption are outside the pixel grid.
* **Town plan.** Use [Martinoli and Perotti, PDF p. 251](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=251), full page 2,380 pixels high, offset (920, 930). The symbols are approximate locators. A planned outline cannot establish that the building was finished as drawn.
* **Later plan.** Use the October 1997 plan reproduced in [Aslanidi, p. 75, plan 6.2](https://dspace.lib.ntua.gr/xmlui/bitstream/handle/123456789/7998/aslanidid_purgospita.pdf?sequence=1#page=75), full page 2,360 pixels high, offset (200, 185). This supplies a second reading of the housing groups.

The shortlist is manual. It favours road centres and visible ground contacts around the market, shops, cinema and customs house. Roof edges move in an oblique view, the quay has changed and the precise foot of a shaded wall can be hard to see. The label MS followed by a number refers to a Microsoft footprint’s `source_line`. The labels `fit` and `check` identify the picks used to estimate a transform and the ones kept aside. The lost buildings themselves supply no fit points.

[align.py](../../pipeline/atlas/align.py) uses linear least squares to fit an eight-parameter ground-plane projection to the aerial. Each plan gets a separate rotation, uniform scale and translation after reversing image Y. The [report](alignment.json) measures distances in grid metres. The root mean square error (RMSE) describes the fit points. Each leave-one-out trial refits the transform after removing one fit point, then predicts the missing point. Read the resulting array in fit order, skipping the check rows.

| Source | Points fitted | Fit RMSE | Held-out check errors | Leave-one-out errors |
| --- | ---: | ---: | ---: | ---: |
| 1938 aerial | 7 | 2.78 m | 1.08 and 2.38 m | 1.12–14.38 m |
| Town plan | 8 | 4.40 m | 4.75 m | 2.17–10.62 m |
| 1997 plan | 8 | 3.62 m | 1.64 m | 2.34–8.04 m |

The two readings of the Casa centre differ by **1.28 m**. Those of the Municipio end differ by **7.86 m**. Several points use the same modern references, so agreement can conceal a common error. A further useful test is to project the *target* through every reduced fit and measure its displacement from the full fit. The aerial Casa centre shifts by up to 4.84 m. The Municipio waterfront end shifts by up to **33.65 m**, well outside its display ring. On the town plan the corresponding shifts are 2.71 m and 2.83 m. The choice of the wing’s position therefore relies heavily on the plan and the surviving building.

### Fifteen housing comparisons

The 1997 plan labels are local to that sheet. In `later.housing` each of the fifteen manually paired symbols is compared with the centre of its atlas model’s bounding box from [views.json](views.json). The offsets run from 3.53 m at 07 to 17.23 m at 13. An offset may reflect the symbol, a projecting stair, a replacement building or local distortion beyond the fit points. At 09 the 6.27 m separation leaves the [orientation dispute](README.md#reading-the-drawings-before-building) unresolved. None of these readings automatically moves an atlas house.

[Geographic sources and terms](../island/README.md#sources-and-terms) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [Microsoft CDLA Permissive 2.0](../island/microsoft/CDLA-Permissive-2.0.txt) · [Project licences](../../LICENSE.md)
