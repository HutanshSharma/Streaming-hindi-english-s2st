# Municipal counters: building plans, water connections, parking, stray dogs, drains.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_plan(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 15, 60)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        fee=rupees(rng.choice([8000, 14000, 22000, 35000])),
        area=small(rng.choice([90, 120, 150, 200])),
        app=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        ward=small(rng.randrange(2, 55)),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 12)),
        days=small(rng.choice([15, 21, 30])),
        relation=S.pick(rng, E.RELATION_M), **g)


sc_plan = Scenario(
    "building_plan", "A house plan waiting on sanction past the monsoon",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_plan,
    [
        L(
            V("{greet}, {name} {g_bol}, मकान का नक़्शा पास करवाना है।",
              "{greet}, {name} {g_bol}, makaan ka naksha paas karvaana hai.",
              "{greet}, this is {name}; I need a house plan sanctioned."),
            V("{greet}, मैं {name} {g_bol} {locality} से, आवेदन {app} के बारे में।",
              "{greet}, main {name} {g_bol} {locality} se, aavedan {app} ke baare mein.",
              "{greet}, this is {name} from {locality}, about application {app}."),
            V("{d1} को नक़्शा जमा किया था, {months} महीने हो गए।",
              "{d1} ko naksha jama kiya tha, {months} mahine ho gaye.",
              "I submitted the plan on {d1}, and {months} months have passed."),
            V("{name} {g_bol}, {fee} भी जमा हो चुके हैं, काम नहीं बढ़ा।",
              "{name} {g_bol}, {fee} bhi jama ho chuke hain, kaam nahin badha.",
              "This is {name}; {fee} has been paid as well, and the work has not moved."),
        ),
        L(
            V("आवेदन संख्या {app} है और प्लॉट वार्ड {ward} में पड़ता है।",
              "Aavedan sankhya {app} hai aur plot ward {ward} mein padta hai.",
              "The application number is {app} and the plot falls in ward {ward}."),
            V("ज़मीन {area} वर्ग गज़ की है, नक़्शा उसी हिसाब से बना है।",
              "Zameen {area} varg gaz ki hai, naksha usi hisaab se bana hai.",
              "The plot is {area} square yards, and the plan is drawn to that."),
        ),
        L(
            V("{fee} {d1} को ही भर दिए थे, रसीद मेरे पास है।",
              "{fee} {d1} ko hi bhar diye the, raseed mere paas hai.",
              "I paid {fee} on {d1} itself, and I have the receipt."),
            V("वास्तुकार ने सारे काग़ज़ {app} के साथ लगा दिए थे।",
              "Vaastukaar ne saare kaagaz {app} ke saath laga diye the.",
              "The architect attached all the papers with {app}."),
        ),
        OPT(
            V("बरसात से पहले नींव डालनी थी, अब वह भी निकल गई।",
              "Barsaat se pehle neenv daalni thi, ab wah bhi nikal gayi.",
              "The foundation was to be laid before the rains, and that has gone past now."),
            V("मेरे {relation} के साथ मिलकर मकान बनवाना है।",
              "Mere {relation} ke saath milkar makaan banvaana hai.",
              "The house is to be built together with my {relation}."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई नियम तोड़ा गया है।",
              "{app} mein na koi kaagaz kam hai, na koi niyam toda gaya hai.",
              "On {app} no paper is missing, and no rule has been broken."),
            V("{area} गज़ पर जितना बन सकता है, उतना ही दिखाया गया है।",
              "{area} gaz par jitna ban sakta hai, utna hi dikhaaya gaya hai.",
              "Only as much as is permitted on {area} yards has been shown."),
        ),
        OPT(
            V("वार्ड {ward} के दफ़्तर में तीन बार जा {g_chuka} हूँ।",
              "Ward {ward} ke daftar mein teen baar ja {g_chuka} hoon.",
              "I have been to the ward {ward} office three times."),
            V("हर बार कहा जाता है कि फ़ाइल ऊपर भेज दी गई है।",
              "Har baar kaha jaata hai ki file oopar bhej di gayi hai.",
              "Every time I am told the file has been sent upward."),
        ),
        OPT(
            V("{city} में बाक़ी लोगों के नक़्शे जल्दी पास हो रहे हैं।",
              "{city} mein baaki logon ke naksha jaldi paas ho rahe hain.",
              "Other people's plans in {city} are being sanctioned quickly."),
            V("मेरी फ़ाइल में ऐसा क्या है, यह कोई बताता नहीं।",
              "Meri file mein aisa kya hai, yah koi bataata nahin.",
              "What is different about my file, nobody will say."),
        ),
        OPT(
            V("अगर कोई कमी है तो लिखकर दे दीजिए, आज ही पूरी कर {g_dunga}।",
              "Agar koi kami hai to likhkar de dijiye, aaj hi poori kar {g_dunga}.",
              "If anything is lacking, give it in writing and I will complete it today."),
            V("किराए का मकान छोड़ना है, इसलिए जल्दी की ज़रूरत है।",
              "Kiraaye ka makaan chhodna hai, isliye jaldi ki zaroorat hai.",
              "I have to give up a rented house, so there is some urgency."),
        ),
        L(
            V("अगर {days} दिन में नक़्शा पास नहीं हुआ, तो काम एक साल टल जाएगा।",
              "Agar {days} din mein naksha paas nahin hua, to kaam ek saal tal jaayega.",
              "If the plan is not sanctioned within {days} days, the work will slip a year."),
            V("अगर {d2} तक मंज़ूरी मिल जाए, तो मैं काम शुरू करवा {g_dunga}।",
              "Agar {d2} tak manzoori mil jaaye, to main kaam shuru karva {g_dunga}.",
              "If sanction comes by {d2}, I will have the work started."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} किस मेज़ पर है।",
              "Kripya {phone} par bata dijiye ki {app} kis mez par hai.",
              "Please tell me on {phone} which desk {app} is on."),
            V("मंज़ूरी मिलते ही {phone} पर ख़बर कर दीजिए।",
              "Manzoori milte hi {phone} par khabar kar dijiye.",
              "As soon as sanction comes, let me know on {phone}."),
        ),
    ])


