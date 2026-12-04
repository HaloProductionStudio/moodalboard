
const LETTERS = ['C','D','E','F','G','A','B'];
const LETTER_PC = {C:0,D:2,E:4,F:5,G:7,A:9,B:11};
const MAJOR = [0,2,4,5,7,9,11];
const SHARP_KEYS = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];
const FLAT_KEYS = ['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'];
const FLAT_NAMES = ['C','D♭','D','E♭','E','F','G♭','G','A♭','A','B♭','B'];
const CHROMA_DEG = ['1','b2','2','b3','3','4','b5','5','b6','6','b7','7'];
const TUNING = {6:40,5:45,4:50,3:55,2:59,1:64};
const OPEN_PC = [4,9,2,7,11,4];

/* Modes. char = the one degree that sets the mode apart (shown in red everywhere).
   Dorian keeps its hand-written changes and licks inside STYLES (own:true).
   Every other mode lists progressions as bare scale degrees; each feel dresses them with its own chord
   colours, keeping only colours whose notes all sit inside the mode. feels = which feel pedals may use it.
   Mode licks are written in scale steps (0 = low root, 7 = the octave), so they follow the mode's own notes.
   A step followed by < or > is a half step below or above it. */
const MODES = [
  {id:'ionian', name:'Ionian', short:'ION', degrees:['1','2','3','4','5','6','7'], char:'4', charLabel:'4th',
    charName:'natural 4th (the Ionian note)', parentOffset:0, minor:false,
    mood:'Sunny Home', feel3:'Bright, resolved, home', moodLine:'Home. Bright daylight. Resolution. The happy ending.',
    listen:[['“Amazing Grace”','Pure Ionian resolution. Every note feels like it belongs.'],['“Blue Ridge Cabin Home”, Flatt & Scruggs','Ionian sunshine in the bluegrass tradition.'],['“Here Comes the Sun”, The Beatles','Relief, warmth returning. Textbook Ionian emotion.']],
    charTip:'The 4th wants to fall to the 3rd. Land on it over the IV and V chords, and only pass through it over the I.',
    progs:[
      {name:'Front porch', bars:'1 | 1 | 4 | 4 | 1 | 1 | 5 | 1', feels:'bg ng gy rk jb', note:'I, IV and V. The IV chord is where the 4th lives.'},
      {name:'Fifties', bars:'1 | 6 | 4 | 5', feels:'sl rk jb ng', note:'The I–vi–IV–V loop.'},
      {name:'Four chords', bars:'1 | 5 | 6 | 4', feels:'rk jb ng sl', note:'Same four chords, reordered so it never quite stops.'},
      {name:'Two-five-one', bars:'2 | 5 | 1 | 1', feels:'jz gy sl fk', note:'The cadence that defines a major key.'},
      {name:'Turnaround', bars:'1 6 | 2 5 | 1 6 | 2 5', feels:'jz gy sl fk', note:'Two beats per chord, round and round.'},
      {name:'Walk up', bars:'1 | 2 | 3 | 4 | 1 | 2 | 5 | 1', feels:'bg ng jb', note:'Up the scale by step to the IV, then home through the V.'},
      {name:'Plagal vamp', bars:'1 | 4 | 1 | 4', feels:'fk sl jb rk', note:'Just I and IV. The 4th of the key is the root of the second chord.'},
      {name:'Rhythm turn', bars:'1 6 | 2 5 | 3 6 | 2 5', feels:'jz gy', note:'The iii chord stands in for the I in bar 3.'},
      {name:'Fiddle tune', bars:'1 | 1 | 5 | 5 | 1 | 4 | 5 | 1', feels:'bg ng gy', note:'Eight bars, three chords.'},
      {name:'Four on top', bars:'1 | 1 4 | 1 | 5 4', feels:'rk jb fk', note:'Quick IV chords on the back half of bars 2 and 4.'}
    ],
    licks:[
      {name:'Four falls to three', steps:'7 9 11 10 9 8 7 9 | 10 9 7~'},
      {name:'Major seven arpeggio', steps:'7 9 11 13 14 13 11 9 | 10 9 7~'}
    ]},

  {id:'dorian', name:'Dorian', short:'DOR', degrees:['1','2','b3','4','5','6','b7'], char:'6', charLabel:'6th',
    charName:'natural 6th (the Dorian note)', parentOffset:10, minor:true, own:true,
    mood:'Smoky Cool', feel3:'Smoky, cool, groove, confidence', moodLine:'If Aeolian is crying in the rain, Dorian is slow-dancing in it.',
    listen:[['“Shady Grove”, Doc Watson','Classic Dorian in the Appalachian tradition, haunting and modal.'],['“So What”, Miles Davis','The Dorian anthem: cool, sophisticated, endlessly groovy.'],['“Evil Ways”, Santana','Dorian swagger with Latin heat.']]},

  {id:'phrygian', name:'Phrygian', short:'PHR', degrees:['1','b2','b3','4','5','b6','b7'], char:'b2', charLabel:'♭2',
    charName:'♭2 (the Phrygian note)', parentOffset:8, minor:true,
    mood:'Dark Fire', feel3:'Dark, ancient, tense', moodLine:'Darkness at the edge of the desert. Ancient stone.',
    listen:[['“White Rabbit”, Jefferson Airplane','Phrygian tension from start to finish.'],['“Reuben’s Train” (darker modal arrangements)','Touches Phrygian gravity in the old-time tradition.'],['Any flamenco piece','Phrygian (or Phrygian Dominant) is the engine of flamenco guitar.']],
    charTip:'The ♭2 sits a half step above the root. Lean on it, then let it fall home. The ♭II chord is the same move in harmony.',
    tonic:{jazz:['susb9','m7']},
    progs:[
      {name:'Spanish steps', bars:'1 | b2 | 1 | b2', feels:'bg ng fk sl jb jz gy rk', note:'Tonic and the chord a half step above it. This is the whole sound.'},
      {name:'Climb and fall', bars:'1 | b2 | b3 | b2', feels:'rk jb ng bg gy fk', note:'Up two chords and back down through the ♭II.'},
      {name:'Drop from four', bars:'4 | b3 | b2 | 1', feels:'bg ng rk jb gy sl', note:'Four chords falling by step to the tonic.'},
      {name:'Over the pedal', bars:'1 | b2/1 | 1 | b2/1', feels:'fk sl jz jb rk ng', note:'Keep the tonic in the bass and move the ♭II over it.'},
      {name:'Seven below', bars:'1 | b7 | b2 | 1', feels:'rk jb bg ng fk gy', note:'Down a step, then back in from the half step above.'},
      {name:'Dark vamp', bars:'1 | 1 | b2 | b7', feels:'jz fk sl jb', note:'Two bars of tonic, then the two chords either side of it.'},
      {name:'Six and two', bars:'1 | b6 | b2 | 1', feels:'sl jz gy bg rk', note:'The ♭VI sets up the ♭II.'},
      {name:'Eight-bar storm', bars:'1 | 1 | b2 | b2 | b3 | b2 | 1 | 1', feels:'bg ng gy rk jb', note:'Slow harmonic rhythm. Two bars on each of the first two chords.'},
      {name:'Sus and settle', bars:'1 | 1 | b2 | 1', feels:'jz sl fk', note:'Three bars of tonic colour around one bar of ♭II.'}
    ],
    licks:[
      {name:'Half step home', steps:'7 8 7 8 9 8 7 6 | 7 8h 9 8 7~'},
      {name:'Flat-two triad', steps:'8 10 12 15 14 12 10 8 | 7~'}
    ]},

  {id:'lydian', name:'Lydian', short:'LYD', degrees:['1','2','3','#4','5','6','7'], char:'#4', charLabel:'♯4',
    charName:'♯4 (the Lydian note)', parentOffset:7, minor:false,
    mood:'Wonder Dream', feel3:'Floating, dreamy, wonder', moodLine:'Floating. Dreaming with your eyes open. Wonder.',
    listen:[['“Big Sciota” (fiddle tune)','Moments that brush Lydian with that floating ♯4.'],['The Simpsons Theme, Danny Elfman','Quirky, slightly off-kilter Lydian brightness.'],['“Flying in a Blue Dream”, Joe Satriani','Pure Lydian weightlessness.']],
    charTip:'The ♯4 is the one note a major scale does not have. Hold it over the I chord and it floats. The major II chord carries it in the harmony.',
    tonic:{jazz:['maj7#11'], funk:['maj7#11','maj7'], soul:['maj7#11','maj7']},
    progs:[
      {name:'Float', bars:'1 | 2 | 1 | 2', feels:'bg ng fk sl jb jz gy rk', note:'I and the major chord a whole step above it. This is the Lydian vamp.'},
      {name:'Over the pedal', bars:'1 | 2/1 | 1 | 2/1', feels:'fk sl jz jb rk ng', note:'The II chord over a tonic bass. Nothing sounds more Lydian.'},
      {name:'Lift', bars:'1 | 2 | 7 | 1', feels:'jz sl fk ng jb', note:'The vii chord here is minor, a half step under the tonic.'},
      {name:'Wide sky', bars:'1 | 1 | 2 | 2 | 1 | 1 | 5 | 2', feels:'bg ng gy rk jb', note:'Ends on the II, so the loop keeps hanging.'},
      {name:'Six and two', bars:'1 | 6 | 2 | 1', feels:'sl rk jb bg ng gy jz', note:'A minor vi before the bright II.'},
      {name:'Stair', bars:'1 | 2 | 3 | 2', feels:'rk jb ng fk bg gy', note:'Up three chords by step and back one.'},
      {name:'Dream vamp', bars:'1 | 1 | 2 | 6', feels:'jz fk sl', note:'Two bars to let the tonic ring.'},
      {name:'Five drop', bars:'1 | 5 | 2 | 1', feels:'bg rk gy ng jb', note:'The V is a plain major chord here, with no pull back to I.'}
    ],
    licks:[
      {name:'Sharp-four hang', steps:'7 9 10 11 10 9 10 11 | 14 13 10~'},
      {name:'Triad a step up', steps:'8 10 12 15 12 10 8 10 | 9 7~'},
      {name:'Major seven, then the ♯4', steps:'7 9 11 13 14 13 11 10 | 9 10 11~'}
    ]},

  {id:'mixolydian', name:'Mixolydian', short:'MIX', degrees:['1','2','3','4','5','6','b7'], char:'b7', charLabel:'♭7',
    charName:'♭7 (the Mixolydian note)', parentOffset:5, minor:false,
    mood:'Front Porch', feel3:'Earthy, bluesy, confident', moodLine:'The front porch on a Saturday night. Good company and a hot jam.',
    listen:[['“Old Joe Clark”','Mixolydian through and through. That ♭7 is right in the melody.'],['“Salt Creek” / “Boil Them Cabbage Down”','Fiddle tunes that live in Mixolydian country.'],['“Fire on the Mountain”, Grateful Dead','Jerry Garcia’s bluegrass roots meet Mixolydian rock.'],['“Sweet Home Alabama”, Lynyrd Skynyrd','Mixolydian muscle in Southern rock.']],
    charTip:'The ♭VII to I motion is the engine here. It rolls rather than resolves. In a melody, approach the root from the ♭7 below and make it count.',
    tonic:{jazz:['13','7sus4','9']},
    /* The first seven progressions and the first two licks come from the Halo Music Studio lesson "Mixolydian: A Deep Dive". */
    progs:[
      {name:'The Classic Mixolydian Roll', bars:'1 | b7 | 4 | 1', feels:'bg ng fk sl jb jz gy rk', note:'Open, rolling, front-porch energy.'},
      {name:'The Two-Chord Vamp', bars:'1 | b7 | 1 | b7', feels:'bg ng fk sl jb jz gy rk', note:'Hypnotic, driving, jam-ready. This is Mixolydian stripped to its essence.'},
      {name:'The Extended Roll', bars:'1 | b7 | 4 | b7', feels:'bg ng rk jb fk sl', note:'The ♭VII keeps coming back, pulling the progression along like a current. Great for verses.'},
      {name:'Adding Minor Color', bars:'1 | 2 | b7 | 4', feels:'bg ng sl jb jz gy rk', note:'More emotional depth. The ii adds a touch of longing before the ♭VII to IV resolution.'},
      {name:'The Darker Side', bars:'1 | 5 | b7 | 1', feels:'bg ng fk sl jb jz gy rk', note:'The minor v is distinctly Mixolydian. In a regular major key the V is major. Here it is softer and moodier.'},
      {name:'Diminished walk-up', bars:'1 | 2 | 3 | 4', feels:'bg ng jb gy jz', note:'Listen to the bass walk up step by step. The diminished iii is a passing chord into the IV.'},
      {name:'Half-diminished colour', bars:'1 | 3 | 4 | b7', feels:'jz sl fk ng', note:'The iii adds a moment of dark tension before the brightness of the IV and the ♭VII.'},
      {name:'Old-time', bars:'1 | 1 | b7 | b7 | 1 | 1 | b7 | 1', feels:'bg ng gy rk', note:'An eight-bar fiddle-tune shape on two chords.'},
      {name:'Over the pedal', bars:'1 | b7/1 | 4/1 | 1', feels:'jb rk ng fk jz sl', note:'The bass stays on the tonic under all four bars.'},
      {name:'One-chord groove', bars:'1 | 1 | 1 | 4', feels:'fk sl jz jb', note:'Three bars on the dominant tonic.'},
      {name:'Long jam', bars:'1 | 1 | 4 | 4 | 1 | 1 | b7 | 4', feels:'jb bg ng rk gy', note:'Eight bars that end away from home.'}
    ],
    licks:[
      {name:'The ♭7-to-root resolution', steps:'7 8 9 10 11 10 9 6 | 8 7~'},
      {name:'Pentatonic with the ♭7', steps:'14 12 14 11 13 11 12 11 | 9 8~'},
      {name:'Dominant arpeggio', steps:'7 9 11 13 14 13 11 9 | 8 6 7~'},
      {name:'Blues third', steps:'7 9<h 9 11 13 11 9<h 9 | 7 6 7~'}
    ]},

  {id:'aeolian', name:'Aeolian', short:'AEO', degrees:['1','2','b3','4','5','b6','b7'], char:'b6', charLabel:'♭6',
    charName:'♭6 (the Aeolian note)', parentOffset:3, minor:true,
    mood:'Heavy Heart', feel3:'Sorrowful, heavy, honest', moodLine:'Sorrow. Loss. The long walk home in the dark.',
    listen:[['“Man of Constant Sorrow”','Deep Aeolian weight. The melody descends and aches.'],['“O Death”, Ralph Stanley (unaccompanied)','Aeolian stripped to the bone.'],['“All Along the Watchtower”, Hendrix / Dylan','Aeolian urgency and power.'],['“Stairway to Heaven” (intro and verse), Led Zeppelin','Classic Aeolian mood.']],
    charTip:'The ♭6 is a half step above the 5th and pulls down into it. The ♭VI and iv chords both carry it.',
    progs:[
      {name:'Minor fall', bars:'1 | b6 | b7 | 1', feels:'bg ng fk sl jb jz gy rk', note:'Down to the ♭VI, then step back up home.'},
      {name:'Epic', bars:'1 | b6 | b3 | b7', feels:'rk jb ng bg sl', note:'Four chords, each one a brighter major than the last.'},
      {name:'Four and one', bars:'1 | 4 | 1 | 4', feels:'fk sl jz gy bg jb', note:'Minor i to minor iv. The iv is what separates this from Dorian.'},
      {name:'Down the stairs', bars:'1 | b7 | b6 | b7', feels:'rk jb fk bg ng', note:'Down two steps and back up one.'},
      {name:'Soft two-five', bars:'2 | 5 | 1 | 1', feels:'jz gy sl', note:'A minor ii–v–i with every note inside the mode. No leading tone.'},
      {name:'With the leading tone', bars:'1 | 4 | 5:7 | 1', feels:'gy jz sl', note:'The V7 in bar 3 borrows a leading tone from harmonic minor. One bar outside, then home.'},
      {name:'Lament', bars:'1 | 1 | 4 | 4 | b6 | b7 | 1 | 1', feels:'bg ng gy rk jb', note:'Eight bars with a slow climb back in bars 5 and 6.'},
      {name:'Six-four vamp', bars:'1 | 1 | b6 | 4', feels:'fk sl jz jb', note:'Both moving chords carry the ♭6.'},
      {name:'Minor five', bars:'1 | 5 | 4 | 1', feels:'bg ng rk gy fk', note:'All three chords are minor.'}
    ],
    licks:[
      {name:'Flat-six sigh', steps:'11 12 11 9 7 9 11 12 | 11 10 9 7~'},
      {name:'Flat-six triad', steps:'12 14 16 14 12 11 9 7 | 5 4 7~'}
    ]},

  {id:'locrian', name:'Locrian', short:'LOC', degrees:['1','b2','b3','4','b5','b6','b7'], char:'b5', charLabel:'♭5',
    charName:'♭5 (the Locrian note)', parentOffset:1, minor:true,
    mood:'Shaky Ground', feel3:'Unstable, dread, unresolved', moodLine:'Unstable ground. The floor tilting under your feet.',
    listen:[['“Enter Sandman”, Metallica','Locrian intervals in the riff. That ♭5 does the heavy lifting.'],['“YYZ”, Rush','Touches Locrian territory with rhythmic complexity.']],
    charTip:'The ♭5 takes away the stable fifth, so the tonic chord is diminished. Treat the root as a place you visit, not a place you rest.',
    progs:[
      {name:'Half step up', bars:'1 | b2 | 1 | b2', feels:'bg ng fk sl jb jz gy rk', note:'A diminished tonic and the major chord a half step above it.'},
      {name:'Tritone', bars:'1 | b5 | 1 | b5', feels:'bg ng fk sl jb jz gy rk', note:'Tonic to the chord a tritone away, the least settled move there is.'},
      {name:'Circle of tension', bars:'1 | b7 | b2 | 1', feels:'rk jb bg ng gy fk', note:'Leaves by step and returns from the half step above.'},
      {name:'Over the pedal', bars:'1 | b2/1 | b5/1 | b2/1', feels:'jz fk sl jb rk ng', note:'Hold the tonic in the bass. Only the chords above it move.'},
      {name:'Minor third up', bars:'1 | b3 | b2 | 1', feels:'bg ng rk gy sl jz', note:'The ♭iii is the first stable-sounding chord you meet.'},
      {name:'Eight bars, no rest', bars:'1 | 1 | b2 | b2 | b5 | b5 | b2 | 1', feels:'bg ng gy rk jb', note:'Two bars on each chord, and none of them resolves.'},
      {name:'Half-diminished vamp', bars:'1 | 1 | 4 | b2', feels:'jz sl fk', note:'Two bars to sit inside the tonic chord.'}
    ],
    licks:[
      {name:'Diminished tonic', steps:'7 9 11 13 14 13 11 9 | 8 7~'},
      {name:'Tritone pull', steps:'7 11 7 11 10 9 8 7 | 11 10 8 7~'}
    ]}
];

