"""Production book (one HTML file), shot list CSV and cue sheet CSV, all from project/story/storyboard.py."""
import sys,os,csv,base64,html,subprocess;R0=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R0);sys.path.insert(0,'project/story');import storyboard as B
from concurrent.futures import ThreadPoolExecutor
F=B.FILM;E=html.escape;tc=lambda t:f'{int(t//60)}:{t%60:04.1f}'
CAM=dict(push='Slow push in',pull='Pull back',hold='Locked, breathing only',drift='Lateral drift',iso='Extreme wide, figure small in white',path='Travelling move along a drawn path')
FR=dict(push='Medium, text and figures',pull='Medium to wide',hold='Medium, eye level',drift='Medium wide',iso='Extreme wide',path='Wide, inside the artwork')
OUT=dict(cut='Cut on action',pose='Pose cut in place',thru='Zoom through a bubble',iris='Bubble opens on the next scene',ink='Ink flood',white='Screen white becomes paper white',travel='Continuous travel',black='Cut to black',hold='Hold, then end')
def thumb(s):
    t=s['t0']+(s['t1']-s['t0'])*(.8 if not s['path'] else .75);b=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i','project/renders/internet_friends_1080p.mp4','-frames:v','1','-vf','scale=400:-1','-q:v','6','-f','mjpeg','-'],capture_output=True).stdout;return base64.b64encode(b).decode()
