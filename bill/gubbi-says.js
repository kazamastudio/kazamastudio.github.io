/* Two things Gubbi says about a bill. She reads it first.
   TOASTS  the cheers that comes and goes on the screen once it has printed
   ROASTS  the one-liner printed on the bill
   Each rule: [name, how good a fit it is, what has to be true, what she says].
   Several can fit; the best one she hasn't used lately wins.
     q('chai')   how many of that key are on the bill (0 if it isn't there)
     own         the lines people wrote themselves                              */
const num=n=>n.toLocaleString('en-IN');
const HEAVY=/\b(died|death|dead|passed away|funeral|grief|grieving|cancer|hospital|surgery|miscarriage|divorce|depress\w*|lost (my|a|our) (mum|mom|dad|father|mother|brother|sister|friend|baby|dog|cat|grand\w+|nani|dadi|nana|dada))\b/i;
const URGENT=/\b(suicid\w*|kill myself|end my life|self.?harm\w*|want to die)\b/i;
// "cheers, meera." is the first line, this is the second. Under 45 letters, it is only up for a moment
const TOASTS=[
 ['swap',9,c=>c.q('heartbreak')&&c.q('a new friend'),()=>'to who left, and who turned up.'],
 ['bothbrave',10,c=>c.q('crying')&&c.q('therapy'),()=>'to crying, and to getting help.'],
 ['door',9,c=>c.q('leaving a job')&&c.q('job interviews'),()=>'to the next door.'],
 ['soft',8,c=>c.q('naps')&&c.q('sunsets'),()=>'to naps, sunsets and not much else.'],
 ['home',8,c=>c.q('moving house')&&c.q('plants'),()=>'to new walls and old plants.'],
 ['lovebrave',9,c=>c.q('falling in love')&&c.q('a brave thing'),()=>'to love, and the nerve it took.'],
 ['chai',7,c=>c.q('chai')>1,c=>`to ${num(c.q('chai'))} cups of chai.`],
 ['mum',7,c=>c.q('calls to mum'),()=>'to mum, who always picks up.'],
 ['miss',10,c=>c.q('missing someone'),()=>'to the one you’re missing.'],
 ['brave',8,c=>c.q('a brave thing'),()=>'to the brave thing you did.'],
 ['love',8,c=>c.q('falling in love'),()=>'to falling, and still falling.'],
 ['friend',7,c=>c.q('a new friend'),()=>'to the new friend. keep them.'],
 ['heart',7,c=>c.q('heartbreak'),()=>'to hearts that mend.'],
 ['tears',7,c=>c.q('crying'),()=>'to a good cry and a glass of water.'],
 ['help',7,c=>c.q('therapy'),()=>'to asking for help.'],
 ['days',8,c=>c.q('good days')>1,c=>`to ${num(c.q('good days'))} really good days.`],
 ['dogs',7,c=>c.q('dogs')>1,c=>`to all ${num(c.q('dogs'))} dogs.`],
 ['monday',6,c=>c.q('“i’ll start monday”'),()=>'to monday. the next one, for sure.'],
 ['goa',6,c=>c.q('goa plans'),()=>'to goa, some day.'],
 ['quit',7,c=>c.q('leaving a job'),()=>'to leaving at the right time.'],
 ['hire',7,c=>c.q('job interviews'),()=>'to whoever is lucky enough to hire you.'],
 ['exam',6,c=>c.q('exams'),()=>'to never opening that book again.'],
 ['plants',6,c=>c.q('plants'),()=>'to the one plant that made it.'],
 ['weddings',6,c=>c.q('weddings'),()=>'to every plate at every wedding.'],
 ['maggi',6,c=>c.q('maggi'),()=>'to maggi, for being there.'],
 ['cook',6,c=>c.q('cooking'),()=>'to the two meals that worked.'],
 ['sun',7,c=>c.q('sunsets'),()=>'to stopping for the sunset.'],
 ['nap',6,c=>c.q('naps'),()=>'to every single nap.'],
 ['box',6,c=>c.q('moving house'),()=>'to box 4, wherever it is.'],
 ['road',6,c=>c.q('traffic'),()=>'to getting there in the end.'],
 ['books',5,c=>c.q('books'),()=>'to the books. they can wait.'],
 ['own',8.5,c=>c.own.length==1&&[...c.own[0]].length<24,c=>`to “${c.own[0]}”.`],
 ['owns',8,c=>c.own.length>1,()=>'to the lines you wrote yourself.'],
 ['single',8,c=>c.size==1,()=>'to keeping it simple.'],
 ['long',7,c=>c.size>=12,()=>'to all of it. what a year.'],
 ['rough',7.5,c=>c.mood<=-3,()=>'to getting through it.'],
 ['bright',7.5,c=>c.mood>=3,()=>'to one more like this.'],
 ['mixed',5,c=>c.up&&c.down,()=>'to the good bits and the other bits.'],
 ['owl',7,c=>c.hour<5,()=>'to going to bed now.'],
 ['xmas',7,c=>c.month==12&&(c.date==24||c.date==25),()=>'to a merry christmas.'],
 ['lastday',9,c=>c.month==12&&c.date==31,()=>'to the last few hours of it.'],
 ['new',8,c=>c.month==1,()=>'to starting again at zero.'],
 ['made',3,()=>1,()=>'to making it to the counter.'],
 ['you',3,()=>1,()=>'to you, mostly.'],
 ['next',3,()=>1,()=>'to whatever comes next.'],
];
const HELLOS=['cheers','cheers','three cheers','raise a chai','clink clink','well done'];
const GENTLE=[['g1','to carrying it this far.'],['g2','to them, and to you.'],['g3','one day at a time.']];
const heavy=bill=>bill.some(b=>!b.k&&HEAVY.test(b.line)),urgent=bill=>bill.some(b=>!b.k&&URGENT.test(b.line));
function readBill(bill,name){const now=new Date(),h=now.getHours();
  return{own:bill.filter(b=>!b.k).map(b=>b.line),size:bill.length,q:k=>(bill.find(b=>b.k==k)||{n:0}).n,max:Math.max(...bill.map(b=>b.n)),same:bill.every(b=>b.k&&ITEMS.some(i=>i.key==b.k&&i.n==b.n)),
    mood:bill.reduce((a,b)=>a+(b.mood||0),0),up:bill.some(b=>b.mood>0),down:bill.some(b=>b.mood<0),hour:h,date:now.getDate(),month:now.getMonth()+1,left:31-now.getDate(),clock:`${h%12||12} ${h<12?'am':'pm'}`}}
