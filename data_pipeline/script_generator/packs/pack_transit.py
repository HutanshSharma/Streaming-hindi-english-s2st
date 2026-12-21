# City transport: metro cards, monthly passes, shared autos, bus breakdowns.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_metro(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        amount=rupees(rng.choice([200, 500, 1000])),
        balance=rupees(rng.choice([40, 65, 90])),
        card=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        ref=S.numeric_code(rng, 6, [6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([9, 10]), rng.choice([0, 15, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_metro = Scenario(
    "metro_card", "Money loaded onto a metro card that never showed up",
    ["amounts", "times", "digits", "organisations", "negation", "condition"],
    b_metro,
    [
        L(
            V("{greet}, {name} {g_bol}, मेट्रो कार्ड में पैसा नहीं चढ़ा।",
              "{greet}, {name} {g_bol}, metro card mein paisa nahin chadha.",
              "{greet}, this is {name}; the money did not load onto my metro card."),
            V("{greet}, मैं {name} {g_bol} {city} से, कार्ड {card} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, card {card} mera hai.",
              "{greet}, this is {name} from {city}; card {card} is mine."),
            V("{d1} को {time} पर {amount} डलवाए थे।",
              "{d1} ko {time} par {amount} dalvaaye the.",
              "At {time} on {d1} I had {amount} loaded."),
            V("{name} {g_bol}, खाते से पैसा कट गया, कार्ड में नहीं आया।",
              "{name} {g_bol}, khaate se paisa kat gaya, card mein nahin aaya.",
              "This is {name}; the money left my account and did not reach the card."),
        ),
        L(
            V("कार्ड संख्या {card} है और संदर्भ {ref} मिला था।",
              "Card sankhya {card} hai aur sandarbh {ref} mila tha.",
              "The card number is {card} and the reference was {ref}."),
            V("{locality} वाले स्टेशन की मशीन पर डलवाया था।",
              "{locality} waale station ki machine par dalvaaya tha.",
              "I loaded it at the machine at the {locality} station."),
        ),
        L(
            V("अब कार्ड में सिर्फ़ {balance} पड़ा है।",
              "Ab card mein sirf {balance} pada hai.",
              "Now only {balance} is left on the card."),
            V("रोज़ आने-जाने में इतना काफ़ी नहीं है।",
              "Roz aane-jaane mein itna kaafi nahin hai.",
              "That is not enough for the daily commute."),
        ),
        OPT(
            V("मशीन से पर्ची नहीं निकली थी।",
              "Machine se parchi nahin nikli thi.",
              "The machine did not print a slip."),
            V("पर बैंक का संदेश मेरे फ़ोन में है।",
              "Par bank ka sandesh mere phone mein hai.",
              "But the bank message is in my phone."),
        ),
        L(
            V("न मैंने दोबारा डलवाया, न किसी और कार्ड में।",
              "Na maine dobaara dalvaaya, na kisi aur card mein.",
              "I did not load it again, nor onto any other card."),
            V("{card} ही मेरे पास है, और कोई कार्ड नहीं।",
              "{card} hi mere paas hai, aur koi card nahin.",
              "{card} is the only card I have."),
        ),
        OPT(
            V("स्टेशन पर खिड़की वाले से भी कहा था।",
              "Station par khidki waale se bhi kaha tha.",
              "I had also told the man at the counter at the station."),
            V("उन्होंने यहाँ फ़ोन करने को कहा।",
              "Unhone yahaan phone karne ko kaha.",
              "He told me to ring here."),
        ),
        OPT(
            V("रोज़ {time} पर दफ़्तर के लिए {g_nikalta} हूँ।",
              "Roz {time} par daftar ke liye {g_nikalta} hoon.",
              "I leave for the office at {time} every day."),
            V("लाइन में लगने का समय नहीं रहता।",
              "Line mein lagne ka samay nahin rehta.",
              "There is no time to stand in a queue."),
        ),
        OPT(
            V("अगर पैसा कार्ड में न चढ़ सके, तो खाते में लौटा दीजिए।",
              "Agar paisa card mein na chadh sake, to khaate mein lautaa dijiye.",
              "If the money cannot be loaded onto the card, return it to the account."),
            V("दोनों में से कुछ भी चल जाएगा।",
              "Donon mein se kuch bhi chal jaayega.",
              "Either of the two will do."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं आया, तो मुझे शिकायत लिखनी पड़ेगी।",
              "Agar {days} din mein paisa nahin aaya, to mujhe shikaayat likhni padegi.",
              "If the money does not come within {days} days, I will have to complain in writing."),
            V("अगर {ref} पर जाँच हो जाए, तो सब साफ़ दिख जाएगा।",
              "Agar {ref} par jaanch ho jaaye, to sab saaf dikh jaayega.",
              "If {ref} is looked into, everything will show clearly."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hua.",
              "Please tell me on {phone} what happened with {ref}."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_monthpass(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        fee=rupees(rng.choice([600, 850, 1100])),
        fine=rupees(rng.choice([150, 250, 400])),
        pass_no=S.alpha_code(rng, 2, 6, style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days=small(rng.choice([3, 5, 7])), **g)


sc_monthpass = Scenario(
    "monthly_pass", "A monthly bus pass rejected by the conductor",
    ["amounts", "dates", "digits", "organisations", "negation", "condition"],
    b_monthpass,
    [
        L(
            V("{greet}, {name} {g_bol}, मासिक पास कंडक्टर ने नहीं माना।",
              "{greet}, {name} {g_bol}, maasik pass conductor ne nahin maana.",
              "{greet}, this is {name}; the conductor did not accept my monthly pass."),
            V("{greet}, मैं {name} {g_bol} {city} से, पास {pass_no} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, pass {pass_no} mera hai.",
              "{greet}, this is {name} from {city}; pass {pass_no} is mine."),
            V("{d1} को {fee} देकर पास बनवाया था।",
              "{d1} ko {fee} dekar pass banvaaya tha.",
              "On {d1} I paid {fee} and had the pass made."),
            V("{name} {g_bol}, बस में {fine} का जुर्माना भी लगा दिया गया।",
              "{name} {g_bol}, bus mein {fine} ka jurmaana bhi laga diya gaya.",
              "This is {name}; a fine of {fine} was imposed on me in the bus too."),
        ),
        L(
            V("पास संख्या {pass_no} है और {d1} से चालू है।",
              "Pass sankhya {pass_no} hai aur {d1} se chaalu hai.",
              "The pass number is {pass_no} and it is valid from {d1}."),
            V("{locality} से शहर तक का रास्ता उसमें जुड़ा है।",
              "{locality} se shahar tak ka raasta usmein juda hai.",
              "The route from {locality} to the city is included in it."),
        ),
        L(
            V("कंडक्टर ने कहा कि मोहर साफ़ नहीं दिख रही।",
              "Conductor ne kaha ki mohar saaf nahin dikh rahi.",
              "The conductor said the stamp was not clearly visible."),
            V("जबकि पास आपके ही दफ़्तर से बना था।",
              "Jabki pass aapke hi daftar se bana tha.",
              "Yet the pass was made at your own office."),
        ),
        OPT(
            V("सारे यात्रियों के सामने बहस हुई।",
              "Saare yaatriyon ke saamne behas hui.",
              "There was an argument in front of all the passengers."),
            V("मुझे बीच रास्ते में उतरना पड़ा।",
              "Mujhe beech raaste mein utarna pada.",
              "I had to get off midway."),
        ),
        L(
            V("न पास की तारीख़ निकली है, न फ़ोटो बदली है।",
              "Na pass ki taareekh nikli hai, na photo badli hai.",
              "The pass has not expired, and the photo has not been changed."),
            V("{pass_no} पर सब साफ़ लिखा है।",
              "{pass_no} par sab saaf likha hai.",
              "Everything is clearly written on {pass_no}."),
        ),
        OPT(
            V("{fine} की रसीद मेरे पास है।",
              "{fine} ki raseed mere paas hai.",
              "I have the receipt for {fine}."),
            V("उस पर बस का नंबर भी लिखा है।",
              "Us par bus ka number bhi likha hai.",
              "The bus number is written on it as well."),
        ),
        OPT(
            V("रोज़ इसी बस से दफ़्तर {g_jata} हूँ।",
              "Roz isi bus se daftar {g_jata} hoon.",
              "I go to the office by this very bus every day."),
            V("पहले कभी कोई दिक़्क़त नहीं हुई।",
              "Pehle kabhi koi diqqat nahin hui.",
              "There was never any trouble before."),
        ),
        OPT(
            V("अगर पास दोबारा बनवाना पड़े, तो बनवा {g_lunga}।",
              "Agar pass dobaara banvaana pade, to banvaa {g_lunga}.",
              "If the pass has to be remade, I will have it remade."),
            V("पर {fine} वापस होना चाहिए।",
              "Par {fine} waapas hona chaahiye.",
              "But {fine} should be returned."),
        ),
        L(
            V("अगर {days} दिन में {fine} नहीं लौटा, तो मैं लिखकर शिकायत कर {g_dunga}।",
              "Agar {days} din mein {fine} nahin lauta, to main likhkar shikaayat kar {g_dunga}.",
              "If {fine} is not returned within {days} days, I will complain in writing."),
            V("अगर {pass_no} पर नई मोहर लग जाए, तो मामला ख़त्म।",
              "Agar {pass_no} par nayi mohar lag jaaye, to maamla khatm.",
              "If a fresh stamp is put on {pass_no}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कहाँ आना है।",
              "Kripya {phone} par bata dijiye ki kahaan aana hai.",
              "Please tell me on {phone} where to come."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_sharedauto(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        fare=rupees(rng.choice([15, 20, 25])),
        taken=rupees(rng.choice([40, 50, 60])),
        reg=S.vehicle_reg(rng, st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([7, 8]), rng.choice([0, 30]), "shaam"),
        riders=small(rng.choice([6, 7, 8])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_sharedauto = Scenario(
    "shared_auto", "A shared auto charging above the fixed fare and overloading",
    ["amounts", "times", "numbers", "digits", "negation", "condition"],
    b_sharedauto,
    [
        L(
            V("{greet}, {name} {g_bol}, साझा ऑटो तय किराए से ज़्यादा ले रहा है।",
              "{greet}, {name} {g_bol}, saajha auto tay kiraaye se zyaada le raha hai.",
              "{greet}, this is {name}; a shared auto is charging above the fixed fare."),
            V("{greet}, मैं {name} {g_bol} {city} से शिकायत कर {g_raha} हूँ।",
              "{greet}, main {name} {g_bol} {city} se shikaayat kar {g_raha} hoon.",
              "{greet}, this is {name} from {city} making a complaint."),
            V("{d1} को {time} पर {locality} से बैठा था।",
              "{d1} ko {time} par {locality} se baitha tha.",
              "At {time} on {d1} I boarded from {locality}."),
            V("{name} {g_bol}, किराया {fare} है, {taken} ले लिए।",
              "{name} {g_bol}, kiraaya {fare} hai, {taken} le liye.",
              "This is {name}; the fare is {fare} and {taken} was taken."),
        ),
        L(
            V("ऑटो का नंबर {reg} है, मैंने लिख लिया था।",
              "Auto ka number {reg} hai, maine likh liya tha.",
              "The auto number is {reg}; I noted it down."),
            V("{locality} से बस अड्डे तक का रास्ता है।",
              "{locality} se bus adde tak ka raasta hai.",
              "The route is from {locality} to the bus stand."),
        ),
        L(
            V("उसमें {riders} सवारी बैठा रखी थीं।",
              "Usmein {riders} sawaari baitha rakhi theen.",
              "He had {riders} passengers seated in it."),
            V("बैठने की जगह ही नहीं थी।",
              "Baithne ki jagah hi nahin thi.",
              "There was simply no room to sit."),
        ),
        OPT(
            V("किराए की सूची ऑटो में लगी ही नहीं थी।",
              "Kiraaye ki soochi auto mein lagi hi nahin thi.",
              "The fare list was not displayed in the auto at all."),
            V("पूछने पर चालक ने बहस की।",
              "Poochhne par chaalak ne behas ki.",
              "When I asked, the driver argued."),
        ),
        L(
            V("न मैंने रास्ता बदलवाया, न कहीं रुकवाया।",
              "Na maine raasta badalvaaya, na kahin rukvaaya.",
              "I neither had the route changed nor stopped anywhere."),
            V("{fare} ही बनता है, यह सब जानते हैं।",
              "{fare} hi banta hai, yah sab jaante hain.",
              "{fare} is what is due, and everybody knows it."),
        ),
        OPT(
            V("रोज़ {time} पर इसी रास्ते से {g_lautta} हूँ।",
              "Roz {time} par isi raaste se {g_lautta} hoon.",
              "I return by this route at {time} every day."),
            V("हर दिन यही हाल रहता है।",
              "Har din yahi haal rehta hai.",
              "It is the same story every day."),
        ),
        OPT(
            V("सवारी ज़्यादा बैठाने से ख़तरा भी रहता है।",
              "Sawaari zyaada baithaane se khatra bhi rehta hai.",
              "Carrying too many passengers is dangerous as well."),
            V("बच्चे भी इसी से स्कूल जाते हैं।",
              "Bachche bhi isi se school jaate hain.",
              "Children go to school in these too."),
        ),
        OPT(
            V("अगर चालक को समझा दिया जाए, तो बात बन जाएगी।",
              "Agar chaalak ko samjha diya jaaye, to baat ban jaayegi.",
              "If the driver is given a warning, that will settle it."),
            V("मुझे पैसा नहीं चाहिए।",
              "Mujhe paisa nahin chaahiye.",
              "I do not want the money back."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो मैं ऊपर शिकायत कर {g_dunga}।",
              "Agar {days} din mein kuch nahin hua, to main oopar shikaayat kar {g_dunga}.",
              "If nothing happens within {days} days, I will complain higher up."),
            V("अगर {reg} पर कार्रवाई हो जाए, तो सबको फ़ायदा होगा।",
              "Agar {reg} par kaarvaai ho jaaye, to sabko faayda hoga.",
              "If action is taken on {reg}, everyone will benefit."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि शिकायत दर्ज हुई या नहीं।",
              "Kripya {phone} par bata dijiye ki shikaayat darj hui ya nahin.",
              "Please tell me on {phone} whether the complaint was registered."),
            V("{d2} तक {phone} पर ख़बर कर दीजिए।",
              "{d2} tak {phone} par khabar kar dijiye.",
              "Let me know on {phone} by {d2}."),
        ),
    ])


def b_busbreak(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), village=S.pick(rng, E.VILLAGE),
        fare=rupees(rng.choice([280, 420, 560])),
        extra=rupees(rng.choice([150, 250, 350])),
        ticket=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "raat"),
        hours=small(rng.choice([3, 4, 5])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_busbreak = Scenario(
    "bus_breakdown", "A long-distance bus broke down and passengers paid their own way",
    ["amounts", "times", "numbers", "digits", "negation", "condition"],
    b_busbreak,
    [
        L(
            V("{greet}, {name} {g_bol}, आपकी बस रास्ते में ख़राब हो गई थी।",
              "{greet}, {name} {g_bol}, aapki bus raaste mein kharaab ho gayi thi.",
              "{greet}, this is {name}; your bus broke down on the way."),
            V("{greet}, मैं {name} {g_bol} {city} से, टिकट {ticket} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, ticket {ticket} mera hai.",
              "{greet}, this is {name} from {city}; ticket {ticket} is mine."),
            V("{d1} को {time} पर बस {village} के पास रुक गई थी।",
              "{d1} ko {time} par bus {village} ke paas ruk gayi thi.",
              "At {time} on {d1} the bus stopped near {village}."),
            V("{name} {g_bol}, {fare} का टिकट था, फिर भी {extra} और लगे।",
              "{name} {g_bol}, {fare} ka ticket tha, phir bhi {extra} aur lage.",
              "This is {name}; the ticket was {fare} and still {extra} more was spent."),
        ),
        L(
            V("टिकट संख्या {ticket} है और किराया {fare} था।",
              "Ticket sankhya {ticket} hai aur kiraaya {fare} tha.",
              "The ticket number is {ticket} and the fare was {fare}."),
            V("{village} के पास सड़क किनारे {hours} घंटे खड़े रहे।",
              "{village} ke paas sadak kinaare {hours} ghante khade rahe.",
              "We stood by the roadside near {village} for {hours} hours."),
        ),
        L(
            V("कोई दूसरी बस नहीं भेजी गई।",
              "Koi doosri bus nahin bheji gayi.",
              "No other bus was sent."),
            V("हमें ख़ुद टैक्सी करके आगे जाना पड़ा।",
              "Hamen khud taxi karke aage jaana pada.",
              "We had to take a taxi onward ourselves."),
        ),
        OPT(
            V("बस में बुज़ुर्ग और छोटे बच्चे भी थे।",
              "Bus mein buzurg aur chhote bachche bhi the.",
              "There were elderly people and small children in the bus too."),
            V("रात में कोई दुकान भी खुली नहीं थी।",
              "Raat mein koi dukaan bhi khuli nahin thi.",
              "At night not even a shop was open."),
        ),
        L(
            V("न चालक ने कुछ बताया, न दफ़्तर से फ़ोन उठा।",
              "Na chaalak ne kuch bataaya, na daftar se phone utha.",
              "The driver told us nothing, and the office did not pick up."),
            V("{ticket} पर दफ़्तर का नंबर लिखा था।",
              "{ticket} par daftar ka number likha tha.",
              "The office number was printed on {ticket}."),
        ),
        OPT(
            V("टैक्सी की रसीद मेरे पास है।",
              "Taxi ki raseed mere paas hai.",
              "I have the taxi receipt."),
            V("उस पर {extra} लिखा है।",
              "Us par {extra} likha hai.",
              "{extra} is written on it."),
        ),
        OPT(
            V("अगले दिन सुबह काम पर पहुँचना था।",
              "Agle din subah kaam par pahunchna tha.",
              "I had to reach work the next morning."),
            V("उसी वजह से टैक्सी करनी पड़ी।",
              "Usi wajah se taxi karni padi.",
              "That is why we had to hire a taxi."),
        ),
        OPT(
            V("अगर पूरा पैसा न लौटे, तो {extra} ही लौटा दीजिए।",
              "Agar poora paisa na laute, to {extra} hi lautaa dijiye.",
              "If the whole amount cannot be returned, return at least {extra}."),
            V("इतना भी ठीक रहेगा।",
              "Itna bhi theek rahega.",
              "Even that will be all right."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं लौटा, तो मैं उपभोक्ता मंच जा {g_jaunga}।",
              "Agar {days} din mein paisa nahin lauta, to main upbhokta manch ja {g_jaunga}.",
              "If the money is not returned within {days} days, I will go to the consumer forum."),
            V("अगर {ticket} पर वापसी हो जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {ticket} par waapsi ho jaaye, to mujhe koi shikaayat nahin.",
              "If a refund is made against {ticket}, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि दावा कैसे करना है।",
              "Kripya {phone} par bata dijiye ki daava kaise karna hai.",
              "Please tell me on {phone} how to make the claim."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


SCENARIOS = [sc_metro, sc_monthpass, sc_sharedauto, sc_busbreak]
