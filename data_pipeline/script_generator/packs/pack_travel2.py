# Visas, tour packages, car hire, waitlists, lost luggage and toll passes.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small, weekday


def b_visa(rng):
    name, g, _ = S.gendered(rng)
    fee = rng.choice([4000, 6500, 8000, 12000])
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        fee=num(fee), d1=d1, d2=d2,
        app=S.alpha_code(rng, 2, 8, [2, 4, 4]), phone=S.phone(rng),
        time=clock(rng.choice([9, 10, 11]), rng.choice([0, 15, 30]), "subah"),
        weeks=small(rng.randrange(2, 10)),
        days=small(rng.choice([3, 5, 7])),
        company=S.pick(rng, E.COMPANY), father=S.person(rng, "m"), **g)


sc_visa = Scenario(
    "visa_appointment", "A visa appointment and a mismatch in the papers",
    ["travel", "documents", "times", "negation", "condition", "self-correction"],
    b_visa,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, वीज़ा की अपॉइंटमेंट को लेकर बात करनी है।",
              "{greet}, main {name} {g_bol}, visa ki appointment ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a visa appointment."),
            V("{greet}, {name} {g_bol} {city} से, आवेदन में एक सुधार करवाना है।",
              "{greet}, {name} {g_bol} {city} se, aavedan mein ek sudhaar karvaana hai.",
              "{greet}, this is {name} from {city}; I need a correction made to an application."),
            V("आवेदन {app} पर {d1} को {time} की अपॉइंटमेंट मिली है।",
              "Aavedan {app} par {d1} ko {time} ki appointment mili hai.",
              "On application {app} I have been given an appointment at {time} on {d1}."),
            V("{name} {g_bol}, {fee} फ़ीस भर {g_chuka} हूँ पर तारीख़ नहीं मिल रही।",
              "{name} {g_bol}, {fee} fees bhar {g_chuka} hoon par taareekh nahin mil rahi.",
              "This is {name}; I have paid the fee of {fee} but cannot get a date."),
        ),
        L(
            V("आवेदन नंबर {app} है, और फ़ीस {fee} जमा हो चुकी है।",
              "Aavedan number {app} hai, aur fees {fee} jama ho chuki hai.",
              "The application number is {app}, and the fee of {fee} has been paid."),
            V("{fee} मैंने {d1} को ही ऑनलाइन भर दी थी, रसीद मेरे पास है।",
              "{fee} maine {d1} ko hi online bhar di thi, raseed mere paas hai.",
              "I paid the {fee} online on {d1} itself, and I have the receipt."),
        ),
        L(
            V("फ़ॉर्म में पिता का नाम {father} ग़लत स्पेलिंग में चढ़ गया है।",
              "Form mein pita ka naam {father} galat spelling mein chadh gaya hai.",
              "On the form my father's name, {father}, has gone in with the wrong spelling."),
            V("नाम {father} का है, सॉरी, स्पेलिंग ग़लत है, बाक़ी सब ठीक है।",
              "Naam {father} ka hai, sorry, spelling galat hai, baaki sab theek hai.",
              "The name is {father} — sorry, it is the spelling that is wrong; everything else is right."),
        ),
        OPT(
            V("पासपोर्ट में स्पेलिंग अलग है, और फ़ॉर्म में अलग चढ़ी है।",
              "Passport mein spelling alag hai, aur form mein alag chadhi hai.",
              "The spelling in the passport is one thing, and what went on the form is another."),
            V("{d2} को मैंने सुधार के लिए मेल भी किया था, जवाब नहीं आया।",
              "{d2} ko maine sudhaar ke liye mail bhi kiya tha, jawaab nahin aaya.",
              "On {d2} I emailed asking for a correction as well, and no reply came."),
        ),
        L(
            V("मैंने फ़ॉर्म में कुछ ग़लत नहीं भरा, सिस्टम ने ही बदल दिया।",
              "Maine form mein kuch galat nahin bhara, system ne hi badal diya.",
              "I filled nothing wrongly on the form; the system itself changed it."),
            V("न मेरा कोई पुराना वीज़ा रिजेक्ट हुआ, न {app} में कोई कमी है।",
              "Na mera koi purana visa reject hua, na {app} mein koi kami hai.",
              "No earlier visa of mine was rejected, and there is no shortcoming in {app}."),
        ),
        OPT(
            V("{company} की तरफ़ से {d2} को जाना है, टिकट भी बुक हो चुकी है।",
              "{company} ki taraf se {d2} ko jaana hai, ticket bhi book ho chuki hai.",
              "I have to travel on {d2} for {company}, and the ticket is already booked."),
            V("{weeks} हफ़्ते बाद की तारीख़ मिली तो सारा काम बिगड़ जाएगा।",
              "{weeks} hafte baad ki taareekh mili to saara kaam bigad jaayega.",
              "If I am given a date {weeks} weeks later, the whole thing will fall apart."),
        ),
        OPT(
            V("{locality} वाला सेंटर घर से दूर है, एक ही चक्कर में काम हो जाए।",
              "{locality} waala centre ghar se door hai, ek hi chakkar mein kaam ho jaaye.",
              "The centre at {locality} is far from home; let the work be done in one trip."),
            V("सारे काग़ज़ तैयार हैं, बस नाम की स्पेलिंग ठीक होनी है।",
              "Saare kaagaz taiyaar hain, bas naam ki spelling theek honi hai.",
              "All the papers are ready; only the spelling of the name needs correcting."),
        ),
        OPT(
            V("अगर ऑनलाइन सुधर सकता है तो बता दीजिए, मैं {app} से कर {g_dunga}।",
              "Agar online sudhar sakta hai to bata dijiye, main {app} se kar {g_dunga}.",
              "If it can be corrected online, tell me and I will do it through {app}."),
            V("{time} वाली अपॉइंटमेंट पर मैं आधा घंटा पहले पहुँच {g_jaunga}।",
              "{time} waali appointment par main aadha ghanta pehle pahunch {g_jaunga}.",
              "I will reach half an hour early for the {time} appointment."),
        ),
        L(
            V("अगर {days} दिन में सुधार नहीं हुआ, तो मुझे दोबारा फ़ीस भरनी पड़ेगी।",
              "Agar {days} din mein sudhaar nahin hua, to mujhe dobaara fees bharni padegi.",
              "If it is not corrected within {days} days, I will have to pay the fee again."),
            V("{days} दिन में {app} ठीक कीजिए, वरना मेरी यात्रा रुक जाएगी।",
              "{days} din mein {app} theek kijiye, warna meri yaatra ruk jaayegi.",
              "Please correct {app} within {days} days, otherwise my travel will be held up."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d1} को क्या-क्या लाना है।",
              "Kripya {phone} par bata dijiye ki {d1} ko kya-kya laana hai.",
              "Please tell me on {phone} what I need to bring on {d1}."),
            V("सुधार होते ही {phone} पर मैसेज भिजवा दीजिए।",
              "Sudhaar hote hi {phone} par message bhijva dijiye.",
              "As soon as the correction is made, please have a message sent to {phone}."),
        ),
    ],
)