function pick(pool,c,memory){
  let said=[];try{said=JSON.parse(localStorage.getItem(memory))||[]}catch(e){}if(!Array.isArray(said))said=[];
  const score=([id,w])=>{const i=said.lastIndexOf(id);return w+Math.random()*2-(i<0?0:20-(said.length-1-i)*.5)}; // said lately? go to the back
  const best=pool.map(r=>[score(r),r]).sort((a,b)=>b[0]-a[0])[0][1];
  try{localStorage.setItem(memory,JSON.stringify([...said,best[0]].slice(-30)))}catch(e){}
  return best[2](c)}
const fits=(rules,c)=>rules.filter(r=>r[2](c)).map(([id,w,,f])=>[id,w,f]);
// returns the two lines of the toast. A line about self-harm gets a real message, and it stays on the screen
const urgentWords='please tell someone you trust how you feel, today. you matter more than any bill.';
function gubbiToasts(bill,name){const c=readBill(bill,name),to=s=>name&&kind!='trip'&&kind!='work'?`${s}, ${name}.`:s+'.';
  if(heavy(bill))return[to('go gently'),pick(GENTLE.map(([id,s])=>[id,5,()=>s]),c,'said')];
  const S=SAYS[kind];if(S)return[S.hello(pick(S.hellos.map(h=>[h,5,()=>h]),c,'hellos'),name),pick(fits([...S.toasts,...COMMON],c),c,'said')];
  return[to(pick(HELLOS.map(h=>[h,5,()=>h]),c,'hellos')),pick(fits(TOASTS,c),c,'said')]}
function gubbiRoasts(bill){const c=readBill(bill,''),S=SAYS[kind];return pick(heavy(bill)||urgent(bill)?NOJOKES:fits(S?S.roasts:ROASTS,c),c,'roasts')}
// a verdict for a line someone wrote, until they write a better one
const VERDICTS=[[HEAVY,'WITH LOVE'],[URGENT,''],[/\b(cat|dog|kitten|puppy|pup)s?\b/i,'BEST DECISION'],[/\b(learn\w*|taught|course|class)\b/i,'LOOK AT YOU'],[/\b(mov(ed|ing)|new (city|house|flat|country))\b/i,'BRAVE'],[/\b(love|crush|date|dating|married|engaged)\b/i,'AWW'],
 [/\b(run|ran|marathon|km|swim|swam|hike|trek|yoga)\b/i,'SHOW OFF'],[/\b(baby|born|son|daughter|niece|nephew)\b/i,'HELLO, SMALL ONE'],[/\b(trip|travel\w*|flight|beach|mountain\w*|train)\b/i,'SEND PHOTOS'],[/\b(boss|office|meeting\w*|deadline\w*|work)\b/i,'COULD BE A MAIL'],
 [/\b(bought|shopping|shoes|phone|spent)\b/i,'NEEDED IT'],[/\b(fail\w*|reject\w*|lost|broke|missed|quit)\b/i,'THEIR LOSS'],[/\b(biryani|pizza|dosa|cake|momos?|coffee|ate|cook\w*|dal)\b/i,'SAVE ME SOME'],[/\b(sang|song|guitar|paint\w*|drew|draw|wrote|book|film)\b/i,'ENCORE']];
