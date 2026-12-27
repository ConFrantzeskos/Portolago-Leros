// Each board carries the proposed shot, a model reference, and any gap between them.
const acts = []
function act(numeral, title, period) {
  acts.push({numeral, title, period, shots: []})
}
function shot(seconds, file, lens, eye, hour, title, move, sound, gap = '') {
  const src = file.startsWith('@') ? '../../../pictures/early/' + file.slice(1) + '-800.jpg'
            : file.startsWith('/') ? '../../../pictures' + file + '.jpg'
            : '../' + file + '.jpg'
  acts[acts.length - 1].shots.push({frames: seconds * 24, src, lens, eye, hour, title, move, sound, gap})
}

act('I', 'A swamp', 'Leros  ·  Before the town')
shot(11, 'centre/shallows', 48, '11 cm over water', '07:27', 'A piece of sky',
  'Float so low that the only sky we see at first is caught between two stems in the water. Let the dark take more than half the frame.',
  'Two thicknesses of reed rubbing together. Water just under our ear.')
shot(9, 'centre/reeds', 40, '29 cm', '07:27', 'Against the light',
  'Rise a hand’s breadth. A gust passes through the whole bed. Let one heavy head take its time coming back.',
  'The gust moves away from us. One gull, a long way off.')
shot(11, 'sunday/jaws', 35, '1.52 m', '07:21', 'A lake big enough for a fleet',
  'Go out to the headland. Ease sideways until the hills overlap and the last strip of open sea disappears.',
  'The wind blows straight past us now. No town behind us.',
  'Check the overlap on the ground. The cape still needs its surface.')
shot(12, '@story-reeds', 28, '2.20 m', '07:35', 'Our Lady of the Lake',
  'Come back over the pools. Find the few houses on the hill, the villas of Lerian families back from Egypt, then Panagia Limniotissa at the water’s edge.',
  'Rushes brushing the underside of the boat. A dog answers another across the flats.',
  'Wet ground only. Locate the villas and chapel before aiming the glide.')
shot(10, '@story-gum', 20, '1.40 m', '07:41', 'The thirsty trees',
  'Start tight on the white bark. Follow the first saplings Italy planted to drain the marsh up into the air. Lose a leaf in the sun.',
  'A higher, much drier rattle takes over from the reeds.',
  'Use the leaves. This mature avenue and its houses belong to the next act.')
shot(9, '@story-lepida', 40, '2.00 m', '07:44', 'The first engine',
  'Come off the leaves onto a pale wing. Let the flying boat overtake us on its way to Lepida.',
  'Propellers come back from the enclosed hills. The sudden long tear of spray.',
  'The aeroplane is a mark for scale. Its turn needs a flight test.')
shot(8, 'sunday/inlet', 80, '1.55 m', '07:33', 'Lepida',
  'Let the little hull run into the shadow of the great steel hangars. Stay on the slipways as the wash reaches them.',
  'A second, deeper engine behind the first. Water runs off the concrete.')
shot(8, '@barracks-front', 35, '1.60 m', '07:45', 'The opposite shore',
  'Track the stone wall at Gonià to the sailors’ barracks. Hold the far end of the line, where the basin opens out.',
  'Boots keep a brisk time on the other side of the wall.',
  'Keep the headquarters out until the pale finish is checked.')
shot(8, '@story-reeds', 48, '32 cm', '07:47', 'The first straight line',
  'Pick out a survey peg among the stems. Find another, and a third. As the string pulls taut it drives the water off in beads.',
  'Three blows, nearer each time. A wet cord twangs against wood.',
  'Peg, cord and half-drained flats needed. This is the ground before staking.')
shot(7, '@story-above', 35, '58 m', '07:48', '20 January 1934',
  'Follow the sea wall on Lago’s plan for Portolago. A naval town for Italy’s empire. Turn inland on a curve wide enough to carry the breeze.',
  'Paper lifting in the draught. Stone dragged against stone.',
  'This later town is a map of the move. Insert the cleared 1934 sheet here.')