def b_tour(rng):
    name, g, _ = S.gendered(rng)
    people = rng.randrange(2, 8)
    per = rng.randrange(8, 40) * 1000
    paid = per * people
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), to=S.pick(rng, E.CITY),
        company=S.pick(rng, E.COMPANY), people=small(people), per=num(per),
        paid=num(paid), d1=d1, d2=d2,
        nights=small(rng.choice([3, 4, 5, 6])),
        booking=S.alpha_code(rng, 2, 6, [2, 3, 3]), phone=S.phone(rng),
        hotel=S.pick(rng, E.APARTMENT),
        days=small(rng.choice([3, 5, 7])),
        advance=num(paid // 2), **g)


sc_tour = Scenario(
    "tour_package", "A tour package that was nothing like what was sold",
    ["travel", "amounts", "dates", "negation", "condition", "self-correction"],
    b_tour,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, आपके टूर पैकेज को लेकर शिकायत है।",
              "{greet}, main {name} {g_bol}, aapke tour package ko lekar shikaayat hai.",
              "{greet}, this is {name}; I have a complaint about your tour package."),
            V("{greet}, {name} {g_bol} {city} से, {company} से {to} का पैकेज लिया था।",
              "{greet}, {name} {g_bol} {city} se, {company} se {to} ka package liya tha.",
              "{greet}, this is {name} from {city}; I took a package to {to} from {company}."),
            V("बुकिंग {booking} पर {paid} दे {g_chuka} हूँ, और यात्रा ख़राब रही।",
              "Booking {booking} par {paid} de {g_chuka} hoon, aur yaatra kharaab rahi.",
              "I have paid {paid} on booking {booking}, and the trip was a bad one."),
            V("{name} {g_bol}, {d1} को {to} गए थे, वहाँ सब कुछ उल्टा निकला।",
              "{name} {g_bol}, {d1} ko {to} gaye the, wahaan sab kuch ulta nikla.",
              "This is {name}; we went to {to} on {d1}, and everything there turned out wrong."),
        ),
        L(
            V("बुकिंग नंबर {booking} है, और हम {people} लोग गए थे।",
              "Booking number {booking} hai, aur hum {people} log gaye the.",
              "The booking number is {booking}, and {people} of us travelled."),
            V("{nights} रात का पैकेज था, {per} प्रति व्यक्ति के हिसाब से।",
              "{nights} raat ka package tha, {per} prati vyakti ke hisaab se.",
              "It was a {nights}-night package, at {per} per person."),
        ),
        L(
            V("कुल {paid} दिए थे, जिसमें होटल और खाना दोनों शामिल थे।",
              "Kul {paid} diye the, jismein hotel aur khaana dono shaamil the.",
              "I paid {paid} in all, which included both the hotel and the food."),
            V("रक़म {per} की नहीं, सॉरी, {per} प्रति व्यक्ति थी और कुल {paid} गए।",
              "Raqam {per} ki nahin, sorry, {per} prati vyakti thi aur kul {paid} gaye.",
              "The amount was not {per} — sorry, {per} was per person and {paid} went in all."),
        ),
        OPT(
            V("जो होटल दिखाया गया था, वो नहीं मिला, {hotel} में ठहराया गया।",
              "Jo hotel dikhaaya gaya tha, wo nahin mila, {hotel} mein thahraaya gaya.",
              "The hotel we were shown was not given; we were put up at {hotel}."),
            V("{hotel} में न सफ़ाई थी, न गर्म पानी, {nights} रात मुश्किल से कटीं।",
              "{hotel} mein na safaai thi, na garam paani, {nights} raat mushkil se kateen.",
              "At {hotel} there was neither cleanliness nor hot water; the {nights} nights were hard to get through."),
        ),
        L(
            V("मैंने पैकेज में कोई बदलाव नहीं माँगा था, सब वैसा ही चाहिए था।",
              "Maine package mein koi badlaav nahin maanga tha, sab waisa hi chaahiye tha.",
              "I had asked for no change in the package; I wanted everything as sold."),
            V("न मैंने पेमेंट रोकी, न {booking} में कोई शर्त तोड़ी।",
              "Na maine payment roki, na {booking} mein koi shart todi.",
              "I withheld no payment, nor did I break any condition of {booking}."),
        ),
        OPT(
            V("गाइड भी {d2} को एक ही दिन आया, बाक़ी दिन हम ख़ुद घूमे।",
              "Guide bhi {d2} ko ek hi din aaya, baaki din hum khud ghoome.",
              "The guide came only on one day, {d2}; the other days we went around ourselves."),
            V("दो जगहें जो पैकेज में थीं, वो {d2} को दिखाई ही नहीं गईं।",
              "Do jagahein jo package mein theen, wo {d2} ko dikhaayi hi nahin gayeen.",
              "Two places that were in the package were simply not shown to us on {d2}."),
        ),
        OPT(
            V("खाना भी सिर्फ़ दो वक़्त का था, जबकि तीन वक़्त का वादा था।",
              "Khaana bhi sirf do waqt ka tha, jabki teen waqt ka vaada tha.",
              "The food was only two meals a day, when three had been promised."),
            V("{people} लोगों में दो बुज़ुर्ग थे, उन्हें बहुत परेशानी हुई।",
              "{people} logon mein do buzurg the, unhein bahut pareshaani hui.",
              "Among the {people} of us were two elderly people, who suffered a great deal."),
        ),
        OPT(
            V("मुझे पूरा {paid} नहीं चाहिए, पर आधा तो वापस होना ही चाहिए।",
              "Mujhe poora {paid} nahin chaahiye, par aadha to waapas hona hi chaahiye.",
              "I do not want the whole {paid} back, but half of it certainly should be returned."),
            V("{advance} तो मैंने {d1} से पहले ही दे दिया था।",
              "{advance} to maine {d1} se pehle hi de diya tha.",
              "I had paid the {advance} even before {d1}."),
        ),
        L(
            V("अगर {days} दिन में {booking} पर जवाब नहीं आया, तो मैं उपभोक्ता फ़ोरम {g_jaunga}।",
              "Agar {days} din mein {booking} par jawaab nahin aaya, to main upbhokta forum {g_jaunga}.",
              "If no reply comes on {booking} within {days} days, I will go to the consumer forum."),
            V("{days} दिन में {paid} का हिसाब कीजिए, वरना मैं रिव्यू और शिकायत दोनों {g_karunga}।",
              "{days} din mein {paid} ka hisaab kijiye, warna main review aur shikaayat dono {g_karunga}.",
              "Please settle the {paid} within {days} days, otherwise I will post a review and file a complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कितना वापस कर रहे हैं।",
              "Kripya {phone} par bata dijiye ki kitna waapas kar rahe hain.",
              "Please tell me on {phone} how much you are refunding."),
            V("{booking} का पूरा ब्यौरा {phone} पर भेज दीजिए।",
              "{booking} ka poora byora {phone} par bhej dijiye.",
              "Please send the full details of {booking} to {phone}."),
        ),
    ],
)