const SPARE=['NOTED','RESPECT','WOW, OK','GOOD FOR YOU','SAY NO MORE','NO REGRETS','GO ON','ICONIC'];
const verdict=line=>{const r=VERDICTS.find(v=>v[0].test(line));const s=(SAYS[kind]||{}).spare||SPARE;return r?r[1]:s[[...line].reduce((a,ch)=>a+ch.codePointAt(0),0)%s.length]};

/* ---------- the roast, printed on the bill ----------
   Short and cheeky, never mean. Under 64 letters. Same shape as the rules above. */
const ROASTS=[
 // she noticed two things
 ['fight',9,c=>c.q('gym')&&c.q('maggi'),()=>'the gym and the maggi had a fight. maggi won.'],
 ['cause',9,c=>c.q('chai')&&c.q('3 am thoughts'),()=>'cause: chai. effect: 3 am.'],
 ['shower',9,c=>c.q('“on my way”')&&c.q('traffic'),()=>'“stuck in traffic”, said the person in the shower.'],
 ['commit',9,c=>c.q('goa plans')&&c.q('“let’s meet soon”'),()=>'your plans have commitment issues.'],
 ['sawyou',9,c=>c.q('books')&&c.q('“last episode”'),()=>'the books saw you pick the tv.'],
 ['nap',9,c=>c.q('“i’ll start monday”')&&c.q('naps'),()=>'monday plan: nap. tuesday plan: see monday.'],
 ['paneer2',9,c=>c.q('weddings')&&c.q('gym'),()=>'one side of you is gym. the other is wedding buffet.'],
 ['broke',9,c=>c.q('2 am orders')&&c.q('leaving a job'),()=>'quit the job, kept the 2 am shopping. bold.'],
 ['warm',9,c=>c.q('“per my last mail”')&&c.q('leaving a job'),()=>'as per your last mail, it really was the last mail.'],
 ['wet',9,c=>c.q('lost umbrellas')&&c.q('plants'),()=>'you got watered more than the plants did.'],
 // the numbers
 ['blood',7,c=>c.q('chai')>=200,()=>'blood group: chai positive.'],
 ['zero',7,c=>c.q('“i’ll start monday”')>1,c=>`${num(c.q('“i’ll start monday”'))} mondays started. 0 finished.`],
 ['five',7,c=>c.q('“on my way”'),()=>'your “5 minutes” needs its own clock.'],
 ['evidence',7,c=>c.q('screenshots')>=50,()=>'that’s not a gallery. that’s evidence.'],
 ['eat',7,c=>c.q('calls to mum')>1,c=>`${num(Math.round(c.q('calls to mum')*.9))} of those calls were “did you eat?”`],
 ['still',7,c=>c.q('“last episode”'),()=>'the tv asked if you’re still there. are you?'],
 ['rent',7,c=>c.q('traffic')>=24,()=>'you live in that car. pay it rent.'],
 ['owners',7,c=>c.q('dogs'),()=>'you remember every dog and not one owner.'],
 ['lazy',8,c=>c.size>=5&&c.same,()=>'you didn’t change a single number. noted.'],
 ['big',8,c=>c.max>=9999,c=>`${num(c.max)}? be serious.`],
 // one thing
 ['gym',7,c=>c.q('gym'),()=>'the gym misses your money. only your money.'],
 ['goa',7,c=>c.q('goa plans'),()=>'the goa group chat needs a funeral.'],
 ['nine',7,c=>c.q('3 am thoughts'),()=>'3 am you should meet 9 am you.'],
 ['exams',7,c=>c.q('exams'),()=>'syllabus: seen, from far away.'],
 ['weak',7,c=>c.q('job interviews'),()=>'strengths: patience. weakness: 9 am.'],
 ['pyjamas',7,c=>c.q('2 am orders'),()=>'your delivery guy knows all your pyjamas.'],
 ['support',7,c=>c.q('plants'),()=>'the plants have started a support group.'],
 ['uncle',7,c=>c.q('“beta, shaadi?”'),()=>'next time say “after you, uncle”.'],
 ['paneer',7,c=>c.q('weddings'),()=>'came for the couple. stayed for the paneer.'],
 ['decor',7,c=>c.q('books'),()=>'that’s not reading. that’s interior design.'],
 ['two',7,c=>c.q('maggi'),()=>'it was never 2 minutes.'],
 ['regards',7,c=>c.q('“per my last mail”'),()=>'those “warm regards” were ice cold.'],
 ['exit',7,c=>c.q('leaving a job'),()=>'exit interview: 9/10, would leave again.'],
 ['soon',7,c=>c.q('“let’s meet soon”'),()=>'“soon” is doing a lot of work here.'],
 ['rehearse',7,c=>c.q('naps'),()=>'that’s not a nap. that’s a second night.'],
 ['roses',7,c=>c.q('family forwards'),()=>'your phone is 40% roses by now.'],
 ['box',7,c=>c.q('moving house'),()=>'box 4 has your charger. and your scissors.'],
 ['smoke',7,c=>c.q('cooking'),()=>'the smoke alarm is not a timer.'],
 ['typing',7,c=>c.q('falling in love'),()=>'typed “haha” and stared at it for an hour.'],
 ['dry',7,c=>c.q('lost umbrellas'),()=>'somewhere, some strangers are very dry.'],
 ['sun',7,c=>c.q('sunsets'),()=>'it’s one sun. you have 400 photos of it.'],
 ['phone',7,c=>c.q('a brave thing'),()=>'brave, but still won’t pick up unknown numbers.'],
 ['scare',7,c=>c.q('a new friend'),()=>'one new friend. try not to scare them.'],
 ['password',6,c=>c.q('heartbreak'),()=>'their loss. also their movie password.'],
 ['happy',6,c=>c.q('good days'),()=>'suspiciously happy. gubbi is looking into it.'],
 // the bill itself
 ['typed',7,c=>c.own.length,()=>'you typed that one yourself. in public.'],
 ['waste',9,c=>c.size==1,()=>'one item. gubbi switched the printer on for this.'],
 ['postcode',8,c=>c.size>=12,()=>'this bill needs its own postcode.'],
 ['sponsor',7,c=>c.mood>=3,()=>'way too happy. is this sponsored?'],
 ['manager',6,c=>c.mood<=-3,()=>'2026 would like to see its manager.'],
 ['wait',7,c=>c.hour<5,c=>`it’s ${c.clock}. this could have waited.`],
 ['hr',4,()=>1,()=>'do not show this to hr.'],
 ['legal',4,()=>1,()=>'legally, this counts as a personality.'],
 ['minute',4,()=>1,()=>'the printer needs a minute after that.'],
 ['tenten',4,()=>1,()=>'10/10 story. 4/10 decisions.'],
 ['closure',4,()=>1,()=>'we don’t give cash back. or closure.'],
 ['terms',4,()=>1,()=>'you agreed to the terms. you never read them.'],
];
const NOJOKES=[['nj1',5,()=>'no jokes on this one. just a small bird, sitting with you.'],['nj2',5,()=>'this one is on the house.'],['nj3',5,()=>'gubbi has put her pencil down for this.']];