shot(6, 'sunday/ledge', 28, '14 cm over stone', '07:50', 'The line takes a wave',
  'Cut from the white line on paper to the pale coping. Look over it as the first wave flattens against the masonry.',
  'A hollow smack. Little stones rushing back.',
  'The step below this mark is needed to see the water strike.')
shot(5, 'centre/reeds', 40, '29 cm', '07:51', 'When the wind drops',
  'Find the one stem still moving after the others stop. Keep its tip just to the left of centre.',
  'Just enough quiet to hear water knocking against the stem.')
shot(8, 'raising/shadow', 37, '13 cm', '07:51', 'The plumb line',
  'Cut from the stem to the thread. The brass point swings past a pencil mark on a batten. Follow its shadow back across the first white wall.',
  'A man is breathing hard up on the boards. On the last swing he holds his breath.')
shot(8, 'raising/rungs', 25, '1.10 m', '07:51', 'Seventy-five metres of white',
  'Look up the ladder. Let the scaffolding run away from us along the naval store until we lose count of the bays.',
  'A boot lands on a plank. Men hammer at different speeds all along the shore. Our boat starts up.')

act('II', 'The centre of the universe', 'Thursday 6 April 1939')
shot(15, '@cover', 24, '2.00 m', '08:00', 'All this way for a coffee',
  'Come in fast by boat. Six years of work by Petracco and Bernabiti go by in seconds. Slow at the pipe rail until we can follow one lamp all the way past.',
  'The engine cuts out early. A last pull of the oars. The boat nudges the quay.')
shot(10, '@story-window', 75, '1.30 m', '08:00', 'Via Querini Stampalia',
  'Step into the cool shade. Let the curved glass give back a little of the street. Italian signs outside. Greek families own six of the seven blocks.',
  'A blind rolls up above our heads. Something is being delivered in the next doorway.')
shot(8, 'centre/tailor', 38, '1.52 m', '08:00', 'The turn of a cuff',
  'Slide along the tailor’s window. Stay close enough to see where the sleeve turns in at the wrist. Let a line of cream cuffs catch the light.',
  'A pair of heavy shears closes on a counter. Steam starts up next door.',
  'The coats are still too regular. Move to the window and give the stitches side light.')
shot(14, 'thursday/nickel', 50, '1.23 m', '08:00', 'Somebody has gone outside',
  'Go in close enough for the spoon in its glass to stand taller than the shop opposite. A door swings. Light climbs the nickel. The coffee waits.',
  'The hiss dies. A chair leg judders over stone, just outside.')
shot(10, 'centre/curve', 62, '1.57 m', '08:00', 'Where to put the chair',
  'Follow the scrape out. Let the two sweeps of concrete slip past each other at different speeds.',
  'Two voices are still deciding. The chair comes back a little.',
  'Use the bend. The street beyond it needs the rest of the town.')
shot(12, '@market-tower', 28, '1.55 m', '10:10', 'Under the water tank',
  'Walk under the brick tower of the Mercato. Lose the clock. Let one cream column pass close enough to take the whole frame.',
  'An empty crate slides down off a stack. The voices change under the vault.')
shot(20, 'thursday/tipping', 45, '1.34 m', '10:10', 'Four lemons',
  'Emerge on the seller’s side. Let the brass pan rock twice, then almost a third time. Stay for the two needles to meet.',
  'A tiny brass click. Somewhere on the terrazzo a coin spins long after we think it must have fallen flat.')
shot(17, 'august/spring', 20, '1.29 m', '10:10', 'Remember this seat',
  'Come to rest between these two columns. Follow the long hand of the clock out past the young palms. We will sit here again one August.',
  'The clock above us. A rush of air brushes one ear.')
shot(10, 'thursday/roof', 17, '1.46 m', '10:10', 'Wait for the swallow',
  'Tip back into the white circle of open sky. A wing crosses in less than a second. Give it eight seconds to come back. It never does.',
  'One sharp call makes a ring of echoes. Underneath it the market carries on.')
