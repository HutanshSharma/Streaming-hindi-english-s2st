# Hospitals, labs, pharmacies and clinics.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small, weekday


# --------------------------------------------------------------------------
# Booking an appointment for an elderly patient
# --------------------------------------------------------------------------

def b_appt(rng):
    name, g, _ = S.gendered(rng)
    d1 = S.a_date(rng)
    wd1 = rng.randrange(0, 5)
    wd2 = (wd1 + rng.choice([1, 2])) % 6
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL),
        doctor=S.person(rng, "m"), dept=S.pick(rng, E.DEPARTMENT),
        patient=S.person(rng, "m"), relation=S.pick(rng, E.RELATION_M),
        age=small(rng.randrange(58, 86)), d1=d1,
        day1=weekday(wd1), day2=weekday(wd2),
        time=clock(rng.choice([9, 10, 11, 4, 5]), rng.choice([0, 15, 30]),
                   rng.choice(["subah", "shaam"])),
        file=S.alpha_code(rng, 2, 4, [2, 2, 2]),
        med=S.pick(rng, E.MEDICINE), fee=num(rng.choice([500, 600, 800, 1000])),
        phone=S.phone(rng), city=S.pick(rng, E.CITY), **g)


sc_appt = Scenario(
    "hospital_appointment", "Booking a hospital appointment",
    ["health", "dates", "times", "negation", "condition", "self-correction"],
    b_appt,
    [
        L(
            V("{greet}, मुझे डॉक्टर {doctor} के साथ अपॉइंटमेंट बुक करनी है।",
              "{greet}, mujhe doctor {doctor} ke saath appointment book karni hai.",
              "{greet}, I need to book an appointment with Doctor {doctor}."),
            V("{greet}, मैं {name} {g_bol} {city} से, {hospital} में अपॉइंटमेंट चाहिए।",
              "{greet}, main {name} {g_bol} {city} se, {hospital} mein appointment chaahiye.",
              "{greet}, this is {name} from {city}; I need an appointment at {hospital}."),
        ),
        L(
            V("वो {dept} में बैठते हैं, {hospital} की पुरानी बिल्डिंग में।",
              "Wo {dept} mein baithte hain, {hospital} ki purani building mein.",
              "He sits in {dept}, in the old building of {hospital}."),
            V("{dept} वाले डॉक्टर {doctor} से ही दिखाना है, किसी और से नहीं।",
              "{dept} waale doctor {doctor} se hi dikhaana hai, kisi aur se nahin.",
              "I want to see Doctor {doctor} in {dept} only, nobody else."),
        ),
        L(
            V("मरीज़ मेरे {relation} हैं, नाम है {patient}, उम्र {age} साल।",
              "Mareez mere {relation} hain, naam hai {patient}, umar {age} saal.",
              "The patient is my {relation}; the name is {patient}, aged {age}."),
            V("{patient} को दिखाना है, वो {age} साल के हैं और चल नहीं पाते।",
              "{patient} ko dikhaana hai, wo {age} saal ke hain aur chal nahin paate.",
              "I need to have {patient} seen; he is {age} and cannot walk."),
        ),
        L(
            V("पिछली बार उनका ईसीजी {d1} को हुआ था, रिपोर्ट मेरे पास है।",
              "Pichhli baar unka ECG {d1} ko hua tha, report mere paas hai.",
              "The last time, his ECG was done on {d1}, and I have the report."),
            V("फ़ाइल नंबर {file} है, {d1} की सारी जाँच उसी में लगी है।",
              "File number {file} hai, {d1} ki saari jaanch usi mein lagi hai.",
              "The file number is {file}; all the tests from {d1} are attached in it."),
        ),
        L(
            V("क्या आप {day1} को {time} का टाइम दे सकते हैं?",
              "Kya aap {day1} ko {time} ka time de sakte hain?",
              "Can you give me a slot on {day1} at {time}?"),
            V("अरे नहीं, {day1} को तो उनका डायलिसिस होता है, {day2} कर दीजिए।",
              "Are nahin, {day1} ko to unka dialysis hota hai, {day2} kar dijiye.",
              "Oh no, his dialysis is on {day1} — please make it {day2}."),
        ),
        OPT(
            V("और प्लीज़ एक बात नोट कर लीजिए, उन्हें {med} से एलर्जी है।",
              "Aur please ek baat note kar lijiye, unhein {med} se allergy hai.",
              "And please note one thing: he is allergic to {med}."),
            V("{med} बिल्कुल नहीं देनी है, पिछली बार बहुत दिक़्क़त हो गई थी।",
              "{med} bilkul nahin deni hai, pichhli baar bahut dikkat ho gayi thi.",
              "{med} must not be given at all; last time it caused a lot of trouble."),
        ),
        OPT(
            V("कंसल्टेशन फ़ीस {fee} ही है न, या सीनियर सिटिज़न को छूट मिलती है?",
              "Consultation fees {fee} hi hai na, ya senior citizen ko chhoot milti hai?",
              "The consultation fee is {fee}, isn't it, or is there a discount for senior citizens?"),
            V("{fee} मैं काउंटर पर ही दे {g_dunga}, कार्ड चलता है या कैश चाहिए?",
              "{fee} main counter par hi de {g_dunga}, card chalta hai ya cash chaahiye?",
              "I will pay the {fee} at the counter; do you take cards or is cash needed?"),
        ),
        OPT(
            V("व्हीलचेयर का इंतज़ाम हो जाएगा क्या, {patient} सीढ़ी नहीं चढ़ पाते?",
              "Wheelchair ka intezaam ho jaayega kya, {patient} seedhi nahin chadh paate?",
              "Could a wheelchair be arranged, since {patient} cannot climb stairs?"),
            V("{hospital} की पार्किंग में जगह मिल जाएगी न {day2} को?",
              "{hospital} ki parking mein jagah mil jaayegi na {day2} ko?",
              "Will there be space in the parking at {hospital} on {day2}?"),
        ),
        L(
            V("अगर {day2} को स्लॉट नहीं है, तो अगले हफ़्ते का दे दीजिए, पर {time} के आसपास।",
              "Agar {day2} ko slot nahin hai, to agle hafte ka de dijiye, par {time} ke aaspaas.",
              "If there is no slot on {day2}, give me one next week, but around {time}."),
            V("कन्फ़र्मेशन {phone} पर भेज दीजिए, यही नंबर फ़ाइल {file} में भी है।",
              "Confirmation {phone} par bhej dijiye, yahi number file {file} mein bhi hai.",
              "Please send the confirmation to {phone}; that number is on file {file} as well."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A lab report that is late, and then wrong
# --------------------------------------------------------------------------

def b_lab(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 1, 6)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        patient=S.person(rng, "f"), relation=S.pick(rng, E.RELATION_F),
        doctor=S.person(rng, "m"), d1=d1, d2=d2,
        time=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "subah"),
        lab=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        amt=num(rng.randrange(8, 45) * 100),
        age=small(rng.randrange(20, 70)), phone=S.phone(rng),
        days=small(rng.choice([2, 3, 4])), **g)


sc_lab = Scenario(
    "lab_report", "A lab report that is late and has the wrong name",
    ["health", "dates", "negation", "condition", "self-correction"],
    b_lab,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {hospital} की लैब से रिपोर्ट नहीं मिली।",
              "{greet}, main {name} {g_bol}, {hospital} ki lab se report nahin mili.",
              "{greet}, this is {name}; I have not received a report from the lab at {hospital}."),
            V("{greet}, {name} {g_bol} {city} से, ब्लड टेस्ट की रिपोर्ट का पूछना था।",
              "{greet}, {name} {g_bol} {city} se, blood test ki report ka poochna tha.",
              "{greet}, this is {name} from {city}; I wanted to ask about a blood test report."),
        ),
        L(
            V("सैंपल {d1} को {time} दिया था, रसीद नंबर {lab} है।",
              "Sample {d1} ko {time} diya tha, raseed number {lab} hai.",
              "The sample was given on {d1} at {time}; the receipt number is {lab}."),
            V("लैब नंबर {lab} है, सैंपल {d1} की सुबह लिया गया था।",
              "Lab number {lab} hai, sample {d1} ki subah liya gaya tha.",
              "The lab number is {lab}; the sample was taken on the morning of {d1}."),
        ),
        L(
            V("मरीज़ मेरी {relation} हैं, नाम {patient}, उम्र {age} साल।",
              "Mareez meri {relation} hain, naam {patient}, umar {age} saal.",
              "The patient is my {relation}, {patient}, aged {age}."),
            V("रिपोर्ट {patient} के नाम से बननी है, {age} साल की हैं वो।",
              "Report {patient} ke naam se banni hai, {age} saal ki hain wo.",
              "The report has to be in the name of {patient}; she is {age}."),
        ),
        L(
            V("आपने {d2} तक देने को कहा था, पर अभी तक नहीं आई।",
              "Aapne {d2} tak dene ko kaha tha, par abhi tak nahin aayi.",
              "You had said it would be given by {d2}, but it has still not come."),
            V("{d2} को मैं ख़ुद लैब गया था, वहाँ भी कुछ पता नहीं चला।",
              "{d2} ko main khud lab gaya tha, wahaan bhi kuch pata nahin chala.",
              "On {d2} I went to the lab myself, and even there nothing could be found out."),
        ),
        L(
            V("जो रिपोर्ट ऑनलाइन आई, उसमें नाम कुछ और है, {patient} नहीं।",
              "Jo report online aayi, usmein naam kuch aur hai, {patient} nahin.",
              "The report that came online has a different name on it, not {patient}."),
            V("नाम {patient} होना चाहिए था, सॉरी, {patient} ही सही है, पर छपा कुछ और है।",
              "Naam {patient} hona chaahiye tha, sorry, {patient} hi sahi hai, par chhapa kuch aur hai.",
              "The name should have been {patient} — sorry, {patient} is correct — but something else is printed."),
        ),
        OPT(
            V("डॉक्टर {doctor} को {d2} को ही दिखाना था, अब अपॉइंटमेंट निकल गई।",
              "Doctor {doctor} ko {d2} ko hi dikhaana tha, ab appointment nikal gayi.",
              "I was to show it to Doctor {doctor} on {d2}, and now the appointment has gone."),
            V("{doctor} साहब दवा तब तक शुरू नहीं करेंगे जब तक रिपोर्ट न मिले।",
              "{doctor} saahab dawa tab tak shuru nahin karenge jab tak report na mile.",
              "Doctor {doctor} will not start the medicine until the report comes."),
        ),
        OPT(
            V("पैसे {amt} मैंने {d1} को ही जमा कर दिए थे, रसीद भी है।",
              "Paise {amt} maine {d1} ko hi jama kar diye the, raseed bhi hai.",
              "I paid the {amt} on {d1} itself, and I have the receipt."),
            V("न मैंने सैंपल दोबारा दिया, न {amt} से ज़्यादा कुछ बाक़ी है।",
              "Na maine sample dobaara diya, na {amt} se zyaada kuch baaki hai.",
              "I did not give the sample again, and nothing beyond {amt} is pending."),
        ),
        OPT(
            V("{patient} की तबीयत ठीक नहीं है, इसलिए हम रोज़ फ़ोन कर रहे हैं।",
              "{patient} ki tabiyat theek nahin hai, isliye hum roz phone kar rahe hain.",
              "{patient} is not well, which is why we are calling every day."),
            V("रिपोर्ट {phone} पर व्हाट्सएप कर दीजिए, कॉपी बाद में ले {g_lunga}।",
              "Report {phone} par WhatsApp kar dijiye, copy baad mein le {g_lunga}.",
              "Please send the report on WhatsApp to {phone}; I will collect the copy later."),
        ),
        L(
            V("अगर {days} दिन में सही रिपोर्ट नहीं मिली, तो मैं पैसे वापस माँग {g_lunga}।",
              "Agar {days} din mein sahi report nahin mili, to main paise waapas maang {g_lunga}.",
              "If I do not get the correct report within {days} days, I will ask for the money back."),
            V("{days} दिन में नाम सुधारकर दोबारा भेजिए, {lab} के साथ।",
              "{days} din mein naam sudhaarkar dobaara bhejiye, {lab} ke saath.",
              "Please correct the name and send it again within {days} days, along with {lab}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A medicine order delivered wrong
# --------------------------------------------------------------------------

def b_pharmacy(rng):
    name, g, _ = S.gendered(rng)
    amt = rng.randrange(3, 35) * 100
    d1, d2 = S.two_dates(rng, 1, 7)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), patient=S.person(rng, "f"),
        doctor=S.person(rng, "m"), amt=num(amt),
        order=S.alpha_code(rng, 2, 6, [2, 3, 3]), d1=d1, d2=d2,
        strips=small(rng.randrange(2, 16)), phone=S.phone(rng),
        med=S.pick(rng, E.MEDICINE),
        days=small(rng.choice([1, 2, 3])),
        mg=num(rng.choice([125, 250, 375, 500, 625, 650, 750, 850])), **g)


sc_pharmacy = Scenario(
    "pharmacy_order", "A medicine order delivered wrong",
    ["health", "amounts", "negation", "condition", "self-correction"],
    b_pharmacy,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, दवाई का ऑर्डर ग़लत आया है।",
              "{greet}, main {name} {g_bol} {locality} se, dawaai ka order galat aaya hai.",
              "{greet}, this is {name} from {locality}; the medicine order has come wrong."),
            V("{greet}, {name} {g_bol}, {shop} से दवाई मँगवाई थी, उसमें गड़बड़ है।",
              "{greet}, {name} {g_bol}, {shop} se dawaai mangvaayi thi, usmein gadbad hai.",
              "{greet}, this is {name}; I had ordered medicine from {shop}, and there is a problem with it."),
        ),
        L(
            V("ऑर्डर नंबर {order} है, {d1} को बुक किया था।",
              "Order number {order} hai, {d1} ko book kiya tha.",
              "The order number is {order}; I placed it on {d1}."),
            V("{d1} वाला ऑर्डर है, नंबर {order}, और {amt} का बिल बना था।",
              "{d1} waala order hai, number {order}, aur {amt} ka bill bana tha.",
              "It is the order from {d1}, number {order}, and the bill came to {amt}."),
        ),
        L(
            V("{order} के पर्चे में {mg} एमजी वाली दवा लिखी थी, और आपने दूसरी भेज दी।",
              "{order} ke parche mein {mg} MG waali dawa likhi thi, aur aapne doosri bhej di.",
              "The prescription on {order} said the {mg} MG one, and you have sent a different one."),
            V("डोज़ {mg} की चाहिए थी, सॉरी, {mg} एमजी ही, पर {order} के पैकेट में कुछ और है।",
              "Dose {mg} ki chaahiye thi, sorry, {mg} MG hi, par {order} ke packet mein kuch aur hai.",
              "The dose needed was {mg} — sorry, {mg} MG exactly — but the packet for {order} has something else."),
        ),
        L(
            V("दवा मेरी माँ {patient} के लिए है, डॉक्टर {doctor} ने लिखी है।",
              "Dawa meri maa {patient} ke liye hai, doctor {doctor} ne likhi hai.",
              "The medicine is for my mother, {patient}; Doctor {doctor} prescribed it."),
            V("डॉक्टर {doctor} का पर्चा मैंने ऐप में {d1} को अपलोड भी किया था।",
              "Doctor {doctor} ka parcha maine app mein {d1} ko upload bhi kiya tha.",
              "I had uploaded the prescription from Doctor {doctor} in the app on {d1} as well."),
        ),
        L(
            V("{strips} स्ट्रिप मँगाई थीं, और डिब्बे में सिर्फ़ दो निकलीं।",
              "{strips} strip mangaayi theen, aur dibbe mein sirf do nikleen.",
              "I had ordered {strips} strips, and only two came out of the box."),
            V("पैकेट {d2} को आया, उसमें {strips} में से आधी दवा ही थी।",
              "Packet {d2} ko aaya, usmein {strips} mein se aadhi dawa hi thi.",
              "The packet came on {d2}, with only half of the {strips} inside."),
        ),
        OPT(
            V("{patient} को {med} से एलर्जी है, वो वाली बिल्कुल मत भेजिएगा।",
              "{patient} ko {med} se allergy hai, wo waali bilkul mat bhejiyega.",
              "{patient} is allergic to {med}; please do not send that one at all."),
            V("न मैंने ऑर्डर बदला, न {mg} एमजी के अलावा कोई दूसरा ब्रांड माँगा था।",
              "Na maine order badla, na {mg} MG ke alaawa koi doosra brand maanga tha.",
              "I did not change the order, nor did I ask for any brand other than the {mg} MG one."),
        ),
        OPT(
            V("पेमेंट {amt} ऑनलाइन हो चुका है, कैश कुछ नहीं दिया।",
              "Payment {amt} online ho chuka hai, cash kuch nahin diya.",
              "The payment of {amt} has been made online; no cash was given."),
            V("डिलीवरी वाला {d2} को बिना बिल के ही सामान पकड़ा गया।",
              "Delivery waala {d2} ko bina bill ke hi saamaan pakda gaya.",
              "On {d2} the delivery man handed over the goods without a bill."),
        ),
        OPT(
            V("दवा रोज़ की है, इसलिए {days} दिन से ज़्यादा इंतज़ार नहीं कर {g_sakta}।",
              "Dawa roz ki hai, isliye {days} din se zyaada intezaar nahin kar {g_sakta}.",
              "The medicine is a daily one, so I cannot wait more than {days} days."),
            V("{shop} पास ही है, कोई आदमी भेज दीजिए तो मैं ग़लत वाली लौटा {g_dunga}।",
              "{shop} paas hi hai, koi aadmi bhej dijiye to main galat waali lauta {g_dunga}.",
              "{shop} is nearby; send someone and I will return the wrong one."),
        ),
        L(
            V("अगर {days} दिन में सही दवा नहीं आई, तो {amt} वापस कर दीजिए।",
              "Agar {days} din mein sahi dawa nahin aayi, to {amt} waapas kar dijiye.",
              "If the correct medicine does not come within {days} days, please refund the {amt}."),
            V("कृपया {phone} पर बता दीजिए कि सही दवा कब तक भेज रहे हैं।",
              "Kripya {phone} par bata dijiye ki sahi dawa kab tak bhej rahe hain.",
              "Please tell me on {phone} by when you will send the correct medicine."),
        ),
    ],
)