def b_water_conn(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        apartment=S.pick(rng, E.APARTMENT),
        fee=rupees(rng.choice([3500, 6000, 9000, 14000])),
        tanker=rupees(rng.choice([600, 900, 1400])),
        app=S.numeric_code(rng, 8, [4, 4], style=st),
        ward=small(rng.randrange(2, 55)),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 10)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_water_conn = Scenario(
    "water_connection", "A new water connection paid for but never laid",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_water_conn,
    [
        L(
            V("{greet}, {name} {g_bol}, पानी का नया कनेक्शन लेना था।",
              "{greet}, {name} {g_bol}, paani ka naya connection lena tha.",
              "{greet}, this is {name}; I wanted a new water connection."),
            V("{greet}, मैं {name} {g_bol} {apartment}, {locality} से बोल रहा।",
              "{greet}, main {name} {g_bol} {apartment}, {locality} se bol raha.",
              "{greet}, this is {name} from {apartment} in {locality}."),
            V("आवेदन {app} {d1} को दिया था, अब तक कुछ नहीं हुआ।",
              "Aavedan {app} {d1} ko diya tha, ab tak kuch nahin hua.",
              "I gave application {app} on {d1} and nothing has happened yet."),
            V("{name} {g_bol}, {fee} जमा किए थे, लाइन अब तक नहीं पड़ी।",
              "{name} {g_bol}, {fee} jama kiye the, line ab tak nahin padi.",
              "This is {name}; I paid {fee}, and the line has still not been laid."),
        ),
        L(
            V("आवेदन संख्या {app} है और मकान वार्ड {ward} में है।",
              "Aavedan sankhya {app} hai aur makaan ward {ward} mein hai.",
              "The application number is {app} and the house is in ward {ward}."),
            V("{fee} {d1} को ही जमा हो गए थे, रसीद मेरे पास है।",
              "{fee} {d1} ko hi jama ho gaye the, raseed mere paas hai.",
              "{fee} was paid on {d1} itself, and I have the receipt."),
        ),
        L(
            V("{months} महीने से टैंकर मँगवाकर काम चला {g_raha} हूँ।",
              "{months} mahine se tanker mangvaakar kaam chala {g_raha} hoon.",
              "For {months} months I have been managing by ordering tankers."),
            V("हर टैंकर {tanker} का पड़ता है, यह रोज़ का ख़र्च है।",
              "Har tanker {tanker} ka padta hai, yah roz ka kharch hai.",
              "Each tanker costs {tanker}, and this is a daily expense."),
        ),
        OPT(
            V("{locality} में बाक़ी घरों में लाइन पहले से पड़ी है।",
              "{locality} mein baaki gharon mein line pehle se padi hai.",
              "The line is already laid to the other houses in {locality}."),
            V("सिर्फ़ मेरे यहाँ तक लाना है, मुश्किल से बीस फ़ुट का काम है।",
              "Sirf mere yahaan tak laana hai, mushkil se bees foot ka kaam hai.",
              "It only has to come up to my place, barely twenty feet of work."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई बक़ाया है।",
              "{app} mein na koi kaagaz kam hai, na koi bakaaya hai.",
              "On {app} no paper is missing, and nothing is outstanding."),
            V("मैंने कहीं से अवैध कनेक्शन नहीं लिया, यह जाँच लीजिए।",
              "Maine kahin se avaidh connection nahin liya, yah jaanch lijiye.",
              "I have taken no illegal connection from anywhere; please check that."),
        ),
        OPT(
            V("वार्ड {ward} के दफ़्तर में पूछा तो ठेकेदार का नाम बता दिया।",
              "Ward {ward} ke daftar mein poochha to thekedaar ka naam bata diya.",
              "When I asked at the ward {ward} office, they gave me a contractor's name."),
            V("ठेकेदार कहता है कि आदेश ही नहीं आया।",
              "Thekedaar kehta hai ki aadesh hi nahin aaya.",
              "The contractor says no order has come at all."),
        ),
        OPT(
            V("{city} में गर्मी में पानी का संकट और बढ़ जाता है।",
              "{city} mein garmi mein paani ka sankat aur badh jaata hai.",
              "The water shortage gets worse in {city} in the summer."),
            V("घर में बुज़ुर्ग हैं, रोज़ टैंकर का इंतज़ार मुश्किल है।",
              "Ghar mein buzurg hain, roz tanker ka intazaar mushkil hai.",
              "There are elderly people at home, and waiting for a tanker daily is hard."),
        ),
        OPT(
            V("अगर खुदाई की अनुमति चाहिए, तो मैं ले आ {g_jaunga}।",
              "Agar khudaai ki anumati chaahiye, to main le aa {g_jaunga}.",
              "If permission to dig is needed, I will get it."),
            V("{fee} के अलावा और कुछ लगे तो बता दीजिए।",
              "{fee} ke alaawa aur kuch lage to bata dijiye.",
              "If anything beyond {fee} is payable, please tell me."),
        ),
        L(
            V("अगर {days} दिन में लाइन नहीं पड़ी, तो मैं शिकायत ऊपर करूँगा।",
              "Agar {days} din mein line nahin padi, to main shikaayat oopar karoonga.",
              "If the line is not laid within {days} days, I will take the complaint higher."),
            V("अगर {d2} तक काम हो जाए, तो {tanker} का ख़र्च बच जाएगा।",
              "Agar {d2} tak kaam ho jaaye, to {tanker} ka kharch bach jaayega.",
              "If the work is done by {d2}, the expense of {tanker} will be saved."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर कब काम होगा।",
              "Kripya {phone} par bata dijiye ki {app} par kab kaam hoga.",
              "Please tell me on {phone} when work on {app} will happen."),
            V("आदमी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Aadmi bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending men, let me know on {phone}."),
        ),
    ])