shot(13, 'thursday/bend', 32, '2.80 m on plan', '12:30', 'Goodbye at the shop',
  'Stay inside the cinema. Begin to climb the turn of the stair at the speed of a hand sliding along the walnut.',
  'A child calls back to the shopkeeper, «Arrivederci, signora!» Soles clatter past the open door.')
shot(15, 'thursday/follow', 34, '2.80 m on plan', '12:30', 'Wait for me',
  'Stop halfway up. Hold the fleck of daylight where the grain turns. Give the faster child time to come back.',
  'Small feet running hard. «Περίμενέ με!» The first voice returns. «Έλα!» They go away together, much slower.')
shot(12, 'thursday/bend', 32, '2.80 m on plan', '12:30', 'Polished by hands',
  'Resume the climb. The thin stripe of light runs ahead of us up the rail and turns into the dark at the landing.',
  'The feet have gone. The wood gives once under our weight.')
shot(4, '@cinema-hall', 21, '2.05 m', '12:30', 'A roof over every seat',
  'Look up. Give the intact ceiling just four seconds. Keep the centre of the frame for a star.',
  'The room closes around the last little sound.')
shot(23, 'thursday/letter', 35, '4.89 m on plan', '16:30', 'The next word',
  'One flat on Viale Impero. Wait with the pen in the shade. A patch of sun creeps over wet ink and falls off the page onto wood.',
  'A shutter catch taps the plaster. The door shuts in another room. The chair stays empty.',
  'Stay wide. The date and hour in the prop letter need checking.')
shot(14, 'thursday/letter', 35, '4.89 m on plan', '16:30', 'A draught',
  'An edge of paper lifts and drops. Move in until the shadow of a leaf fills the sheet. Go straight through the window to find it.',
  'Paper skims the tabletop. The shutter is quiet. All that moves now is outside.',
  'Continuous move. This is the starting frame.')
shot(22, '@story-gum', 20, '4.20 m', '16:30', 'Try to find the house again',
  'Rise past one real leaf into a whole plantation of silver. Look back. The trees that drank the marsh now hide the garrison.',
  'One dry rattle grows into a tremendous surf. Even the engines on the bay disappear.')
shot(15, '/town/hospital-front', 32, '1.55 m', '18:00', 'The way in',
  'Come through the agaves towards the naval hospital by the door a frightened islander or a sailor would remember.',
  'Evening hush. The sound of a wheeled trolley coming closer behind a wall.')
shot(22, 'thursday/heel', 43, '89 cm', '18:00', 'Somebody laid this by hand',
  'Drop to the dark inlay. Take one right angle of the Greek key in the terrazzo at walking speed. Let the cool light from the door fall across it.',
  'One wheel squeaks. The squeak comes round more slowly. It stops by the bench.')
shot(14, 'thursday/heel', 43, '89 cm', '18:00', 'What the glass heard',
  'Keep the bench just out of focus. Hold the black line where it turns. In the war a concrete lip will take its place at exactly this height.',
  'A submarine diesel starts out on the bay. The glass in the door answers it.')

act('III', 'The hard years', 'Leros  ·  War and confinement')
shot(10, 'sunday/church-front', 32, '1.65 m', '13–14 Oct 1940 · 23:00', 'The first blow',
  'Let cloud close over the bells of San Francesco. Stay outside through the British carrier raid. The Italian bulletin counts thirty-four dead.',
  'Aircraft low in the dark. Slates skitter down onto stone.',
  'Daylight approach only. Check the breach against the archive. The hour is a lighting proposal.')
shot(10, 'sunday/story-wireless', 48, '1.52 m', '8 Sep 1943 · 18:21', 'The announcement',
  'Edge towards the amber dial. As news of the Italian armistice reaches Leros, let the curtain lift and the room grow cool.',
  'Valve hum. Across the dark water, one Greek church bell after another.')
shot(6, 'sunday/half', 40, '1.60 m', '15 Sep · 06:13', 'A week later',
  'Widen just enough to pick up another boat. Britain and Italy now hold the island together.',
  'A line slaps a mast. The shore wakes up.')