# --------------------------------------------------------------------------
# An ambulance that did not arrive
# --------------------------------------------------------------------------

def b_ambulance(rng):
    name, g, _ = S.gendered(rng)
    quoted = rng.randrange(8, 40) * 100
    asked = quoted + rng.randrange(3, 20) * 100
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), village=S.pick(rng, E.VILLAGE),
        patient=S.person(rng, "m"), relation=S.pick(rng, E.RELATION_M),
        quoted=num(quoted), asked=num(asked), extra=num(asked - quoted),
        d1=S.a_date(rng),
        time=clock(rng.choice([1, 2, 10, 11]), rng.choice([0, 15, 30]), "raat"),
        mins=small(rng.choice([20, 30, 45])),
        waited=small(rng.choice([60, 75, 90])),
        phone=S.phone(rng), driver=S.person(rng, "m"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_ambulance = Scenario(
    "ambulance_booking", "An ambulance that came late and overcharged",
    ["health", "times", "amounts", "negation", "condition", "self-correction"],
    b_ambulance,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, एंबुलेंस को लेकर शिकायत है।",
              "{greet}, main {name} {g_bol} {locality} se, ambulance ko lekar shikaayat hai.",
              "{greet}, this is {name} from {locality}; I have a complaint about an ambulance."),
            V("{greet}, {name} {g_bol}, {d1} की रात आपकी एंबुलेंस बुक की थी।",
              "{greet}, {name} {g_bol}, {d1} ki raat aapki ambulance book ki thi.",
              "{greet}, this is {name}; I had booked your ambulance on the night of {d1}."),
        ),
        L(
            V("मेरे {relation} {patient} की तबीयत {time} अचानक बिगड़ गई थी।",
              "Mere {relation} {patient} ki tabiyat {time} achaanak bigad gayi thi.",
              "My {relation}, {patient}, suddenly became unwell at {time}."),
            V("{patient} को {hospital} ले जाना था, इसलिए {time} फ़ोन किया था।",
              "{patient} ko {hospital} le jaana tha, isliye {time} phone kiya tha.",
              "{patient} had to be taken to {hospital}, which is why I called at {time}."),
        ),
        L(
            V("आपने {time} पर {mins} मिनट में पहुँचने को कहा था, और गाड़ी {waited} मिनट में आई।",
              "Aapne {time} par {mins} minute mein pahunchne ko kaha tha, aur gaadi {waited} minute mein aayi.",
              "At {time} you said it would reach in {mins} minutes, and the vehicle came in {waited} minutes."),
            V("{waited} मिनट नहीं, सॉरी, उससे भी ज़्यादा लग गए, {time} पर {mins} का वादा था।",
              "{waited} minute nahin, sorry, usse bhi zyaada lag gaye, {time} par {mins} ka vaada tha.",
              "Not {waited} minutes — sorry, it took even longer, and at {time} {mins} had been promised."),
        ),
        L(
            V("किराया {quoted} बताया गया था, पर ड्राइवर {driver} ने {asked} माँगे।",
              "Kiraaya {quoted} bataaya gaya tha, par driver {driver} ne {asked} maange.",
              "The fare quoted was {quoted}, but the driver, {driver}, demanded {asked}."),
            V("{extra} ज़्यादा लिए गए, और रसीद भी नहीं दी {driver} ने।",
              "{extra} zyaada liye gaye, aur raseed bhi nahin di {driver} ne.",
              "{extra} extra was taken, and {driver} did not give a receipt either."),
        ),
        L(
            V("गाड़ी में ऑक्सीजन का सिलेंडर खाली था, जो {hospital} तक चलना चाहिए था।",
              "Gaadi mein oxygen ka cylinder khaali tha, jo {hospital} tak chalna chaahiye tha.",
              "The oxygen cylinder in the vehicle was empty, when it should have lasted till {hospital}."),
            V("न कोई स्टाफ़ साथ था, न स्ट्रेचर ठीक था, {patient} को हम ख़ुद उठाकर लाए।",
              "Na koi staff saath tha, na stretcher theek tha, {patient} ko hum khud uthaakar laaye.",
              "There was no staff with it and the stretcher was broken; we carried {patient} ourselves."),
        ),
        OPT(
            V("{locality} से {hospital} मुश्किल से बीस मिनट का रास्ता है।",
              "{locality} se {hospital} mushkil se bees minute ka raasta hai.",
              "From {locality} to {hospital} is barely a twenty-minute drive."),
            V("हम {village} से नहीं, {locality} से ही बुला रहे थे, पता साफ़ बताया था।",
              "Hum {village} se nahin, {locality} se hi bula rahe the, pata saaf bataaya tha.",
              "We were calling from {locality}, not from {village}; the address was given clearly."),
        ),
        OPT(
            V("मैंने दो बार {phone} से कॉल किया, हर बार रास्ते में बोला गया।",
              "Maine do baar {phone} se call kiya, har baar raaste mein bola gaya.",
              "I called twice from {phone}, and each time I was told it was on the way."),
            V("न कोई बुकिंग मैसेज आया, न {driver} का नंबर दिया गया, हम {time} तक फ़ोन करते रहे।",
              "Na koi booking message aaya, na {driver} ka number diya gaya, hum {time} tak phone karte rahe.",
              "No booking message came and the number of {driver} was never given; we kept calling until {time}."),
        ),
        OPT(
            V("{patient} अब ठीक हैं, पर उस रात जो हुआ वो ठीक नहीं था।",
              "{patient} ab theek hain, par us raat jo hua wo theek nahin tha.",
              "{patient} is better now, but what happened that night was not right."),
            V("{asked} में से कम से कम {extra} तो वापस होने ही चाहिए।",
              "{asked} mein se kam se kam {extra} to waapas hone hi chaahiye.",
              "Out of the {asked}, at least the {extra} should certainly be returned."),
        ),
        L(
            V("अगर {days} दिन में {extra} वापस नहीं हुआ, तो मैं सीएमओ ऑफ़िस में शिकायत {g_karunga}।",
              "Agar {days} din mein {extra} waapas nahin hua, to main CMO office mein shikaayat {g_karunga}.",
              "If the {extra} is not returned within {days} days, I will complain to the CMO's office."),
            V("{days} दिन में जवाब दीजिए और {phone} पर बात कर लीजिए।",
              "{days} din mein jawaab dijiye aur {phone} par baat kar lijiye.",
              "Please reply within {days} days and speak to me on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A hospital bill with items that were never given
# --------------------------------------------------------------------------

def b_hbill(rng):
    name, g, _ = S.gendered(rng)
    total = rng.randrange(30, 250) * 1000
    # the disputed part is always a slice of the bill, so the fair figure
    # it leaves behind is a real amount
    disputed = max(2000, int(total * rng.choice([0.1, 0.15, 0.2, 0.25]) // 1000) * 1000)
    days_adm = rng.randrange(2, 9)
    d1, d2 = S.two_dates(rng, 2, 9)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        patient=S.person(rng, "f"), relation=S.pick(rng, E.RELATION_F),
        total=num(total), disputed=num(disputed), fair=num(total - disputed),
        d1=d1, d2=d2, adm=small(days_adm),
        bill=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        room=num(rng.choice([1500, 2000, 2500, 3500])),
        doctor=S.person(rng, "m"), phone=S.phone(rng),
        days=small(rng.choice([3, 5, 7])), **g)


sc_hbill = Scenario(
    "hospital_bill", "A hospital bill with charges that do not belong",
    ["health", "amounts", "negation", "condition", "self-correction"],
    b_hbill,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {hospital} के बिल को लेकर बात करनी है।",
              "{greet}, main {name} {g_bol}, {hospital} ke bill ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a bill from {hospital}."),
            V("{greet}, {name} {g_bol} {city} से, डिस्चार्ज बिल में कई चीज़ें ग़लत जुड़ी हैं।",
              "{greet}, {name} {g_bol} {city} se, discharge bill mein kai cheezein galat judi hain.",
              "{greet}, this is {name} from {city}; several things have been wrongly added to the discharge bill."),
        ),
        L(
            V("मरीज़ मेरी {relation} {patient} थीं, {d1} को भर्ती हुई थीं।",
              "Mareez meri {relation} {patient} theen, {d1} ko bharti hui theen.",
              "The patient was my {relation}, {patient}, admitted on {d1}."),
            V("{patient} {adm} दिन भर्ती रहीं, {d2} को डिस्चार्ज हुईं।",
              "{patient} {adm} din bharti raheen, {d2} ko discharge hueen.",
              "{patient} stayed admitted for {adm} days and was discharged on {d2}."),
        ),
        L(
            V("बिल नंबर {bill} है और कुल {total} बना है।",
              "Bill number {bill} hai aur kul {total} bana hai.",
              "The bill number is {bill} and the total comes to {total}."),
            V("{bill} वाले बिल में {total} लिखा है, जो बहुत ज़्यादा है।",
              "{bill} waale bill mein {total} likha hai, jo bahut zyaada hai.",
              "The bill under {bill} says {total}, which is far too much."),
        ),
        L(
            V("रूम का किराया {room} रोज़ तय हुआ था, पर जोड़ा उससे ज़्यादा गया है।",
              "Room ka kiraaya {room} roz tay hua tha, par joda usse zyaada gaya hai.",
              "The room rent was fixed at {room} a day, but more than that has been added."),
            V("{adm} दिन का किराया {room} के हिसाब से बनता है, बाक़ी {disputed} समझ नहीं आ रहे।",
              "{adm} din ka kiraaya {room} ke hisaab se banta hai, baaki {disputed} samajh nahin aa rahe.",
              "The rent for {adm} days works out at {room} a day; I cannot make sense of the other {disputed}."),
        ),
        L(
            V("कुछ दवाइयाँ और जाँच जोड़ी गई हैं जो {patient} को दी ही नहीं गईं।",
              "Kuch dawaaiyaan aur jaanch jodi gayi hain jo {patient} ko di hi nahin gayeen.",
              "Some medicines and tests have been added that were never given to {patient}."),
            V("न वो इंजेक्शन लगे, न वो स्कैन {d2} तक हुआ, फिर भी बिल में हैं।",
              "Na wo injection lage, na wo scan {d2} tak hua, phir bhi bill mein hain.",
              "Those injections were not given and that scan was not done up to {d2}, yet they are in the bill."),
        ),
        OPT(
            V("डॉक्टर {doctor} ने ख़ुद कहा था कि आईसीयू की ज़रूरत नहीं है।",
              "Doctor {doctor} ne khud kaha tha ki ICU ki zaroorat nahin hai.",
              "Doctor {doctor} himself said there was no need for the ICU."),
            V("{doctor} साहब की विज़िट दिन में एक बार होती थी, बिल में तीन लिखी हैं।",
              "{doctor} saahab ki visit din mein ek baar hoti thi, bill mein teen likhi hain.",
              "Doctor {doctor} visited once a day, but the bill shows three."),
        ),
        OPT(
            V("मेरे हिसाब से बिल {fair} बनना चाहिए, {total} नहीं।",
              "Mere hisaab se bill {fair} banna chaahiye, {total} nahin.",
              "By my reckoning the bill should be {fair}, not {total}."),
            V("मैं {fair} आज ही जमा करने को तैयार हूँ, बाक़ी पर सफ़ाई चाहिए।",
              "Main {fair} aaj hi jama karne ko taiyaar hoon, baaki par safaai chaahiye.",
              "I am ready to deposit {fair} today itself, but I need an explanation for the rest."),
        ),
        OPT(
            V("हमने {adm} दिन में कोई अतिरिक्त सुविधा नहीं ली, न अटेंडेंट का बेड लिया।",
              "Humne {adm} din mein koi atirikt suvidha nahin li, na attendant ka bed liya.",
              "In those {adm} days we took no extra facilities and no attendant's bed."),
            V("{d1} से {d2} तक का पूरा ब्यौरा आइटम के हिसाब से चाहिए।",
              "{d1} se {d2} tak ka poora byora item ke hisaab se chaahiye.",
              "I need a full item-wise breakdown from {d1} to {d2}."),
        ),
        L(
            V("अगर {days} दिन में बिल ठीक नहीं हुआ, तो मैं उपभोक्ता फ़ोरम में {g_jaunga}।",
              "Agar {days} din mein bill theek nahin hua, to main upbhokta forum mein {g_jaunga}.",
              "If the bill is not corrected within {days} days, I will go to the consumer forum."),
            V("सुधरा हुआ बिल {phone} पर भेज दीजिए, {bill} के साथ।",
              "Sudhra hua bill {phone} par bhej dijiye, {bill} ke saath.",
              "Please send the corrected bill to {phone}, along with {bill}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A physiotherapy package that was not delivered
# --------------------------------------------------------------------------

def b_physio(rng):
    name, g, _ = S.gendered(rng)
    sessions = rng.choice([10, 12, 15, 20])
    done = rng.randrange(2, sessions - 2)
    total = sessions * rng.choice([300, 400, 500, 600])
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), doctor=S.person(rng, "m"),
        sessions=small(sessions), done=small(done), left=small(sessions - done),
        total=num(total), refund=num(total * (sessions - done) // sessions),
        d1=d1, d2=d2,
        time=clock(rng.choice([8, 9, 5, 6]), rng.choice([0, 30]),
                   rng.choice(["subah", "shaam"])),
        phone=S.phone(rng), days=small(rng.choice([3, 5, 7])),
        rcpt=S.alpha_code(rng, 2, 5, [2, 3, 2]), **g)


sc_physio = Scenario(
    "physio_package", "A paid physiotherapy package left half done",
    ["health", "amounts", "times", "negation", "condition", "self-correction"],
    b_physio,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, फ़िज़ियोथेरेपी के पैकेज को लेकर बात करनी है।",
              "{greet}, main {name} {g_bol}, physiotherapy ke package ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a physiotherapy package."),
            V("{greet}, {name} {g_bol} {locality} से, {hospital} में मेरा पैकेज चल रहा था।",
              "{greet}, {name} {g_bol} {locality} se, {hospital} mein mera package chal raha tha.",
              "{greet}, this is {name} from {locality}; my package was running at {hospital}."),
        ),
        L(
            V("मैंने {d1} को {sessions} सेशन का पैकेज {total} में लिया था।",
              "Maine {d1} ko {sessions} session ka package {total} mein liya tha.",
              "On {d1} I took a package of {sessions} sessions for {total}."),
            V("पैकेज {total} का था, रसीद नंबर {rcpt}, तारीख़ {d1}।",
              "Package {total} ka tha, raseed number {rcpt}, taareekh {d1}.",
              "The package was for {total}, receipt number {rcpt}, dated {d1}."),
        ),
        L(
            V("अब तक सिर्फ़ {done} सेशन हुए हैं, {left} बाक़ी हैं।",
              "Ab tak sirf {done} session hue hain, {left} baaki hain.",
              "So far only {done} sessions have been done; {left} are left."),
            V("{done} के बाद कोई सेशन नहीं हुआ, {d2} से सेंटर ही बंद है।",
              "{done} ke baad koi session nahin hua, {d2} se centre hi band hai.",
              "After {done} no session has taken place; the centre has been closed since {d2}."),
        ),
        L(
            V("डॉक्टर {doctor} ने {sessions} सेशन लिखे थे, आधे में छोड़ना ठीक नहीं।",
              "Doctor {doctor} ne {sessions} session likhe the, aadhe mein chhodna theek nahin.",
              "Doctor {doctor} had prescribed {sessions} sessions, and stopping halfway is not right."),
            V("{doctor} साहब कह रहे हैं कि {left} सेशन पूरे होने ज़रूरी हैं।",
              "{doctor} saahab keh rahe hain ki {left} session poore hone zaroori hain.",
              "Doctor {doctor} says it is necessary to complete the remaining {left} sessions."),
        ),
        L(
            V("{rcpt} वाली रसीद पर मेरा स्लॉट {time} का था, और हर बार वहाँ कोई नहीं मिलता।",
              "{rcpt} waali raseed par mera slot {time} ka tha, aur har baar wahaan koi nahin milta.",
              "The receipt {rcpt} puts my slot at {time}, and each time there is nobody there."),
            V("न फ़ोन उठता है, न {time} वाले स्लॉट पर कोई थेरेपिस्ट आता है, {d2} से यही हाल है।",
              "Na phone uthta hai, na {time} waale slot par koi therapist aata hai, {d2} se yahi haal hai.",
              "Nobody picks up the phone and no therapist comes for the {time} slot; it has been like this since {d2}."),
        ),
        OPT(
            V("मैंने {done} में से एक भी सेशन कैंसल नहीं किया, हर बार समय पर {g_gaya} हूँ।",
              "Maine {done} mein se ek bhi session cancel nahin kiya, har baar samay par {g_gaya} hoon.",
              "I did not cancel even one of the {done} sessions; I went on time every time."),
            V("न मैंने पैकेज बदला, न {total} के अलावा कुछ बाक़ी रखा।",
              "Na maine package badla, na {total} ke alaawa kuch baaki rakha.",
              "I did not change the package, nor did I leave anything pending beyond {total}."),
        ),
        OPT(
            V("या तो {left} सेशन करवाइए, या {refund} वापस कीजिए।",
              "Ya to {left} session karvaaiye, ya {refund} waapas kijiye.",
              "Either arrange the remaining {left} sessions, or refund {refund}."),
            V("मुझे {refund} ही चाहिए, पूरा {total} नहीं माँग {g_raha} हूँ।",
              "Mujhe {refund} hi chaahiye, poora {total} nahin maang {g_raha} hoon.",
              "I only want {refund}; I am not asking for the whole {total} back."),
        ),
        OPT(
            V("कमर का दर्द {d2} के बाद फिर बढ़ गया है, इसलिए जल्दी है।",
              "Kamar ka dard {d2} ke baad phir badh gaya hai, isliye jaldi hai.",
              "The back pain has increased again since {d2}, which is why it is urgent."),
            V("{hospital} के काउंटर पर भी {d2} को पूछा था, कोई जवाब नहीं मिला।",
              "{hospital} ke counter par bhi {d2} ko poocha tha, koi jawaab nahin mila.",
              "I also asked at the {hospital} counter on {d2}, and got no answer."),
        ),
        L(
            V("अगर {days} दिन में कुछ तय नहीं हुआ, तो मैं लिखित शिकायत {g_dunga}।",
              "Agar {days} din mein kuch tay nahin hua, to main likhit shikaayat {g_dunga}.",
              "If nothing is settled within {days} days, I will give a written complaint."),
            V("{days} दिन में {phone} पर बता दीजिए कि सेशन कब से शुरू होंगे।",
              "{days} din mein {phone} par bata dijiye ki session kab se shuru honge.",
              "Please tell me on {phone} within {days} days when the sessions will start again."),
        ),
    ],
)


