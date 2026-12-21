# Dentists, eyes, vaccination slots, diet advice, hearing aids and blood banks.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small, weekday


def b_dental(rng):
    name, g, _ = S.gendered(rng)
    quoted = rng.randrange(30, 250) * 100
    asked = quoted + rng.randrange(10, 120) * 100
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        doctor=S.person(rng, "m"), quoted=num(quoted), asked=num(asked),
        extra=num(asked - quoted), d1=d1, d2=d2,
        file=S.alpha_code(rng, 2, 5, [2, 3, 2]), phone=S.phone(rng),
        sittings=small(rng.randrange(3, 10)),
        done=small(rng.randrange(1, 4)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_dental = Scenario(
    "dental_treatment", "A dental course whose cost keeps rising",
    ["health", "amounts", "dates", "negation", "condition", "self-correction"],
    b_dental,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, दाँत के इलाज का ख़र्चा बढ़ता जा रहा है।",
              "{greet}, main {name} {g_bol}, daant ke ilaaj ka kharcha badhta ja raha hai.",
              "{greet}, this is {name}; the cost of a dental treatment keeps rising."),
            V("{greet}, {name} {g_bol} {city} से, {hospital} में इलाज चल रहा है मेरा।",
              "{greet}, {name} {g_bol} {city} se, {hospital} mein ilaaj chal raha hai mera.",
              "{greet}, this is {name} from {city}; my treatment is going on at {hospital}."),
            V("फ़ाइल {file} पर {quoted} तय हुआ था, अब {asked} माँगा जा रहा है।",
              "File {file} par {quoted} tay hua tha, ab {asked} maanga ja raha hai.",
              "On file {file} the agreed figure was {quoted}, and now {asked} is being asked for."),
            V("{name} {g_bol}, {d1} को डॉक्टर {doctor} ने {sittings} सिटिंग बताई थीं।",
              "{name} {g_bol}, {d1} ko doctor {doctor} ne {sittings} sitting bataayi theen.",
              "This is {name}; on {d1} Doctor {doctor} said there would be {sittings} sittings."),
        ),
        L(
            V("फ़ाइल नंबर {file} है, और इलाज {d1} को शुरू हुआ था।",
              "File number {file} hai, aur ilaaj {d1} ko shuru hua tha.",
              "The file number is {file}, and the treatment began on {d1}."),
            V("{d1} को {hospital} में पहली सिटिंग हुई थी, डॉक्टर {doctor} ने देखा था।",
              "{d1} ko {hospital} mein pehli sitting hui thi, doctor {doctor} ne dekha tha.",
              "The first sitting was at {hospital} on {d1}, and Doctor {doctor} examined me."),
        ),
        L(
            V("पूरा इलाज {quoted} में तय हुआ था, {sittings} सिटिंग मिलाकर।",
              "Poora ilaaj {quoted} mein tay hua tha, {sittings} sitting milaakar.",
              "The whole treatment was agreed at {quoted}, counting all {sittings} sittings."),
            V("रक़म {asked} की नहीं, सॉरी, तय {quoted} हुआ था और अब {extra} ज़्यादा माँगा जा रहा है।",
              "Raqam {asked} ki nahin, sorry, tay {quoted} hua tha aur ab {extra} zyaada maanga ja raha hai.",
              "The amount is not {asked} — sorry, {quoted} was agreed and now {extra} more is being asked."),
        ),
        OPT(
            V("अब तक सिर्फ़ {done} सिटिंग हुई हैं, बाक़ी अभी बाक़ी हैं।",
              "Ab tak sirf {done} sitting hui hain, baaki abhi baaki hain.",
              "So far only {done} sittings have been done; the rest are still pending."),
            V("{d2} को तीसरी सिटिंग थी, उसी दिन नया ख़र्चा बताया गया।",
              "{d2} ko teesri sitting thi, usi din naya kharcha bataaya gaya.",
              "The third sitting was on {d2}, and that is the day the new cost was mentioned."),
        ),
        L(
            V("मैंने न इलाज बदलवाया, न {file} में कुछ और जुड़वाया।",
              "Maine na ilaaj badalvaaya, na {file} mein kuch aur judvaaya.",
              "I neither changed the treatment nor had anything added to {file}."),
            V("न मैंने महँगी चीज़ माँगी, न {d1} के बाद कोई नई शिकायत बताई।",
              "Na maine mehngi cheez maangi, na {d1} ke baad koi nayi shikaayat bataayi.",
              "I asked for nothing expensive, nor did I report any new complaint after {d1}."),
        ),
        OPT(
            V("डॉक्टर {doctor} ने {d1} को लिखकर दिया था कि {quoted} में सब हो जाएगा।",
              "Doctor {doctor} ne {d1} ko likhkar diya tha ki {quoted} mein sab ho jaayega.",
              "Doctor {doctor} gave it in writing on {d1} that everything would be done within {quoted}."),
            V("वो पर्चा अब भी मेरे पास है, {phone} पर फ़ोटो भेज {g_sakta}।",
              "Wo parcha ab bhi mere paas hai, {phone} par photo bhej {g_sakta}.",
              "I still have that slip; I can send a photograph from {phone}."),
        ),
        OPT(
            V("बीच में इलाज छोड़ा भी नहीं जा सकता, दाँत खुला पड़ा है।",
              "Beech mein ilaaj chhoda bhi nahin ja sakta, daant khula pada hai.",
              "The treatment cannot be abandoned midway either; the tooth is lying open."),
            V("{done} सिटिंग का पैसा मैं दे {g_chuka} हूँ, रसीद भी है।",
              "{done} sitting ka paisa main de {g_chuka} hoon, raseed bhi hai.",
              "I have paid for the {done} sittings already, and I have the receipts."),
        ),
        OPT(
            V("अगर {extra} बढ़ाना ही था तो {d1} को ही बता देते।",
              "Agar {extra} badhaana hi tha to {d1} ko hi bata dete.",
              "If the {extra} had to be added, it should have been said on {d1}."),
            V("मुझे {file} का पूरा हिसाब चाहिए, किस चीज़ के कितने पैसे हैं।",
              "Mujhe {file} ka poora hisaab chaahiye, kis cheez ke kitne paise hain.",
              "I want a full account of {file}, showing the charge for each item."),
        ),
        L(
            V("अगर {days} दिन में {file} का हिसाब नहीं मिला, तो मैं शिकायत {g_karunga}।",
              "Agar {days} din mein {file} ka hisaab nahin mila, to main shikaayat {g_karunga}.",
              "If I do not get the account for {file} within {days} days, I will complain."),
            V("{days} दिन में {quoted} पर काम पूरा कीजिए, वरना मैं दूसरा डॉक्टर देख {g_lunga}।",
              "{days} din mein {quoted} par kaam poora kijiye, warna main doosra doctor dekh {g_lunga}.",
              "Please finish the work for {quoted} within {days} days, otherwise I will look for another doctor."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि अगली सिटिंग कब है।",
              "Kripya {phone} par bata dijiye ki agli sitting kab hai.",
              "Please tell me on {phone} when the next sitting is."),
            V("{file} का बिल {phone} पर भेज दीजिए, मैं देखकर बात {g_karunga}।",
              "{file} ka bill {phone} par bhej dijiye, main dekhkar baat {g_karunga}.",
              "Please send the bill for {file} to {phone}; I will look at it and then talk."),
        ),
    ],
)