/* ---------- the other kinds of bill ----------
   Each kind has its own cheers, roasts and spare verdicts. Same shapes as above.
   hello(word, name) is the first line of the cheers.                         */
const COMMON=TOASTS.filter(r=>['own','owns','owl','xmas','lastday','single'].includes(r[0]));
const SAYS={
 friends:{
  hellos:['cheers','clink clink','raise a chai','here’s to you'],hello:(h,n)=>n?`${h}, ${n}.`:h+'.',
  spare:['KEEPING','CLASSIC US','OBVIOUSLY','NO NOTES','TOLD YOU','AGAIN?','SAME','ICONIC'],
  toasts:[
   ['vn',8,c=>c.q('voice notes')>1,c=>`to ${num(c.q('voice notes'))} voice notes.`],
   ['3am',9,c=>c.q('3 am calls'),()=>'to the friend who picks up at 3 am.'],
   ['jokes',7,c=>c.q('inside jokes'),()=>'to the jokes nobody else gets.'],
   ['secret',7,c=>c.q('secrets kept'),()=>'to every secret, kept.'],
   ['clothes',6,c=>c.q('borrowed clothes'),()=>'to the hoodie. it’s theirs now.'],
   ['fight',8,c=>c.q('fights'),()=>'to fighting, and coming back.'],
   ['miss',10,c=>c.q('missing them'),()=>'to them, wherever they are.'],
   ['road',6,c=>c.q('road trips'),()=>'to the flat tyre and the songs.'],
   ['chai',6,c=>c.q('chai')>1,c=>`to ${num(c.q('chai'))} chais, same order.`],
   ['reach',6,c=>c.q('“reached?”'),()=>'to always asking “reached?”'],
   ['two',4,()=>1,()=>'to the two of you.'],['more',4,()=>1,()=>'to many more years of this.'],['keep',4,()=>1,()=>'to keeping each other.']],
  roasts:[
   ['vn',9,c=>c.q('voice notes'),()=>'4 minute voice note. 3 minutes of “anyway”.'],
   ['meet',9,c=>c.q('“let’s meet soon”'),()=>'“let’s meet soon” is a lifestyle, not a plan.'],
   ['advice',8,c=>c.q('bad advice'),()=>'bad advice, taken together. that’s friendship.'],
   ['jacket',8,c=>c.q('borrowed clothes'),()=>'that jacket lives with them now. let it go.'],
   ['gossip',8,c=>c.q('gossip'),()=>'gossip, but make it research.'],
   ['cancel',8,c=>c.q('plans cancelled'),()=>'cancelled plans: the best plans.'],
   ['memes',7,c=>c.q('memes sent'),()=>'you two speak fluent meme.'],
   ['owl',7,c=>c.hour<5,c=>`it’s ${c.clock}. call them instead.`],
   ['split',4,()=>1,()=>'split 50/50. you still owe them a chai.'],
   ['annoy',4,()=>1,()=>'certified annoying. to each other only.'],
   ['group',4,()=>1,()=>'do not show this to the group chat.'],
   ['plan',4,()=>1,()=>'no membership fee. lifetime plan.'],
   ['know',4,()=>1,()=>'they know too much. you’re stuck now.']]},
 trip:{
  hellos:['greetings','love','hello','cheers'],hello:(h,n)=>n?`${h} from ${n}.`:`${h} from the road.`,
  spare:['SEND PHOTOS','JEALOUS','TAKE ME','WORTH IT','SCENIC','MEMORIES','AGAIN, PLS','CLASSIC'],
  toasts:[
   ['pics',8,c=>c.q('photos')>1,c=>`to ${num(c.q('photos'))} photos of one view.`],
   ['food',7,c=>c.q('street food'),()=>'to the street food. no regrets.'],
   ['lost',8,c=>c.q('getting lost'),()=>'to getting lost, and the cafe.'],
   ['locals',8,c=>c.q('locals'),()=>'to the strangers who helped.'],
   ['sun',7,c=>c.q('sunsets'),()=>'to stopping for the sunset.'],
   ['chai',7,c=>c.q('train chai'),()=>'to chai on a moving train.'],
   ['budget',7,c=>c.q('budget'),()=>'to the budget. rest in peace.'],
   ['bus',6,c=>c.q('missed bus'),()=>'to running for the bus.'],
   ['next',4,()=>1,()=>'to the next trip.'],['seat',4,()=>1,()=>'to the window seat.'],['home',4,()=>1,()=>'to coming home with stories.']],
  roasts:[
   ['pics',9,c=>c.q('photos'),()=>'all those photos. you’ll post one. with a filter.'],
   ['pack',9,c=>c.q('packing'),()=>'packed for a month. wore the same t-shirt.'],
   ['budget',9,c=>c.q('budget'),()=>'the budget left on day 2. you stayed till day 6.'],
   ['maps',8,c=>c.q('wrong turns')||c.q('getting lost'),()=>'google maps has filed a complaint.'],
   ['beach',8,c=>c.q('“5 more minutes”'),()=>'“5 more minutes” at the beach. 2 hours.'],
   ['sun',8,c=>c.q('sunburn'),()=>'sunscreen: packed. sunscreen: used? no.'],
   ['owl',7,c=>c.hour<5,c=>`it’s ${c.clock}. the photos can wait till morning.`],
   ['again',4,()=>1,()=>'you need a holiday from this holiday.'],
   ['ooo',4,()=>1,()=>'your out-of-office is still on.'],
   ['mum',4,()=>1,()=>'mum asked if you ate. you lied.'],
   ['plan',4,()=>1,()=>'already planning the next one. we can tell.']]},
 love:{
  hellos:['cheers','aww','clink clink','here’s to you'],hello:(h,n)=>n?`${h}, ${n}.`:h+'.',
  spare:['AWW','KEEPING','CUTE','OBSESSED','STOP IT','MINE','ALWAYS','SWEET'],
  toasts:[
   ['fries',7,c=>c.q('stolen fries'),()=>'to fries, shared unequally.'],
   ['hang',8,c=>c.q('“no, you hang up”'),()=>'to never hanging up first.'],
   ['movies',7,c=>c.q('movie nights'),()=>'to falling asleep on movie night.'],
   ['far',9,c=>c.q('long distance'),()=>'to every km, and getting closer.'],
   ['fight',8,c=>c.q('fights'),()=>'to fighting, then making up.'],
   ['gm',7,c=>c.q('good morning texts'),()=>'to good mornings, even bad ones.'],
   ['cook',6,c=>c.q('cooking'),()=>'to the meals, even the burnt ones.'],
   ['two',4,()=>1,()=>'to the two of you.'],['more',4,()=>1,()=>'to many more of these.'],['stay',4,()=>1,()=>'to the one who stayed.']],
  roasts:[
   ['eat',9,c=>c.q('“what do you want to eat?”'),()=>'still no answer to “what do you want to eat?”'],
   ['fries',9,c=>c.q('stolen fries'),()=>'the fries were never yours. you knew this.'],
   ['hoodie',8,c=>c.q('hoodies'),()=>'the hoodie changed owners. legally.'],
   ['movie',8,c=>c.q('movie nights'),()=>'movie night: 2 hours picking, 12 minutes watching.'],
   ['sorry',7,c=>c.q('apologies'),()=>'“sorry” said 31 times. meant 30.'],
   ['owl',7,c=>c.hour<5,c=>`it’s ${c.clock}. go to sleep, both of you.`],
   ['cute',4,()=>1,()=>'disgustingly cute. please stop.'],
   ['friends',4,()=>1,()=>'your friends are tired of hearing about this.'],
   ['blind',4,()=>1,()=>'love is blind. the bill is not.'],
   ['who',4,()=>1,()=>'very cute. now, who’s paying?']]},
 goals:{
  hellos:['go get them','here’s to you','one box at a time','fresh page','you’ve got this'],hello:(h,n)=>n?`${h}, ${n}.`:h+'.',
  spare:['TO DO'],
  toasts:[
   ['5k',8,c=>c.q('run a 5k'),()=>'to the first kilometre. the rest follows.'],
   ['home',8,c=>c.q('call home every sunday'),()=>'to sunday calls home.'],
   ['solo',8,c=>c.q('go on a solo trip'),()=>'to the solo trip. go.'],
   ['books',7,c=>c.q('read 12 books'),()=>'to one book a month.'],
   ['sea',7,c=>c.q('see the sea'),()=>'to seeing the sea.'],
   ['try',4,()=>1,()=>'to box number one.'],['jan',4,()=>1,()=>'to a fresh page.'],
   ['you',4,()=>1,()=>'to you, starting today.'],['small',4,()=>1,()=>'to small steps. they count.']],
  roasts:[
   ['books',8,c=>c.q('read 12 books'),()=>'one chapter a night. that’s the whole trick.'],
   ['gym',8,c=>c.q('go to the gym 3 times a week'),()=>'pack the gym bag tonight. future you says thanks.'],
   ['sleep',8,c=>c.q('sleep before midnight'),()=>'phone on the other side of the room. trust us.'],
   ['phone',8,c=>c.q('spend less time on my phone'),()=>'you’re reading this on a phone. we noticed.'],
   ['water',7,c=>c.q('drink more water'),()=>'a bottle on the desk does half the work.'],
   ['steps',7,c=>c.q('walk 8,000 steps a day'),()=>'take the stairs. every time. annoying, but works.'],
   ['plant',7,c=>c.q('plant something and keep it alive'),()=>'water it on sundays. name it something nice.'],
   ['cook',7,c=>c.q('cook more, order less'),()=>'delete one food app. just one.'],
   ['fridge',5,()=>1,()=>'print this. stick it on the fridge. tick loudly.'],
   ['box',5,()=>1,()=>'the hardest box is the first one.'],
   ['slow',4,()=>1,()=>'slow is fine. stopped is the only problem.'],
   ['dec',4,()=>1,()=>'see you in december with a pen.'],
   ['pin',4,()=>1,()=>'pin this where you’ll see it every morning.']]},
 work:{
  hellos:['time to log off','clocking out','well done, you','that’s a wrap'],hello:h=>h+'.',
  spare:['NOTED','PER MY EMAIL','CIRCLE BACK','LOOPING IN HR','APPROVED','ESCALATED','OK BOSS','ON IT'],
  toasts:[
   ['meet',7,c=>c.q('meetings'),()=>'to the meetings that could be emails.'],
   ['chai',7,c=>c.q('chai breaks'),()=>'to chai breaks. the real work.'],
   ['apr',7,c=>c.q('appraisal'),()=>'to “next year”, they said.'],
   ['promo',9,c=>c.q('promotion'),()=>'to the promotion. finally.'],
   ['pals',8,c=>c.q('good work friends'),()=>'to the work friends who got you through.'],
   ['quit',7,c=>c.q('leaving a job'),()=>'to draft number 8. it’s coming.'],
   ['mon',6,c=>c.q('mondays'),()=>'to every monday you survived.'],
   ['off',4,()=>1,()=>'to logging off on time.'],['wknd',4,()=>1,()=>'to the weekend.'],['you',4,()=>1,()=>'to you, not the job.']],
  roasts:[
   ['meet',9,c=>c.q('meetings'),()=>'this meeting could have been an email.'],
   ['call',9,c=>c.q('“quick call?”'),()=>'a “quick call” has never been quick.'],
   ['per',8,c=>c.q('“per my last email”'),()=>'per my last email: see above.'],
   ['mute',8,c=>c.q('“you’re on mute”'),()=>'you’re still on mute. we can’t hear you.'],
   ['tabs',8,c=>c.q('tabs open'),()=>'all those tabs. the music is coming from one.'],
   ['over',8,c=>c.q('overtime'),()=>'unpaid overtime: a hobby, apparently.'],
   ['owl',7,c=>c.hour<5,c=>`it’s ${c.clock}. the email can wait.`],
   ['hr',4,()=>1,()=>'do not show this to hr.'],
   ['laptop',4,()=>1,()=>'your laptop wants a holiday too.'],
   ['all',4,()=>1,()=>'reply all is not a personality.'],
   ['paid',4,()=>1,()=>'you’re not paid enough to read this.']]}};