shot(9, 'basil', 62, '74 mm over stone', 'Sun 26 Sep · 08:24', 'An errand',
  'Get down beside the sprig of basil. Give us time to work out how to undo the little knot of cotton.',
  'A single leaf drags across stone. Water folds under the quay.')
shot(13, 'sunday/quiet', 40, '1.13 m', '26 Sep · 08:45', 'The little boat',
  'Look over the rail from a child’s height. Beyond the fishing boat lie Vasilissa Olga and HMS Intrepid. Fix the boat against the hill.',
  'The small hull knocks its neighbour. A rope taps. Nothing hurries.')
shot(6, 'sunday/sky', 110, '1.13 m', '26 Sep · 08:59', 'Look into the sun',
  'Search from the same piece of dry land. One speck tips far enough to give the rest of the German aircraft away.',
  'Engines run together over the headland. No warning bell.')
shot(4, 'sunday/quiet', 40, '1.13 m', '26 Sep · 08:59', 'Back at the pier',
  'Come down hard onto the little boat. Leave four whole seconds for the eye to find it again.',
  'The line still taps the mast.')
shot(2.5, 'sunday/water', 40, '1.13 m', '26 Sep · 09:00', 'Sixty frames',
  'Lock the camera. White water climbs up the hillside behind the ships. Wait here for the sound to travel to shore.',
  'Only the old harbour sounds for all sixty frames. Hold the blast.')
shot(3.5, 'sunday/water', 40, '1.13 m', '26 Sep · 09:00', 'It reaches us',
  'Stay on the same frame through the impact. The shore takes the blow.',
  'The crack arrives. Every little sound beside us vanishes.')
shot(9, 'sunday/magazine', 50, '1.13 m', '26 Sep · 09:07', 'Seven minutes',
  'Go tighter on Olga. A brief orange light abaft the second funnel gives way to black smoke.',
  'Steam from Intrepid’s boiler keeps screaming long after we have to take a breath.',
  'Ship scale only. Fire is lost and the smoke breaks up in this test.')
shot(9, 'sunday/last', 100, '1.60 m', '26 Sep · 09:13', 'The bow',
  'From the end of the Gonià pier wait for the narrow triangle between the bow and the hill to become a single line of sea.',
  'Ringing in our ears. Water lapping at the piles comes back first.',
  'Keep the underside dark until its colour is established.')
shot(16, 'sunday/monday', 40, '1.13 m', '27 Sep · 06:27', 'Monday',
  'Return to the same pier. Let us count what is missing. The little boat has swung on its painter. It is still here.',
  'The same rope, at a different tempo.',
  'The change of swing still needs staging.')
shot(8, 'sunday/ward', 26, '1.58 m', 'October · 18:00', 'Under the rock',
  'Pass the stacked bunks one by one. Follow the stone vault round the turn of the hospital shelter.',
  'The whole air raid dwindles to a tremor in the rock.')
shot(9, 'sunday/lip', 43, '89 cm', 'October · 18:00', 'The line on the floor',
  'Take exactly the height and glass of the inlaid floor. Follow the concrete lip of the trough to the fourth tap.',
  'A drop hits stone. We hear it twice.')
shot(6, 'sunday/taps', 28, '1.52 m', 'October · 18:00', 'Between the doors',
  'Step clear of the bath set into the floor and squeeze through the steel doors.',
  'One deep scrape through the hinges.')
shot(9, 'sunday/table', 24, '1.50 m', 'October · 18:00', 'One table',
  'Let the red tiles come into view. Italians, British, Germans and islanders were brought under this same rock.',
  'A basin set down carefully. A little water still moving in it.')
shot(5, 'sunday/wing-with', 26, '1.00 m', 'Autumn · 10:48', 'Count the windows',
  'Stand in Piazza Roma. Start at the round balcony and follow the windows out along the seaward wing of the Town Hall.',
  'Wind is getting round the corner of the building.')
shot(8, 'sunday/wing-without', 26, '1.00 m', 'Autumn · 10:48', 'Where the wing was',
  'Cut on one frame. Keep the tripod locked. Count the floors again, against the sky.',
  'Air rushes straight through where the wall stood.',
  'The cut tests the missing volume. The exposed wound needs evidence.')