def b_eye(rng):
    name, g, _ = S.gendered(rng)
    paid = rng.randrange(20, 250) * 100
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        doctor=S.person(rng, "m"), paid=num(paid), d1=d1, d2=d2,
        file=S.alpha_code(rng, 2, 5, [2, 3, 2]), phone=S.phone(rng),
        relation=S.pick(rng, E.RELATION_M), patient=S.person(rng, "m"),
        age=small(rng.randrange(55, 85)),
        weeks=small(rng.randrange(2, 10)),
        days=small(rng.choice([3, 5, 7])),
        power=small(rng.choice([2, 3, 4, 5])), **g)


sc_eye = Scenario(
    "eye_checkup", "Spectacles made to the wrong prescription",
    ["health", "numbers", "dates", "negation", "condition", "self-correction"],
    b_eye,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, चश्मे का नंबर ग़लत बना दिया गया है।",
              "{greet}, main {name} {g_bol}, chashme ka number galat bana diya gaya hai.",
              "{greet}, this is {name}; the spectacles have been made to the wrong prescription."),
            V("{greet}, {name} {g_bol} {city} से, {hospital} से आँख की जाँच करवाई थी।",
              "{greet}, {name} {g_bol} {city} se, {hospital} se aankh ki jaanch karvaayi thi.",
              "{greet}, this is {name} from {city}; I had an eye test done at {hospital}."),
            V("फ़ाइल {file} पर {paid} का चश्मा बना था, और वो चल नहीं रहा।",
              "File {file} par {paid} ka chashma bana tha, aur wo chal nahin raha.",
              "Spectacles costing {paid} were made on file {file}, and they do not work."),
            V("{name} {g_bol}, मेरे {relation} {patient} को चश्मे से चक्कर आ रहे हैं।",
              "{name} {g_bol}, mere {relation} {patient} ko chashme se chakkar aa rahe hain.",
              "This is {name}; my {relation}, {patient}, is getting dizzy from the spectacles."),
        ),
        L(
            V("मरीज़ मेरे {relation} {patient} हैं, उम्र {age} साल।",
              "Mareez mere {relation} {patient} hain, umar {age} saal.",
              "The patient is my {relation}, {patient}, aged {age}."),
            V("{patient} की जाँच {d1} को डॉक्टर {doctor} ने की थी।",
              "{patient} ki jaanch {d1} ko doctor {doctor} ne ki thi.",
              "The examination of {patient} was done by Doctor {doctor} on {d1}."),
        ),
        L(
            V("{file} के पर्चे में नंबर {power} लिखा था, और चश्मा किसी और नंबर का बना है।",
              "{file} ke parche mein number {power} likha tha, aur chashma kisi aur number ka bana hai.",
              "The prescription on {file} said a power of {power}, and the spectacles were made to some other power."),
            V("नंबर {power} का नहीं, सॉरी, {file} में {power} ही था, पर बना कुछ और।",
              "Number {power} ka nahin, sorry, {file} mein {power} hi tha, par bana kuch aur.",
              "The power is not {power} — sorry, {file} said {power}, and something else was made."),
        ),
        OPT(
            V("{paid} मैंने {d1} को ही जमा कर दिए थे, रसीद मेरे पास है।",
              "{paid} maine {d1} ko hi jama kar diye the, raseed mere paas hai.",
              "I paid the {paid} on {d1} itself, and I have the receipt."),
            V("चश्मा {d2} को मिला था, और उसी दिन से दिक़्क़त शुरू हो गई।",
              "Chashma {d2} ko mila tha, aur usi din se dikkat shuru ho gayi.",
              "The spectacles were given on {d2}, and the trouble began that very day."),
        ),
        L(
            V("{patient} ने चश्मा गिराया नहीं, न किसी और से नंबर बदलवाया।",
              "{patient} ne chashma giraaya nahin, na kisi aur se number badalvaaya.",
              "{patient} has not dropped the spectacles, nor had the power changed elsewhere."),
            V("न फ़्रेम टूटा है, न {file} में कोई दूसरा नंबर लिखा है।",
              "Na frame toota hai, na {file} mein koi doosra number likha hai.",
              "The frame is not broken, and no other power is written in {file}."),
        ),
        OPT(
            V("डॉक्टर {doctor} को {d2} को दिखाया था, उन्होंने दोबारा जाँच की बात कही।",
              "Doctor {doctor} ko {d2} ko dikhaaya tha, unhone dobaara jaanch ki baat kahi.",
              "I showed it to Doctor {doctor} on {d2}, and he spoke of a fresh examination."),
            V("{weeks} हफ़्ते से {patient} ठीक से पढ़ भी नहीं पा रहे।",
              "{weeks} hafte se {patient} theek se padh bhi nahin pa rahe.",
              "For {weeks} weeks {patient} has not even been able to read properly."),
        ),
        OPT(
            V("इस उम्र में {age} साल के आदमी के लिए ये बहुत तकलीफ़ है।",
              "Is umar mein {age} saal ke aadmi ke liye ye bahut takleef hai.",
              "For a man of {age}, this is a great hardship."),
            V("सीढ़ी चढ़ने-उतरने में डर लगता है, गिरने का ख़तरा है।",
              "Seedhi chadhne-utarne mein dar lagta hai, girne ka khatra hai.",
              "There is fear in going up and down stairs; there is a risk of falling."),
        ),
        OPT(
            V("या तो {power} नंबर का नया चश्मा बनाइए, या {paid} वापस कीजिए।",
              "Ya to {power} number ka naya chashma banaaiye, ya {paid} waapas kijiye.",
              "Either make new spectacles to power {power}, or refund the {paid}."),
            V("दोबारा जाँच का पैसा मैं नहीं {g_dunga}, ग़लती आपकी तरफ़ से है।",
              "Dobaara jaanch ka paisa main nahin {g_dunga}, galati aapki taraf se hai.",
              "I will not pay for a second examination; the mistake is on your side."),
        ),
        L(
            V("अगर {days} दिन में {file} पर चश्मा ठीक नहीं हुआ, तो मैं शिकायत {g_karunga}।",
              "Agar {days} din mein {file} par chashma theek nahin hua, to main shikaayat {g_karunga}.",
              "If the spectacles on {file} are not corrected within {days} days, I will complain."),
            V("{days} दिन में {paid} वापस कीजिए, वरना मुझे आगे जाना पड़ेगा।",
              "{days} din mein {paid} waapas kijiye, warna mujhe aage jaana padega.",
              "Please refund the {paid} within {days} days, otherwise I will have to take it further."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि दोबारा जाँच कब होगी।",
              "Kripya {phone} par bata dijiye ki dobaara jaanch kab hogi.",
              "Please tell me on {phone} when the re-examination will take place."),
            V("{file} का पर्चा {phone} पर भेज दीजिए, मुझे रिकॉर्ड चाहिए।",
              "{file} ka parcha {phone} par bhej dijiye, mujhe record chaahiye.",
              "Please send the prescription from {file} to {phone}; I need it for my records."),
        ),
    ],
)