const QUAL = {
  '':        {iv:[0,4,7],         label:'',         rn:''},
  'm':       {iv:[0,3,7],         label:'m',        rn:'',      minor:true},
  'dim':     {iv:[0,3,6],         label:'dim',      rn:'°',     minor:true},
  '5':       {iv:[0,7],           label:'5',        rn:'5'},
  '6':       {iv:[0,4,7,9],       label:'6',        rn:'6'},
  '69':      {iv:[0,4,7,9,2],     label:'6/9',      rn:'6/9'},
  'add9':    {iv:[0,4,7,2],       label:'add9',     rn:'add9'},
  '7':       {iv:[0,4,7,10],      label:'7',        rn:'7'},
  '9':       {iv:[0,4,7,10,2],    label:'9',        rn:'9'},
  '13':      {iv:[0,4,7,10,2,9],  label:'13',       rn:'13'},
  '7sus4':   {iv:[0,5,7,10],      label:'7sus4',    rn:'7sus4'},
  'susb9':   {iv:[0,5,7,10,1],    label:'7sus♭9',   rn:'7sus♭9'},
  'maj7':    {iv:[0,4,7,11],      label:'maj7',     rn:'maj7'},
  'maj7#11': {iv:[0,4,7,11,6],    label:'maj7♯11',  rn:'maj7♯11'},
  'm6':      {iv:[0,3,7,9],       label:'m6',       rn:'6',     minor:true},
  'm69':     {iv:[0,3,7,9,2],     label:'m6/9',     rn:'6/9',   minor:true},
  'm7':      {iv:[0,3,7,10],      label:'m7',       rn:'7',     minor:true},
  'm9':      {iv:[0,3,7,10,2],    label:'m9',       rn:'9',     minor:true},
  'm11':     {iv:[0,3,7,10,2,5],  label:'m11',      rn:'11',    minor:true},
  'm7b5':    {iv:[0,3,6,10],      label:'m7♭5',     rn:'ø7',    minor:true}
};