def b_carrental(rng):
    name, g, _ = S.gendered(rng)
    quoted = rng.randrange(15, 60) * 100
    charged = quoted + rng.randrange(5, 40) * 100
    d1 = S.a_date(rng)
    return dict(
        name=name, city=S.pick(rng, E.CITY), to=S.pick(rng, E.CITY),
        company=S.pick(rng, E.COMPANY), quoted=num(quoted), charged=num(charged),
        extra=num(charged - quoted), d1=d1, d2=S.a_date(rng),
        booking=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        reg=S.vehicle_reg(rng), phone=S.phone(rng),
        km=num(rng.choice([150, 200, 250, 300])),
        driver=S.person(rng, "m"), days=small(rng.choice([2, 3, 5])),
        deposit=num(rng.choice([2000, 3000, 5000])), **g)


sc_carrental = Scenario(
    "car_rental", "A hired car charged well above the quote",
    ["travel", "amounts", "digits", "negation", "condition", "self-correction"],
    b_carrental,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, किराए की गाड़ी का बिल ज़्यादा लगा है।",
              "{greet}, main {name} {g_bol}, kiraaye ki gaadi ka bill zyaada laga hai.",
              "{greet}, this is {name}; the bill for a hired car has been charged too high."),
            V("{greet}, {name} {g_bol} {city} से, {company} से गाड़ी बुक की थी।",
              "{greet}, {name} {g_bol} {city} se, {company} se gaadi book ki thi.",
              "{greet}, this is {name} from {city}; I had booked a car from {company}."),
            V("बुकिंग {booking} पर {quoted} तय हुआ था, और लिए {charged} गए।",
              "Booking {booking} par {quoted} tay hua tha, aur liye {charged} gaye.",
              "On booking {booking} the agreed figure was {quoted}, and {charged} was taken."),
            V("{name} {g_bol}, गाड़ी {reg} का हिसाब ग़लत बना है।",
              "{name} {g_bol}, gaadi {reg} ka hisaab galat bana hai.",
              "This is {name}; the account for vehicle {reg} has been worked out wrongly."),
        ),
        L(
            V("बुकिंग नंबर {booking} है, और गाड़ी का नंबर {reg}।",
              "Booking number {booking} hai, aur gaadi ka number {reg}.",
              "The booking number is {booking}, and the vehicle number is {reg}."),
            V("{d1} को {city} से {to} जाना था, और उसी दिन लौटना था।",
              "{d1} ko {city} se {to} jaana tha, aur usi din lautna tha.",
              "On {d1} I had to go from {city} to {to} and return the same day."),
        ),
        L(
            V("{km} किलोमीटर का पैकेज {quoted} में तय हुआ था।",
              "{km} kilometre ka package {quoted} mein tay hua tha.",
              "A package of {km} kilometres was agreed at {quoted}."),
            V("रक़म {charged} की नहीं, सॉरी, तय {quoted} हुआ था और लिए {charged} गए।",
              "Raqam {charged} ki nahin, sorry, tay {quoted} hua tha aur liye {charged} gaye.",
              "The amount was not {charged} — sorry, {quoted} was agreed and {charged} was taken."),
        ),
        OPT(
            V("{extra} किस बात के लिए लिए गए, ये बिल में कहीं नहीं लिखा।",
              "{extra} kis baat ke liye liye gaye, ye bill mein kahin nahin likha.",
              "What the {extra} was taken for is written nowhere on the bill."),
            V("ड्राइवर {driver} ने रास्ते में ही पैसे माँगने शुरू कर दिए।",
              "Driver {driver} ne raaste mein hi paise maangne shuru kar diye.",
              "The driver, {driver}, started asking for money while we were still on the way."),
        ),
        L(
            V("मैंने न रास्ता बदलवाया, न {km} किलोमीटर से ज़्यादा चलाया।",
              "Maine na raasta badalvaaya, na {km} kilometre se zyaada chalaaya.",
              "I neither changed the route nor went beyond {km} kilometres."),
            V("न गाड़ी {reg} में कोई नुक़सान हुआ, न कोई चालान कटा।",
              "Na gaadi {reg} mein koi nuksaan hua, na koi chaalaan kata.",
              "No damage was done to vehicle {reg}, and no fine was issued."),
        ),
        OPT(
            V("टोल और पार्किंग का पैसा मैंने अलग से नक़द दिया था।",
              "Toll aur parking ka paisa maine alag se naqad diya tha.",
              "I paid the toll and parking separately in cash."),
            V("{driver} जी ने कोई रसीद नहीं दी, बस मोबाइल पर हिसाब दिखा दिया।",
              "{driver} ji ne koi raseed nahin di, bas mobile par hisaab dikha diya.",
              "{driver} gave no receipt; he just showed the figures on his phone."),
        ),
        OPT(
            V("{deposit} की सिक्योरिटी भी पहले ली गई थी, वो अलग है।",
              "{deposit} ki security bhi pehle li gayi thi, wo alag hai.",
              "A security of {deposit} was also taken earlier, which is separate."),
            V("{d2} को मैंने ऐप में शिकायत डाली थी, जवाब नहीं आया।",
              "{d2} ko maine app mein shikaayat daali thi, jawaab nahin aaya.",
              "I put a complaint in the app on {d2}, and no reply came."),
        ),
        OPT(
            V("एसी भी आधे रास्ते बंद रहा, और गाड़ी पुरानी थी।",
              "AC bhi aadhe raaste band raha, aur gaadi purani thi.",
              "The air conditioning was off for half the journey, and the car was an old one."),
            V("मुझे सिर्फ़ {extra} वापस चाहिए, बाक़ी पर कोई सवाल नहीं।",
              "Mujhe sirf {extra} waapas chaahiye, baaki par koi sawaal nahin.",
              "I only want the {extra} back; I have no question about the rest."),
        ),
        L(
            V("अगर {days} दिन में {extra} वापस नहीं आया, तो मैं शिकायत दर्ज {g_karunga}।",
              "Agar {days} din mein {extra} waapas nahin aaya, to main shikaayat darj {g_karunga}.",
              "If the {extra} is not returned within {days} days, I will register a complaint."),
            V("{days} दिन में बिल सुधारकर {quoted} कीजिए, वरना मैं रिव्यू {g_dunga}।",
              "{days} din mein bill sudhaarkar {quoted} kijiye, warna main review {g_dunga}.",
              "Please correct the bill to {quoted} within {days} days, otherwise I will post a review."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि पैसा कब वापस आएगा।",
              "Kripya {phone} par bata dijiye ki paisa kab waapas aayega.",
              "Please tell me on {phone} when the money will come back."),
            V("{booking} का पूरा बिल {phone} पर भेज दीजिए।",
              "{booking} ka poora bill {phone} par bhej dijiye.",
              "Please send the full bill for {booking} to {phone}."),
        ),
    ],
)