def b_vaccine(rng):
    name, g, _ = S.gendered(rng)
    fee = rng.choice([250, 400, 600, 800, 1200])
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), fee=num(fee), d1=d1, d2=d2,
        child=S.person(rng, "f"), phone=S.phone(rng),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        months=small(rng.randrange(2, 13)),
        time=clock(rng.choice([9, 10, 11]), rng.choice([0, 15, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])),
        dose=small(rng.choice([1, 2, 3])), **g)


sc_vaccine = Scenario(
    "vaccination_slot", "A vaccination slot booked and then cancelled",
    ["health", "times", "amounts", "negation", "condition", "self-correction"],
    b_vaccine,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, टीके की अपॉइंटमेंट कैंसल हो गई है।",
              "{greet}, main {name} {g_bol}, teeke ki appointment cancel ho gayi hai.",
              "{greet}, this is {name}; a vaccination appointment has been cancelled."),
            V("{greet}, {name} {g_bol} {locality} से, {hospital} में स्लॉट बुक किया था।",
              "{greet}, {name} {g_bol} {locality} se, {hospital} mein slot book kiya tha.",
              "{greet}, this is {name} from {locality}; I had booked a slot at {hospital}."),
            V("रेफ़रेंस {ref} पर {d1} को {time} का स्लॉट मिला था।",
              "Reference {ref} par {d1} ko {time} ka slot mila tha.",
              "On reference {ref} I was given a slot at {time} on {d1}."),
            V("{name} {g_bol}, {child} का {dose} नंबर टीका लगना था।",
              "{name} {g_bol}, {child} ka {dose} number teeka lagna tha.",
              "This is {name}; dose number {dose} was due for {child}."),
        ),
        L(
            V("बच्ची का नाम {child} है, और उम्र {months} महीने है।",
              "Bachchi ka naam {child} hai, aur umar {months} mahine hai.",
              "The child's name is {child}, and she is {months} months old."),
            V("{child} को {dose} नंबर की ख़ुराक {d1} को लगनी थी।",
              "{child} ko {dose} number ki khuraak {d1} ko lagni thi.",
              "{child} was to be given dose number {dose} on {d1}."),
        ),
        L(
            V("{d1} को {time} पहुँचे तो कहा गया कि स्टॉक ख़त्म है।",
              "{d1} ko {time} pahunche to kaha gaya ki stock khatam hai.",
              "We reached at {time} on {d1} and were told the stock had run out."),
            V("समय {time} का नहीं, सॉरी, {time} ही था, और हम वक़्त पर पहुँचे थे।",
              "Samay {time} ka nahin, sorry, {time} hi tha, aur hum waqt par pahunche the.",
              "The time was not {time} — sorry, it was {time} — and we reached on time."),
        ),
        OPT(
            V("{fee} की फ़ीस पहले ही ऑनलाइन भर दी गई थी।",
              "{fee} ki fees pehle hi online bhar di gayi thi.",
              "The fee of {fee} had already been paid online."),
            V("पैसा {d1} को कट गया था, और टीका लगा ही नहीं।",
              "Paisa {d1} ko kat gaya tha, aur teeka laga hi nahin.",
              "The money was deducted on {d1}, and the vaccination never happened."),
        ),
        L(
            V("हमने स्लॉट कैंसल नहीं किया, और न ही {d1} के बाद दोबारा बुक किया।",
              "Humne slot cancel nahin kiya, aur na hi {d1} ke baad dobaara book kiya.",
              "We did not cancel the slot, nor did we book again after {d1}."),
            V("न {ref} पर कोई और तारीख़ दी गई, न कोई फ़ोन आया।",
              "Na {ref} par koi aur taareekh di gayi, na koi phone aaya.",
              "No other date was given on {ref}, and no call came."),
        ),
        OPT(
            V("{d2} को दोबारा गए थे, तब भी वही जवाब मिला।",
              "{d2} ko dobaara gaye the, tab bhi wahi jawaab mila.",
              "We went again on {d2}, and got the same answer."),
            V("{hospital} के काउंटर पर हर बार अलग बात बताई जाती है।",
              "{hospital} ke counter par har baar alag baat bataayi jaati hai.",
              "At the {hospital} counter a different thing is said each time."),
        ),
        OPT(
            V("{months} महीने की बच्ची को बार-बार लेकर आना आसान नहीं है।",
              "{months} mahine ki bachchi ko baar-baar lekar aana aasaan nahin hai.",
              "Bringing a {months}-month-old child again and again is not easy."),
            V("टीके का समय निकल गया तो {dose} नंबर की ख़ुराक बेकार हो जाएगी।",
              "Teeke ka samay nikal gaya to {dose} number ki khuraak bekaar ho jaayegi.",
              "If the window passes, dose number {dose} will be of no use."),
        ),
        OPT(
            V("या तो नई तारीख़ दीजिए, या {fee} वापस कर दीजिए।",
              "Ya to nayi taareekh dijiye, ya {fee} waapas kar dijiye.",
              "Either give a new date, or refund the {fee}."),
            V("स्टॉक आ जाए तो {phone} पर बता दीजिए, मैं उसी दिन आ {g_jaunga}।",
              "Stock aa jaaye to {phone} par bata dijiye, main usi din aa {g_jaunga}.",
              "When the stock comes, tell me on {phone} and I will come the same day."),
        ),
        L(
            V("अगर {days} दिन में {ref} पर नई तारीख़ नहीं मिली, तो मैं सीएमओ को लिख {g_dunga}।",
              "Agar {days} din mein {ref} par nayi taareekh nahin mili, to main CMO ko likh {g_dunga}.",
              "If no new date is given on {ref} within {days} days, I will write to the CMO."),
            V("{days} दिन में {fee} वापस कीजिए, वरना मुझे शिकायत करनी पड़ेगी।",
              "{days} din mein {fee} waapas kijiye, warna mujhe shikaayat karni padegi.",
              "Please refund the {fee} within {days} days, otherwise I will have to complain."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि टीका कब लग पाएगा।",
              "Kripya {phone} par bata dijiye ki teeka kab lag paayega.",
              "Please tell me on {phone} when the vaccination can be done."),
            V("{ref} का स्टेटस {phone} पर अपडेट करवा दीजिए।",
              "{ref} ka status {phone} par update karva dijiye.",
              "Please have the status of {ref} updated to {phone}."),
        ),
    ],
)


