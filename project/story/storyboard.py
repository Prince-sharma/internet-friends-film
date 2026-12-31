"""The whole film as data. Everything downstream (documents, animatic, cue sheet, scratch score) is generated from this file.
Edit a line, run  tools/make_docs.py  and  tools/animatic.py , and it all moves together."""
import json,os
HERE=os.path.dirname(__file__);BPM=72;RATE=3.4;BEAT=60/BPM;BAR=4*BEAT
P=[tuple(r) for r in json.load(open(os.path.join(HERE,'../assets/panels.json')))]
P=[r for r in P if r not in[(430,21979,291,123)]]+[(0,390,358,371),(374,390,357,371),(748,390,357,371),(814,1880,222,182),(0,4872,358,440),(268,5126,118,165),(442,5328,290,496),(748,5840,172,440),(828,10625,652,478),(0,11133,1480,460),(0,21964,402,439),(1122,23405,358,439),(0,24317,1480,549),(0,9850,1480,310),(0,10178,1480,432),(374,1623,357,439),(1122,1623,358,439),(374,4872,357,440)]
ROWS=[0,390,778,1167,1623,2079,2535,2991,3504,3960,4416,4872,5328,5840,6296,9408,9850,10178,10625,11133,11610,12066,12878,13657,14437,14893,15349,15743,16199,16655,17111,17567,17961,18564,19020,19414,19808,20202,20596,21052,21508,21964,22420,22814,23405,23861,24317]
RECT={}
for i,y0 in enumerate(ROWS):
    y1=ROWS[i+1] if i+1<len(ROWS) else 99999
    R=[r for r in P if y0-6<=r[1]<y1-6];main=sorted([r for r in R if abs(r[1]-y0)<8],key=lambda r:r[0]);sub=sorted([r for r in R if r not in main],key=lambda r:(r[1],r[0]))
    for j,r in enumerate(main):RECT[f'{i+1}.{j+1}']=r
    for j,r in enumerate(sub):RECT[f'{i+1}{"abcdefghij"[j]}']=r