with ThreadPoolExecutor(8) as ex:TH=dict(zip([s['id'] for s in F],ex.map(thumb,F)))
PROMPT={
'I. Little Bit':('0:00','Solo felt piano, close-miked, soft hammers and pedal noise audible, faint tape hiss. 72 bpm, F major. A six-note theme: a rising fifth, a small step down, and home. Sparse left hand, lots of air. After 13 s a warm analogue pad and sub swell under a held suspended chord for 5 s. No drums, no vocals.'),
'II. Hi! Hi!':('0:27','Pizzicato strings, marimba and celesta, 72 bpm felt in double time, F major. Light, curious, slightly clumsy. The piano theme returns as a celesta tune. Small chiptune answers, two or three notes at most. Ends on an open C chord so it can loop. No drums, no vocals, no quoted melodies.'),
'III. Goodnight':('2:37','Felt piano and warm pad, 72 bpm, F major to D minor and back. Two themes: his (a rising fifth) and hers (the same shape in thirds above). They overlap once, then his is left unfinished. A version for two pianos, closer and quieter, follows. Intimate, unhurried. No percussion.'),
'IV. Birches / the planet':('6:17','Strings enter over felt piano, then stop for a bare two-note motif. A cheerful original synth-pop miniature of 12 s, no resemblance to any existing song. Then pipe organ pedal in D, piano sixteenth notes, high strings and sub, growing for 10 s to a wide F major. Awe, not triumph. No drums.'),
'V. Platforms':('7:03','D minor, 72 bpm. Piano theme with wrong harmony, descending Shepard-like tones, low organ clusters. Builds to bowed low strings and full organ for 12 s, then a mechanical piano ostinato, then every toy instrument from movement II at once with no gaps. Hard stop into two piano notes and room tone.'),
'VI. Faucet':('9:33','Glass and bell tones, over-quantised, very clean, against a loose human piano. One repeated note like a dripping tap. A music-box version of the movement II tune with a visible loop seam. Strings a few cents flat under the birch trees. Thins to an open fifth. No percussion.'),
'VII. Static':('12:17','A beautiful, airless glass pad repeating three chords exactly. Then organ, strings, piano sixteenths and sub, 16 s, dense crescendo to an unresolved suspended chord, cut dead. Long cathedral tail. Theme on solo piano, very quiet, last note withheld.'),
'VIII. Trust':('13:30','Piano alone, then one voice added for each person who arrives. 72 bpm, D minor finding F major. A single comic organ chord, played completely straight. The theme moves to strings as the net connects. Warm, communal, no drum build, no drop.'),
'IX. Goodnight, internet friends':('15:37','Celesta and slow pizzicato recall movement II at half the energy. Then felt piano alone under a night sky: the theme once, slower, home note at last. A final rolled F major add 9, left to ring until it is gone. The last 10 seconds or so contain no music at all.')}
MV={}
for c in B.CHAP.values():MV.setdefault(c['mvt'].split(' (')[0],[]).append(c)
css="""body{font:16px/1.55 ui-serif,Georgia,serif;color:#111;background:#fff;max-width:1180px;margin:0 auto;padding:48px 28px}h1{font-size:44px;line-height:1.1;margin:0 0 8px}h2{font-size:28px;margin:72px 0 12px;border-top:3px solid #111;padding-top:18px}h3{font-size:20px;margin:36px 0 6px}p{max-width:72ch}nav a{margin-right:18px}a{color:inherit}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:20px 18px;margin-top:14px}.g figure{margin:0}.g img{width:100%;border:1.5px solid #111;display:block}.g figcaption{font-size:14px;line-height:1.4;margin-top:6px}.n{font-variant-numeric:tabular-nums;color:#555;font-size:13px}table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.4}td,th{text-align:left;vertical-align:top;border-top:1px solid #bbb;padding:7px 10px 7px 0}th{border-top:0}.w{overflow-x:auto}li{max-width:72ch}"""
H=[f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Internet Friends: production book</title><style>{css}</style>',
'<h1>Internet Friends</h1><p>Production book for an animated short adapted from <a href="https://xkcd.com/3338/">xkcd 3338</a> by Randall Munroe, used under <a href="https://creativecommons.org/licenses/by-nc/2.5/">CC BY-NC 2.5</a>. Non-commercial.</p>',
f'<p>{len(B.RECT)-2} drawn panels become {len(F)} shots in 11 chapters. Running time {int(F[-1]["t1"]//60)} min {int(F[-1]["t1"]%60)} s: dialogue is timed at 3.4 words a second plus a beat to look at the drawing, and every chapter ends on a bar line at 72 bpm.</p>',
'<nav><a href="#a">1 Breakdown</a><a href="#b">2 Storyboard</a><a href="#c">3 Shot list</a><a href="#d">4 Style and motion</a><a href="#e">5 Music and sound</a><a href="#f">6 Notes for sharing</a></nav>']
H.append('''<h2 id="a">1. Narrative breakdown and panel inventory</h2>
<p>The comic follows one person online from age 11 to middle age. What changes is not him but the space between people: first bubbles, then a neighbourhood, then a planet, then a few giant hubs, then static. The film keeps one figure and one dotted line through all of it.</p>
<h3>What is planted, and where it pays off</h3><ul>
<li><b>Where do you live?</b> Asked of a child in chapter 2, asked again of adults in chapter 11, with the same "Ooh, jealous!". Same framing both times.</li>
<li><b>Fireflies.</b> A line about Virginia at the start; the last image has them in it.</li>
<li><b>Birch trees.</b> Something two people love together, then something a machine offers more of, then the real trees at the edge of the last field.</li>
<li><b>Turkish delight.</b> A conversation about being tempted by something that turns out hollow. The assistant offers exactly that.</li>
<li><b>The web of trust.</b> A nerdy aside in chapters 3 and 5. The way home in chapter 10.</li>
<li><b>The desk.</b> It keeps coming back between adventures. The last two times nobody is sitting at it.</li></ul>''')
for c in B.CHAP.values():
    H.append(f'<h3>{c["id"]}. {E(c["title"])}</h3><p>{E(c["idea"])} <span class="n">Emotional turn: {E(c["turn"])}. {tc(c["t0"])} to {tc(c["t1"])}.</span></p><div class="w"><table><tr><th>Panel</th><th>What happens</th><th>Shot</th></tr>')
    seen=set()
    for s in F:
        if s['ch']==c['id']:
            for k,d in s['panels']:H.append(f'<tr><td class="n">{E(k)}</td><td>{E(d)}</td><td class="n">{s["id"]}</td></tr>')
    H.append('</table></div>')
H.append('<p class="n">Panel numbers are row.column in the published comic; letters are insets.</p><h2 id="b">2. Storyboard</h2><p>Frames are from the finished film.</p>')
for c in B.CHAP.values():
    H.append(f'<h3>{c["id"]}. {E(c["title"])} <span class="n">{c["t1"]-c["t0"]:.0f} s</span></h3><div class="g">')
    for s in F:
        if s['ch']==c['id']:H.append(f'<figure><img loading="lazy" alt="Shot {s["id"]}" src="data:image/jpeg;base64,{TH[s["id"]]}"><figcaption><span class="n">{s["id"]} · {tc(s["t0"])} · {s["t1"]-s["t0"]:.1f} s</span><br>{E(" ".join(d for _,d in s["panels"]))}</figcaption></figure>')
    H.append('</div>')