def b_diet(rng):
    name, g, _ = S.gendered(rng)
    paid = rng.randrange(15, 120) * 100
    sessions = rng.randrange(4, 14)
    done = rng.randrange(1, sessions - 1)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        doctor=S.person(rng, "f"), paid=num(paid),
        sessions=small(sessions), done=small(done),
        left=small(sessions - done), d1=d1, d2=d2,
        rcpt=S.alpha_code(rng, 2, 5, [2, 3, 2]), phone=S.phone(rng),
        weeks=small(rng.randrange(2, 12)),
        refund=num(int(paid * (sessions - done) / sessions // 100) * 100),
        days=small(rng.choice([3, 5, 7])), **g)


sc_diet = Scenario(
    "diet_consultation", "A diet programme paid for and then abandoned",
    ["health", "amounts", "numbers", "negation", "condition", "self-correction"],
    b_diet,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, डाइट का प्रोग्राम बीच में ही रुक गया है।",
              "{greet}, main {name} {g_bol}, diet ka program beech mein hi ruk gaya hai.",
              "{greet}, this is {name}; a diet programme has stopped halfway."),
            V("{greet}, {name} {g_bol} {city} से, {hospital} से डाइट प्लान लिया था।",
              "{greet}, {name} {g_bol} {city} se, {hospital} se diet plan liya tha.",
              "{greet}, this is {name} from {city}; I had taken a diet plan from {hospital}."),
            V("रसीद {rcpt} पर {sessions} सेशन का {paid} लिया गया था।",
              "Raseed {rcpt} par {sessions} session ka {paid} liya gaya tha.",
              "On receipt {rcpt}, {paid} was taken for {sessions} sessions."),
            V("{name} {g_bol}, {done} सेशन के बाद किसी ने फ़ोन ही नहीं किया।",
              "{name} {g_bol}, {done} session ke baad kisi ne phone hi nahin kiya.",
              "This is {name}; after {done} sessions nobody has called at all."),
        ),
        L(
            V("रसीद नंबर {rcpt} है, और प्लान {d1} को शुरू हुआ था।",
              "Raseed number {rcpt} hai, aur plan {d1} ko shuru hua tha.",
              "The receipt number is {rcpt}, and the plan started on {d1}."),
            V("{d1} को डॉक्टर {doctor} ने {sessions} सेशन का प्लान बनाया था।",
              "{d1} ko doctor {doctor} ne {sessions} session ka plan banaaya tha.",
              "On {d1} Doctor {doctor} drew up a plan of {sessions} sessions."),
        ),
        L(
            V("अब तक {done} सेशन हुए हैं, और {left} बाक़ी हैं।",
              "Ab tak {done} session hue hain, aur {left} baaki hain.",
              "So far {done} sessions have taken place, and {left} are left."),
            V("संख्या {done} की नहीं, सॉरी, {done} ही हुए हैं, {left} अब भी बाक़ी हैं।",
              "Sankhya {done} ki nahin, sorry, {done} hi hue hain, {left} ab bhi baaki hain.",
              "The number is not {done} — sorry, exactly {done} have happened, and {left} remain."),
        ),
        OPT(
            V("{d2} के बाद न कोई डाइट चार्ट आया, न कोई फ़ॉलो अप।",
              "{d2} ke baad na koi diet chart aaya, na koi follow up.",
              "After {d2} neither a diet chart came nor any follow-up."),
            V("{weeks} हफ़्ते से {hospital} का फ़ोन ही नहीं उठता।",
              "{weeks} hafte se {hospital} ka phone hi nahin uthta.",
              "For {weeks} weeks nobody at {hospital} has answered the phone."),
        ),
        L(
            V("मैंने एक भी सेशन कैंसल नहीं किया, हर बार समय पर {g_gaya} हूँ।",
              "Maine ek bhi session cancel nahin kiya, har baar samay par {g_gaya} hoon.",
              "I did not cancel a single session; I went on time every time."),
            V("न {rcpt} पर कोई पैसा बाक़ी है, न मैंने प्लान बदलवाया।",
              "Na {rcpt} par koi paisa baaki hai, na maine plan badalvaaya.",
              "No money is outstanding on {rcpt}, nor did I have the plan changed."),
        ),
        OPT(
            V("डॉक्टर {doctor} ने {d1} को कहा था कि हफ़्ते में एक बार मिलेंगे।",
              "Doctor {doctor} ne {d1} ko kaha tha ki hafte mein ek baar milenge.",
              "Doctor {doctor} said on {d1} that we would meet once a week."),
            V("{doctor} मैम अब अस्पताल में हैं ही नहीं, ऐसा {d2} को बताया गया।",
              "{doctor} ma'am ab aspataal mein hain hi nahin, aisa {d2} ko bataaya gaya.",
              "I was told on {d2} that Doctor {doctor} is no longer at the hospital at all."),
        ),
        OPT(
            V("वज़न और शुगर दोनों की वजह से ये प्लान ज़रूरी था।",
              "Wazan aur sugar dono ki wajah se ye plan zaroori tha.",
              "This plan was necessary because of both my weight and my sugar."),
            V("बीच में छोड़ने से फ़ायदा नहीं, उल्टा नुक़सान हो रहा है।",
              "Beech mein chhodne se faayda nahin, ulta nuksaan ho raha hai.",
              "Stopping halfway is of no benefit; it is doing harm instead."),
        ),
        OPT(
            V("या तो {left} सेशन करवाइए, या {refund} वापस कीजिए।",
              "Ya to {left} session karvaaiye, ya {refund} waapas kijiye.",
              "Either arrange the {left} sessions, or refund {refund}."),
            V("मुझे पूरा {paid} नहीं चाहिए, सिर्फ़ {refund} की बात कर {g_raha} हूँ।",
              "Mujhe poora {paid} nahin chaahiye, sirf {refund} ki baat kar {g_raha} hoon.",
              "I do not want the whole {paid}; I am only talking about {refund}."),
        ),
        L(
            V("अगर {days} दिन में {rcpt} पर कुछ तय नहीं हुआ, तो मैं शिकायत {g_karunga}।",
              "Agar {days} din mein {rcpt} par kuch tay nahin hua, to main shikaayat {g_karunga}.",
              "If nothing is settled on {rcpt} within {days} days, I will complain."),
            V("{days} दिन में {refund} भेजिए, वरना मुझे उपभोक्ता फ़ोरम जाना पड़ेगा।",
              "{days} din mein {refund} bhejiye, warna mujhe upbhokta forum jaana padega.",
              "Please send the {refund} within {days} days, otherwise I will have to go to the consumer forum."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि सेशन कब से शुरू होंगे।",
              "Kripya {phone} par bata dijiye ki session kab se shuru honge.",
              "Please tell me on {phone} from when the sessions will restart."),
            V("{rcpt} का हिसाब {phone} पर भेज दीजिए।",
              "{rcpt} ka hisaab {phone} par bhej dijiye.",
              "Please send the account for {rcpt} to {phone}."),
        ),
    ],
)