RECT['15 net (upper)']=RECT['15 net (lower)']=(0,6296,1480,3108)
CH=[ # id, title, idea, emotional turn, musical movement
 ('1','A room with a computer in it','A child asks to go online. The house, the desk, the phone line, then a rectangle of light.','nostalgia','I. Little Bit'),
 ('2','People, everywhere','Tiny rooms full of strangers. Where do you live? Does Virginia have fireflies? Then the first small rejection, and he keeps going.','discovery','II. Hi! Hi!'),
 ('3','The neighbourhood','The map gets bigger and sillier. Pop-ups, file trades, public keys, clubhouse rules. He learns how to be let in.','play','II. Hi! Hi! (variation)'),
 ('4','The place we mostly hang out','A small forum. Narnia, Turkish delight, a well-made tag system, and one person who gets it. Goodnight.','belonging','III. Goodnight'),
 ('5','Never talked to anyone about this','The network thickens around them while their conversations get quieter and closer. It is suddenly 2:30 in the morning.','intimacy','III. Goodnight (deepening)'),
 ('6','Birch trees','They meet. Two bubbles become one. Far below them the archipelago has become a planet.','love, awe','IV. Birches / the planet'),
 ('7','Walled gardens','Rabbit holes sink, platforms rise like waves, and the old forum grows a cobweb.','unease','V. Platforms'),
 ('8','The word faucet','A million new voices, and none of them there. Writing was a receipt for thought. What are we even doing here?','estrangement','VI. Faucet'),
 ('9','I miss my friends','A kind face offers him Turkish delight. He finally answers.','loneliness, refusal','VII. Static'),
 ('10','A net','He goes back. People were still there. They find a way to know who is real, by trusting each other.','repair','VIII. Trust'),
 ('11','Ooh, jealous','Where do you live? The same questions, now asked by grown-ups who have learned to turn up. Two empty chairs. A car. The sky.','human connection','IX. Goodnight, internet friends'),
]
SHOTS=[]
def S(ch,panels,words,cam,note,act,out,snd,extra=0,dur=None,path=None,poc=None):SHOTS.append(dict(ch=str(ch),panels=panels,words=words,cam=cam,note=note,act=act,out=out,snd=snd,extra=extra,dur=dur,path=path,poc=poc))
# cam: push | pull | hold | drift | iso | path.   out: cut | pose | thru | iris | ink | white | travel | black
# ------------------------------------------------ 1
S(1,[('1.1','A child stands behind the desk and asks Mom to go online. Okay, but only for a little bit; she needs the phone.')],0,'hold','Wide, one white room. No panel border: the paper is the room.','Weight shift before he speaks, look up toward Mom off screen, small hop at "okay".','pose','Tape air, felt piano motif, pencil on each word',poc=(0,7.2))
S(1,[('1.2','He sits down at the computer.'),('1.3','He logs on to an online service.')],0,'push','Slow push while he crosses behind the desk.','Walk on twos, climbs the chair, settles, leans in.','cut','Footsteps, chair scrape, keys',poc=(7.2,10.15))
S(1,[('1.4','The modem shouts. A voice welcomes him.')],0,'hold','Tilt up just enough to give the noise the whole ceiling.','Head tips back at the screech, then forward at the welcome.','ink','Modem, written from scratch; music holds its breath',poc=(10.15,13.35))
S(1,[('2.1','The room goes dark; only the monitor is lit.'),('2.2','Closer.'),('2.3','Closer.'),('2.4','The screen is wider than the frame.')],0,'push','One unbroken dolly. Four panels become a single move into the light.','None. The camera is the child.','white','Mains hum, warm synth swell, sub',poc=(13.35,18.33))
S(1,[('3.1','He is a small figure in a bubble, in an endless white.'),('3.2','He loops the loop. "Wheee!"')],0,'path','Match: white screen to white world. Camera lags him, then catches up.','Tumble with overlap in the limbs, bubble squashes into the turn.','pose','Bubble pop, marimba and pizzicato, air rushing by speed',poc=(18.33,24.6))
# ------------------------------------------------ 2
S(2,[('3.3','A bigger bubble with a crowd inside drifts into view.')],0,'pull','Drift wide until the crowd is the biggest thing in the world.','They notice him one by one.','pose','Room-of-people murmur made of soft pops',poc=(24.6,26.6667))
S(2,[('3.4','He pokes in. They ask his age, sex and location. He has to ask what that means.')],10,'push','Bubble walls merge as he leans in.','He presses the wall, it gives; heads turn in sequence.','thru','Bubble-on-bubble squeak, blips')
S(2,[('4.1','Location: where do you live? Virginia. You? California.')],11,'push','Inside now. Three figures.','Little bounces on each answer.','pose','Celesta answers each place name')
S(2,[('4.2','What is California like? Sunny. Does Virginia have fireflies? Yes. "Ooh, jealous!"')],16,'push','FIRST PLANT of the ending: hold one beat longer than the joke needs.','He sits up, proud of the fireflies.','pose','A single firefly note, high; returns in the last scene',extra=1.2)
S(2,[('4.3','How old are you? 11. She realises he is a baby.')],11,'hold','Lower angle, she is taller than she was.','She looms; he shrinks a head-height.','pose','Marimba slips a semitone')
S(2,[('4.4','The bubble grows a hand and flicks him out. "Shoo."')],1,'pull','Sudden wide. Comedy distance.','Anticipation on the hand, flick on ones.','cut','Flick, slide whistle on low strings, silence for one beat',extra=1.2)
S(2,[('5.1','A friendly hello meets a stranger yelling about chemtrails. Never mind.')],8,'drift','Follow the dotted line; the line is his path through the film.','He back-pedals.','pose','Pop, wrong pop')
S(2,[('5.2','Someone shows him a space picture. Can he save it? Sure!')],11,'push','Lean toward the picture.','He leans until the bubble bulges.','pose','Glass bells for the galaxy')
S(2,[('5.3','A folder tree: Pictures, Pretty, Space.')],3,'hold','The interface as architecture, seen from the front.','Cursor hesitates between folders, then files it.','pose','Two mouse clicks')
S(2,[('5a','At the desk: leaning in.'),('5b','The bubble version of him, reading.'),('5c','The bubble version of him, back out in the world.')],0,'hold','Body and bubble share one framing. He is in two places.','Same tilt of the head in both.','pose','Room tone under the score',dur=2.5)
S(2,[('5.4','Someone else shows him a game. Neat!')],6,'push','Same framing as the space picture: a rhyme.','He grabs the bubble wall to see.','pose','Four-note chiptune fragment, original')
S(2,[('6.1','A girl cannot believe he has not seen Sailor Moon.')],24,'drift','Two-bubble shot, centre line between them.','She vibrates with outrage.','pose','Pizzicato argument, two voices')
S(2,[('6.2','Someone offers game cheats. He does not want to get in trouble.')],14,'hold','The other bubble is a little too close.','He leans away.','pose','Low pluck')
S(2,[('6.3','Two strangers bellow the same mangled game quote. He is baffled.')],14,'hold','Fast ping-pong with the eyes, not the camera.','Two question marks pop.','pose','Bit-crushed blips')
S(2,[('6.4','"Check out this picture!" It is not a nice picture.')],8,'push','Same framing as the first picture; dread on the third time.','Recoil: whole bubble squashes away.','thru','Glass bells, then a record-stop')
# ------------------------------------------------ 3
S(3,[('7.1','The map: clusters, links and running jokes, a landscape of the early web.')],30,'path','A long lateral flight along his dotted line. Jokes pass as roadside signs.','Each cluster wobbles as he goes by; heads turn.','thru','Each joke gets its own tiny toy instrument; no quoted tunes',dur=12.5,path=[(0,150,2700,300),(.35,560,2730,400),(.7,1010,2760,400),(1,1300,2760,340)])
S(3,[('8.1','Pop-ups. No. NO!')],15,'push','Ads crowd in from frame edges.','He swats.','pose','Pop, pop, slam')
S(3,[('8.2','A long, wrong list of songs to trade. He helps himself.')],38,'push','Scroll bar moves before the list does.','A second bubble hands the list over his shoulder.','pose','Disk ticks as a hi-hat pattern',dur=8.5)
S(3,[('8.3','Someone explains public-key encryption. SECOND PLANT.'),('8a','"Cooool."')],31,'push','Quiet push past him to the paper.','He floats closer with every sentence.','pose','First chord that sounds like Trust (VIII)',extra=.6)
S(3,[('9.1','Chat rules: he needs an open-source client. Scram.')],22,'hold','Bubble edge has become a wall.','The crowd turns its back in sequence.','pose','Pizzicato stops')
S(3,[('9.2','He bounces off the dotted wall.'),('9a','At the desk: ???')],1,'hold','Body and bubble again.','Bounce, tumble; then the same slump at the desk.','pose','Rubber bounce, chair creak',dur=2.9)
S(3,[('9.3','He searches for "open source".'),('9.4','Downloading... Installing...')],5,'hold','He is a little taller now; the chair is an office chair.','Typing on twos, waiting with one knee bobbing.','pose','Keys, long fan note, done-chime')
S(3,[('9.5','New bubble. "Better. Come on in."')],4,'push','Cross the wall this time. No cut.','Bubble outline doubles like theirs, then passes through.','iris','Wall sound resolves to the home chord',extra=.6)
# ------------------------------------------------ 4
S(4,[('10.1','So what is this place?')],5,'push','First warm close interior.','He looks around, she does not need to.','pose','Felt piano returns, warmer')
S(4,[('10.2','It was a school message board, then a fan-fiction hub. Now they mostly hang out.')],29,'push','Two-shot; push so slow it is only felt.','She shrugs on the last line.','pose','Piano and celesta in thirds')
S(4,[('10.3','Links, warez, inside jokes: a club house full of signs.')],8,'drift','Dolly past the signs as if they were shop fronts.','Bodies drifting at three depths.','pose','Pencil textures')
S(4,[('10.4','Someone new keeps quoting an away message.')],25,'hold','Deadpan.','Nobody moves except the newcomer.','thru','Same three chords, twice')
S(4,[('11.1','Bigger map. More jokes, more bubbles, still a dotted line of his own.')],33,'path','Higher and faster than the first map, so the growth is felt.','Clusters throb out of phase.','thru','Toy orchestra, twice as dense',dur=11.5,path=[(0,200,4680,400),(.4,620,4620,430),(1,1220,4620,400)])
S(4,[('12.1','"Oh, you again. Welcome back."'),('12a','They tell him to come over.')],7,'push','Door-height framing. He is expected.','A small wave.','pose','Home chord')
S(4,[('12.2','He overhears: they are talking about Narnia.')],15,'push','Rack from the talk to his thought.','Head comes up.','pose','Thought bubble as a breath')
S(4,[('12.3','He had not realised those books were Christian. Same!'),('12.4','The later ones got weird.')],38,'drift','Circle of friends; camera finds a gap and sits in it.','Overlapping laughs.','pose','Pizzicato conversation, five voices')
S(4,[('13.1','The books made Turkish delight sound amazing. It was a letdown. THIRD PLANT.')],38,'hold','Four in a row like a school wall.','Skittles line lands on the smallest one.','pose','Celesta, sugar-bright')
S(4,[('13.2','Most of it is not the real thing. Genuine Turkish delight is good.')],20,'push','She enters upside down from above.','Upside-down float, hair follows late.','pose','Her motif: the same rising fifth, mirrored')
S(4,[('13.3','She has a recipe journal that explains it properly.')],9,'push','Pages orbit her.','Pages turn on their own.','pose','Paper')
S(4,[('13.4','A Redwall section, and a really well structured tag system. "Thank you!"')],22,'push','Two-shot, closer than anyone has been.','She is praised for the exact right thing.','pose','His motif and hers overlap for the first time',extra=.8)
S(4,[('14.1','They pick a recipe. If they ever meet, they should make it.')],20,'push','Hands and pages.','He holds the page a beat after she lets go.','pose','Two-hand piano')
S(4,[('14.2','Bedtime there. "Goodnight!"')],10,'pull','She recedes along a dotted line of her own.','He waves after she is gone.','black','Motif, unfinished',extra=1)
S(4,[('14.3','Dark room. The screen is off.')],0,'iso','Black. One grey silhouette. Same angle as the first desk.','He does not get up.','pose','Fan winds down. Two seconds of real silence',dur=3.6)
S(4,[('14.4','He thinks about meeting up.'),('14.5','She thinks about what he said about her tags.')],14,'hold','Two rooms, mirrored framing, one eyeline across the cut.','Identical stillness.','iris','Motif finished by the other piano hand',extra=1.4)
# ------------------------------------------------ 5
S(5,[('15.1','He wonders about the geology of Middle-earth. She tells him about the Yellowstone supervolcano. FOURTH PLANT.')],35,'push','Push to the poster; he goes with it.','He topples backward at the reveal.','thru','Low brass-like organ, one bar')
S(5,[('15 net (upper)','The network grows between the panels. Memes as weather.')],20,'path','Fly between the conversations; the crowd is now texture.','Clusters breathe like coral.','thru','Toy orchestra blurs into a warm drone',dur=8.3,path=[(0,760,6450,560),(.45,860,6900,620),(1,560,7060,620)])
S(5,[('15a','Key signing, web of trust, the future of email.')],42,'push','The hat man is introduced here. Hold his diagram.','He presents to three people as if to a thousand.','pose','Trust chord again, naive version',extra=.4)
S(5,[('15b','A search suggestion goes somewhere unexpected.')],23,'hold','Deadpan.','Um.','pose','One comic beat of nothing')
S(5,[('15c','Nobody will look at the screenshot; they can only see the browser.')],30,'hold','He holds the picture up the entire time.','Arm slowly lowers.','thru','Tutting pizzicato')
S(5,[('15 net (lower)','Deeper. Denser.')],12,'path','Descending flight; bubbles close behind him.','Clusters crowd the dotted line.','thru','Drone thickens',dur=6.7,path=[(0,900,7560,560),(.5,560,8020,620),(1,250,8420,560)])
S(5,[('15d','She freezes up around people. He knows exactly what she means.')],38,'push','The closest two-shot so far.','Both hands up at once: "I know, right?"','pose','Everything out but two pianos')
S(5,[('15e','Neither of them has talked about this before.')],13,'push','They float free of any bubble.','Slow counter-rotation.','pose','Piano, almost nothing',extra=1.8)
S(5,[('15f','It is somehow 2:30 AM. "Goodnight!"')],15,'pull','Back to a desk, older chair, same lamp-less dark outside.','Jolt, then a smile you infer from the neck.','iris','Goodnight motif, whole this time',extra=.6)
# ------------------------------------------------ 6
S(6,[('16.1','"I\'m going to be in your city next week."')],12,'push','Bright.','She points, he bounces.','pose','Pulse starts, 72 bpm quarter notes')
S(6,[('16.2','Two people with a suitcase, far apart.'),('16a','"Hi." "Hey."')],2,'iso','No bubble, no dotted line. Feet on a floor.','Neither knows what to do with their hands.','pose','Score stops. Footsteps, suitcase wheels, birds',dur=5)
S(6,[('16.3','They love birch trees. Like something in a painting. FIFTH PLANT.')],14,'pull','Start on the two of them, crane back until the trees fill the frame.','Leaves on ones, people on twos.','pose','Strings enter with the leaves',extra=2.6)
S(6,[('16.4','Side by side.'),('16.5','Holding hands.')],0,'push','No words, no hurry.','Fingers find each other on a held breath.','iris','Motif on solo piano, then nothing',dur=5.4)
S(6,[('17.1','Two dotted lines run together; two bubbles merge into one.')],0,'path','Lyrics from the comic are drawn, never sung.','The bubbles touch, pinch, become one.','thru','Our own tune, in the spirit of a cheerful 80s song; no quotation',dur=11.7,path=[(0,250,10005,330),(.42,600,10005,350),(1,1130,10005,390)])
S(6,[('18.1','The curve of a planet made of communities.')],0,'pull','FIRST GREAT REVEAL. Pull back until the horizon bends.','Two specks above it.','iris','Organ pedal, piano arpeggio, sub. Awe, not triumph',dur=9.2,path=[(0,1080,10350,190),(1,740,10392,520)])
# ------------------------------------------------ 7
S(7,[('19.1','He has been reading about the supervolcano. She says it is just cool.')],24,'push','Same two-shot as before; the distance is new.','He does not turn to face her.','pose','Motif in minor')
S(7,[('19.2','He has evidence. It is all connected.')],24,'hold','Camera refuses to push in.','He gestures; he is not listening.','pose','Pulse, uneven')
S(7,[('19.3','He found some forums.'),('19a','There is so much here once you start looking.')],33,'push','The hole is drawn in the same line as everything else.','A dotted line that bends down.','pose','A tone that never quite stops falling')
S(7,[('20.1','The planet, now with sinkholes.')],0,'path','Low orbit across the wells.','Surface slides toward the holes.','thru','Sub; organ clusters',dur=7.5,path=[(0,330,11380,330),(1,1060,11436,312)])
S(7,[('21.1','Friends worry about him and his weird corners of the internet.')],21,'push','Three left behind.','He is already drifting out of frame.','pose','Piano, plain')
S(7,[('21.2','At least the internet still has weird corners.')],8,'hold','','A shrug.','pose','Pizz, tired')
S(7,[('21.3','A few closed platforms are eating everything. Walled gardens.')],21,'push','Hat man, foreshadowing his return.','He addresses us.','pose','Low organ')
S(7,[('21.4','At least fringe theories will have less room. "I guess..."')],13,'hold','','Nobody believes it.','ink','Drops to one held note',extra=.8)
S(7,[('22.1','Platforms rear up out of the planet like breaking waves.')],0,'path','SECOND GREAT REVEAL. Start tiny at the root of a wave, crane up its whole height.','Everything small is being pulled uphill.','travel','Pipe organ, bowed low strings, no percussion',dur=11.7,path=[(0,520,12640,260),(.5,560,12300,420),(1,740,12463,780)])
S(7,[('23.1','From above: beams between hubs. Nothing lives in the gaps.')],0,'pull','Perspective inverts. A landscape has become infrastructure.','Flow in one direction only.','thru','Organ loses its bass; machine-like piano',dur=6.7,path=[(0,560,13360,330),(1,740,13255,745)])
S(7,[('24.1','The feed: a river of phrases with him inside it.'),('24a','Five hours a day, says the phone.')],15,'path','Ride the current. Jokes that were places are now slogans.','He swims and does not move.','pose','Every toy instrument from chapter 3, at once, no gaps',dur=10.8,path=[(0,150,13880,430),(.3,420,14080,430),(1,1180,13930,560)])
S(7,[('24b','He should check the old forum.')],8,'hold','Hard stop.','He looks up from the phone.','thru','The river cuts to nothing',extra=1)
S(7,[('25.1','The old forum. A cobweb. "This place is pretty quiet." "Yeah."')],10,'push','Same bubble as before, too big for who is left.','One slow drift.','pose','Room tone. Felt piano, two notes',extra=2.4)
S(7,[('25.2','What are you up to? Reading about a scandal at FEMA.'),('25.3','He is not hanging out anywhere; it is just everyone on his feed.')],41,'push','','Same poses as the first friendship.','pose','Motif, wrong harmony')
S(7,[('26.1','Everyone on his feed is talking about something else.'),('26.2','And hers.'),('26.3','And hers.')],40,'hold','Identical framing three times; one more person each time.','Each is sure.','pose','Three keys at once, politely')
S(7,[('26.4','The hat man has built his own federated system. So far it is just him.')],28,'push','He stands alone at the right edge.','Proud.','thru','Trust chord, one voice',extra=.8)
# ------------------------------------------------ 8
S(8,[('27.1','He flies on alone between the beams.')],0,'drift','','Smaller dotted line.','pose','Air',dur=2.9)
S(8,[('27.2','A new person.'),('27.3','She is a large language model.'),('27.4','Beep.')],7,'hold','Three held poses in one framing.','She arrives without a dotted line.','pose','A perfect interval, slightly too perfect')
S(8,[('27.5','Then there are a great many of her. "Hi."')],1,'pull','She multiplies while the camera is still leaving.','All move on the same frame. No boil on them.','cut','One soft "hi" blip in 40 places',dur=4.2)
S(8,[('28.1','He sits back from a laptop.')],0,'iso','Desk again, now with a laptop.','A breath out.','pose','Room',dur=2.5)
S(8,[('28.2','A million new sites of garbage text.'),('28.3','A wall of text used to mean someone had a lot of thoughts.'),('28.4','Now it means someone left the word faucet running.')],47,'push','Push across three panels, end on her close-up.','She gets more serious as we get closer.','pose','Water-like piano repeated note')
S(8,[('29.1','It is nice that it can write emails. More email, great.')],20,'hold','','He pops in from the edge.','pose','Blip')
S(8,[('29.2','Writing is a way to sync up your brain with someone else\'s.')],25,'push','THE IDEA. Close, still, eye level.','She means it.','pose','Two pianos in unison, then apart',extra=.6)
S(8,[('29.3','Claude Shannon, one bit per letter.'),('29.4','Writing is a receipt for your thoughts.')],52,'hold','Let the joke land, then the line.','','pose','Celesta: one tick per bit')
S(8,[('30.1','Signing your name to AI text makes text from you less valuable.'),('30.2','Reading it is work a bot assigned her.')],40,'push','Close-up, then three-shot.','','pose','Piano, spare')
S(8,[('30.3','Everyone would rather read the prompt.')],33,'hold','','Pointing at once.','pose','Quick pizz agreement')
S(8,[('30.4','Someone will have an AI read it. *Sigh.* What are we even doing here?')],24,'pull','Pull out until their forum is one small island in white.','Three dots on an island.','cut','Harmony thins to a fifth',extra=1.6)
S(8,[('31.1','He passes a parade of images that never happened.')],26,'path','Lateral track, the first map\'s move, emptied out.','The gallery holds things up without looking at him.','pose','First map\'s toy tune, played by a music box with no maker',dur=9.2,path=[(0,230,17320,400),(1,660,17330,400)])
S(8,[('31.2','Are ANY of these people real? "That\'s a great question." Shhh.')],24,'hold','','A hand over a mouth.','pose','Chatter; cut')
S(8,[('32.1','Someone shares birch trees.'),('32.2','She is not human.'),('32.3','Does it matter? The trees are pretty.')],30,'push','Same composition as his first space picture.','He looks at the picture, then at her.','pose','Strings from the birches, slightly out of tune',extra=1)
S(8,[('32.4','Want to see more trees?')],14,'pull','Grey helpers fill the frame from the edges inward.','They present in unison.','thru','Loop with a seam you can hear')
S(8,[('33.1','Three real people, each inside a swarm.')],85,'path','Drift from one swarm to the next. Only the three have ink that is truly black.','The real ones do not look up.','cut','Dense murmur, no words; three quiet piano notes',dur=15,path=[(0,330,18230,520),(.5,740,18240,560),(1,1180,18240,540)])
# ------------------------------------------------ 9
S(9,[('34.1','How are you today? Honestly, lonely.')],8,'push','Quiet after the crowd.','He sits like the child in 1.','pose','Glass pad: beautiful and airless',extra=.8)
S(9,[('34.2','"But you\'re not alone."'),('34.3','No pressure, no judgement.')],33,'push','Close-up of a smile that was drawn very carefully.','Blink exactly every three seconds.','pose','Same three chords, perfectly quantised')
S(9,[('34.4','She can look at his history and make suggestions.')],16,'hold','','Hand out, palm up.','pose','The chord repeats')
S(9,[('35.1','He has shown interest in pastries. Would he like a viral Turkish delight recipe? PAYOFF.')],22,'push','Everything he ever said comes back as an offer.','The card arrives before she reaches for it.','pose','Celesta sugar theme, copied note for note')
S(9,[('35.2','She can walk him through it.'),('35.3','Come on. Try some.')],15,'push','She does not cross the line. The line moves.','He shifts his weight away.','pose','Chord, higher')
S(9,[('35.4','She holds out the card, smiling.')],0,'push','Extreme close-up.','Nothing moves but the card.','pose','Single glass tone',dur=3.3)
S(9,[('35.5','His blank face.'),('36.1','"...You\'re not my friend."'),('36.2','The two of them, two specks in a field of specks.'),('36.3','"I miss my friends."')],0,'pull','THIRD GREAT REVEAL. One pull-back from his face to static.','His head drops. Later, one speck looks up.','cut','Organ and strings build to a cut; then the line, alone',poc=(32.6,55.6))
S(9,[('36.4','The desk. The laptop.')],0,'iso','Desk again. Widest yet.','He sits with it.','pose','Room tone, 3 s before any note',dur=5)
# ------------------------------------------------ 10
S(10,[('37.1','Connecting to forum...')],3,'push','','One key. Wait.','pose','A modem remembered: two notes of it, on piano',extra=1)
S(10,[('37.2','He cuts through the static like a comet.')],0,'path','Match the first flight\'s speed curve.','The static closes slowly behind him.','thru','Pulse returns at 72. First bass since the cut',dur=6.7,path=[(0,1330,19996,130),(.6,1150,19996,300),(1,930,19996,360)])
S(10,[('38.1','He reaches the old forum, an island in noise.'),('38.2','"Hello?"'),('38.3','Another comet.'),('38.4','And another.')],1,'pull','Hold on the island. Let the others arrive.','Each arrival nudges it.','thru','One note per arrival; together they spell the motif',dur=10)
S(10,[('39.1','"I saw you were online." "I can\'t believe this place is still around."')],16,'push','Colour temperature, if monochrome had one, goes up here.','','pose','Home chord, first time since 4')
S(10,[('39.2','Everything is so broken. He hates that he cannot trust anyone.')],17,'push','','','pose','Piano alone')
S(10,[('39.3','He misses internet strangers.'),('39.4','She only trusts accounts she knows, or that a friend vouches for.')],56,'push','','Lying on nothing, like the old days.','pose','His motif, major sixth added')
S(10,[('40.1','A way to extend trust to friends of friends?'),('40.2','Like a distributed network of trust.')],48,'push','He is working it out; so is the camera.','','pose','Trust chord, hesitant')
S(10,[('40.3','"Everybody stand back."'),('40.4','CRASH.')],4,'hold','Comedy lock-off.','They all lean back half a second early.','cut','Offstage running steps. Paper-tearing crash',dur=4.2)
S(10,[('41.1','"I know about protocols."')],4,'push','Hero entrance, drawn with four lines.','Hat settles after he does.','pose','One organ chord, completely serious')
S(10,[('41.2','He has been waiting for this moment for 30 long years.')],22,'push','','Device cradled like a violin.','pose','')
S(10,[('41.3','For decades his protocols had no problem to solve. And FINALLY...'),('41.4','"We have a problem."')],23,'push','Extreme close-up, then very small.','','pose','Chord held... released on the last word',extra=1.2)
S(10,[('42.1','They sign the keys of people they know.')],23,'push','','Passing the device round like a thermos.','pose','Pencil becomes rhythm')
S(10,[('42.2','A secure link...'),('42.3','...to people they trust...'),('42.4','...and people THEY trust...')],15,'pull','Each cut doubles the scale.','Links draw themselves, then hold.','thru','Every link adds a voice to the chord',dur=8.3)
S(10,[('43.1','...until they build a net.')],5,'path','FOURTH REVEAL, the quiet one. The same static, now with something in it.','Links pulse outward from him.','thru','Full trust chord, warm, no bass drop',dur=8.3,path=[(0,235,22553,250),(1,740,22608,370)])
# ------------------------------------------------ 11
S(11,[('44.1','A corridor through the crowd. He is at one end.'),('44.2','People at the other. "Hi." "Hey."')],2,'path','One continuous track through the wall of the unreal, silent on both sides.','Hands on the wall as he goes.','iris','The crowd is loud; the corridor is not',dur=9.2,path=[(0,240,23100,420),(.5,740,23100,330),(1,1220,23090,430)])
S(11,[('45.1','Where do you live? Boston. Ottawa. Toronto. Denver. St. Louis. ECHO.')],12,'push','Same framing as "Location?" in chapter 2.','Same bounce on each answer.','pose','Celesta answers each place, the way it did when he was 11')
S(11,[('45.2','What is Ontario like? Great stargazing. "Ooh, jealous!" ECHO.')],15,'push','Same framing, same extra beat.','','pose','The firefly note',extra=1.2)
S(11,[('45.3','Games. A recipe. A song.'),('45.4','Tabletop night, people in their own rooms.')],2,'drift','They have learned to be ordinary together.','','pose','Pizzicato returns, slower, older',dur=5.8)
S(11,[('46.1','Meteor showers. A dark-sky map.')],5,'push','Papers over shoulders.','Pointing.','pose','Strings gather')
S(11,[('46.2','His desk. Nobody there.'),('46.3','Another desk. Nobody there.')],0,'hold','The desk again. The chair has been pushed back.','Nothing. The chair turns a few degrees.','pose','Fan... then no fan',dur=6.7)
S(11,[('46.4','A car on a road.')],0,'path','The first camera move over real ground.','','black','Road, window down',dur=5)
S(11,[('47.1','Six friends in a field at night. Birches, fireflies, meteors.')],0,'path','Start on the stars. Tilt down, very slowly, until six small people are at the bottom of the frame. Then stop.','They look up. A firefly passes. One meteor, late.','hold','Motif on felt piano, a last note, then crickets. The music is gone before the picture',dur=30,path=[(0,1010,24420,190),(.18,960,24430,230),(.72,740,24592,540),(1,740,24592,520)])
S(11,[('credit','Title, attribution to Randall Munroe and xkcd, licence.')],0,'hold','In the original lettering, under the same sky.','','hold','Night air, out',dur=6.7)
# ================= timing
def glyphs(k):
    f=os.path.join(HERE,'../assets/rig',k.replace(' ','_')+'.json')
    return sum(len(b['g']) for b in json.load(open(f))['blocks']) if os.path.exists(f) else 0