H.append('<h2 id="c">3. Shot list</h2><div class="w"><table><tr><th>Shot</th><th>Time</th><th>Framing and camera</th><th>Character animation</th><th>Out by</th><th>Sound</th></tr>')
for s in F:H.append(f'<tr><td class="n">{s["id"]}</td><td class="n">{tc(s["t0"])}<br>{s["t1"]-s["t0"]:.1f} s</td><td>{FR[s["cam"]]}. {CAM[s["cam"]]}. {E(s["note"])}</td><td>{E(s["act"]) or "Idle life only"}</td><td>{OUT[s["out"]]}</td><td>{E(s["snd"]) or "Continues"}</td></tr>')
H.append('''</table></div><h2 id="d">4. Visual style guide and motion language</h2>
<h3>Line and tone</h3><ul>
<li><b>Ink.</b> Black (#000) for anyone real. Grey (#555) for anyone who is not. The comic already draws the bots this way, and the film never breaks it.</li>
<li><b>Paper.</b> Pure white, no texture. Emptiness is the main compositional tool: a lone figure takes up to 15% of frame height.</li>
<li><b>Source.</b> Outlines are traced from the 2× original, so every bump in the line is Munroe's. Figures that have to act are rebuilt as jointed pen strokes placed on the original joints, with the original head outlines.</li>
<li><b>Lettering.</b> The comic's own lettering, wiped on in writing order. Credits are assembled from letters harvested from the comic. No typeface appears in the film.</li>
<li><b>Panel borders.</b> They appear once, in the first second, and open. After that the world has no frames until the monitor.</li></ul>
<h3>How things move</h3><ul>
<li><b>Drawings on twos, camera on ones.</b> 12 drawings a second under a 24 fps camera.</li>
<li><b>Line boil</b> changes 8 times a second between 4 variants, small enough to feel rather than see. The bots hold perfectly still between poses, with no boil.</li>
<li><b>Acting</b> is weight, tilt and pause. Breathing is half a pixel. Every step has anticipation, and heads settle after bodies.</li>
<li><b>Camera easing</b> is critically damped: it never overshoots, and it arrives late to him rather than early.</li>
<li><b>Zooms are exponential,</b> so a pull-back feels like constant speed from one face to a million people.</li>
<li><b>Two people in conversation</b> stay on the same screen positions across pose cuts, so a cut reads as a change of pose.</li></ul>
<h3>Transitions, reusable</h3><ul>
<li><b>Bubble zoom.</b> The next scene is inside a small bubble in this one. Default between places.</li>
<li><b>Match circle.</b> Bubble, head, clearing in the crowd, planet: the same outline carries a cut.</li>
<li><b>Ink flood.</b> Reserved for doors that close: going online, and the platforms.</li>
<li><b>Dotted line.</b> His path. The camera may follow it anywhere, and it stops when he stops wandering.</li>
<li><b>Hard cut to silence.</b> Twice in the film: the "I miss my friends" static and the end of the feed.</li></ul>
<h3>Not used</h3><p>Crossfades between panels, slide-ins, bounces, drop shadows, colour, texture overlays, generated illustration.</p>''')
H.append('<h2 id="e">5. Music and sound design</h2><p>Nine movements, all at 72 bpm and all around F major and D minor, so any movement can hand over to the next on a bar line (3.33 s). One theme runs through the film: a rising fifth, a small step down, and home. It is left unfinished when someone is left alone, and is answered by a second voice when they are not.</p><div class="w"><table><tr><th>Movement</th><th>Starts</th><th>Used in</th><th>Brief for a composer or music model</th></tr>')
for m,(t,p) in PROMPT.items():
    cs=MV[m];H.append(f'<tr><td><b>{E(m)}</b></td><td class="n">{tc(cs[0]["t0"])}</td><td>{E(", ".join(c["title"] for c in cs))}</td><td>{E(p)}</td></tr>')