SCENARIOS = [sc_appt, sc_lab, sc_pharmacy, sc_ambulance, sc_hbill, sc_physio]


# Openers that do not begin with a greeting.
sc_appt.lines[0].variants += [
    V("मेरे {relation} {patient} को डॉक्टर {doctor} से दिखाना है, {age} साल के हैं।",
      "Mere {relation} {patient} ko doctor {doctor} se dikhaana hai, {age} saal ke hain.",
      "I need my {relation}, {patient}, who is {age}, seen by Doctor {doctor}."),
    V("फ़ाइल नंबर {file} पर {hospital} में एक अपॉइंटमेंट चाहिए थी।",
      "File number {file} par {hospital} mein ek appointment chaahiye thi.",
      "I needed an appointment at {hospital} against file number {file}."),
]

sc_lab.lines[0].variants += [
    V("लैब नंबर {lab} की रिपोर्ट {d2} तक मिलनी थी, अब तक नहीं आई।",
      "Lab number {lab} ki report {d2} tak milni thi, ab tak nahin aayi.",
      "The report for lab number {lab} was due by {d2} and has still not come."),
    V("{name} {g_bol}, {patient} के टेस्ट की रिपोर्ट का पूछना था।",
      "{name} {g_bol}, {patient} ke test ki report ka poochna tha.",
      "This is {name}; I wanted to ask about the test report for {patient}."),
]