shot(8, 'sunday/saddle', 32, '1.26 m', '12 Nov · 14:33', 'The saddle',
  'Keep down. Look up into the dust as German forces land by sea and parachute. Leave the top of the ridge in view.',
  'Wind blowing grit across stone. The engines keep coming.',
  'Terrain study. Landing positions and trails are unresolved.')
shot(10, 'sunday/evening', 35, '1.42 m', '16 Nov · 16:33', 'Fifty-two days',
  'Come back to the mouth of the bay. After forty-seven days of raids and five of battle, Leros falls. Let shadow take the ground where we stood.',
  'The wind still blows as it did before the town.')
shot(7, 'sunday/story-flag', 60, '1.50 m', '17 Nov · 06:00', 'Before sunrise',
  'Follow the Italian ensign down as far as the roof of the barracks. Stay there.',
  'Cold canvas snaps once. The halyard touches the mast.',
  'This later light fixes position only. Shoot before dawn.')
shot(9, 'sunday/loaf', 70, '70 cm over stone', '20 Nov · 07:00', 'Bread',
  'Move close to the blue stripe in the cloth. For five days without rations, Italian prisoners ate bread islanders could barely spare.',
  'The wrapper catches in the breeze.',
  'The cloth still lies open in the afternoon light. Wrap the loaf and try it before breakfast.')
shot(9, 'sunday/return', 35, '1.60 m', '7 Mar 1948 · 15:36', 'Lakki again',
  'The island joins Greece. Find the hotel side a few paces from the child’s mark. Let a boat cross its own reflection.',
  'Bring back exactly the harbour sounds we heard for sixty frames.',
  'Wartime far shore. Check the post-war view.')
shot(13, 'sunday/sangiorgio-quay', 38, '1.55 m', '1949–64 · 07:00', 'The Royal Technical Schools',
  'Move along the former submarine barracks at San Giorgio. The military school here and at Lepida took roughly sixteen thousand boys, many young leftists or captured partisans.',
  'A saw at work behind a wall. A whistle cuts it short.',
  'The building before conversion. The workshop sounds are proposed.')
shot(12, '@airmen-front', 40, '1.55 m', 'From 1958 · 08:00', 'The transfers',
  'Cross to Lepida. Psychiatric patients were sent to Leros from 1958. Hold the whole façade as the transfers to these barracks begin in 1964.',
  'Wind works the same loose grille over and over.',
  'Barracks as built. The locked wards have yet to be documented here.')
shot(14, '/town/regina-passage', 32, '1.20 m', '1961–93 · 08:00', 'Caserma Regina',
  'Stay on the ground floor. The diagonal tiles go on and on. Here PIKPA housed 914 children with severe disabilities.',
  'The long echo of one door shutting. Leave the corridor quiet after it.',
  'Separate institution. The model records the building before its conversion.')
shot(15, '/island/parteni-hill', 45, '1.55 m', '1967–70 · 16:00', 'Partheni',
  'Turn north. Hold on the bare shore. The military junta imprisoned political exiles here and at San Giorgio.',
  'Winter wind. Slowly, the wash of the sea below the chapel.',
  'Keep the coast empty. The camps have no measured reconstruction here.')

act('IV', 'It starts to shift', 'Leros  ·  The work of many hands')
shot(21, '/island/parteni-hill', 50, '1.52 m', '1969–70 · 16:10', 'Agia Kioura',
  'Stay by the sea. Inside the chapel, exiled artists painted fellow prisoners, island women and guards. Approach the youngest exile, painted as Christ.',
  'Let the water die away. Hold in silence for the sixteen songs the prisoners recorded in secret.',
  'Hold this shore until a cleared image of the actual paintings is available. No tape playback.')
shot(21, '@airmen-square', 35, '1.60 m', 'From 1989 · 07:30', 'An open shutter',
  'Go back to Lepida. Wait on one window until both shutters swing out. Reform begins in Pavilion 16. Twenty-six community flats follow.',
  'Wood jams halfway, then moves. Suddenly we can hear birds behind us.',
  'Use the barracks exterior. No pavilion number can be read from this view.')