/* ---------- the catalogue, part two: more to say ---------- */
HELLOS.push('here’s to you','raise a glass');
SPARE.push('FAIR','SOLID','LEGEND','BIG MOOD','SURE, OK','WILD','PROUD');
VERDICTS.push([/\b(exams?|tests?|results?)\b/i,'PASSED, OK'],[/\b(wedding|shaadi)s?\b/i,'ATE WELL'],[/\b(coffee|chai|tea)\b/i,'REFILL'],[/\b(cried|cry|crying|tears)\b/i,'IT’S OK'],
 [/\b(job|promotion|promoted|hired|offer)\b/i,'CONGRATS'],[/\b(bike|car|scooty|scooter)\b/i,'VROOM'],[/\b(phone|screen time|reels?)\b/i,'PUT IT DOWN'],[/\b(sleep|slept|naps?)\b/i,'MORE, PLEASE'],
 [/\b(birthday|bday)s?\b/i,'CAKE?'],[/\b(friends?|bestie)\b/i,'KEEP THEM'],[/\b(mum|mom|dad|papa|amma|appa)\b/i,'CALL THEM'],[/\b(money|salary|savings|rent|emi)\b/i,'OUCH'],[/\b(pizza|biryani|momos|food|dosa)\b/i,'YUM']);
