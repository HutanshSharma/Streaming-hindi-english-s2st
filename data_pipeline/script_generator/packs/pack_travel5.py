# Travel, fifth set: hill permits, boat rides, camp stays, lost ticket at the counter.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_permit(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), dept=S.pick(rng, E.DEPARTMENT),
        fee=rupees(rng.choice([200, 400, 600])),
        reg=S.vehicle_reg(rng, st),
        ref=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        people=small(rng.choice([4, 5, 6])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_permit = Scenario(
    "hill_permit", "A travel permit for a restricted hill route not issued",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_permit,
    [
        L(
            V("{greet}, {name} {g_bol}, पहाड़ी रास्ते का परमिट नहीं मिला।",
              "{greet}, {name} {g_bol}, pahaadi raaste ka permit nahin mila.",
              "{greet}, this is {name}; the permit for the hill route has not come."),
            V("{greet}, मैं {name} {g_bol} {city} से, आवेदन {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, aavedan {ref} mera hai.",
              "{greet}, this is {name} from {city}; application {ref} is mine."),
            V("{d1} को {dept} में ऑनलाइन भरा था।",
              "{d1} ko {dept} mein online bhara tha.",
              "On {d1} I filled it online at {dept}."),
            V("{name} {g_bol}, {people} लोग जा रहे हैं, गाड़ी {reg} है।",
              "{name} {g_bol}, {people} log ja rahe hain, gaadi {reg} hai.",
              "This is {name}; {people} people are going and the vehicle is {reg}."),
        ),
        L(
            V("आवेदन संख्या {ref} है और {fee} शुल्क भी दे दिया था।",
              "Aavedan sankhya {ref} hai aur {fee} shulk bhi de diya tha.",
              "The application number is {ref} and I also paid the {fee} fee."),
            V("गाड़ी {reg} है, सब काग़ज़ जोड़ दिए थे।",
              "Gaadi {reg} hai, sab kaagaz jod diye the.",
              "The vehicle is {reg} and I attached all the papers."),
        ),
        L(
            V("यात्रा {d2} की है, होटल भी बुक हो चुका है।",
              "Yaatra {d2} ki hai, hotel bhi book ho chuka hai.",
              "The trip is on {d2} and the hotel is already booked."),
            V("परमिट के बिना बैरियर से आगे नहीं जाने देंगे।",
              "Permit ke bina barrier se aage nahin jaane denge.",
              "Without the permit they will not let us past the barrier."),
        ),
        OPT(
            V("सब लोगों की पहचान की नक़ल लगा दी थी।",
              "Sab logon ki pehchaan ki naqal laga di thi.",
              "I had attached identity copies for everybody."),
            V("बच्चों की भी जोड़ दी थी।",
              "Bachchon ki bhi jod di thi.",
              "I attached the children ones too."),
        ),
        L(
            V("न कोई नाम बदला, न तारीख़।",
              "Na koi naam badla, na taareekh.",
              "No name was changed, and no date."),
            V("{ref} पर सब वैसा ही है।",
              "{ref} par sab waisa hi hai.",
              "Everything on {ref} is as it was."),
        ),
        OPT(
            V("वेबसाइट पर स्थिति बस लंबित दिखती है।",
              "Website par sthiti bas lambit dikhti hai.",
              "The status on the website just shows pending."),
            V("कारण कहीं नहीं लिखा।",
              "Kaaran kahin nahin likha.",
              "No reason is written anywhere."),
        ),
        OPT(
            V("अगर मौक़े पर भी बन सकता है, तो बता दीजिए।",
              "Agar mauke par bhi ban sakta hai, to bata dijiye.",
              "If it can be made on the spot as well, do tell me."),
            V("मैं वहीं बनवा {g_lunga}।",
              "Main wahin banvaa {g_lunga}.",
              "I will get it made there."),
        ),
        OPT(
            V("साल में एक बार ही छुट्टी मिलती है।",
              "Saal mein ek baar hi chhutti milti hai.",
              "I get leave only once a year."),
            V("यह यात्रा छूट जाए, तो बहुत नुक़सान है।",
              "Yah yaatra chhoot jaaye, to bahut nuqsaan hai.",
              "If this trip is missed, it is a big loss."),
        ),
        L(
            V("अगर {days} दिन में परमिट नहीं आया, तो यात्रा रद्द करनी पड़ेगी।",
              "Agar {days} din mein permit nahin aaya, to yaatra radd karni padegi.",
              "If the permit does not come within {days} days, the trip will have to be cancelled."),
            V("अगर {ref} मंज़ूर हो जाए, तो हम {d2} को निकल जाएँगे।",
              "Agar {ref} manzoor ho jaaye, to hum {d2} ko nikal jaayenge.",
              "If {ref} is approved, we will set out on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} किसके पास है।",
              "Kripya {phone} par bata dijiye ki {ref} kiske paas hai.",
              "Please tell me on {phone} who is holding {ref}."),
            V("मंज़ूरी मिलते ही {phone} पर भेज दीजिए।",
              "Manzoori milte hi {phone} par bhej dijiye.",
              "As soon as approval comes, send it to {phone}."),
        ),
    ])


def b_boat(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        rate=rupees(rng.choice([150, 250, 400])),
        taken=rupees(rng.choice([600, 900, 1200])),
        ref=S.numeric_code(rng, 6, [6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([4, 5]), rng.choice([0, 30]), "shaam"),
        people=small(rng.choice([4, 5, 6])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_boat = Scenario(
    "boat_ride", "A lake boat ride charged well above the board rate",
    ["amounts", "times", "numbers", "digits", "negation", "condition"],
    b_boat,
    [
        L(
            V("{greet}, {name} {g_bol}, नाव की सवारी का पैसा ज़्यादा लिया गया।",
              "{greet}, {name} {g_bol}, naav ki sawaari ka paisa zyaada liya gaya.",
              "{greet}, this is {name}; too much was charged for the boat ride."),
            V("{greet}, मैं {name} {g_bol} {city} से शिकायत कर {g_raha} हूँ।",
              "{greet}, main {name} {g_bol} {city} se shikaayat kar {g_raha} hoon.",
              "{greet}, this is {name} from {city} making a complaint."),
            V("{d1} को {time} पर {locality} की झील पर गए थे।",
              "{d1} ko {time} par {locality} ki jheel par gaye the.",
              "At {time} on {d1} we went to the lake at {locality}."),
            V("{name} {g_bol}, बोर्ड पर {rate} लिखा है, {taken} ले लिए।",
              "{name} {g_bol}, board par {rate} likha hai, {taken} le liye.",
              "This is {name}; the board says {rate} and {taken} was taken."),
        ),
        L(
            V("पर्ची संख्या {ref} है, वही मेरे पास है।",
              "Parchi sankhya {ref} hai, wahi mere paas hai.",
              "The slip number is {ref}, and I have it."),
            V("हम {people} लोग थे, एक ही नाव में।",
              "Hum {people} log the, ek hi naav mein.",
              "We were {people} people, in one boat."),
        ),
        L(
            V("बोर्ड पर प्रति व्यक्ति {rate} साफ़ लिखा है।",
              "Board par prati vyakti {rate} saaf likha hai.",
              "The board clearly says {rate} per person."),
            V("फिर {taken} किस हिसाब से बने, यह बताइए।",
              "Phir {taken} kis hisaab se bane, yah bataaiye.",
              "So explain how {taken} was arrived at."),
        ),
        OPT(
            V("नाव वाले ने कहा कि शाम का दाम अलग है।",
              "Naav waale ne kaha ki shaam ka daam alag hai.",
              "The boatman said the evening rate is different."),
            V("बोर्ड पर ऐसा कुछ नहीं लिखा।",
              "Board par aisa kuch nahin likha.",
              "Nothing like that is written on the board."),
        ),
        L(
            V("न हमने ज़्यादा चक्कर लगवाए, न देर की।",
              "Na hamne zyaada chakkar lagvaaye, na der ki.",
              "We neither asked for extra rounds nor delayed."),
            V("{people} लोगों का आधा घंटा ही था।",
              "{people} logon ka aadha ghanta hi tha.",
              "It was just half an hour for {people} people."),
        ),
        OPT(
            V("वहाँ और भी परिवार खड़े थे।",
              "Wahaan aur bhi parivaar khade the.",
              "Other families were standing there too."),
            V("सबसे यही हो रहा था।",
              "Sabse yahi ho raha tha.",
              "The same thing was happening with everyone."),
        ),
        OPT(
            V("जीवन रक्षक जैकेट भी ठीक से नहीं दी गई।",
              "Jeevan rakshak jacket bhi theek se nahin di gayi.",
              "The life jackets were not given properly either."),
            V("बच्चों के लिए छोटी जैकेट नहीं थी।",
              "Bachchon ke liye chhoti jacket nahin thi.",
              "There was no small jacket for the children."),
        ),
        OPT(
            V("मुझे पैसा वापस नहीं चाहिए।",
              "Mujhe paisa waapas nahin chaahiye.",
              "I do not want the money back."),
            V("बस दाम की सूची सही लगवा दीजिए।",
              "Bas daam ki soochi sahi lagvaa dijiye.",
              "Just have the correct rate list put up."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो मैं पर्यटन दफ़्तर को लिख {g_dunga}।",
              "Agar {days} din mein kuch nahin hua, to main paryatan daftar ko likh {g_dunga}.",
              "If nothing happens within {days} days, I will write to the tourism office."),
            V("अगर {ref} पर जाँच हो जाए, तो आगे किसी के साथ ऐसा नहीं होगा।",
              "Agar {ref} par jaanch ho jaaye, to aage kisi ke saath aisa nahin hoga.",
              "If {ref} is looked into, this will not happen to anyone else."),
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


def b_camp(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), village=S.pick(rng, E.VILLAGE),
        rate=rupees(rng.choice([1200, 1800, 2500])),
        advance=rupees(rng.choice([2000, 3000, 5000])),
        total=rupees(rng.choice([7200, 10800, 15000])),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        people=small(rng.choice([4, 6, 8])),
        nights=small(rng.choice([2, 3])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_camp = Scenario(
    "camp_stay", "A riverside camp stay that turned out nothing like the booking",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_camp,
    [
        L(
            V("{greet}, {name} {g_bol}, कैंप में जो बताया था, वैसा कुछ नहीं था।",
              "{greet}, {name} {g_bol}, camp mein jo bataaya tha, waisa kuch nahin tha.",
              "{greet}, this is {name}; the camp was nothing like what was described."),
            V("{greet}, मैं {name} {g_bol} {city} से, बुकिंग {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, booking {ref} meri hai.",
              "{greet}, this is {name} from {city}; booking {ref} is mine."),
            V("{d1} को {village} के पास {nights} रात के लिए पहुँचे थे।",
              "{d1} ko {village} ke paas {nights} raat ke liye pahunche the.",
              "On {d1} we reached near {village} for {nights} nights."),
            V("{name} {g_bol}, {people} लोग थे, {total} दे {g_chuka} हूँ।",
              "{name} {g_bol}, {people} log the, {total} de {g_chuka} hoon.",
              "This is {name}; we were {people} people and I have paid {total}."),
        ),
        L(
            V("बुकिंग संख्या {ref} है और एक रात का {rate} था।",
              "Booking sankhya {ref} hai aur ek raat ka {rate} tha.",
              "The booking number is {ref} and one night was {rate}."),
            V("{advance} पहले ही भेज दिया था।",
              "{advance} pehle hi bhej diya tha.",
              "I had already sent {advance}."),
        ),
        L(
            V("तस्वीरों में नदी किनारे तंबू दिखाए गए थे।",
              "Tasveeron mein nadi kinaare tamboo dikhaaye gaye the.",
              "The photographs showed tents by the river."),
            V("हमें सड़क के पास वाले तंबू दे दिए गए।",
              "Hamen sadak ke paas waale tamboo de diye gaye.",
              "We were given the tents near the road."),
        ),
        OPT(
            V("गरम पानी का इंतज़ाम भी नहीं था।",
              "Garam paani ka intezaam bhi nahin tha.",
              "There was no hot water arrangement either."),
            V("रात में बहुत ठंड था।",
              "Raat mein bahut thand tha.",
              "It was very cold at night."),
        ),
        L(
            V("न हमने तंबू बदलवाने को कहा, न कोई झगड़ा किया।",
              "Na hamne tamboo badalvaane ko kaha, na koi jhagda kiya.",
              "We neither asked to change tents nor made a scene."),
            V("{ref} में जो लिखा था, वही माँगा था।",
              "{ref} mein jo likha tha, wahi maanga tha.",
              "We asked only for what was written in {ref}."),
        ),
        OPT(
            V("खाने में भी वही दिन भर एक चीज़ मिली।",
              "Khaane mein bhi wahi din bhar ek cheez mili.",
              "In the food too we got the same one thing all day."),
            V("बच्चों ने कुछ खाया ही नहीं।",
              "Bachchon ne kuch khaaya hi nahin.",
              "The children ate nothing at all."),
        ),
        OPT(
            V("अगर पूरा पैसा न लौटा सकें, तो आधा लौटा दीजिए।",
              "Agar poora paisa na lautaa saken, to aadha lautaa dijiye.",
              "If you cannot return the whole amount, return half."),
            V("इतना भी ठीक रहेगा।",
              "Itna bhi theek rahega.",
              "Even that will be all right."),
        ),
        OPT(
            V("वहाँ और दो परिवारों ने भी यही कहा था।",
              "Wahaan aur do parivaaron ne bhi yahi kaha tha.",
              "Two other families there had said the same thing."),
            V("सबका यही अनुभव रहा।",
              "Sabka yahi anubhav raha.",
              "Everyone had the same experience."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं आया, तो मैं समीक्षा लिख {g_dunga}।",
              "Agar {days} din mein jawaab nahin aaya, to main sameeksha likh {g_dunga}.",
              "If no reply comes within {days} days, I will write a review."),
            V("अगर {ref} पर कुछ लौटा दिया जाए, तो मामला ख़त्म।",
              "Agar {ref} par kuch lautaa diya jaaye, to maamla khatm.",
              "If something is refunded against {ref}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki kya ho sakta hai.",
              "Please tell me on {phone} what can be done."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_lostticket(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, city=S.pick(rng, E.CITY), train=S.pick(rng, E.TRAIN),
        fare=rupees(rng.choice([680, 950, 1400])),
        fine=rupees(rng.choice([200, 300, 500])),
        pnr=S.numeric_code(rng, 10, [3, 3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([6, 7]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_lostticket = Scenario(
    "duplicate_ticket", "Asking for a duplicate ticket after losing the printout",
    ["organisations", "amounts", "times", "digits", "negation", "condition"],
    b_lostticket,
    [
        L(
            V("{greet}, {name} {g_bol}, टिकट का काग़ज़ खो गया है।",
              "{greet}, {name} {g_bol}, ticket ka kaagaz kho gaya hai.",
              "{greet}, this is {name}; the ticket printout has been lost."),
            V("{greet}, मैं {name} {g_bol} {city} से, पी एन आर {pnr} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, pee en aar {pnr} mera hai.",
              "{greet}, this is {name} from {city}; PNR {pnr} is mine."),
            V("{d2} को {time} पर {train} से जाना है।",
              "{d2} ko {time} par {train} se jaana hai.",
              "I have to travel on {train} at {time} on {d2}."),
            V("{name} {g_bol}, {fare} का टिकट था, काग़ज़ नहीं मिल {g_raha}।",
              "{name} {g_bol}, {fare} ka ticket tha, kaagaz nahin mil {g_raha}.",
              "This is {name}; the ticket was {fare} and the printout cannot be found."),
        ),
        L(
            V("पी एन आर {pnr} है और {d1} को बुक किया था।",
              "pee en aar {pnr} hai aur {d1} ko book kiya tha.",
              "The PNR is {pnr} and it was booked on {d1}."),
            V("भुगतान का संदेश मेरे फ़ोन में है।",
              "Bhugtaan ka sandesh mere phone mein hai.",
              "The payment message is in my phone."),
        ),
        L(
            V("दूसरी नक़ल के लिए {fine} लगता है, ऐसा सुना था।",
              "Doosri naqal ke liye {fine} lagta hai, aisa suna tha.",
              "I had heard {fine} applies for a duplicate."),
            V("वह देने को तैयार हूँ।",
              "Wah dene ko taiyaar hoon.",
              "I am ready to pay that."),
        ),
        OPT(
            V("पहचान पत्र मेरे पास है, वही दिखा {g_dunga}।",
              "Pehchaan patra mere paas hai, wahi dikha {g_dunga}.",
              "I have my identity card and will show that."),
            V("नाम और उम्र सब मेल खाएँगे।",
              "Naam aur umar sab mel khaayenge.",
              "The name and age will all match."),
        ),
        L(
            V("न टिकट किसी और को दिया, न रद्द करवाया।",
              "Na ticket kisi aur ko diya, na radd karvaaya.",
              "I neither gave the ticket to anyone else nor cancelled it."),
            V("{pnr} पर सीट मेरे नाम ही है।",
              "{pnr} par seat mere naam hi hai.",
              "The seat on {pnr} is in my own name."),
        ),
        OPT(
            V("घर में सफ़ाई के दौरान काग़ज़ कहीं चला गया।",
              "Ghar mein safaai ke dauraan kaagaz kahin chala gaya.",
              "The paper went somewhere during the cleaning at home."),
            V("बहुत ढूँढा, नहीं मिला।",
              "Bahut dhoondha, nahin mila.",
              "I searched a lot and could not find it."),
        ),
        OPT(
            V("अगर मोबाइल पर दिखाने से काम चल जाए, तो बता दीजिए।",
              "Agar mobile par dikhaane se kaam chal jaaye, to bata dijiye.",
              "If showing it on the mobile will do, please tell me."),
            V("संदेश मेरे पास मौजूद है।",
              "Sandesh mere paas maujood hai.",
              "I have the message with me."),
        ),
        OPT(
            V("सफ़र ज़रूरी है, शादी में जाना है।",
              "Safar zaroori hai, shaadi mein jaana hai.",
              "The journey matters; I have to attend a wedding."),
            V("टिकट दोबारा लेना बहुत भारी पड़ेगा।",
              "Ticket dobaara lena bahut bhaari padega.",
              "Buying the ticket again would be a big burden."),
        ),
        L(
            V("अगर {days} दिन में नक़ल नहीं मिली, तो मैं स्टेशन पर आ {g_jaunga}।",
              "Agar {days} din mein naqal nahin mili, to main station par aa {g_jaunga}.",
              "If the duplicate does not come within {days} days, I will come to the station."),
            V("अगर {pnr} पर नक़ल बन जाए, तो मेरा काम हो जाएगा।",
              "Agar {pnr} par naqal ban jaaye, to mera kaam ho jaayega.",
              "If a duplicate is issued on {pnr}, my work is done."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि किस खिड़की पर जाना है।",
              "Kripya {phone} par bata dijiye ki kis khidki par jaana hai.",
              "Please tell me on {phone} which counter to go to."),
            V("काग़ज़ की सूची {phone} पर भेज दीजिए।",
              "Kaagaz ki soochi {phone} par bhej dijiye.",
              "Send the list of papers to {phone}."),
        ),
    ])


SCENARIOS = [sc_permit, sc_boat, sc_camp, sc_lostticket]