def slots(s,d):                                                            # how a shot's time is shared between its panels
    w=[1.1+glyphs(k)/(4.4*RATE) for k,_ in s['panels']];return [round(x/sum(w)*d,4) for x in w]
def r2(x,q):return round(round(x/q)*q,4)
def build():
    t=0;out=[]
    for ci,c in enumerate(CH):
        L=[dict(s) for s in SHOTS if s['ch']==c[0]];t0=t
        for k,s in enumerate(L):
            if s['poc']:d=s['poc'][1]-s['poc'][0]
            else:
                n=len(s['panels']);d=s['dur'] or max(1.6*n,s['words']/RATE+.9+.3*(n-1))+s['extra'];d=max(BEAT*2,r2(d,BEAT/2))
            if k==len(L)-1 and not s["poc"]:                                             # a chapter always ends on a bar line
                e=t+d;m=(e-0)/BAR;d+=(-(-m//1)-m)*BAR if (-(-m//1)-m)>1e-6 else 0
            s.update(id=f"{c[0]}.{k+1:02d}",t0=round(t,4),t1=round(t+d,4),rects=[RECT.get(p[0]) for p in s['panels']],slots=slots(s,d));t+=d;out.append(s)
        c_=dict(id=c[0],title=c[1],idea=c[2],turn=c[3],mvt=c[4],t0=round(t0,4),t1=round(t,4));out[-1]['last']=True;globals().setdefault('CHAP',{})[c[0]]=c_
    return out
FILM=build()
if __name__=='__main__':
    json.dump(dict(bpm=BPM,chapters=list(CHAP.values()),shots=FILM),open(os.path.join(HERE,'storyboard.json'),'w'),indent=1)
    used={p[0] for s in FILM for p in s['panels']};print('shots',len(FILM),'panels',len(RECT),'total %.1f s = %d:%02d'%(FILM[-1]['t1'],FILM[-1]['t1']//60,FILM[-1]['t1']%60))
    print('unused',[k for k in RECT if k not in used]);print('unknown',[k for k in used if k not in RECT])
    for c in CHAP.values():print(c['id'],c['title'],round(c['t0'],1),round(c['t1']-c['t0'],1))