def b_waitlist(rng):
    name, g, _ = S.gendered(rng)
    fare = rng.randrange(5, 30) * 100
    people = rng.randrange(1, 5)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, frm=S.pick(rng, E.CITY), to=S.pick(rng, E.CITY),
        train=S.pick(rng, E.TRAIN), fare=num(fare * people),
        people=small(people), d1=d1, d2=d2,
        pnr=S.numeric_code(rng, 10, [3, 3, 4]), phone=S.phone(rng),
        wl=small(rng.randrange(8, 60)),
        days=small(rng.choice([2, 3, 5])),
        got=num(int(fare * people * 0.3 // 10) * 10),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]), **g)


sc_waitlist = Scenario(
    "railway_waitlist", "A waitlisted ticket that was cut without a refund",
    ["travel", "digits", "amounts", "negation", "condition", "self-correction"],
    b_waitlist,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, वेटिंग टिकट का पैसा वापस नहीं आया।",
              "{greet}, main {name} {g_bol}, waiting ticket ka paisa waapas nahin aaya.",
              "{greet}, this is {name}; the money for a waitlisted ticket has not come back."),
            V("{greet}, {name} {g_bol}, {frm} से {to} की टिकट अपने आप कट गई।",
              "{greet}, {name} {g_bol}, {frm} se {to} ki ticket apne aap kat gayi.",
              "{greet}, this is {name}; a ticket from {frm} to {to} was cancelled by itself."),
            V("पीएनआर {pnr} पर {fare} कटे थे, वापस सिर्फ़ {got} आए।",
              "PNR {pnr} par {fare} kate the, waapas sirf {got} aaye.",
              "{fare} was taken on PNR {pnr}, and only {got} has come back."),
            V("{name} {g_bol}, {d1} की यात्रा थी और टिकट कन्फ़र्म ही नहीं हुई।",
              "{name} {g_bol}, {d1} ki yaatra thi aur ticket confirm hi nahin hui.",
              "This is {name}; the journey was on {d1} and the ticket never got confirmed."),
        ),
        L(
            V("पीएनआर नंबर {pnr} है, और {people} लोगों की टिकट थी।",
              "PNR number {pnr} hai, aur {people} logon ki ticket thi.",
              "The PNR number is {pnr}, and the ticket was for {people} people."),
            V("{train} में {frm} से {to} की बुकिंग थी, तारीख़ {d1}।",
              "{train} mein {frm} se {to} ki booking thi, taareekh {d1}.",
              "The booking was on the {train} from {frm} to {to}, for {d1}."),
        ),
        L(
            V("वेटिंग {wl} पर रुक गई थी, और चार्ट बनते ही टिकट कट गई।",
              "Waiting {wl} par ruk gayi thi, aur chart bante hi ticket kat gayi.",
              "The waitlist stopped at {wl}, and the ticket was cancelled when the chart was made."),
            V("वेटिंग {wl} की नहीं, सॉरी, {wl} पर ही अटकी थी, कन्फ़र्म नहीं हुई।",
              "Waiting {wl} ki nahin, sorry, {wl} par hi atki thi, confirm nahin hui.",
              "The waitlist was not {wl} — sorry, it was stuck at {wl} and never confirmed."),
        ),
        OPT(
            V("पूरा {fare} कटा था, और वापस सिर्फ़ {got} आया।",
              "Poora {fare} kata tha, aur waapas sirf {got} aaya.",
              "The full {fare} was taken, and only {got} came back."),
            V("इतनी कटौती किस नियम से हुई, ये कहीं नहीं लिखा।",
              "Itni katauti kis niyam se hui, ye kahin nahin likha.",
              "Under what rule such a deduction was made is written nowhere."),
        ),
        L(
            V("मैंने टिकट कैंसल नहीं की, वो अपने आप कटी थी।",
              "Maine ticket cancel nahin ki, wo apne aap kati thi.",
              "I did not cancel the ticket; it was cancelled automatically."),
            V("न हमने यात्रा की, न {pnr} पर कोई और सेवा ली।",
              "Na humne yaatra ki, na {pnr} par koi aur seva li.",
              "We did not travel, nor did we take any other service on {pnr}."),
        ),
        OPT(
            V("{d2} को कस्टमर केयर पर बात की थी, नंबर {cno} मिला था।",
              "{d2} ko customer care par baat ki thi, number {cno} mila tha.",
              "I spoke to customer care on {d2} and was given number {cno}."),
            V("शिकायत {cno} पर कहा गया था कि सात दिन में आ जाएगा।",
              "Shikaayat {cno} par kaha gaya tha ki saat din mein aa jaayega.",
              "On complaint {cno} I was told it would come within seven days."),
        ),
        OPT(
            V("हमें उस दिन बस से जाना पड़ा, वो ख़र्चा अलग से हुआ।",
              "Humein us din bus se jaana pada, wo kharcha alag se hua.",
              "We had to go by bus that day, which was a separate expense."),
            V("{to} में ज़रूरी काम था, इसलिए {d1} की टिकट पहले से ली थी।",
              "{to} mein zaroori kaam tha, isliye {d1} ki ticket pehle se li thi.",
              "I had important work in {to}, which is why I booked the ticket for {d1} in advance."),
        ),
        OPT(
            V("पैसा उसी कार्ड पर आना चाहिए जिससे बुकिंग हुई थी।",
              "Paisa usi card par aana chaahiye jisse booking hui thi.",
              "The money should come back to the same card the booking was made from."),
            V("मुझे {pnr} का पूरा हिसाब चाहिए, कितना कटा और क्यों।",
              "Mujhe {pnr} ka poora hisaab chaahiye, kitna kata aur kyun.",
              "I want a full account of {pnr} — how much was deducted and why."),
        ),
        L(
            V("अगर {days} दिन में {pnr} का बाक़ी पैसा नहीं आया, तो मैं शिकायत {g_karunga}।",
              "Agar {days} din mein {pnr} ka baaki paisa nahin aaya, to main shikaayat {g_karunga}.",
              "If the rest of the money on {pnr} does not come within {days} days, I will complain."),
            V("{days} दिन में {pnr} का हिसाब भेजिए, वरना मुझे आगे जाना पड़ेगा।",
              "{days} din mein {pnr} ka hisaab bhejiye, warna mujhe aage jaana padega.",
              "Please send the account for {pnr} within {days} days, otherwise I will have to take it further."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि बाक़ी रक़म कब आएगी।",
              "Kripya {phone} par bata dijiye ki baaki raqam kab aayegi.",
              "Please tell me on {phone} when the remaining amount will come."),
            V("{pnr} का ब्यौरा मेल और {phone} दोनों पर भेज दीजिए।",
              "{pnr} ka byora mail aur {phone} dono par bhej dijiye.",
              "Please send the details of {pnr} both by email and to {phone}."),
        ),
    ],
)