/* How each feel colours a bare scale degree, by the kind of seventh chord the mode builds there.
   Options whose notes fall outside the mode are dropped automatically. Rock has a second, all-power-chord set. */
const PALETTE = {
  bluegrass:[{maj7:[''], '7':[''], m7:['m'], m7b5:['dim']}],
  newgrass:[{maj7:['','maj7','add9'], '7':['','7'], m7:['m7','m'], m7b5:['m7b5']}],
  funk:[{maj7:['maj7'], '7':['9','13','7'], m7:['m7','m9'], m7b5:['m7b5']}],
  soul:[{maj7:['maj7'], '7':['9','13'], m7:['m7','m9'], m7b5:['m7b5']}],
  jamband:[{maj7:['','maj7'], '7':['','7','9'], m7:['m','m7'], m7b5:['m7b5']}],
  jazz:[{maj7:['maj7','maj7#11','69'], '7':['13','9','7'], m7:['m9','m11','m7','m69'], m7b5:['m7b5']}],
  gypsy:[{maj7:['6','69'], '7':['7','9'], m7:['m6','m7','m'], m7b5:['m7b5']}],
  rock:[{maj7:[''], '7':[''], m7:['m'], m7b5:['dim']}, {maj7:['5'], '7':['5'], m7:['5'], m7b5:['dim']}]
};

/* Feels. progs, licks, sixth and dress are the hand-written Dorian set; patterns are scale-step licks used for
   every other mode. Progressions: bars split by "|", chords in a bar by space. Chord = degree:quality, optional /bass-degree.
   Licks: written as string.fret in A (root on string 6, fret 5); the app moves them to the chosen key.
   h hammer-on, / slide, b whole-step bend, ~ let ring, (a,b) two notes together. */