TOASTS.push(
 ['biryani',6,c=>c.q('biryani'),()=>'to biryani, every single time.'],['reels',6,c=>c.q('reels'),()=>'to putting the phone down. tomorrow.'],
 ['city',8,c=>c.q('new city'),()=>'to the new city, and the nerve.'],['kind',7,c=>c.q('kindness'),()=>'to the kind strangers.'],
 ['no',7,c=>c.q('saying no'),()=>'to every no that kept you sane.'],['concert',6,c=>c.q('concert'),()=>'to the song you screamed.'],
 ['rent',6,c=>c.q('rent'),()=>'to paying rent and still smiling.'],['cricket',6,c=>c.q('cricket'),()=>'to every last-over finish.'],
 ['sick',6,c=>c.q('sick days'),()=>'to mum’s soup.'],['glow',6,c=>c.q('glow up'),()=>'to the glow up. it’s showing.'],
 ['wins',3,()=>1,()=>'to the small wins.'],['cup',3,()=>1,()=>'to another cup of chai.'],['here',3,()=>1,()=>'to still being here.'],['easy',3,()=>1,()=>'to going easy on yourself.']);
ROASTS.push(
 ['reels',8,c=>c.q('reels'),c=>`${num(c.q('reels'))} reels. you remember none.`],['parcels',8,c=>c.q('online shopping'),()=>'the delivery guy knows your birthday.'],
 ['hobby',8,c=>c.q('new hobby'),()=>'five hobbies, one guitar, zero songs.'],['auto',8,c=>c.q('auto fights'),()=>'auto drivers have a group chat about you.'],
 ['5min',8,c=>c.q('“5 minutes”'),()=>'“5 minutes away”, said from the shower.'],['pass',7,c=>c.q('passwords'),()=>'your password is “forgot123”. we checked.'],
 ['biryani',8,c=>c.q('biryani'),()=>'biryani is not a personality. it’s close.'],['cricket',7,c=>c.q('cricket'),()=>'you shouted at the tv all year. it didn’t hear.'],
 ['circles',7,c=>c.q('dark circles'),()=>'the dark circles have dark circles.'],['glow',7,c=>c.q('glow up'),()=>'glow up: loading. please wait.'],
 ['rentr',7,c=>c.q('rent'),()=>'rent: the only thing that always shows up.'],['plot',4,()=>1,()=>'main character energy. side character budget.'],
 ['wifi',4,()=>1,()=>'this year ran on chai and bad wifi.'],['regret',4,()=>1,()=>'no refunds. no regrets. some regrets.'],['isis',4,()=>1,()=>'a certified “it is what it is” year.']);