def b_parking(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        neighbour=S.person(rng), reg=S.vehicle_reg(rng, st),
        charge=rupees(rng.choice([600, 900, 1500, 2200])),
        slot=small(rng.randrange(3, 60)),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 16)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_parking = Scenario(
    "parking_slot", "A society parking slot being used by somebody else",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_parking,
    [
        L(
            V("{greet}, {name} {g_bol}, पार्किंग को लेकर शिकायत है।",
              "{greet}, {name} {g_bol}, parking ko lekar shikaayat hai.",
              "{greet}, this is {name}; I have a complaint about parking."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, स्लॉट {slot} मेरा है।",
              "{greet}, main {name} {g_bol} {apartment} se, slot {slot} mera hai.",
              "{greet}, this is {name} from {apartment}; slot {slot} is mine."),
            V("{months} महीने से हर महीने {charge} दे {g_raha} हूँ।",
              "{months} mahine se har mahine {charge} de {g_raha} hoon.",
              "I have been paying {charge} every month for {months} months."),
            V("{name} {g_bol}, अपनी गाड़ी {reg} खड़ी करने की जगह नहीं मिलती।",
              "{name} {g_bol}, apni gaadi {reg} khadi karne ki jagah nahin milti.",
              "This is {name}; I cannot find room to park my vehicle {reg}."),
        ),
        L(
            V("स्लॉट संख्या {slot} मेरे नाम पर है, पर्ची {ref} है।",
              "Slot sankhya {slot} mere naam par hai, parchi {ref} hai.",
              "Slot number {slot} is in my name, and the slip is {ref}."),
            V("हर महीने {charge} समय पर जमा {g_karta} हूँ, एक बार भी देर नहीं की।",
              "Har mahine {charge} samay par jama {g_karta} hoon, ek baar bhi der nahin ki.",
              "I pay {charge} on time every month and have never once been late."),
        ),
        L(
            V("{d1} से {neighbour} की गाड़ी वहीं खड़ी रहती है।",
              "{d1} se {neighbour} ki gaadi wahin khadi rehti hai.",
              "Since {d1}, {neighbour}'s vehicle has been standing there."),
            V("{neighbour} से कहा भी, पर उन्होंने गाड़ी नहीं हटाई।",
              "{neighbour} se kaha bhi, par unhone gaadi nahin hataai.",
              "I did speak to {neighbour}, but they did not move the vehicle."),
        ),
        OPT(
            V("{reg} को बाहर सड़क पर खड़ी करनी पड़ती है।",
              "{reg} ko baahar sadak par khadi karni padti hai.",
              "{reg} has to be parked outside on the road."),
            V("वहाँ {d2} को किसी ने शीशा तोड़ दिया था।",
              "Wahaan {d2} ko kisi ne sheesha tod diya tha.",
              "There on {d2} somebody broke a window."),
        ),
        L(
            V("मैंने कभी किसी और का स्लॉट नहीं लिया, न कोई झगड़ा किया।",
              "Maine kabhi kisi aur ka slot nahin liya, na koi jhagda kiya.",
              "I have never taken anybody else's slot, and I have not quarrelled."),
            V("{ref} पर जो लिखा है, मैं उसी का हक़ माँग {g_raha} हूँ।",
              "{ref} par jo likha hai, main usi ka haq maang {g_raha} hoon.",
              "I am only asking for what {ref} says is mine."),
        ),
        OPT(
            V("{apartment} में और भी लोग इसी बात से परेशान हैं।",
              "{apartment} mein aur bhi log isi baat se pareshaan hain.",
              "Others in {apartment} are troubled by the same thing."),
            V("बैठक में यह बात उठाई भी गई, पर कुछ नहीं हुआ।",
              "Baithak mein yah baat uthaai bhi gayi, par kuch nahin hua.",
              "The matter was raised at the meeting as well, and nothing came of it."),
        ),
        OPT(
            V("स्लॉट {slot} पर नंबर लिखवा दीजिए तो झगड़ा ही न हो।",
              "Slot {slot} par number likhva dijiye to jhagda hi na ho.",
              "If the number is painted on slot {slot}, there would be no dispute at all."),
            V("{reg} का नंबर भी वहीं लिख दिया जाए तो साफ़ रहेगा।",
              "{reg} ka number bhi wahin likh diya jaaye to saaf rahega.",
              "If {reg}'s number is written there too, it will be clear."),
        ),
        OPT(
            V("{charge} देने में कोई आपत्ति नहीं, बस जगह मिलनी चाहिए।",
              "{charge} dene mein koi aapatti nahin, bas jagah milni chaahiye.",
              "I have no objection to paying {charge}; the place just has to be available."),
            V("{locality} में बाहर खड़ी गाड़ी सुरक्षित नहीं रहती।",
              "{locality} mein baahar khadi gaadi surakshit nahin rehti.",
              "A vehicle parked outside in {locality} is not safe."),
        ),
        L(
            V("अगर {days} दिन में जगह ख़ाली नहीं हुई, तो मैं {charge} देना बंद कर {g_dunga}।",
              "Agar {days} din mein jagah khaali nahin hui, to main {charge} dena band kar {g_dunga}.",
              "If the space is not cleared within {days} days, I will stop paying {charge}."),
            V("अगर स्लॉट {slot} पर निशान लग जाए, तो बात यहीं ख़त्म हो जाएगी।",
              "Agar slot {slot} par nishaan lag jaaye, to baat yahin khatm ho jaayegi.",
              "If slot {slot} is marked, the matter will end here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {ref}."),
            V("कुछ तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Kuch tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once something is settled, let me know on {phone}."),
        ),
    ])