H.append('''</table></div><h3>Sound rules</h3><ul>
<li><b>Real rooms have air.</b> Fans, chairs, floors, leaves. Online space has almost none, until the last act.</li>
<li><b>Sound leads the picture</b> by 4 to 8 frames into every new place (J-cut), and the old room's tone hangs on for up to a second (L-cut).</li>
<li><b>Voices are never words.</b> A person speaking is pencil on paper. A crowd is soft pitched pops from the home scale. The same pops, sped up and stacked, become static.</li>
<li><b>Silence is scored:</b> after "Shoo", in the dark room, after the feed stops, after the static cuts, and for roughly the last 10 seconds.</li>
<li><b>Nothing sampled.</b> The modem is an original synthesis in the spirit of the real sound, and no song or service jingle is quoted. Where the comic quotes a song, the words stay drawn and unsung.</li></ul>
<h3>Mix</h3><p>Stereo, 48 kHz. About −18 LUFS integrated with a wide range, peaks limited to −1 dBFS. Nine separate stems in <code>project/audio/film_stems</code>: piano, playful, organ, strings, synth and bass, pencil, voices, Foley, ambience. The full timestamped cue sheet is in <code>docs/cue_sheet.csv</code>.</p>
<h2 id="f">6. Notes for sharing</h2><ul>
<li><b>Licence.</b> The comic is CC BY-NC 2.5. Share the film freely, not commercially, and keep the credit that closes it.</li>
<li><b>Drawn quotations.</b> Song lines, titles and platform marks that are part of the comic's drawings stay as drawn. None is sung, played or read aloud. The service logo in panel 1.3 is left out.</li>
<li><b>Named public figures</b> appear only in the comic's own lettering in chapter 8 and are never drawn.</li></ul></html>''')
open('docs/production_book.html','w').write('\n'.join(H))
with open('docs/shot_list.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('shot chapter start_s end_s duration_s panels framing camera direction character_animation transition_out sound'.split())
    for s in F:w.writerow([s['id'],B.CHAP[s['ch']]['title'],s['t0'],s['t1'],round(s['t1']-s['t0'],3),' '.join(k for k,_ in s['panels']),FR[s['cam']],CAM[s['cam']],s['note'],s['act'],OUT[s['out']],s['snd']])
with open('docs/cue_sheet.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['start','start_s','bar_72bpm','track','shot','cue'])
    rows=[(c['t0'],'MUSIC','',c['mvt']+' begins') for c in B.CHAP.values()]+[(s['t0'],'SCENE SOUND',s['id'],s['snd']) for s in F if s['snd']]+[(max(0,s['t1']-.45),'TRANSITION',s['id'],OUT[s['out']]+': soft whoosh, then pop') for s in F if s['out'] in('thru','iris','ink')]+[(s['t0']+.4,'DIALOGUE LETTERING',s['id'],f"{s['words']} words of pencil, following the reveal") for s in F if s['words']]
    for t,a,b,c in sorted(rows,key=lambda r:r[0]):w.writerow([tc(t),round(t,3),round(t/B.BAR+1,2),a,b,c])
import json
T=json.load(open('project/timing/poc.json'))['T'];Q=[(0,'MUSIC','Felt piano theme, tape air'),(T['mom'],'LETTERING','He asks (pencil)'),(T['okay'],'LETTERING','Mom answers from off screen'),(T['need'],'LETTERING','She needs the phone'),(6.3,'FOLEY','Small hop'),(T['walk'],'FOLEY','Six footsteps, quieter behind the desk'),(T['chair'],'FOLEY','Chair scrape'),(T['sit'],'FOLEY','Sits, wood creak'),(T['keys'],'FOLEY','Five keys'),(T['modem'][0],'FOLEY','Modem: dial tones'),(T['modem'][1],'FOLEY','Modem: carrier and wobble'),(T['modem'][2],'FOLEY','Modem: noise burst'),(T['welcome'],'FOLEY','Three-note glass chime'),(T['ink'],'AMBIENCE','Ink flood, low rush; warm synth swell begins'),(T['inkEnd'],'AMBIENCE','Tube thump, mains hum'),(T['white'],'MUSIC','Marimba, pizzicato, celesta, 4 chips; bubble pop'),(T['fly'],'AMBIENCE','Air, level follows his speed'),(T['whee'],'LETTERING','Wheee; slide'),(T['blob'],'FOLEY','A room of soft pops notices him'),(T['fade'],'FOLEY','Ten bubbles leave, one falling pop each'),(T['face'],'AMBIENCE','Room tone only'),(T['pull1'],'MUSIC','Organ pedal'),(T['notf'],'LETTERING','He answers her'),(T['pull2'],'MUSIC','Strings, sub, piano sixteenths; crowd of pops becomes static'),(T['silence'],'MUSIC','Hard cut, dome tail'),(T['miss'],'LETTERING','The last line'),(53.25,'MUSIC','Theme, last note withheld'),(T['hush'],'AMBIENCE','Static withdraws'),(T['credit'],'MUSIC','Rolled F add 9, out')]
with open('docs/cue_sheet_poc.csv','w',newline='') as f:w=csv.writer(f);w.writerow(['start_s','frame_24fps','track','cue']);[w.writerow([round(t,2),round(t*24),a,b.replace('4 chips','light chiptune')]) for t,a,b in sorted(Q)]
print(os.path.getsize('docs/production_book.html')//1024,'KB',len(rows),'cues')