const add2=(k,o)=>{const S=SAYS[k];for(const x of['toasts','roasts','spare','hellos'])if(o[x])S[x].push(...o[x])};
add2('friends',{hellos:['three cheers'],spare:['BESTIE','SAME BRAIN','LOYAL','TRUE'],
 toasts:[['hype',7,c=>c.q('hype'),()=>'to the one who hypes you up.'],['quiet',7,c=>c.q('silence'),()=>'to the good kind of quiet.'],['air',7,c=>c.q('airport pickups'),()=>'to 4 am airport pickups.'],
  ['again',7,c=>c.q('reunions'),()=>'to picking up where you left off.'],['sofa',8,c=>c.q('crying'),()=>'to their sofa, and the tissues.'],['some',3,()=>1,()=>'to always having a someone.'],['next',3,()=>1,()=>'to the next chai together.']],
 roasts:[['late',8,c=>c.q('late replies'),()=>'replies in 3 days. still the fastest friend.'],['plate',8,c=>c.q('food stolen'),()=>'they ate off your plate. you let them.'],
  ['more',8,c=>c.q('“one last drink”'),()=>'“just one more” is a lie you both agree on.'],['pics',8,c=>c.q('photos'),c=>`${num(c.q('photos'))} bad photos. they posted the worst.`],
  ['gc',8,c=>c.q('group chat'),c=>`${num(c.q('group chat'))} messages. 3 plans. 0 met.`],['right',7,c=>c.q('advice ignored'),()=>'they were right. don’t tell them.'],
  ['billf',7,c=>c.q('bill fights'),()=>'fought over the bill. both paid. both lost.'],['cell',4,()=>1,()=>'one brain cell. shared on weekends.'],['older',4,()=>1,()=>'rule one: never ask who’s older.']]});