const STYLES = [
  {id:'bluegrass', name:'Bluegrass', sub:'boom-chuck', capo:true,
    code:'bg', lickFeel:'straight eighths',
    patterns:[{name:'Run down', steps:'14 13 12 11 10 9 8 7 | 6 5 6 7 4 6 7~'},{name:'Hammer-on climb', steps:'0 1h 2 3h 4 5h 6 7 | 8h 9 10 11 12/ 13 14~'},{name:'Crosspick roll', steps:'10 12 14 10 12 14 10 12 | 9 11 14 9 11 14 8 11 | 7~'}],
    tempo:'Cut time · 96–120 to the half note',
    count:8, pat:'B . D . B . D U',
    hand:'Bass note on 1 and 3 (root, then the fifth), strum on 2 and 4. Keep the strums short and the pick hand loose.',
    voicing:'Open-position triads, no sevenths. Let the open strings drone.',
    sixth:'You hear the mode when the IV chord comes up major. In the melody, the 6th is the one note that separates this from plain minor.',
    progs:[
      {name:'Mountain modal', bars:'1:m | 1:m | b7: | b7: | 1:m | 1:m | b7: | 1:m', note:'Two chords and a drone. The whole tune lives on i and ♭VII.'},
      {name:'Dorian lift', bars:'1:m | 4: | 1:m | b7: | 1:m | 4: | b7: | 1:m', note:'The major IV in bar 2 is the Dorian moment.'},
      {name:'Fiddle tune B part', bars:'b3: | b3: | b7: | b7: | 1:m | 1:m | b7: | 1:m', note:'Starts up on the ♭III like the second half of a fiddle tune, then falls home.'},
      {name:'High lonesome', bars:'1:m | 1:m | 5:m | 5:m | 1:m | b7: | 5:m | 1:m', note:'Minor v instead of a V7. No leading tone anywhere.'},
      {name:'Back step', bars:'1:m | b7: | 1:m | 1:m | b3: | b7: | 1:m b7: | 1:m', note:'Split bar 7: two beats each.'}
    ],
    licks:[
      {name:'Modal run down', feel:'straight eighths', tab:'1.5 2.8 2.7 2.5 3.7 3.5 3.4 4.7 | 4.5 4.4 4.5 4.7 5.7 4.5 4.7~'},
      {name:'Hammer-on climb', feel:'straight eighths', tab:'6.5 6.7h 6.8 5.5h 5.7 4.4h 4.5 4.7 | 3.4h 3.5 3.7 2.5 2.7/ 2.8 1.5~'},
      {name:'Tag with a blue note', feel:'straight eighths', tab:'6.5 6.8 5.5 5.6h 5.7 4.4 4.5 4.7~', note:'The ♭5 is a passing tone, hammered straight into the 5th.'},
      {name:'Crosspick roll, IV to i', feel:'straight eighths, down-down-up', tab:'3.7 2.7 1.5 3.7 2.7 1.5 3.7 2.7 | 3.5 2.5 1.5 3.5 2.5 1.5 3.4 2.5 | 4.7~'}
    ]},

  {id:'newgrass', name:'Newgrass', sub:'pushed', capo:true,
    code:'ng', lickFeel:'straight eighths',
    voicingAny:'Keep the open strings ringing and add one colour note to each chord: a 7th or a 9th.',
    patterns:[{name:'Stacked fourths', steps:'3 6 4 7 5 8 6 9 | 7 10 8 11 7~'},{name:'Skipping thirds', steps:'7 9 8 10 9 11 10 12 | 11 13 12 14 13 11 14~'},{name:'Sixths in position', steps:'(7,12) (8,13) (9,14) (10,15) | (9,14) (8,13) (7,12)~'}],
    tempo:'4/4 · 104–132 bpm, pushed',
    count:8, pat:'B . D U> . U D U>',
    hand:'Same right hand as bluegrass, but land the chord changes an eighth note early and leave beat 3 open.',
    voicing:'Minor 7 and add9 shapes that keep the open strings. Try holding the tonic in the bass under the IV and ♭VII.',
    sixth:'With the tonic droning underneath, the IV chord puts the 6th on top. Let that note ring across the bar line.',
    dress:{'1:m7':['m7','m'], '4:':['','add9']},
    progs:[
      {name:'Dawg vamp', bars:'1:m7 | 4:7 | 1:m7 | 4:7 | b3:maj7 | b7: | 1:m7 | 1:m7', note:'Minor 7 to dominant IV, then a quick trip through ♭III and ♭VII.'},
      {name:'Open air', bars:'1:m7 | 1:m7 | b7:add9 | 4: | 1:m7 | 1:m7 | b7:add9 | 4:', note:'Never resolves in bar 8. Loop it.'},
      {name:'Walk-up', bars:'1:m7 | 2:m7 | b3:maj7 | 4: | 1:m7 | 2:m7 | b7: | 1:m', note:'Every chord is the next step of the mode.'},
      {name:'Pedal tone', bars:'1:m7 | 4:/1 | 1:m7 | 4:/1 | b7:/1 | 4:/1 | 1:m7 | 1:m7', note:'The bass never leaves the tonic. Only the top of the chord moves.'},
      {name:'Push', bars:'b7: | 4: | 1:m | 1:m | b7: | 4: | 5:m7 | 1:m', note:'Starts away from home and arrives in bar 3.'}
    ],
    licks:[
      {name:'Stacked fourths', feel:'straight eighths', tab:'5.5 4.5 5.7 4.7 5.9 3.4 4.5 3.5 | 4.7 3.7 3.4 2.5 4.7~'},
      {name:'Circling the 6th', feel:'straight eighths', tab:'1.5 2.8 2.6 2.7 2.5 3.7 3.5 3.4 | 4.7 4.4 4.5 4.7 5.7 4.7~', note:'The ♭6 sits one fret under the natural 6th for a single eighth note, then resolves up.'},
      {name:'Sixths up the neck', feel:'let both strings ring', tab:'(3.5,1.5) (3.7,1.7) (3.9,1.8) (3.11,1.10) | (3.12,1.12) (3.11,1.10) (3.9,1.8)~'}
    ]},

  {id:'funk', name:'Funk', sub:'16th scratch',
    code:'fk', lickFeel:'sixteenths, short',
    voicingAny:'Three-note shapes on the top strings. Seventh chords throughout, with a 9th or 13th wherever the mode allows it.',
    patterns:[{name:'Single-note skank', steps:'4 6 7 6 4 5 6 7 | 4 6 7 5 4 7~'},{name:'Sliding fourths', steps:'(6,9) (5,8) (4,7) (5,8) | (6,9) (7,10) (6,9) (4,7)~'},{name:'Octave pops', steps:'0 7 0 7 6 7 4 7 | 0 7 0 7 2 3 4 7~'}],
    tempo:'4/4 · 92–108 bpm, sixteenth-note feel',
    count:16, pat:'D> X X U X X D> X X U> X X D> X U X',
    hand:'The strumming hand never stops moving in sixteenths. The fretting hand decides what sounds: squeeze for the chord, relax for the scratch.',
    voicing:'Three-note shapes on the top strings. Minor 7 or minor 9 for the i, a 9 or 13 for the IV.',
    sixth:'The ♭7 of the i chord drops one fret and becomes the 3rd of the IV chord. That note it lands on is the 6th of the key.',
    dress:{'1:m7':['m7','m9'], '4:9':['9','13','7']},
    progs:[
      {name:'The two-chord', bars:'1:m7 | 4:9 | 1:m7 | 4:9', note:'The Dorian vamp. Everything else here is a variation on it.'},
      {name:'Inner voice', bars:'1:m7 1:m6 | 1:m7 1:m6 | 1:m7 1:m6 | 4:9', note:'One chord for three bars. Only the top note moves, ♭7 down to 6.'},
      {name:'Parallel sevenths', bars:'1:m7 2:m7 | 1:m7 2:m7 | 1:m7 2:m7 | b3:maj7 2:m7', note:'Same shape, two frets up and back.'},
      {name:'Sus and release', bars:'1:m9 | 1:m9 | 4:7sus4 | 4:9', note:'Hold the suspension for the whole of bar 3.'},
      {name:'Turnaround', bars:'1:m7 | 4:9 | 1:m7 | 5:m7 4:9', note:'Bar 4 walks back down to the top.'}
    ],
    licks:[
      {name:'Guide-tone stab', feel:'sixteenths, short', tab:'(3.5,2.8) (3.5,2.8) (3.5,2.7) (3.5,2.7) | (3.5,2.8) (3.5,2.7) 4.7 4.5h 4.7~', note:'The top note falls from the ♭7 to the 6th while the ♭3 stays put.'},
      {name:'Single-note skank', feel:'sixteenths, palm-muted', tab:'5.7 4.5 4.7 4.5 5.7 4.4 4.5 4.7 | 5.7 4.5 4.7 5.9 5.7 4.7~'},
      {name:'Sliding fourths', feel:'sixteenths, clipped', tab:'(2.8,1.8) (2.7,1.7) (2.5,1.5) (2.7,1.7) | (2.8,1.8)/ (2.10,1.10) (2.8,1.8) (2.5,1.5)~'}
    ]},

  {id:'soul', name:'Soul', sub:'laid back',
    code:'sl', lickFeel:'slow, behind the beat',
    patterns:[{name:'Hammer and answer', steps:'6h 7 (9,11) 6h 7 (9,11) | 5 6h 7 (9,11)~'},{name:'Falling sixths', steps:'(10,15) (9,14) (8,13) (7,12) | (6,11) (7,12) (8,13)~'},{name:'Slow bend', steps:'9 10 11b 11 10 9 | 8h 9 7~'}],
    tempo:'4/4 · 68–92 bpm, laid back',
    count:8, pat:'. . D> . . U D> .',
    hand:'Short chord stabs on 2 and 4, a little behind the beat. Fill the gaps with double-stops, not more strums.',
    voicing:'Minor 9 and major 7 shapes on the middle strings. Leave the low E to the bass player.',
    sixth:'Root and natural 6th played together is the minor-6 sound. End a fill on that pair and let it hang.',
    dress:{'1:m7':['m7','m9'], '4:9':['9','13']},
    progs:[
      {name:'Sunday walk', bars:'1:m7 | 2:m7 | b3:maj7 | 2:m7', note:'Up the mode by step and back down.'},
      {name:'Velvet', bars:'1:m9 | 4:9 | b3:maj7 | 4:9', note:'The IV chord comes around twice a cycle.'},
      {name:'Lean back', bars:'1:m7 | 5:m7 | 4:9 | 4:9', note:'Two bars on the IV to stretch out.'},
      {name:'Call and answer', bars:'1:m7 4:9 | 1:m7 4:9 | b3:maj7 2:m7 | 1:m7', note:'Two beats per chord until the last bar.'},
      {name:'Gospel side', bars:'1:m7 | b7:maj7 | 2:m7 | 4:7sus4 4:9', note:'The suspension in bar 4 resolves on beat 3.'}
    ],
    licks:[
      {name:'Hammer and answer', feel:'slow, behind the beat', tab:'4.5h 4.7 (3.5,2.5) 4.5h 4.7 (3.5,2.5) | 4.4 4.5h 4.7 (3.5,2.5)~'},
      {name:'Sweet sixths', feel:'let both strings ring', tab:'(4.10,2.10) (4.9,2.8) (4.7,2.7) (4.5,2.5) | (4.4,2.3)/ (4.5,2.5) (4.7,2.7)~', note:'Ends on the root and natural 6th together.'},
      {name:'Slow bend to the 6th', feel:'slow, vocal', tab:'3.5 3.7 2.5b 2.5 3.7 3.5 | 3.4h 3.5 4.7~', note:'Bend the 5th up a whole step so it lands on the natural 6th.'}
    ]},

  {id:'jamband', name:'Jamband', sub:'long vamp',
    code:'jb', lickFeel:'straight eighths',
    patterns:[{name:'Top of the box', steps:'11 13 14 13 12 11 10 9 | 10 11 12 14~'},{name:'Falling threes', steps:'14 13 12 13 12 11 12 11 | 10 11 10 9 10 9 8 7~'},{name:'Climbing fours', steps:'7 8 9 10 8 9 10 11 | 9 10 11 12 13 12 14~'}],
    tempo:'4/4 · 100–126 bpm, open-ended',
    count:8, pat:'D . D U . U D U',
    hand:'One steady strum for as long as it takes. Start quiet and thin, add strings and volume as the jam climbs.',
    voicing:'Full open or barre chords early. Thin out to triads up the neck when the soloist peaks.',
    sixth:'Minor pentatonic with the 6th swapped in for the ♭7 at the top of a phrase. Sit on that note when the IV chord lands.',
    dress:{'1:m':['m','m7'], '4:':['','7'], '4:9':['9','7']},
    progs:[
      {name:'The long vamp', bars:'1:m7 | 1:m7 | 4:9 | 4:9', note:'Two bars each. Stay here as long as you like.'},
      {name:'Three-chord lift', bars:'1:m | b7: | 4: | 4:', note:'Steps down to the ♭VII, then opens up on the IV.'},
      {name:'Climber', bars:'1:m | b3: | 4: | 1:m', note:'Rises through ♭III to IV and drops home.'},
      {name:'Open road', bars:'1:m7 | 1:m7 | b7: 4: | 1:m7', note:'One quick change in bar 3, then back to the drone.'},
      {name:'Peak builder', bars:'1:m | 1:m | b3: | 4: | 1:m | 1:m | b7: | 4:', note:'Eight bars that end on the IV, so the loop keeps lifting.'}
    ],
    licks:[
      {name:'Pentatonic plus one', feel:'straight eighths', tab:'2.5 2.8 1.5 2.8 2.7 2.5 3.7 3.5 | 3.7 2.5 2.7 1.5~'},
      {name:'Falling threes', feel:'straight eighths', tab:'1.5 2.8 2.7 2.8 2.7 2.5 2.7 2.5 | 3.7 2.5 3.7 3.5 3.7 3.5 3.4 4.7~'},
      {name:'Peak phrase', feel:'sustain the last note', tab:'2.13 2.15 1.12 1.14 1.12 2.15 1.12 1.14 | 1.15 1.14 1.12 1.14~', note:'Ends by holding the natural 6th over the top.'}
    ]},

  {id:'jazz', name:'Jazz', sub:'modal comp',
    code:'jz', lickFeel:'swing eighths',
    voicingAny:'Rootless shells and stacked fourths. Put the note that names the mode on top of the voicing.',
    patterns:[{name:'Arpeggio from the third', steps:'9 11 13 15 14 12 11 10 | 8 9 7~'},{name:'Line in fourths', steps:'3 6 9 4 7 10 5 8 | 11 8 5 7~'},{name:'Up one arpeggio, down the next', steps:'7 9 11 13 12 10 8 6 | 7 9 11 13 14~'}],
    tempo:'4/4 swing · 120–168 bpm',
    count:8, pat:'D> . . U> . . . .',
    hand:'Comp, do not strum. Two short hits a bar (beat 1 and the and of 2), then get out of the way.',
    voicing:'Stacked fourths on strings 4, 3 and 2, or rootless shells. Slide the same shape up a step for the ii chord.',
    sixth:'The tonic chord is a minor 6/9 or minor 11, not a plain triad. The 6th is a chord tone here, not a passing note.',
    dress:{'1:m9':['m9','m69'], '4:13':['13','9'], '1:m7':['m7','m9']},
    progs:[
      {name:'Modal plateau', bars:'1:m11 | 1:m11 | 1:m11 | 1:m11 | b2:m11 | b2:m11 | 1:m11 | 1:m11', note:'Bars 5 and 6 slip the whole mode up a half step, then drop back. Everything in those two bars is outside on purpose.'},
      {name:'Unresolved two-five', bars:'1:m9 | 4:13 | 1:m9 | 4:13', note:'It looks like ii–V in the parent major key, but it never resolves. Treat the minor chord as home.'},
      {name:'Planing', bars:'1:m11 | 2:m7 | b3:maj7#11 | 2:m7', note:'Each chord is the mode stacked from a different step.'},
      {name:'Six-nine colours', bars:'1:m69 | 1:m69 | 4:9 | 4:9 | 1:m69 | 5:m7 | 4:13 | 1:m69', note:'The minor 6/9 and the IV9 are nearly the same notes over a different bass.'},
      {name:'Diatonic climb', bars:'1:m7 2:m7 | b3:maj7 4:7 | 5:m7 4:7 | 1:m7', note:'Two beats per chord, up five steps of the mode and back.'}
    ],
    licks:[
      {name:'♭III major 7 over the i', feel:'swing eighths', tab:'3.5 2.5 2.8 1.7 1.5 2.7 2.5 3.7 | 3.4 3.5 4.7~'},
      {name:'Line in fourths', feel:'swing eighths', tab:'5.5 4.5 3.5 5.7 4.7 3.7 4.4 3.4 | 2.5 3.4 4.4 4.7~'},
      {name:'Enclosure', feel:'swing eighths', tab:'2.5 2.8 2.7 2.5 3.8 3.7 3.4 3.5 | 4.7 4.4 4.5 4.6 4.7~', note:'Two chromatic passing tones: a ♭5 on the way down, and a leading tone into the last root.'}
    ]},

  {id:'gypsy', name:'Gypsy Jazz', sub:'la pompe',
    code:'gy', lickFeel:'swing eighths',
    voicingAny:'Three- and four-note shapes on the low strings. Sixth chords in place of major 7ths, and plain dominant 7ths.',
    patterns:[{name:'Triad and sixth, two octaves', steps:'0 2 4 5 7 9 11 12 | 14~'},{name:'Run down from the ninth', steps:'15 14 12 11 9 8 7 5 | 4 5 7~'},{name:'Rolling climb', steps:'7 8 9 8 9 10 9 10 | 11 10 11 12 14~'}],
    tempo:'4/4 swing · 160–220 bpm',
    count:8, pat:'D . D> U D . D> U',
    hand:'La pompe: full chord on 1 and 3, short choked chord on 2 and 4, with a quick upstroke just before each downbeat.',
    voicing:'Three- and four-note shapes on the low strings. The tonic is a minor 6. Major chords are 6 or 6/9. No minor 7 on the tonic.',
    sixth:'The minor-6 tonic chord is the mode: root, ♭3, 5 and natural 6. Arpeggiate it and you are already playing Dorian.',
    dress:{'4:7':['7','9'], 'b7:6':['6','69'], 'b3:6':['6','69']},
    progs:[
      {name:'Dorian pompe', bars:'1:m6 | 1:m6 | 4:9 | 4:9 | 1:m6 | 1:m6 | 4:9 | 1:m6', note:'The minor 6 and the IV9 share four notes. Only the bass moves.'},
      {name:'With the turn', bars:'1:m6 | 1:m6 | 4:7 | 4:7 | 1:m6 | 4:7 | 5:7 | 1:m6', note:'The V7 in bar 7 borrows a leading tone from harmonic minor. One bar outside, then home.'},
      {name:'Caravan road', bars:'1:m6 | 1:m6 | b7:6 | b7:6 | b3:6 | 4:7 | 1:m6 | 5:7', note:'The last bar is a V7 turnaround, outside the mode, to send you back to the top.'},
      {name:'Minor blues, Dorian dress', bars:'1:m6 | 1:m6 | 1:m6 | 1:m6 | 4:7 | 4:7 | 1:m6 | 1:m6 | 5:7 | 4:7 | 1:m6 | 5:7', note:'A 12-bar minor blues with the IV left major. That one change is what makes it Dorian.'},
      {name:'Stroll', bars:'1:m6 4:7 | 1:m6 4:7 | b3:6 4:7 | 1:m6', note:'Two beats per chord. Everything stays inside the mode.'}
    ],
    licks:[
      {name:'Minor-six arpeggio', feel:'swing eighths', tab:'6.5 6.8 5.7 4.4 4.7 3.5 2.5 2.7 | 1.5~'},
      {name:'Half-step approaches', feel:'swing eighths', tab:'6.4 6.5 6.7 6.8 5.6 5.7 4.3 4.4 | 4.6 4.7~', note:'Each chord tone of the minor 6 is approached from one fret below. Three of those approach notes are outside the mode.'},
      {name:'Six-nine run down', feel:'swing eighths', tab:'1.7 1.5 2.7 2.5 3.5 3.4 4.7 4.4 | 5.7 4.4 4.7~'}
    ]},

  {id:'rock', name:'Rock', sub:'straight 8ths',
    code:'rk', lickFeel:'straight eighths',
    voicingAny:'Power chords and open triads. Let the chord that carries the mode’s defining note ring longest.',
    patterns:[{name:'Low-string riff', steps:'0 0 2 0 3 0 5 4 | 0 0 2 0 4 5 6 7~'},{name:'Bend and answer', steps:'10b 11 14 13 12 11 10b 9 | 7 5h 6 7~'},{name:'Fourth stabs', steps:'(4,7) (4,7) (5,8) (4,7) | (6,9) (5,8) (4,7) (4,7)~'}],
    tempo:'4/4 · 100–132 bpm, straight eighths',
    count:8, pat:'D D D> D D D D> U',
    hand:'Palm-muted downstroke eighths, opening up on 2 and 4. Hit the changes hard and on the beat.',
    voicing:'Power chords and open triads. Let the major IV ring wide open against the minor tonic.',
    sixth:'Minor tonic to major IV is the sound. In a solo, bend the 5th up a whole step into the 6th.',
    dress:{'1:m':['m','m7']},
    progs:[
      {name:'Float', bars:'1:m | 4: | 1:m | 4:', note:'Minor tonic, major IV, nothing else.'},
      {name:'Riff rock', bars:'1:5 | b3:5 4:5 | 1:5 | b7:5 4:5', note:'Power chords. Bars 2 and 4 are two beats each.'},
      {name:'Four-chord anthem', bars:'1:m | b3: | b7: | 4:', note:'Ends on the IV, so it wants to go round again.'},
      {name:'Descent', bars:'1:m | 5:m | 4: | 4:', note:'Minor v, then two bars of the major IV.'},
      {name:'Storm', bars:'1:m | 1:m | 4: | 4: | 1:m | 1:m | b7: 4: | 1:m', note:'Slow harmonic rhythm with one quick change in bar 7.'}
    ],
    licks:[
      {name:'Low-string riff', feel:'straight eighths, palm-muted', tab:'6.5 6.5 6.8 6.5 5.5 6.5 5.9 5.7 | 6.5 6.5 6.8 6.5 5.7 4.4 4.5 4.7~'},
      {name:'Bend and answer', feel:'straight eighths', tab:'3.7b 2.5 1.5 2.8 2.7 2.5 3.7b 3.5 | 4.7 4.4h 4.5 4.7~'},
      {name:'Double-stop stabs', feel:'straight eighths', tab:'(3.5,2.5) (3.5,2.5) (3.7,2.7) (3.5,2.5) | (3.7,2.7) (3.5,2.5) (3.4,2.3) (3.5,2.5)~'}
    ]}
];