def b_hearing(rng):
    name, g, _ = S.gendered(rng)
    paid = rng.randrange(80, 600) * 100
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        hospital=S.pick(rng, E.HOSPITAL), paid=num(paid), d1=d1, d2=d2,
        relation=S.pick(rng, E.RELATION_M), patient=S.person(rng, "m"),
        age=small(rng.randrange(62, 88)), phone=S.phone(rng),
        bill=S.alpha_code(rng, 2, 5, [2, 3, 2]),
        months=small(rng.choice([6, 12, 18, 24])),
        weeks=small(rng.randrange(2, 10)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_hearing = Scenario(
    "hearing_aid", "A hearing aid that whistles and nobody will fix",
    ["health", "amounts", "dates", "negation", "condition", "self-correction"],
    b_hearing,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, कान की मशीन ठीक से काम नहीं कर रही।",
              "{greet}, main {name} {g_bol}, kaan ki machine theek se kaam nahin kar rahi.",
              "{greet}, this is {name}; a hearing aid is not working properly."),
            V("{greet}, {name} {g_bol} {city} से, {shop} से हियरिंग एड ली थी।",
              "{greet}, {name} {g_bol} {city} se, {shop} se hearing aid li thi.",
              "{greet}, this is {name} from {city}; I bought a hearing aid from {shop}."),
            V("बिल {bill} पर {paid} की मशीन {d1} को ली थी।",
              "Bill {bill} par {paid} ki machine {d1} ko li thi.",
              "On bill {bill} I bought a machine worth {paid} on {d1}."),
            V("{name} {g_bol}, मेरे {relation} {patient} को मशीन से सीटी सुनाई देती है।",
              "{name} {g_bol}, mere {relation} {patient} ko machine se seeti sunaayi deti hai.",
              "This is {name}; my {relation}, {patient}, hears a whistle from the machine."),
        ),
        L(
            V("मशीन मेरे {relation} {patient} के लिए ली थी, उम्र {age} साल है।",
              "Machine mere {relation} {patient} ke liye li thi, umar {age} saal hai.",
              "The machine was bought for my {relation}, {patient}, who is {age}."),
            V("{patient} की जाँच {hospital} में हुई थी, फिर मशीन ली गई।",
              "{patient} ki jaanch {hospital} mein hui thi, phir machine li gayi.",
              "{patient} was tested at {hospital}, and then the machine was bought."),
        ),
        L(
            V("{d1} को {paid} देकर मशीन ली थी, और {months} महीने की वारंटी थी।",
              "{d1} ko {paid} dekar machine li thi, aur {months} mahine ki warranty thi.",
              "On {d1} I paid {paid} for the machine, and there was a {months}-month warranty."),
            V("रक़म {paid} की थी, सॉरी, {paid} ही दी थी, बिल {bill} पर लिखा है।",
              "Raqam {paid} ki thi, sorry, {paid} hi di thi, bill {bill} par likha hai.",
              "The amount was {paid} — sorry, {paid} is what I paid, and it is written on bill {bill}."),
        ),
        OPT(
            V("{d2} से मशीन में तेज़ सीटी बजने लगी है।",
              "{d2} se machine mein tez seeti bajne lagi hai.",
              "Since {d2} the machine has started whistling loudly."),
            V("{patient} अब मशीन पहनना ही नहीं चाहते, कान में दर्द होता है।",
              "{patient} ab machine pehanna hi nahin chaahte, kaan mein dard hota hai.",
              "{patient} no longer wants to wear the machine at all; it hurts his ear."),
        ),
        L(
            V("मशीन गिरी नहीं, न पानी में भीगी, न किसी और से खुलवाई।",
              "Machine giri nahin, na paani mein bheegi, na kisi aur se khulvaayi.",
              "The machine was not dropped, did not get wet, and was not opened by anyone else."),
            V("न {bill} पर कोई पैसा बाक़ी है, न वारंटी ख़त्म हुई है।",
              "Na {bill} par koi paisa baaki hai, na warranty khatam hui hai.",
              "No money is outstanding on {bill}, and the warranty has not expired."),
        ),
        OPT(
            V("{shop} पर {weeks} हफ़्ते में दो बार जा {g_chuka} हूँ।",
              "{shop} par {weeks} hafte mein do baar ja {g_chuka} hoon.",
              "I have been to {shop} twice in {weeks} weeks."),
            V("हर बार कहा जाता है कि कंपनी में भेजनी पड़ेगी, और भेजी नहीं जाती।",
              "Har baar kaha jaata hai ki company mein bhejni padegi, aur bheji nahin jaati.",
              "Each time I am told it will have to be sent to the company, and it never is."),
        ),
        OPT(
            V("{age} साल की उम्र में सुनाई न देना बहुत तकलीफ़ देता है।",
              "{age} saal ki umar mein sunaayi na dena bahut takleef deta hai.",
              "At {age}, not being able to hear is a great hardship."),
            V("घर में बात करना भी मुश्किल हो गया है, हर बात दोहरानी पड़ती है।",
              "Ghar mein baat karna bhi mushkil ho gaya hai, har baat dohraani padti hai.",
              "Even talking at home has become difficult; everything has to be repeated."),
        ),
        OPT(
            V("वारंटी {months} महीने की है, तो मरम्मत मुफ़्त होनी चाहिए।",
              "Warranty {months} mahine ki hai, to marammat muft honi chaahiye.",
              "The warranty is for {months} months, so the repair should be free."),
            V("अगर ठीक नहीं हो सकती तो {paid} वापस कर दीजिए।",
              "Agar theek nahin ho sakti to {paid} waapas kar dijiye.",
              "If it cannot be repaired, please refund the {paid}."),
        ),
        L(
            V("अगर {days} दिन में {bill} पर मशीन ठीक नहीं हुई, तो मैं शिकायत {g_karunga}।",
              "Agar {days} din mein {bill} par machine theek nahin hui, to main shikaayat {g_karunga}.",
              "If the machine on {bill} is not fixed within {days} days, I will complain."),
            V("{days} दिन में कंपनी भेजिए, वरना मुझे उपभोक्ता फ़ोरम जाना पड़ेगा।",
              "{days} din mein company bhejiye, warna mujhe upbhokta forum jaana padega.",
              "Please send it to the company within {days} days, otherwise I will go to the consumer forum."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि मशीन कब तक वापस आएगी।",
              "Kripya {phone} par bata dijiye ki machine kab tak waapas aayegi.",
              "Please tell me on {phone} by when the machine will come back."),
            V("{bill} की कॉपी चाहिए हो तो {phone} पर बता दीजिए।",
              "{bill} ki copy chaahiye ho to {phone} par bata dijiye.",
              "If you need a copy of {bill}, tell me on {phone}."),
        ),
    ],
)