add2('trip',{hellos:['postcard'],spare:['BUCKET LIST','WANDERLUST','BON VOYAGE'],
 toasts:[['sand',7,c=>c.q('beach'),()=>'to sand where sand shouldn’t be.'],['drive',7,c=>c.q('night drives'),()=>'to night drives and loud songs.'],['view',8,c=>c.q('mountains'),()=>'to the view that shut you up.'],
  ['dish',7,c=>c.q('local food'),()=>'to dishes you can’t pronounce.'],['miss',7,c=>c.q('home'),()=>'to missing home, a little.'],['long',3,()=>1,()=>'to the long way round.'],['bags',3,()=>1,()=>'to unpacking. eventually.']],
 roasts:[['selfie',8,c=>c.q('selfies'),c=>`${num(c.q('selfies'))} selfies. same pose. same smile.`],['charger',8,c=>c.q('charger'),()=>'forgot the charger. bought one. forgot that too.'],
  ['haggle',8,c=>c.q('bargaining'),()=>'bargained for an hour. saved 20 rupees.'],['there',8,c=>c.q('maps'),()=>'“are we there yet?” no. still no.'],
  ['hotel',8,c=>c.q('hotel'),()=>'the hotel photos were of a different hotel.'],['post',7,c=>c.q('postcards'),()=>'postcards written: six. stamps bought: none.'],
  ['delay',7,c=>c.q('delays'),()=>'“10 minutes delay”, said 4 hours ago.'],['bag',4,()=>1,()=>'the suitcase came back heavier. explain.'],['vlog',4,()=>1,()=>'you said “we should vlog this” nine times.']]});
add2('love',{hellos:['here’s to love'],spare:['SWOON','DREAMY','SOULMATE'],
 toasts:[['cuddle',7,c=>c.q('cuddles'),()=>'to the cuddles. all of them.'],['laugh',8,c=>c.q('laughs'),()=>'to laughing at nothing together.'],['song',7,c=>c.q('songs'),()=>'to the songs that are yours.'],
  ['date',7,c=>c.q('anniversaries'),()=>'to remembering the date.'],['notes',7,c=>c.q('letters'),()=>'to every note you kept.'],['chai',7,c=>c.q('tea'),()=>'to chai, made just right.'],
  ['home',3,()=>1,()=>'to feeling at home.'],['luck',3,()=>1,()=>'to getting lucky with each other.']],
 roasts:[['blanket',8,c=>c.q('blanket'),()=>'the blanket has picked a side.'],['ready',8,c=>c.q('waiting'),()=>'“ready in 5” has a whole new meaning now.'],
  ['choose',8,c=>c.q('“you choose”'),()=>'“you choose.” then vetoes everything.'],['bite',8,c=>c.q('shared dessert'),()=>'“just one bite” took half the cake.'],
  ['parents',8,c=>c.q('meeting parents'),()=>'met the parents. you’re in the family chat now.'],['jealous',7,c=>c.q('jealousy'),()=>'jealous of a dog on instagram. twice.'],
  ['ew',4,()=>1,()=>'ew. cute. ew.'],['plants',4,()=>1,()=>'two people, one brain cell, three plants.']]});
add2('work',{hellos:['out of office'],spare:['SYNERGY','KPI MET','ACTION ITEM'],
 toasts:[['wfh',7,c=>c.q('wfh'),()=>'to working in pyjamas.'],['learn',7,c=>c.q('learning'),()=>'to everything you learnt.'],['lunch',6,c=>c.q('team lunch'),()=>'to free food at team lunch.'],
  ['praise',7,c=>c.q('compliments'),()=>'to the one “great work” email.'],['road',6,c=>c.q('commute'),()=>'to every podcast on the commute.'],['pay',3,()=>1,()=>'to payday.'],['fri',3,()=>1,()=>'to friday at 6 pm.']],
 roasts:[['inbox',8,c=>c.q('emails'),c=>`${num(c.q('emails'))} emails. you read the subject lines.`],['circle',8,c=>c.q('“circle back”'),()=>'still circling back. dizzy now.'],
  ['slides',8,c=>c.q('ppt'),c=>`${num(c.q('ppt'))} slides. the meeting got cancelled.`],['excel',8,c=>c.q('excel'),()=>'excel crashed. ctrl+s has trust issues now.'],
  ['stand',8,c=>c.q('standups'),()=>'the standup has been sitting for an hour.'],['salary',8,c=>c.q('salary'),()=>'salary came. salary went. same day.'],
  ['sunday',7,c=>c.q('weekend calls'),()=>'“quick one on sunday?” no.'],['cc',4,()=>1,()=>'cc: your manager. bcc: your mum.'],['li',4,()=>1,()=>'please don’t post this on linkedin. okay, post it.']]});