def b_drain(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        ward=small(rng.randrange(2, 55)),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        charge=rupees(rng.choice([800, 1200, 2000])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        houses=small(rng.choice([8, 14, 22, 30])),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([2, 3, 5])),
        relation=S.pick(rng, E.RELATION_F), **g)


sc_drain = Scenario(
    "drain_overflow", "An open drain overflowing into a lane",
    ["places", "numbers", "digits", "amounts", "negation", "condition"],
    b_drain,
    [
        L(
            V("{greet}, {name} {g_bol} {locality} से, नाली की शिकायत है।",
              "{greet}, {name} {g_bol} {locality} se, naali ki shikaayat hai.",
              "{greet}, this is {name} from {locality}; I have a complaint about a drain."),
            V("{greet}, मैं {name} {g_bol}, वार्ड {ward} में गंदा पानी भर गया है।",
              "{greet}, main {name} {g_bol}, ward {ward} mein ganda paani bhar gaya hai.",
              "{greet}, this is {name}; dirty water has collected in ward {ward}."),
            V("{weeks} हफ़्ते से नाली बंद पड़ी है, कोई देखने नहीं आया।",
              "{weeks} hafte se naali band padi hai, koi dekhne nahin aaya.",
              "The drain has been blocked for {weeks} weeks and nobody has come to look."),
            V("{name} {g_bol}, {d1} को शिकायत {ref} दर्ज करवाई थी।",
              "{name} {g_bol}, {d1} ko shikaayat {ref} darj karvaayi thi.",
              "This is {name}; I registered complaint {ref} on {d1}."),
        ),
        L(
            V("शिकायत संख्या {ref} है और गली वार्ड {ward} में आती है।",
              "Shikaayat sankhya {ref} hai aur gali ward {ward} mein aati hai.",
              "The complaint number is {ref} and the lane falls in ward {ward}."),
            V("{d1} को दर्ज हुई थी, तब से कोई नहीं आया।",
              "{d1} ko darj hui thi, tab se koi nahin aaya.",
              "It was registered on {d1}, and nobody has come since."),
        ),
        L(
            V("गली के {houses} घरों का पानी इसी नाली से जाता है।",
              "Gali ke {houses} gharon ka paani isi naali se jaata hai.",
              "The water from {houses} houses in the lane goes through this drain."),
            V("अब पानी घरों के दरवाज़ों तक आ गया है।",
              "Ab paani gharon ke darwaazon tak aa gaya hai.",
              "Now the water has come up to the doors of the houses."),
        ),
        OPT(
            V("घर में मेरी {relation} बीमार हैं, बदबू से हालत ख़राब है।",
              "Ghar mein meri {relation} beemaar hain, badboo se haalat kharaab hai.",
              "My {relation} at home is unwell, and the smell makes it worse."),
            V("बच्चों का स्कूल जाना भी मुश्किल हो गया है।",
              "Bachchon ka school jaana bhi mushkil ho gaya hai.",
              "Even getting the children to school has become difficult."),
        ),
        L(
            V("गली में किसी ने कचरा नहीं डाला, यह हम सब जानते हैं।",
              "Gali mein kisi ne kachra nahin daala, yah hum sab jaante hain.",
              "Nobody in the lane has thrown rubbish in; we all know that."),
            V("न कोई निर्माण चल रहा है, न किसी ने नाली तोड़ी है।",
              "Na koi nirmaan chal raha hai, na kisi ne naali todi hai.",
              "No construction is going on, and nobody has broken the drain."),
        ),
        OPT(
            V("वार्ड {ward} के दफ़्तर में {weeks} हफ़्ते से फ़ोन कर रहे हैं।",
              "Ward {ward} ke daftar mein {weeks} hafte se phone kar rahe hain.",
              "We have been ringing the ward {ward} office for {weeks} weeks."),
            V("हर बार नई शिकायत संख्या दे दी जाती है।",
              "Har baar nayi shikaayat sankhya de di jaati hai.",
              "Every time a new complaint number is given."),
        ),
        OPT(
            V("{houses} घरों ने मिलकर {charge} चंदा भी जमा कर लिया है।",
              "{houses} gharon ne milkar {charge} chanda bhi jama kar liya hai.",
              "The {houses} houses have together collected {charge} between them."),
            V("अगर नगर निगम न कर सके, तो हम ख़ुद करवा लेंगे।",
              "Agar nagar nigam na kar sake, to hum khud karva lenge.",
              "If the corporation cannot do it, we will get it done ourselves."),
        ),
        OPT(
            V("{city} में बरसात शुरू होने वाली है, तब और बुरा होगा।",
              "{city} mein barsaat shuru hone waali hai, tab aur bura hoga.",
              "The rains are about to start in {city}, and then it will be worse."),
            V("एक बार मशीन भिजवा दीजिए, काम एक दिन का है।",
              "Ek baar machine bhijva dijiye, kaam ek din ka hai.",
              "Send a machine once; it is a single day's work."),
        ),
        L(
            V("अगर {days} दिन में सफ़ाई नहीं हुई, तो हम सब दफ़्तर आएँगे।",
              "Agar {days} din mein safaai nahin hui, to hum sab daftar aayenge.",
              "If it is not cleaned within {days} days, we will all come to the office."),
            V("अगर {d2} तक काम हो जाए, तो बरसात से पहले राहत मिल जाएगी।",
              "Agar {d2} tak kaam ho jaaye, to barsaat se pehle raahat mil jaayegi.",
              "If the work is done by {d2}, there will be relief before the rains."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("गाड़ी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Gaadi bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending a vehicle, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_plan, sc_water_conn, sc_parking, sc_drain]