def b_blood(rng):
    name, g, _ = S.gendered(rng)
    units = rng.randrange(1, 5)
    fee = rng.choice([500, 800, 1200, 1500])
    d1, d2 = S.two_dates(rng, 1, 10)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        patient=S.person(rng), relation=S.pick(rng, E.RELATION_F),
        units=small(units), fee=num(fee), total=num(fee * units),
        d1=d1, d2=d2, file=S.alpha_code(rng, 2, 5, [2, 3, 2]),
        phone=S.phone(rng), donor=S.person(rng, "m"),
        time=clock(rng.choice([10, 11, 4, 5]), rng.choice([0, 30]),
                   rng.choice(["subah", "shaam"])),
        days=small(rng.choice([1, 2, 3])), **g)


sc_blood = Scenario(
    "blood_bank", "Blood promised for an operation and then refused",
    ["health", "numbers", "times", "negation", "condition", "self-correction"],
    b_blood,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, ब्लड बैंक से ख़ून नहीं मिल रहा।",
              "{greet}, main {name} {g_bol}, blood bank se khoon nahin mil raha.",
              "{greet}, this is {name}; the blood bank is not giving us blood."),
            V("{greet}, {name} {g_bol} {city} से, {hospital} में ऑपरेशन होना है।",
              "{greet}, {name} {g_bol} {city} se, {hospital} mein operation hona hai.",
              "{greet}, this is {name} from {city}; an operation is due at {hospital}."),
            V("फ़ाइल {file} पर {units} यूनिट ख़ून चाहिए, और कोई सुन नहीं रहा।",
              "File {file} par {units} unit khoon chaahiye, aur koi sun nahin raha.",
              "On file {file} we need {units} units of blood, and nobody is listening."),
            V("{name} {g_bol}, मेरी {relation} {patient} का ऑपरेशन {d1} को है।",
              "{name} {g_bol}, meri {relation} {patient} ka operation {d1} ko hai.",
              "This is {name}; the operation of my {relation}, {patient}, is on {d1}."),
        ),
        L(
            V("मरीज़ मेरी {relation} {patient} हैं, फ़ाइल नंबर {file} है।",
              "Mareez meri {relation} {patient} hain, file number {file} hai.",
              "The patient is my {relation}, {patient}, and the file number is {file}."),
            V("{patient} का ऑपरेशन {d1} को {time} तय है।",
              "{patient} ka operation {d1} ko {time} tay hai.",
              "The operation of {patient} is fixed for {time} on {d1}."),
        ),
        L(
            V("{file} पर {units} यूनिट चाहिए, और इसके लिए {total} भी जमा कर दिए।",
              "{file} par {units} unit chaahiye, aur iske liye {total} bhi jama kar diye.",
              "On {file} we need {units} units, and we have deposited {total} for it."),
            V("संख्या {units} की नहीं, सॉरी, {file} पर {units} यूनिट ही चाहिए, {fee} प्रति यूनिट।",
              "Sankhya {units} ki nahin, sorry, {file} par {units} unit hi chaahiye, {fee} prati unit.",
              "The number is not {units} — sorry, on {file} we need exactly {units} units, at {fee} per unit."),
        ),
        OPT(
            V("हमने {donor} को डोनर के तौर पर भी भेजा था {d2} को।",
              "Humne {donor} ko donor ke taur par bhi bheja tha {d2} ko.",
              "We also sent {donor} as a donor on {d2}."),
            V("{donor} ने ख़ून दे भी दिया, फिर भी कार्ड नहीं बना।",
              "{donor} ne khoon de bhi diya, phir bhi card nahin bana.",
              "{donor} even gave blood, and still no card was made."),
        ),
        L(
            V("हमने कोई काग़ज़ कम नहीं दिया, सब कुछ {d2} को जमा कर दिया था।",
              "Humne koi kaagaz kam nahin diya, sab kuch {d2} ko jama kar diya tha.",
              "We left no paper short; everything was submitted on {d2}."),
            V("न {file} में कोई कमी है, न {total} में कुछ बाक़ी है।",
              "Na {file} mein koi kami hai, na {total} mein kuch baaki hai.",
              "There is no shortcoming in {file}, and nothing is outstanding on the {total}."),
        ),
        OPT(
            V("{d2} को काउंटर पर कहा गया कि स्टॉक है, आज मना कर दिया।",
              "{d2} ko counter par kaha gaya ki stock hai, aaj mana kar diya.",
              "On {d2} the counter said there was stock, and today they refused."),
            V("हर बार अलग अफ़सर अलग बात कहता है।",
              "Har baar alag afsar alag baat kehta hai.",
              "Each time a different officer says a different thing."),
        ),
        OPT(
            V("ऑपरेशन {time} का है, उससे पहले ख़ून पहुँचना ज़रूरी है।",
              "Operation {time} ka hai, usse pehle khoon pahunchna zaroori hai.",
              "The operation is at {time}, and the blood must reach before that."),
            V("डॉक्टर ने साफ़ कहा है कि {units} यूनिट के बिना ऑपरेशन नहीं होगा।",
              "Doctor ne saaf kaha hai ki {units} unit ke bina operation nahin hoga.",
              "The doctor has said plainly that without {units} units the operation will not happen."),
        ),
        OPT(
            V("अगर यहाँ नहीं है तो किसी और ब्लड बैंक का पता बता दीजिए।",
              "Agar yahaan nahin hai to kisi aur blood bank ka pata bata dijiye.",
              "If it is not available here, please give me the address of another blood bank."),
            V("{total} वापस भी नहीं कर रहे, और ख़ून भी नहीं दे रहे।",
              "{total} waapas bhi nahin kar rahe, aur khoon bhi nahin de rahe.",
              "They are neither refunding the {total} nor giving the blood."),
        ),
        L(
            V("अगर {days} दिन में {file} पर ख़ून नहीं मिला, तो मैं सीएमओ से {g_milunga}।",
              "Agar {days} din mein {file} par khoon nahin mila, to main CMO se {g_milunga}.",
              "If we do not get the blood on {file} within {days} days, I will meet the CMO."),
            V("{days} दिन में {units} यूनिट का इंतज़ाम कीजिए, ऑपरेशन रुका हुआ है।",
              "{days} din mein {units} unit ka intezaam kijiye, operation ruka hua hai.",
              "Please arrange the {units} units within {days} days; the operation is held up."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि ख़ून कब तक मिलेगा।",
              "Kripya {phone} par bata dijiye ki khoon kab tak milega.",
              "Please tell me on {phone} by when the blood will be available."),
            V("{file} का स्टेटस {phone} पर बता दीजिए, हम तैयार बैठे हैं।",
              "{file} ka status {phone} par bata dijiye, hum taiyaar baithe hain.",
              "Please tell me the status of {file} on {phone}; we are sitting ready."),
        ),
    ],
)


SCENARIOS = [sc_dental, sc_eye, sc_vaccine, sc_diet, sc_hearing, sc_blood]
