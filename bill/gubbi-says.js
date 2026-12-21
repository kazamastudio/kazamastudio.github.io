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
function gubbiToasts(bill,name){const c=readBill(bill,name),to=s=>name?`${s}, ${name}.`:s+'.';
  if(heavy(bill))return[to('go gently'),pick(GENTLE.map(([id,s])=>[id,5,()=>s]),c,'said')];
  return[to(pick(HELLOS.map(h=>[h,5,()=>h]),c,'hellos')),pick(fits(TOASTS,c),c,'said')]}
function gubbiRoasts(bill){const c=readBill(bill,'');return pick(heavy(bill)||urgent(bill)?NOJOKES:fits(ROASTS,c),c,'roasts')}
// a verdict for a line someone wrote, until they write a better one
const VERDICTS=[[HEAVY,'WITH LOVE'],[URGENT,''],[/\b(cat|dog|kitten|puppy|pup)s?\b/i,'BEST DECISION'],[/\b(learn\w*|taught|course|class)\b/i,'LOOK AT YOU'],[/\b(mov(ed|ing)|new (city|house|flat|country))\b/i,'BRAVE'],[/\b(love|crush|date|dating|married|engaged)\b/i,'AWW'],
 [/\b(run|ran|marathon|km|swim|swam|hike|trek|yoga)\b/i,'SHOW OFF'],[/\b(baby|born|son|daughter|niece|nephew)\b/i,'HELLO, SMALL ONE'],[/\b(trip|travel\w*|flight|beach|mountain\w*|train)\b/i,'SEND PHOTOS'],[/\b(boss|office|meeting\w*|deadline\w*|work)\b/i,'COULD BE A MAIL'],
 [/\b(bought|shopping|shoes|phone|spent)\b/i,'NEEDED IT'],[/\b(fail\w*|reject\w*|lost|broke|missed|quit)\b/i,'THEIR LOSS'],[/\b(biryani|pizza|dosa|cake|momos?|coffee|ate|cook\w*|dal)\b/i,'SAVE ME SOME'],[/\b(sang|song|guitar|paint\w*|drew|draw|wrote|book|film)\b/i,'ENCORE']];
const SPARE=['NOTED','RESPECT','WOW, OK','GOOD FOR YOU','SAY NO MORE','NO REGRETS','GO ON','ICONIC'];
const verdict=line=>{const r=VERDICTS.find(v=>v[0].test(line));return r?r[1]:SPARE[[...line].reduce((a,ch)=>a+ch.codePointAt(0),0)%SPARE.length]};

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