sc_pharmacy.lines[0].variants += [
    V("ऑर्डर {order} में जो दवाई आई है, वो पर्चे वाली है ही नहीं।",
      "Order {order} mein jo dawaai aayi hai, wo parche waali hai hi nahin.",
      "The medicine that came in order {order} is not the one on the prescription at all."),
    V("{name} {g_bol} {locality} से, {d1} की दवाई के ऑर्डर में गड़बड़ है।",
      "{name} {g_bol} {locality} se, {d1} ki dawaai ke order mein gadbad hai.",
      "This is {name} from {locality}; there is a problem with the medicine order of {d1}."),
]

sc_ambulance.lines[0].variants += [
    V("{d1} को {time} एंबुलेंस बुलाई थी, और वो {waited} मिनट में पहुँची।",
      "{d1} ko {time} ambulance bulaayi thi, aur wo {waited} minute mein pahunchi.",
      "I called an ambulance at {time} on {d1}, and it took {waited} minutes to arrive."),
    V("{name} {g_bol}, {patient} को {hospital} ले जाने में बहुत दिक़्क़त हुई।",
      "{name} {g_bol}, {patient} ko {hospital} le jaane mein bahut dikkat hui.",
      "This is {name}; there was a great deal of trouble getting {patient} to {hospital}."),
]

sc_hbill.lines[0].variants += [
    V("बिल नंबर {bill} में ऐसी चीज़ें जुड़ी हैं जो दी ही नहीं गईं।",
      "Bill number {bill} mein aisi cheezein judi hain jo di hi nahin gayeen.",
      "Bill number {bill} has things added to it that were never given."),
    V("{name} {g_bol}, {patient} के {total} के बिल पर सफ़ाई चाहिए।",
      "{name} {g_bol}, {patient} ke {total} ke bill par safaai chaahiye.",
      "This is {name}; I need an explanation for the bill of {total} for {patient}."),
]

sc_physio.lines[0].variants += [
    V("रसीद {rcpt} पर {sessions} सेशन का पैसा लिया था, और {done} ही हुए।",
      "Raseed {rcpt} par {sessions} session ka paisa liya tha, aur {done} hi hue.",
      "You took the money for {sessions} sessions on receipt {rcpt}, and only {done} have happened."),
    V("{name} {g_bol}, {hospital} का फ़िज़ियो पैकेज बीच में ही रुक गया है।",
      "{name} {g_bol}, {hospital} ka physio package beech mein hi ruk gaya hai.",
      "This is {name}; the physiotherapy package at {hospital} has stopped halfway."),
]