const pretty = s => s.replace(/#/g,'♯').replace(/b/g,'♭');
function keyParts(key){ const letter=key[0], acc=key.slice(1); return {letter, pc:(LETTER_PC[letter]+(acc==='#'?1:acc==='b'?-1:0)+12)%12}; }
function degSemis(deg){ const m=/^([b#]?)(\d)$/.exec(deg); return (MAJOR[m[2]-1]+(m[1]==='b'?-1:m[1]==='#'?1:0)+12)%12; }
function degNote(key, deg){
  const m=/^([b#]?)(\d)$/.exec(deg), num=+m[2], k=keyParts(key);
  const letter=LETTERS[(LETTERS.indexOf(k.letter)+num-1)%7];
  const semis=degSemis(deg), pc=(k.pc+semis)%12;
  let diff=(pc-LETTER_PC[letter]+12)%12; if(diff>6) diff-=12;
  /* strict = the theory spelling (E♯ in G♯ Dorian). name = the same, unless it is an awkward spelling
     of a note outside the mode, in which case null and the caller falls back to a plain name. */
  const strict=Math.abs(diff)<=1 ? letter+(diff===0?'':diff===1?'♯':'♭') : null;
  const name=(!strict||['F♭','C♭','E♯','B♯'].includes(strict)) ? null : strict;
  return {name, strict, pc, semis};
}
/* The twelve key names for a mode: for each pitch, the sharp or flat spelling that needs fewer accidentals
   (and never a double sharp or double flat). */
function keysFor(mode){
  return SHARP_KEYS.map((sharp,pc)=>{
    const score=k=>{ const n=mode.degrees.map(d=>degNote(k,d).strict); return n.includes(null)?99:n.filter(x=>x.length>1).length; };
    const flat=FLAT_KEYS[pc];
    return score(flat)<score(sharp)?flat:sharp;
  });
}
function modeInfo(key, mode){
  const k=keyParts(key), byPc={};
  mode.degrees.forEach(d=>{ const n=degNote(key,d); byPc[n.pc]={name:n.strict||FLAT_NAMES[n.pc], deg:pretty(d), semis:n.semis, role:d==='1'?'root':d===mode.char?'char':'tone'}; });
  return {rootPc:k.pc, byPc, semis:mode.degrees.map(degSemis), parent:mode.parentOffset?byPc[(k.pc+mode.parentOffset)%12].name:null};
}
function pcName(key, mi, pc){
  if(mi.byPc[pc]) return mi.byPc[pc].name;
  const n=degNote(key, CHROMA_DEG[(pc-mi.rootPc+12)%12]); return n.name||FLAT_NAMES[pc];
}
function parseTok(tok){ const [main,bass]=tok.split('/'); const i=main.indexOf(':'); return {deg:main.slice(0,i), q:main.slice(i+1), bass:bass||null}; }
function parseProg(str){ return str.split('|').map(b=>b.trim().split(/\s+/)); }
function roman(deg,q){
  const m=/^([b#]?)(\d)$/.exec(deg), Q=QUAL[q]; let r=['I','II','III','IV','V','VI','VII'][m[2]-1];
  if(Q.minor) r=r.toLowerCase();
  return (m[1]==='b'?'♭':m[1]==='#'?'♯':'')+r+Q.rn;
}
function chordInfo(key, mode, tok){
  const t=parseTok(tok), mi=modeInfo(key,mode), root=degNote(key,t.deg), Q=QUAL[t.q];
  const rootName=mi.byPc[root.pc] && mode.degrees.includes(t.deg) ? mi.byPc[root.pc].name : (root.name||FLAT_NAMES[root.pc]);
  const pcs=Q.iv.map(i=>(root.pc+i)%12);
  let name=rootName+Q.label, rn=roman(t.deg,t.q), bassName=null;
  if(t.bass){ const b=degNote(key,t.bass); if(!pcs.includes(b.pc)) pcs.push(b.pc); bassName=pcName(key,mi,b.pc); name+='/'+bassName; rn+='/'+pretty(t.bass); }
  const tones=pcs.map(pc=>({pc, name:pcName(key,mi,pc), inMode:!!mi.byPc[pc]}));
  return {tok, name, rn, tones, bassName, outside:tones.some(x=>!x.inMode)};
}
/* The kind of seventh chord a mode builds on one of its degrees: maj7, 7, m7 or m7b5. */
function baseType(mode, deg){
  const s=mode.degrees.map(degSemis), i=mode.degrees.indexOf(deg), at=n=>(s[(i+n)%7]-s[i]+12)%12;
  const third=at(2), fifth=at(4), seventh=at(6);
  return third===4 ? (seventh===11?'maj7':'7') : (fifth===6?'m7b5':'m7');
}
function fitsMode(mode, deg, q){ const s=mode.degrees.map(degSemis), r=degSemis(deg); return QUAL[q].iv.every(i=>s.includes((r+i)%12)); }
function progsFor(mode, style){ return mode.own ? style.progs : mode.progs.filter(p=>p.feels.split(' ').includes(style.code)); }
/* Turn a progression into explicit chords. A token with ":" is already explicit (Dorian's hand-written
   changes, varied through style.dress). A bare degree is coloured from the feel's palette. */
function dressProg(style, mode, bars, rnd){
  const pick={}, set=PALETTE[style.id][Math.floor(rnd()*PALETTE[style.id].length)];
  return bars.map(bar=>bar.map(tok=>{
    if(tok.includes(':')){
      const alts=mode.own&&style.dress&&style.dress[tok]; if(!alts) return tok;
      if(!(tok in pick)) pick[tok]=alts[Math.floor(rnd()*alts.length)];
      return parseTok(tok).deg+':'+pick[tok];
    }
    const [deg,bass]=tok.split('/');
    if(!(deg in pick)){
      const type=baseType(mode,deg), wanted=(deg==='1'&&mode.tonic&&mode.tonic[style.id])||set[type];
      const ok=wanted.filter(q=>fitsMode(mode,deg,q));
      pick[deg]=ok.length?ok[Math.floor(rnd()*ok.length)]:type;
    }
    return deg+':'+pick[deg]+(bass?'/'+bass:'');
  }));
}
/* Every colour a degree could get in this feel (used by the self-test). */
function dressOptions(style, mode, tok){
  if(tok.includes(':')) return [tok].concat(((mode.own&&style.dress||{})[tok]||[]).map(q=>parseTok(tok).deg+':'+q));
  const [deg,bass]=tok.split('/'), type=baseType(mode,deg), out=new Set();
  PALETTE[style.id].forEach(set=>{
    const wanted=(deg==='1'&&mode.tonic&&mode.tonic[style.id])||set[type], ok=wanted.filter(q=>fitsMode(mode,deg,q));
    (ok.length?ok:[type]).forEach(q=>out.add(deg+':'+q+(bass?'/'+bass:'')));
  });
  return [...out];
}

/* ---------- licks ---------- */
function parseLick(tab){
  return tab.trim().split(/\s+/).map(tok=>{
    if(tok==='|') return {bar:true};
    const m=/^\(?([^)]+)\)?([hpb\/~]?)$/.exec(tok);
    return {notes:m[1].split(',').map(n=>{ const x=/^(\d)\.(\d+)([hpb\/~]?)$/.exec(n); return {s:+x[1], f:+x[2], t:x[3]}; }), t:m[2]};
  });
}
/* Scale steps to string and fret, written for A (root on string 6, fret 5), inside one hand position. */
function stepPitch(n, semis){ return 12*Math.floor(n/7)+semis[((n%7)+7)%7]; }
function stepSF(p){ return p<=3?[6,p+5]:p<=8?[5,p]:p<=13?[4,p-5]:p<=18?[3,p-10]:p<=22?[2,p-14]:[1,p-19]; }
function parseSteps(str, mode){
  const semis=mode.degrees.map(degSemis), ev=[];
  const one=txt=>{
    const m=/^(\d+)([<>]?)([hb\/~]?)$/.exec(txt), n=+m[1], p=stepPitch(n,semis)+(m[2]==='<'?-1:m[2]==='>'?1:0), sf=stepSF(p);
    return {s:sf[0], f:sf[1], t:m[3], p, bend:m[3]==='b'?stepPitch(n+1,semis)-stepPitch(n,semis):0};
  };
  str.trim().split(/\s+/).forEach(tok=>{
    if(tok==='|'){ ev.push({bar:true}); return; }
    const g=/^\((.+)\)([~]?)$/.exec(tok);
    if(!g){ ev.push({notes:[one(tok)], t:''}); return; }
    const notes=g[1].split(',').map(one).sort((a,b)=>a.p-b.p);
    for(let i=notes.length-2;i>=0;i--) if(notes[i].s===notes[i+1].s){ notes[i].f+=notes[i].s===2?4:5; notes[i].s+=1; }
    ev.push({notes, t:g[2]});
  });
  /* a hammer-on or slide only makes sense onto the same string; going down it becomes a pull-off */
  ev.forEach((e,i)=>{
    if(e.bar||e.notes.length!==1) return;
    const n=e.notes[0], nx=ev[i+1];
    if(n.t!=='h'&&n.t!=='/') return;
    const same=nx&&!nx.bar&&nx.notes.length===1&&nx.notes[0].s===n.s&&nx.notes[0].f!==n.f;
    if(!same) n.t=''; else if(n.t==='h'&&nx.notes[0].f<n.f) n.t='p';
  });
  return ev;
}
function lickShift(events, keyPc){
  const frets=events.filter(e=>!e.bar).flatMap(e=>e.notes.map(n=>n.f)), lo=Math.min(...frets), hi=Math.max(...frets);
  const base=(keyPc-9+12)%12;
  if(lo+base>=0 && hi+base<=15) return base;
  if(lo+base-12>=0) return base-12;
  return base;
}
function renderTab(events, shift){
  const segs=[[]]; events.forEach(e=>{ if(e.bar) segs.push([]); else segs[segs.length-1].push(e); });
  const names=['e','B','G','D','A','E'];
  return segs.map((seg,si)=>{
    const lines=names.map(n=>(si===0?n:' ')+'|-');
    seg.forEach(e=>{
      const cell={}; e.notes.forEach(n=>{ cell[n.s]=String(n.f+shift)+(n.t||e.t||''); });
      const w=Math.max(...Object.values(cell).map(x=>x.length));
      const link=/[hp\/]$/.test(Object.values(cell)[0]);
      for(let s=1;s<=6;s++) lines[s-1]+=(cell[s]||'').padEnd(w,'-')+(link?'':'-');
    });
    return lines.map(l=>l+(si===segs.length-1?'|':'')).join('\n');
  });
}
/* Every pitch a lick sounds, as semitones above the root (licks are written in A). A bend also sounds its target. */
function lickPitches(events){
  const out=[];
  events.filter(e=>!e.bar).forEach(e=>e.notes.forEach(n=>{
    const rel=((TUNING[n.s]+n.f-45)%12+12)%12; out.push(rel);
    if((n.t||e.t)==='b') out.push((rel+(n.bend||2))%12);
  }));
  return out;
}
function lickOutside(events, modeSemis){
  const out=new Set();
  lickPitches(events).forEach(rel=>{ if(!modeSemis.includes(rel)) out.add(CHROMA_DEG[rel]); });
  return [...out];
}
/* All licks available for a mode and feel, each with its tab events. sig = built on the mode's own note. */
function allLicks(mode, style){
  if(mode.own) return style.licks.map(l=>({name:l.name, feel:l.feel, note:l.note||'', ev:parseLick(l.tab), sig:true}));
  const semis=mode.degrees.map(degSemis);
  const make=(l,sig)=>{ const ev=parseSteps(l.steps,mode), out=lickOutside(ev,semis);
    return {name:l.name, feel:style.lickFeel, ev, sig, note:out.length?'Outside the mode on purpose: '+out.map(pretty).join(', ')+'.':''}; };
  return mode.licks.map(l=>make(l,true)).concat(style.patterns.map(l=>make(l,false)));
}
function pickLicks(mode, style, rnd){
  const mix=a=>{ a=a.slice(); for(let i=a.length-1;i>0;i--){ const j=Math.floor(rnd()*(i+1)); [a[i],a[j]]=[a[j],a[i]]; } return a; };
  const all=allLicks(mode,style);
  if(mode.own) return mix(all).slice(0,3);
  return [mix(all.filter(l=>l.sig))[0]].concat(mix(all.filter(l=>!l.sig)).slice(0,2));
}

/* ---------- capo ---------- */
function capoInfo(keyPc, mode){
  const shapes=mode.minor ? [{pc:9,name:'A-minor'},{pc:4,name:'E-minor'},{pc:2,name:'D-minor'}]
                          : [{pc:7,name:'G'},{pc:0,name:'C'},{pc:2,name:'D'},{pc:9,name:'A'},{pc:4,name:'E'}];
  let best=null; shapes.forEach(s=>{ const c=(keyPc-s.pc+12)%12; if(!best||c<best.c) best={c,name:s.name,pc:s.pc}; });
  return best;
}
function capoTip(keyPc, mode){
  const best=capoInfo(keyPc,mode);
  return best.c===0 ? 'No capo. Play open '+best.name+' shapes.' : 'Capo '+best.c+' and play '+best.name+' shapes.';
}

/* ---------- chord shapes ----------
   Frets are listed low E to high e. x = muted.
   OPEN_SRC: open-position chords by name. SHAPE_SRC: movable shapes as offsets from the root's fret on the
   reference string (6 or 5; the root itself may be left out on the top-string funk shapes). */
const OPEN_SRC = {
  'A:':'x02220','A:m':'x02210','A:7':'x02020','A:m7':'x02010','A:maj7':'x02120','A:add9':'x02420','A:5':'x022xx','A:m6':'x02212','A:7sus4':'x02030','A:6':'x02222',
  'B:7':'x21202','B:m7':'x20202',
  'C:':'x32010','C:7':'x32310','C:maj7':'x32000','C:add9':'x32030','C:6':'x32210',
  'D:':'xx0232','D:m':'xx0231','D:7':'xx0212','D:m7':'xx0211','D:maj7':'xx0222','D:add9':'x54230','D:5':'xx023x','D:7sus4':'xx0213','D:6':'xx0202','D:m6':'xx0201',
  'E:':'022100','E:m':'022000','E:7':'020100','E:m7':'022030','E:maj7':'021100','E:5':'022xxx','E:m6':'022020','E:7sus4':'020200',
  'F:maj7':'xx3210',
  'G:':'320003','G:7':'320001','G:maj7':'320002','G:add9':'320203','G:6':'320000',
  'D:/A':'x00232','G:/A':'x00003','A:/E':'002220','D:/E':'000232','G:/D':'xx0003','C:/D':'xx0010'
};
const OPEN = {};
Object.keys(OPEN_SRC).forEach(k=>{
  const m=/^([A-G][#b]?):([^\/]*)(?:\/([A-G][#b]?))?$/.exec(k);
  OPEN[keyParts(m[1]).pc+':'+m[2]+(m[3]?'/'+keyParts(m[3]).pc:'')]=OPEN_SRC[k].split('').map(c=>c==='x'?null:+c);
});
const SHAPE_SRC = {
  barre:{
    '':['6|0 2 2 1 0 0','5|x 0 2 2 2 0'], 'm':['6|0 2 2 0 0 0','5|x 0 2 2 1 0'], '5':['6|0 2 2 x x x','5|x 0 2 2 x x'],
    'dim':['5|x 0 1 2 1 x','6|0 1 2 0 x x'],
    '7':['6|0 2 0 1 0 0','5|x 0 2 0 2 0'], 'm7':['6|0 2 0 0 0 0','5|x 0 2 0 1 0'], 'maj7':['6|0 x 1 1 0 x','5|x 0 2 1 2 0'],
    'add9':['5|x 0 2 4 2 0','6|0 2 4 1 0 0'], '7sus4':['6|0 2 0 2 0 0','5|x 0 2 0 3 0'], '6':['5|x 0 2 2 2 2','6|0 x -1 1 0 x'],
    'm6':['6|0 x -1 0 0 x','5|x 0 2 2 1 2'], 'm7b5':['5|x 0 1 0 1 x','6|0 x 0 0 -1 x']
  },
  jazz:{
    'm7':['6|0 x 0 0 0 x','5|x 0 2 0 1 x'], '7':['6|0 x 0 1 0 x','5|x 0 -1 0 -2 x'], '9':['5|x 0 -1 0 0 x','6|0 -1 0 -1 x x'],
    '13':['6|0 x 0 1 2 x','5|x 0 -1 0 0 2'], 'maj7':['6|0 x 1 1 0 x','5|x 0 2 1 2 x'], 'maj7#11':['5|x 0 1 1 2 x','6|0 x 1 1 -1 x'],
    'm9':['6|0 x 0 0 0 2','5|x 0 -2 0 0 x'], 'm11':['5|x 0 0 0 1 0','6|0 x 0 0 -2 x'], 'm69':['6|0 x -1 0 0 2','5|x 0 -2 -1 0 x'],
    'm6':['6|0 x -1 0 0 x','5|x 0 -2 -1 -2 x'], '6':['6|0 x -1 1 0 x','5|x 0 -1 -1 -2 x'], '69':['6|0 -1 -1 -1 0 0','5|x 0 -1 -1 0 0'],
    '7sus4':['6|0 x 0 2 0 x','5|x 0 2 0 3 x'], 'susb9':['6|0 x 0 2 0 1','5|x 0 0 0 -1 x'], 'm7b5':['5|x 0 1 0 1 x','6|0 x 0 0 -1 x']
  },
  top:{
    'm7':['6|x x 0 0 0 0','5|x x 2 2 1 3'], 'm9':['6|x x 0 0 0 2','5|x x -2 0 0 0'], 'm6':['6|x x -1 0 0 0','5|x x 2 2 1 2'],
    '7':['5|x x -1 0 -2 0','6|x x 0 1 0 x'], '9':['5|x x -1 0 0 0','6|x x 0 1 0 2'], '13':['5|x x -1 0 0 2','6|x x 0 1 2 x'],
    '7sus4':['5|x x 0 0 -2 0','6|x x 0 2 0 x'], 'maj7':['5|x x 2 2 2 4','6|x x 1 1 0 x'], 'm7b5':['6|x x 0 0 -1 0','5|x x 1 0 1 -1']
  }
};
const SHAPES = {};
Object.keys(SHAPE_SRC).forEach(f=>{ SHAPES[f]={}; Object.keys(SHAPE_SRC[f]).forEach(q=>{
  SHAPES[f][q]=SHAPE_SRC[f][q].map(s=>{ const [ref,o]=s.split('|'); return [+ref, o.split(' ').map(x=>x==='x'?null:+x)]; }); }); });
const FAMILIES = {
  bluegrass:['open','barre'], newgrass:['open','barre','jazz'], funk:['top','jazz','barre'], soul:['top','jazz','barre'],
  jamband:['open','barre','jazz'], jazz:['jazz','barre'], gypsy:['jazz','barre'], rock:['open','barre','jazz']
};
/* One playable shape for a chord in this feel. With a capo feel the frets are counted from the capo.
   anchor = fret position to stay close to (so the chords of one progression sit near each other). */
function chordVoicing(style, mode, key, tok, anchor){
  const t=parseTok(tok), keyPc=keyParts(key).pc, capo=style.capo?capoInfo(keyPc,mode).c:0;
  const rootPc=(degNote(key,t.deg).pc-capo+12)%12, bassPc=t.bass?(degNote(key,t.bass).pc-capo+12)%12:null;
  let shapeName='';
  if(capo){ const sk=SHARP_KEYS[(keyPc-capo+12)%12], smi=modeInfo(sk,mode); shapeName=pcName(sk,smi,rootPc)+QUAL[t.q].label+(bassPc!=null?'/'+pcName(sk,smi,bassPc):''); }
  for(const fam of FAMILIES[style.id]){
    if(fam==='open'){
      const hit=OPEN[rootPc+':'+t.q+(bassPc!=null?'/'+bassPc:'')];
      if(hit) return {frets:hit, capo, shapeName, low:0, fam};
      continue;
    }
    const list=SHAPES[fam][t.q]; if(!list) continue;
    let best=null;
    list.forEach(([ref,offs],idx)=>{
      const r0=(rootPc-OPEN_PC[6-ref]+12)%12;
      [r0,r0+12].forEach(r=>{
        const frets=offs.map(o=>o==null?null:o+r), pl=frets.filter(f=>f!=null), lo=Math.min(...pl), hi=Math.max(...pl);
        if(lo<0 || hi>14 || (capo && hi>11)) return;
        const score = fam==='barre' ? (anchor==null?lo:Math.abs(lo-anchor))+idx*0.5
          : (anchor==null?Math.abs(lo-5)+idx:Math.abs(lo-anchor))+(lo===0?20:0);
        if(!best||score<best.score) best={frets,score,low:lo};
      });
    });
    if(best) return {frets:best.frets, capo, shapeName, low:best.low, fam};
  }
  return null;
}
/* Shapes for each different chord in a progression, in order of first appearance. */
function progVoicings(style, mode, key, bars){
  const seen=new Set(), out=[]; let anchor=null;
  bars.forEach(bar=>bar.forEach(tok=>{
    if(seen.has(tok)) return; seen.add(tok);
    const v=chordVoicing(style,mode,key,tok,anchor);
    if(v && anchor==null && v.fam!=='open') anchor=v.low;
    out.push({tok, v});
  }));
  return out;
}
/* The one moveable shape from "The Seven Modes": the parent major scale in a single four-fret position
   (fingering 2-4, 1-2-4, 1-3-4, 1-3-4, 2-4, 1-2 from low E to high e). Every mode is this same shape with a
   different note called home. p = fret of the parent major root on the low E string. */
function masterShape(keyPc, mode){
  const parentPc=(keyPc+mode.parentOffset)%12; let p=(parentPc-4+12)%12; if(p<1) p+=12;
  return {parentPc, lo:p-1, hi:p+2, frets:{6:[p-1,p,p+2], 5:[p-1,p,p+2], 4:[p-1,p+1,p+2], 3:[p-1,p+1,p+2], 2:[p,p+2], 1:[p-1,p]}};
}

function diagramSVG(v, mi){
  const fr=v.frets, fretted=fr.filter(f=>f>0), max=fretted.length?Math.max(...fretted):1, min=fretted.length?Math.min(...fretted):1;
  const base=(max<=5&&(min<=2||fr.includes(0)))?1:min, rows=Math.max(5,max-base+1), L=16, T=26, SW=12.8, RH=17, W=116, H=T+rows*RH+6, sx=i=>L+i*SW;
  let o=`<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" aria-hidden="true">`;
  for(let r=0;r<=rows;r++) o+=`<line class="cd-line" x1="${L}" x2="${sx(5)}" y1="${T+r*RH}" y2="${T+r*RH}"/>`;
  for(let i=0;i<6;i++) o+=`<line class="cd-line" x1="${sx(i)}" x2="${sx(i)}" y1="${T}" y2="${T+rows*RH}"/>`;
  if(base===1) o+=`<rect class="cd-nut" x="${L-1}" y="${T-4.5}" width="${5*SW+2}" height="5"/>`;
  else o+=`<text class="cd-pos" x="${sx(5)+11}" y="${T+RH/2+3.5}">${base}fr</text>`;
  fr.forEach((f,i)=>{
    const x=sx(i);
    if(f==null){ o+=`<text class="cd-x" x="${x}" y="${T-8}">×</text>`; return; }
    const t=mi.byPc[(OPEN_PC[i]+f+v.capo)%12], cls=t?t.role:'out';
    o+= f===0 ? `<circle class="cd-open ${cls}" cx="${x}" cy="${T-11.5}" r="4"/>` : `<circle class="cd-dot ${cls}" cx="${x}" cy="${T+(f-base+0.5)*RH}" r="5.6"/>`;
  });
  return o+'</svg>';
}
function fretText(v){ return v.frets.map(f=>f==null?'x':f).join(v.frets.some(f=>f>9)?' ':''); }