shot(14, '@story-gum', 20, '4.20 m', 'Spring · 08:00', 'The trees flower',
  'Rise through bright eucalyptus until we lose the wards as we lost the flat. This time come to rest on a single flower.',
  'Bees close enough to hear one leave.',
  'The canopy fixes the angle. The blossom needs a close study.')
shot(14, 'thursday/letter', 65, '1.18 m', 'From 2002 · 08:15', 'Light through honey',
  'Come back to a strip of light across wood. Let it pass through a jar of thyme and eucalyptus honey from the Leros cooperative and turn the shadow gold.',
  'A warm tray set down in the pastry kitchen. The lid comes off the jar.',
  'Light reference only. A plain jar and fresh thyme need building, or a visit to KoiSPE with permission.')
shot(19, '@cinema-stage', 20, '2.65 m', 'Summer · 21:40', 'They kept the cinema',
  'Only now turn to stone. Islanders resisted demolition after the war. Travel up the rows towards the place where we saw a roof for four seconds.',
  'Seats fold down. Two people squeeze along a row. The projectionist waits.',
  'Use the seating rake only. This intact auditorium predates the damage.')
shot(20, 'sunday/dark', 35, '2.05 m', '1966–84, 1997–2002 · 21:45', 'Twenty-five summers',
  'Look straight up from the seats. Wait for our eyes to adjust until a single point of light is bright enough to cut on.',
  'Warm air. A small laugh in the dark. The click of a projector relay.',
  'Night colour only. We need the roofless cinema, the true broken edge and stars.')
shot(12, '@cinema-hall', 21, '2.05 m', '2009 · 21:45', 'A ceiling light',
  'Match one star to one lamp. Lower the eye very slowly until the whole room has a ceiling again.',
  'That same click, now indoors. The sound is suddenly as close as the stairs.',
  'Match the restored auditorium against the earlier model.')
shot(11, '@church-bells', 60, '1.65 m', '1951 · 18:00', 'Three bells',
  'Look up through the stone frame of San Francesco, repaired and reopened as Agios Nikolaos. Stay for all three strikes.',
  'The last note goes on across the square.',
  'The old bell frame is a position study for the repaired church.')
shot(14, '@hotel-dusk', 32, '1.56 m', '2026 · 19:45', 'Around the corner',
  'Walk past the cinema and follow the round balcony of the former Albergo Roma. The town has its hotel building back.',
  'A bicycle freewheels across the square. A window opens high up.',
  'Check the 2026 work against this earlier building. No claim of guests in residence.')
shot(14, '@market-tower', 28, '1.55 m', '2025 survey · 20:10', 'The waiting arch',
  'Turn inland. Stay on the western brick arch long enough to see exactly how the steel holds it. Keep the gap in the Town Hall open.',
  'Wind shakes a loose piece of metal. Two pairs of footsteps slow down for each other.',
  'This clean arch gives the position. The weathering and temporary clamps need a new study.')

act('V', 'The summer to come', 'Lakki  ·  An imagined August Thursday')
shot(8, 'august/spring', 20, '1.29 m', '6 Apr 1939 · 10:10', 'The hand of the clock',
  'Find our seat behind the stall one last time. The long hand points to the two. Keep your eye on the roots of both palms.',
  'A coin finishes spinning. No one has picked it up yet.')
shot(12, 'august/noon', 20, '1.29 m', 'August · 12:00', 'Before they come',
  'On the same frame the palms have grown out of sight. A frond keeps falling in and out of the same square of sunshine on the floor.',
  'Van tyres on hot asphalt. A saw in the distance. Stay through the pause when it stops.')
shot(7, 'august/enter', 24, '1.42 m', '21:10', 'The east gate',
  'Walk in from the street. A column on either side of us, the two palms ahead. Pass from deep shade under the roof into the last blue of the evening.',
  'A chair set down, just as it was outside the wine bar. A whole room laughing, too far off to catch the joke.')