def b_luggage(rng):
    name, g, _ = S.gendered(rng)
    value = rng.randrange(10, 120) * 1000
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, frm=S.pick(rng, E.CITY), to=S.pick(rng, E.CITY),
        company=S.pick(rng, E.COMPANY), value=num(value), d1=d1, d2=d2,
        pnr=S.alpha_code(rng, 2, 4, [2, 2, 2]),
        tag=S.numeric_code(rng, 8, [4, 4]), phone=S.phone(rng),
        days=small(rng.choice([2, 3, 5])),
        bags=small(rng.choice([1, 2, 3])),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        offered=num(int(value * 0.3 // 1000) * 1000), **g)


sc_luggage = Scenario(
    "lost_luggage", "A bag that never came off the belt",
    ["travel", "amounts", "digits", "negation", "condition", "self-correction"],
    b_luggage,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, मेरा सामान सफ़र में खो गया है।",
              "{greet}, main {name} {g_bol}, mera saamaan safar mein kho gaya hai.",
              "{greet}, this is {name}; my luggage has been lost in transit."),
            V("{greet}, {name} {g_bol}, {frm} से {to} की यात्रा में बैग नहीं मिला।",
              "{greet}, {name} {g_bol}, {frm} se {to} ki yaatra mein bag nahin mila.",
              "{greet}, this is {name}; a bag went missing on the journey from {frm} to {to}."),
            V("टैग नंबर {tag} है, और बैग {d1} से लापता है।",
              "Tag number {tag} hai, aur bag {d1} se laapata hai.",
              "The tag number is {tag}, and the bag has been missing since {d1}."),
            V("{name} {g_bol}, {bags} बैग में से एक अब तक नहीं मिला।",
              "{name} {g_bol}, {bags} bag mein se ek ab tak nahin mila.",
              "This is {name}; one of my {bags} bags has still not been found."),
        ),
        L(
            V("पीएनआर {pnr} है और टैग नंबर {tag}, दोनों रसीद पर हैं।",
              "PNR {pnr} hai aur tag number {tag}, dono raseed par hain.",
              "The PNR is {pnr} and the tag number is {tag}; both are on the receipt."),
            V("{d1} को {frm} से चले थे और {to} पहुँचे, बैग नहीं आया।",
              "{d1} ko {frm} se chale the aur {to} pahunche, bag nahin aaya.",
              "We left {frm} on {d1} and reached {to}, and the bag did not arrive."),
        ),
        L(
            V("बैग में क़रीब {value} का सामान था, कपड़े और दवाइयाँ भी।",
              "Bag mein kareeb {value} ka saamaan tha, kapde aur dawaaiyaan bhi.",
              "The bag had goods worth about {value}, including clothes and medicines."),
            V("क़ीमत {offered} की नहीं, सॉरी, सामान {value} का था, {offered} दिए जा रहे हैं।",
              "Keemat {offered} ki nahin, sorry, saamaan {value} ka tha, {offered} diye ja rahe hain.",
              "The value is not {offered} — sorry, the goods were worth {value}, and {offered} is being offered."),
        ),
        OPT(
            V("{d1} को ही काउंटर पर रिपोर्ट लिखवाई थी, नंबर {cno} मिला था।",
              "{d1} ko hi counter par report likhvaayi thi, number {cno} mila tha.",
              "I filed a report at the counter on {d1} itself and got number {cno}."),
            V("शिकायत {cno} पर {d2} तक कोई जानकारी नहीं दी गई।",
              "Shikaayat {cno} par {d2} tak koi jaankaari nahin di gayi.",
              "No information was given on complaint {cno} right up to {d2}."),
        ),
        L(
            V("मैंने {tag} वाला बैग कहीं छोड़ा नहीं, वो आपके ही हवाले किया था।",
              "Maine {tag} waala bag kahin chhoda nahin, wo aapke hi hawaale kiya tha.",
              "I did not leave the bag {tag} anywhere; I handed it over to you."),
            V("न {tag} वाले बैग में कुछ मना किया हुआ था, न वज़न ज़्यादा था।",
              "Na {tag} waale bag mein kuch mana kiya hua tha, na wazan zyaada tha.",
              "There was nothing prohibited in bag {tag}, and the weight was not excessive."),
        ),
        OPT(
            V("दवाइयाँ रोज़ की थीं, उनके बिना बहुत दिक़्क़त हो रही है।",
              "Dawaaiyaan roz ki theen, unke bina bahut dikkat ho rahi hai.",
              "The medicines were daily ones, and their loss has caused real difficulty."),
            V("{to} में हमें दोबारा कपड़े ख़रीदने पड़े, वो ख़र्चा अलग है।",
              "{to} mein humein dobaara kapde khareedne pade, wo kharcha alag hai.",
              "In {to} we had to buy clothes all over again, which is a separate expense."),
        ),
        OPT(
            V("{company} वाले कहते हैं कि बैग {frm} में ही रह गया था।",
              "{company} waale kehte hain ki bag {frm} mein hi reh gaya tha.",
              "{company} says the bag was left behind in {frm} itself."),
            V("अगर बैग {frm} में है तो {days} दिन में यहाँ भिजवा दीजिए।",
              "Agar bag {frm} mein hai to {days} din mein yahaan bhijva dijiye.",
              "If the bag is in {frm}, please have it sent here within {days} days."),
        ),
        OPT(
            V("मुझे बैग ही चाहिए, मुआवज़ा उसके बाद की बात है।",
              "Mujhe bag hi chaahiye, muaavza uske baad ki baat hai.",
              "I want the bag itself; compensation is a matter for after that."),
            V("अगर बैग नहीं मिलता तो पूरा {value} मिलना चाहिए।",
              "Agar bag nahin milta to poora {value} milna chaahiye.",
              "If the bag is not found, the full {value} should be paid."),
        ),
        L(
            V("अगर {days} दिन में {tag} नहीं मिला, तो मैं लिखित दावा {g_karunga}।",
              "Agar {days} din mein {tag} nahin mila, to main likhit daava {g_karunga}.",
              "If {tag} is not found within {days} days, I will put in a written claim."),
            V("{days} दिन में {value} पर जवाब दीजिए, वरना मुझे उपभोक्ता फ़ोरम जाना पड़ेगा।",
              "{days} din mein {value} par jawaab dijiye, warna mujhe upbhokta forum jaana padega.",
              "Please reply about the {value} within {days} days, otherwise I will have to go to the consumer forum."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {tag} का कुछ पता चला या नहीं।",
              "Kripya {phone} par bata dijiye ki {tag} ka kuch pata chala ya nahin.",
              "Please tell me on {phone} whether anything has been found about {tag}."),
            V("{cno} पर स्टेटस अपडेट करके {phone} पर सूचना दीजिए।",
              "{cno} par status update karke {phone} par soochna dijiye.",
              "Please update the status on {cno} and send word to {phone}."),
        ),
    ],
)


def b_toll(rng):
    name, g, _ = S.gendered(rng)
    deducted = rng.randrange(2, 20) * 100
    times = rng.randrange(2, 8)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), to=S.pick(rng, E.CITY),
        deducted=num(deducted), times=small(times),
        total=num(deducted * times), d1=d1, d2=d2,
        reg=S.vehicle_reg(rng), tag=S.numeric_code(rng, 10, [4, 3, 3]),
        phone=S.phone(rng), bank=S.pick(rng, E.BANK),
        days=small(rng.choice([3, 5, 7])),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        bal=num(rng.randrange(1, 30) * 100), **g)


sc_toll = Scenario(
    "toll_pass", "A toll tag charged for journeys never made",
    ["travel", "amounts", "digits", "negation", "condition", "self-correction"],
    b_toll,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, टोल टैग से ग़लत पैसे कट रहे हैं।",
              "{greet}, main {name} {g_bol}, toll tag se galat paise kat rahe hain.",
              "{greet}, this is {name}; wrong amounts are being deducted from a toll tag."),
            V("{greet}, {name} {g_bol} {city} से, गाड़ी {reg} के टैग पर शिकायत है।",
              "{greet}, {name} {g_bol} {city} se, gaadi {reg} ke tag par shikaayat hai.",
              "{greet}, this is {name} from {city}; I have a complaint about the tag on vehicle {reg}."),
            V("टैग {tag} से {times} बार {deducted} कट चुके हैं।",
              "Tag {tag} se {times} baar {deducted} kat chuke hain.",
              "{deducted} has been deducted {times} times from tag {tag}."),
            V("{name} {g_bol}, {d1} को गाड़ी घर पर खड़ी थी, फिर भी टोल कटा।",
              "{name} {g_bol}, {d1} ko gaadi ghar par khadi thi, phir bhi toll kata.",
              "This is {name}; on {d1} the car was standing at home and still a toll was taken."),
        ),
        L(
            V("गाड़ी का नंबर {reg} है, और टैग नंबर {tag}।",
              "Gaadi ka number {reg} hai, aur tag number {tag}.",
              "The vehicle number is {reg}, and the tag number is {tag}."),
            V("टैग {bank} के खाते से जुड़ा हुआ है, वहीं से पैसा जाता है।",
              "Tag {bank} ke khaate se juda hua hai, wahin se paisa jaata hai.",
              "The tag is linked to the {bank} account, and the money goes from there."),
        ),
        L(
            V("{d1} से अब तक {times} बार कटौती हुई है, हर बार {deducted}।",
              "{d1} se ab tak {times} baar katauti hui hai, har baar {deducted}.",
              "Since {d1} there have been {times} deductions, {deducted} each time."),
            V("संख्या {times} की नहीं, सॉरी, {times} बार ही कटा है, कुल {total}।",
              "Sankhya {times} ki nahin, sorry, {times} baar hi kata hai, kul {total}.",
              "The number is not {times} — sorry, it was deducted exactly {times} times, {total} in all."),
        ),
        OPT(
            V("उन दिनों गाड़ी {city} से बाहर गई ही नहीं थी।",
              "Un dinon gaadi {city} se baahar gayi hi nahin thi.",
              "On those days the car did not leave {city} at all."),
            V("{to} की तरफ़ तो हम {d2} के बाद गए ही नहीं।",
              "{to} ki taraf to hum {d2} ke baad gaye hi nahin.",
              "We have not gone towards {to} at all since {d2}."),
        ),
        L(
            V("मैंने टैग किसी और गाड़ी पर नहीं लगवाया, वो {reg} पर ही चिपका है।",
              "Maine tag kisi aur gaadi par nahin lagvaaya, wo {reg} par hi chipka hai.",
              "I have not put the tag on any other vehicle; it is stuck on {reg} itself."),
            V("न गाड़ी किसी को दी, न {tag} कहीं खोया है।",
              "Na gaadi kisi ko di, na {tag} kahin khoya hai.",
              "I did not lend the car to anyone, nor has {tag} been lost anywhere."),
        ),
        OPT(
            V("{d2} को कस्टमर केयर पर शिकायत की थी, नंबर {cno} मिला।",
              "{d2} ko customer care par shikaayat ki thi, number {cno} mila.",
              "I complained to customer care on {d2} and got number {cno}."),
            V("शिकायत {cno} पर कहा गया था कि जाँच करके बताएँगे।",
              "Shikaayat {cno} par kaha gaya tha ki jaanch karke bataayenge.",
              "On complaint {cno} I was told they would investigate and let me know."),
        ),
        OPT(
            V("टैग में अब सिर्फ़ {bal} बचे हैं, आगे का सफ़र मुश्किल है।",
              "Tag mein ab sirf {bal} bache hain, aage ka safar mushkil hai.",
              "Only {bal} is left in the tag now, which makes further travel difficult."),
            V("हर बार रीचार्ज करना पड़ता है, और पैसा कहीं और जा रहा है।",
              "Har baar recharge karna padta hai, aur paisa kahin aur ja raha hai.",
              "I have to recharge every time, and the money is going somewhere else."),
        ),
        OPT(
            V("मुझे {times} कटौतियों का पूरा ब्यौरा चाहिए, जगह और समय के साथ।",
              "Mujhe {times} katautiyon ka poora byora chaahiye, jagah aur samay ke saath.",
              "I want a full record of those {times} deductions, with place and time."),
            V("अगर किसी और गाड़ी ने मेरा टैग पढ़ा है तो वो आपकी ग़लती है।",
              "Agar kisi aur gaadi ne mera tag padha hai to wo aapki galati hai.",
              "If another vehicle has had my tag read against it, that is your error."),
        ),
        L(
            V("अगर {days} दिन में {total} वापस नहीं आया, तो मैं शिकायत दर्ज {g_karunga}।",
              "Agar {days} din mein {total} waapas nahin aaya, to main shikaayat darj {g_karunga}.",
              "If the {total} is not returned within {days} days, I will register a complaint."),
            V("{days} दिन में जाँच कीजिए, वरना मैं टैग बंद करवा {g_dunga}।",
              "{days} din mein jaanch kijiye, warna main tag band karva {g_dunga}.",
              "Please investigate within {days} days, otherwise I will have the tag deactivated."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि जाँच में क्या निकला।",
              "Kripya {phone} par bata dijiye ki jaanch mein kya nikla.",
              "Please tell me on {phone} what the investigation found."),
            V("{tag} का स्टेटमेंट {phone} पर भेज दीजिए।",
              "{tag} ka statement {phone} par bhej dijiye.",
              "Please send the statement for {tag} to {phone}."),
        ),
    ],
)


SCENARIOS = [sc_visa, sc_tour, sc_carrental, sc_waitlist, sc_luggage, sc_toll]