shot(11, 'august/nine', 20, '1.29 m', '21:10', 'Room for one more',
  'Sit down. The long hand is back at the two. Look past the dark green ribs of the bar, between the palms and through a real doorway to a lit window in the next street.',
  'A kitchen fan under the clatter. A glass is set down on folded linen. Someone calls a name behind us.')
shot(11, 'august/nine', 20, '1.29 m', '21:10', 'A little oil and a cut lemon',
  'Come close to the plate of olives they have finished. Watch a gust lift a corner of the bill. Find the sky again in the thin glass lip of the bar.',
  'A bottle comes out of ice. Cutlery counted out. High above it all, the heavy palms stir.',
  'Starting frame. Test the close pass, the bill and the plate at table height.')
shot(9, 'august/nine', 20, '1.29 m', '21:10', 'The whole court shifts',
  'A table beside ours moves a few inches to make room. We have to move ours too. Let that little negotiation travel all the way round the court.',
  'Two more chairs dragged over terrazzo. Cut outside on the scrape of the last one.')
shot(18, 'via/crossing', 36, '1.58 m', '21:30', 'Who has arrived',
  'Wait under the bend of Via Querini. A pram threads between the tables on our right. By the time it reaches the kerb the whole café knows who has arrived.',
  'A conversation carries on across the road. A scooter waits out of shot with its engine running.')
shot(12, 'via/crossing', 36, '1.58 m', '21:31', 'An upstairs kitchen',
  'Follow a pair of headlights round the curve, up over the green cross and onto an open shutter. Stop before we can see into the flat.',
  'The engine cuts out. For half a second we hear somebody washing dishes upstairs.',
  'The street fixes the turn. Headlights, pram and upstairs action need motion tests.')
shot(10, '@hotel-dusk', 32, '1.56 m', '21:45', 'The last order',
  'Cross the square after the rush. One supper leaves the warm kitchen at the corner in a white enamel carrier. Follow it towards the water.',
  'Two metal clips snap shut. Fast steps under the balcony. A ferry comes into earshot.',
  'Use the balcony line. The kitchen, carrier and evening light belong to the proposed future.')
shot(14, '@story-bay', 35, '1.48 m', '22:05', 'Down at the quay',
  'Wait by the low pipe rail. Across the water the bare mountain above Lepida comes up green-gold. One ferry wake travels the whole distance towards us.',
  'The deep note from the engines comes back off the hills. The carrier is set down carefully on stone.',
  'Sightline only. The lit mountain is for the modern night. Check the ferry berth.')
shot(13, 'sunday/ledge', 45, '14 cm over stone', '22:08', 'Still warm',
  'Come down beside the carrier. When the lid comes off, steam clouds the back of the spoon. Through it we lose the whole shining town for a second.',
  'The ferry ramp lands with a crash. A moment later, the almost identical little sound of the spoon against enamel.',
  'The wall fixes the height. Build the late supper and test the steam against the lamps.')
shot(14, '@story-front', 85, '1.00 m', '22:10', 'The view coming home',
  'Look back from the water. Read the cinema, the hotel, the dark gap at the Town Hall. The last lit window high in the market tower is a reading room.',
  'Cutlery on a terrace. The ferry drops to idle. A swell takes the length of the quay.',
  'Daylight geography only. Relight the shore. The archive and library are a proposal.')
shot(12, 'august/opening', 29, '26.13 m', '21:10', 'Open sky',
  'Return to the moment a place was made for us. Look down through the opening at two palm crowns and a crescent of tables. Leave the rest of the roofs dark.',
  'A rush of voices rises up through the opening. It falls away as we climb.',
  'Hold the cut back to supper. The climb still needs its first moving test.')
shot(19, '@story-climb', 35, '120 m', '21:11', 'If we really make it happen.',
  'Lift past the eucalyptus until the avenues run like light through the canopy. Hold the whole lake of a bay between its headlands. Leave time to find our table.',
  'The little dry sound of leaves. Just wind now. One ferry horn, and the hills give it back.',
  'This daylight view fixes the reach of the move. The full summer night above Lakki remains to be built.')
