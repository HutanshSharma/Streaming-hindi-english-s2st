# Electricity, water, gas, municipal and civil-supplies calls.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small


# --------------------------------------------------------------------------
# An electricity bill many times the usual one
# --------------------------------------------------------------------------

def b_power(rng):
    name, g, _ = S.gendered(rng)
    usual = rng.randrange(6, 30) * 100
    this = usual * rng.randrange(6, 14) + rng.choice([0, 100, 400])
    reading = rng.randrange(4000, 20000)
    d1, d2 = S.two_dates(rng, 20, 60)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        usual=num(usual), this=num(this), reading=num(reading),
        consumer=S.numeric_code(rng, 7, [3, 4]), d1=d1, d2=d2,
        paid=num(usual), phone=S.phone(rng),
        village=S.pick(rng, E.VILLAGE),
        days=small(rng.choice([3, 5, 7, 10])), **g)


sc_power = Scenario(
    "electricity_bill", "An electricity bill many times the usual one",
    ["utilities", "amounts", "digits", "negation", "condition", "self-correction"],
    b_power,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, बिजली के बिल की शिकायत दर्ज करवानी है।",
              "{greet}, main {name} {g_bol}, bijli ke bill ki shikaayat darj karvaani hai.",
              "{greet}, this is {name}; I want to register a complaint about an electricity bill."),
            V("{greet}, {name} {g_bol} {locality} से, इस बार का बिजली बिल बिल्कुल ग़लत आया है।",
              "{greet}, {name} {g_bol} {locality} se, is baar ka bijli bill bilkul galat aaya hai.",
              "{greet}, this is {name} from {locality}; this time the electricity bill has come completely wrong."),
        ),
        L(
            V("कंज़्यूमर नंबर है {consumer}, घर {locality} में है।",
              "Consumer number hai {consumer}, ghar {locality} mein hai.",
              "The consumer number is {consumer}, and the house is in {locality}."),
            V("मेरा उपभोक्ता नंबर {consumer} है, {city} डिवीज़न में आता है।",
              "Mera upbhokta number {consumer} hai, {city} division mein aata hai.",
              "My consumer number is {consumer}; it falls under the {city} division."),
        ),
        L(
            V("हर महीने बिल लगभग {usual} आता है, पर इस बार {this} आया है।",
              "Har mahine bill lagbhag {usual} aata hai, par is baar {this} aaya hai.",
              "Every month the bill is about {usual}, but this time it has come to {this}."),
            V("बिल {usual} का आता था, सॉरी, {usual} के आसपास, और अब {this} थमा दिया।",
              "Bill {usual} ka aata tha, sorry, {usual} ke aaspaas, aur ab {this} thama diya.",
              "The bill used to be {usual} — sorry, around {usual} — and now {this} has been handed to me."),
        ),
        L(
            V("मीटर रीडिंग वाला {d1} के बाद आया ही नहीं, एवरेज से बिल बना दिया।",
              "Meter reading waala {d1} ke baad aaya hi nahin, average se bill bana diya.",
              "The meter reader has not come since {d1}; the bill was simply made on an average."),
            V("न कोई रीडिंग लेने आया, न {d1} के बाद कोई नोटिस मिला।",
              "Na koi reading lene aaya, na {d1} ke baad koi notice mila.",
              "Nobody came to take a reading, and no notice came after {d1} either."),
        ),
        L(
            V("मीटर में रीडिंग अभी {reading} है, मैं फ़ोटो भेज {g_sakta}।",
              "Meter mein reading abhi {reading} hai, main photo bhej {g_sakta}.",
              "The reading on the meter right now is {reading}; I can send a photograph."),
            V("आज की रीडिंग {reading} है, आप ख़ुद आदमी भेजकर मिलवा लीजिए।",
              "Aaj ki reading {reading} hai, aap khud aadmi bhejkar milva lijiye.",
              "Today's reading is {reading}; send someone yourself and have it matched."),
        ),
        OPT(
            V("घर {d1} से {d2} तक बंद था, हम लोग {village} गए हुए थे।",
              "Ghar {d1} se {d2} tak band tha, hum log {village} gaye hue the.",
              "The house was shut from {d1} to {d2}; we had gone to {village}."),
            V("{d1} से {d2} तक न एसी चला, न मोटर, सिर्फ़ फ़्रिज चालू था।",
              "{d1} se {d2} tak na AC chala, na motor, sirf fridge chaalu tha.",
              "From {d1} to {d2} neither the air conditioner nor the motor ran; only the fridge was on."),
        ),
        OPT(
            V("पिछले महीने का {paid} मैंने {d2} को ऑनलाइन भर दिया था, रसीद भी है।",
              "Pichhle mahine ka {paid} maine {d2} ko online bhar diya tha, raseed bhi hai.",
              "I paid last month's {paid} online on {d2}, and I have the receipt."),
            V("मेरा कोई बकाया नहीं है, {paid} तक सब क्लियर है।",
              "Mera koi bakaaya nahin hai, {paid} tak sab clear hai.",
              "I have no arrears; everything up to {paid} is clear."),
        ),
        OPT(
            V("मीटर पुराना ज़रूर है, पर {reading} साफ़ दिख रही है।",
              "Meter purana zaroor hai, par {reading} saaf dikh rahi hai.",
              "The meter is old, certainly, but {reading} shows clearly on it."),
            V("पड़ोस में सबका बिल {usual} के आसपास ही आया है इस बार।",
              "Pados mein sabka bill {usual} ke aaspaas hi aaya hai is baar.",
              "Everyone in the neighbourhood has got a bill of around {usual} this time."),
        ),
        L(
            V("जब तक {consumer} का बिल ठीक नहीं होता, प्लीज़ कनेक्शन मत काटिएगा।",
              "Jab tak {consumer} ka bill theek nahin hota, please connection mat kaatiyega.",
              "Until the bill on {consumer} is corrected, please do not cut the connection."),
            V("अगर {days} दिन में बिल सही नहीं हुआ, तो मैं ऑफ़िस में लिखित शिकायत {g_dunga}।",
              "Agar {days} din mein bill sahi nahin hua, to main office mein likhit shikaayat {g_dunga}.",
              "If the bill is not corrected within {days} days, I will give a written complaint at the office."),
        ),
        L(
            V("सुधरा हुआ बिल {phone} पर भेज दीजिए, मैं उसी दिन भर {g_dunga}।",
              "Sudhra hua bill {phone} par bhej dijiye, main usi din bhar {g_dunga}.",
              "Please send the corrected bill to {phone} and I will pay it the same day."),
            V("{consumer} पर शिकायत दर्ज करके नंबर मुझे बता दीजिए।",
              "{consumer} par shikaayat darj karke number mujhe bata dijiye.",
              "Please register the complaint against {consumer} and give me the number."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A water supply line that has been leaking for weeks
# --------------------------------------------------------------------------

def b_water(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 5, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        apt=S.pick(rng, E.APARTMENT), consumer=S.numeric_code(rng, 8, [4, 4]),
        d1=d1, d2=d2, phone=S.phone(rng), bill=num(rng.randrange(3, 20) * 100),
        hours=small(rng.choice([1, 2, 3])),
        time=clock(rng.choice([5, 6, 7]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5, 7])),
        weeks=small(rng.choice([2, 3, 4, 6])),
        cno=S.alpha_code(rng, 2, 5, [2, 3, 2]), **g)


sc_water = Scenario(
    "water_supply", "A leaking water line and no supply",
    ["utilities", "civic", "dates", "negation", "condition", "self-correction"],
    b_water,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, पानी की लाइन लीक हो रही है।",
              "{greet}, main {name} {g_bol} {locality} se, paani ki line leak ho rahi hai.",
              "{greet}, this is {name} from {locality}; the water line is leaking."),
            V("{greet}, {name} {g_bol}, {apt} के सामने वाली पाइपलाइन फूटी हुई है।",
              "{greet}, {name} {g_bol}, {apt} ke saamne waali pipeline phooti hui hai.",
              "{greet}, this is {name}; the pipeline in front of {apt} has burst."),
        ),
        L(
            V("कंज़्यूमर नंबर {consumer} है, मकान {apt} में है।",
              "Consumer number {consumer} hai, makaan {apt} mein hai.",
              "The consumer number is {consumer}, and the house is in {apt}."),
            V("मेरा नंबर {consumer} है, नहीं नहीं, ये कंज़्यूमर नंबर है, मकान {apt} में है।",
              "Mera number {consumer} hai, nahin nahin, ye consumer number hai, makaan {apt} mein hai.",
              "My number is {consumer} — no, no, that is the consumer number, and the house is in {apt}."),
        ),
        L(
            V("{d1} से पानी सड़क पर बह रहा है, और घरों में प्रेशर नहीं आ रहा।",
              "{d1} se paani sadak par beh raha hai, aur gharon mein pressure nahin aa raha.",
              "Water has been running onto the road since {d1}, and there is no pressure in the houses."),
            V("लीक {d1} को शुरू हुई थी और {weeks} हफ़्ते से वैसी ही है।",
              "Leak {d1} ko shuru hui thi aur {weeks} hafte se waisi hi hai.",
              "The leak started on {d1} and has been the same for {weeks} weeks."),
        ),
        OPT(
            V("{consumer} पर सप्लाई सिर्फ़ {time} आती है, और वो भी {hours} घंटे से कम।",
              "{consumer} par supply sirf {time} aati hai, aur wo bhi {hours} ghante se kam.",
              "On {consumer} the supply comes only at {time}, and even then for less than {hours} hours."),
            V("{d1} से {hours} घंटे की सप्लाई में से आधा पानी सड़क पर ही बह जाता है।",
              "{d1} se {hours} ghante ki supply mein se aadha paani sadak par hi beh jaata hai.",
              "Since {d1}, half of the {hours} hours of supply runs away onto the road."),
        ),
        L(
            V("मैंने {d2} को शिकायत दर्ज करवाई थी, नंबर {cno} मिला था।",
              "Maine {d2} ko shikaayat darj karvaayi thi, number {cno} mila tha.",
              "I registered a complaint on {d2} and was given number {cno}."),
            V("{cno} पर शिकायत {d2} से खुली है, पर कोई आदमी नहीं आया।",
              "{cno} par shikaayat {d2} se khuli hai, par koi aadmi nahin aaya.",
              "The complaint under {cno} has been open since {d2}, but nobody has come."),
        ),
        OPT(
            V("बिल मैं हर बार समय पर भर {g_raha} हूँ, पिछला {bill} भी जमा है।",
              "Bill main har baar samay par bhar {g_raha} hoon, pichhla {bill} bhi jama hai.",
              "I pay the bill on time every time; the last {bill} is deposited as well."),
            V("न {consumer} पर कोई बकाया है, न कभी कनेक्शन में छेड़छाड़ की है।",
              "Na {consumer} par koi bakaaya hai, na kabhi connection mein chhedchhaad ki hai.",
              "There are no arrears on {consumer}, and I have never tampered with the connection."),
        ),
        OPT(
            V("{locality} की पूरी गली में कीचड़ भर गया है, बच्चे फिसल रहे हैं।",
              "{locality} ki poori gali mein keechad bhar gaya hai, bachche phisal rahe hain.",
              "The whole lane in {locality} is full of mud, and children are slipping."),
            V("{apt} के लोग टैंकर मँगवा रहे हैं, हर बार अलग ख़र्चा होता है।",
              "{apt} ke log tanker mangva rahe hain, har baar alag kharcha hota hai.",
              "The people in {apt} are having tankers brought in, and each time it is an extra expense."),
        ),
        OPT(
            V("जूनियर इंजीनियर {d2} को देखने आए थे, पर काम शुरू नहीं हुआ।",
              "Junior engineer {d2} ko dekhne aaye the, par kaam shuru nahin hua.",
              "The junior engineer came to look on {d2}, but the work did not start."),
            V("अगर पाइप बदलनी है तो बता दीजिए, {weeks} हफ़्ते तो हो ही गए।",
              "Agar pipe badalni hai to bata dijiye, {weeks} hafte to ho hi gaye.",
              "If the pipe has to be replaced, please say so; {weeks} weeks have already gone by."),
        ),
        L(
            V("अगर {days} दिन में लीक बंद नहीं हुई, तो मैं {cno} के साथ नगर निगम में शिकायत {g_karunga}।",
              "Agar {days} din mein leak band nahin hui, to main {cno} ke saath nagar nigam mein shikaayat {g_karunga}.",
              "If the leak is not stopped within {days} days, I will complain to the municipal corporation quoting {cno}."),
            V("{days} दिन में आदमी भेजिए, वरना हम {locality} की पूरी गली मिलकर आवेदन देंगे।",
              "{days} din mein aadmi bhejiye, warna hum {locality} ki poori gali milkar aavedan denge.",
              "Please send someone within {days} days, otherwise the whole lane in {locality} will apply together."),
        ),
        L(
            V("आदमी आने से पहले {phone} पर कॉल करवा दीजिएगा।",
              "Aadmi aane se pehle {phone} par call karva dijiyega.",
              "Please have someone call {phone} before the man comes."),
            V("{cno} पर स्टेटस अपडेट करके मुझे {phone} पर बता दीजिए।",
              "{cno} par status update karke mujhe {phone} par bata dijiye.",
              "Please update the status on {cno} and let me know on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A property tax demand on the wrong area
# --------------------------------------------------------------------------

def b_tax(rng):
    name, g, _ = S.gendered(rng)
    actual = rng.randrange(60, 200) * 10
    shown = actual + rng.randrange(20, 120) * 10
    demand = rng.randrange(4, 40) * 1000
    should = int(demand * rng.choice([0.4, 0.5, 0.6]) // 100) * 100
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        actual=num(actual), shown=num(shown), demand=num(demand),
        should=num(should), d1=d1, d2=d2,
        prop=S.alpha_code(rng, 2, 7, [2, 3, 4]),
        phone=S.phone(rng), days=small(rng.choice([7, 10, 15])),
        father=S.person(rng, "m"), **g)


sc_tax = Scenario(
    "property_tax", "A property tax demand based on the wrong area",
    ["civic", "amounts", "dates", "negation", "condition", "self-correction"],
    b_tax,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, प्रॉपर्टी टैक्स के नोटिस के बारे में बात करनी है।",
              "{greet}, main {name} {g_bol}, property tax ke notice ke baare mein baat karni hai.",
              "{greet}, this is {name}; I need to talk about a property tax notice."),
            V("{greet}, {name} {g_bol} {locality} से, मेरे मकान का टैक्स ग़लत लगाया गया है।",
              "{greet}, {name} {g_bol} {locality} se, mere makaan ka tax galat lagaaya gaya hai.",
              "{greet}, this is {name} from {locality}; the tax on my house has been assessed wrongly."),
        ),
        L(
            V("प्रॉपर्टी आईडी {prop} है, मकान {locality} में है।",
              "Property ID {prop} hai, makaan {locality} mein hai.",
              "The property ID is {prop}, and the house is in {locality}."),
            V("{city} नगर निगम में मेरी प्रॉपर्टी आईडी {prop} दर्ज है।",
              "{city} nagar nigam mein meri property ID {prop} darj hai.",
              "My property ID {prop} is registered with the {city} municipal corporation."),
        ),
        L(
            V("रिकॉर्ड में एरिया {shown} वर्ग फ़ीट चढ़ा है, जबकि मकान {actual} वर्ग फ़ीट का है।",
              "Record mein area {shown} varg feet chadha hai, jabki makaan {actual} varg feet ka hai.",
              "The record shows the area as {shown} square feet, whereas the house is {actual} square feet."),
            V("एरिया {shown} नहीं, सॉरी, {actual} वर्ग फ़ीट है, रजिस्ट्री में भी यही लिखा है।",
              "Area {shown} nahin, sorry, {actual} varg feet hai, registry mein bhi yahi likha hai.",
              "The area is not {shown} — sorry, it is {actual} square feet, and the registry says the same."),
        ),
        L(
            V("इसीलिए डिमांड {demand} की आ गई, जबकि बननी {should} चाहिए थी।",
              "Isiliye demand {demand} ki aa gayi, jabki banni {should} chaahiye thi.",
              "That is why the demand has come to {demand}, when it should have been {should}."),
            V("नोटिस {d1} का है और उसमें {demand} माँगा गया है।",
              "Notice {d1} ka hai aur usmein {demand} maanga gaya hai.",
              "The notice is dated {d1} and asks for {demand}."),
        ),
        L(
            V("मकान {father} जी के नाम था, और {d2} को मेरे नाम ट्रांसफ़र हुआ।",
              "Makaan {father} ji ke naam tha, aur {d2} ko mere naam transfer hua.",
              "The house was in the name of {father}, and it was transferred to my name on {d2}."),
            V("नाम में भी {father} जी ही चढ़ा है, जबकि {d2} को म्यूटेशन हो चुका है।",
              "Naam mein bhi {father} ji hi chadha hai, jabki {d2} ko mutation ho chuka hai.",
              "The name still shows {father}, although the mutation was done on {d2}."),
        ),
        OPT(
            V("मैंने कोई निर्माण नहीं करवाया, न ही कोई मंज़िल बढ़ाई {d2} के बाद।",
              "Maine koi nirmaan nahin karvaaya, na hi koi manzil badhaayi {d2} ke baad.",
              "I have not done any construction, nor added any floor since {d2}."),
            V("न कोई दुकान है, न किराएदार, {actual} वर्ग फ़ीट में हम ख़ुद रह रहे हैं।",
              "Na koi dukaan hai, na kiraayedaar, {actual} varg feet mein hum khud reh rahe hain.",
              "There is no shop and no tenant; we live in those {actual} square feet ourselves."),
        ),
        OPT(
            V("पिछले साल तक टैक्स {should} ही आता था, रसीदें मेरे पास हैं।",
              "Pichhle saal tak tax {should} hi aata tha, raseedein mere paas hain.",
              "Until last year the tax was {should}; I have the receipts."),
            V("{d1} के नोटिस में पुराना पता भी छपा है, वो भी ठीक करवाना है।",
              "{d1} ke notice mein purana pata bhi chhapa hai, wo bhi theek karvaana hai.",
              "The notice of {d1} also has the old address printed on it, which needs correcting too."),
        ),
        OPT(
            V("नाप के लिए आपका आदमी आ जाए तो मैं {d2} के काग़ज़ दिखा {g_dunga}।",
              "Naap ke liye aapka aadmi aa jaaye to main {d2} ke kaagaz dikha {g_dunga}.",
              "If your man comes for the measurement, I will show him the papers from {d2}."),
            V("मैं टैक्स भरने को तैयार हूँ, पर {should} वाला, {demand} वाला नहीं।",
              "Main tax bharne ko taiyaar hoon, par {should} waala, {demand} waala nahin.",
              "I am ready to pay the tax, but the {should} one, not the {demand} one."),
        ),
        L(
            V("अगर {days} दिन में {prop} पर सुधार नहीं हुआ, तो मैं अपील दायर {g_karunga}।",
              "Agar {days} din mein {prop} par sudhaar nahin hua, to main appeal daayar {g_karunga}.",
              "If {prop} is not corrected within {days} days, I will file an appeal."),
            V("{days} दिन में रिकॉर्ड ठीक कीजिए, फिर मैं उसी दिन {should} जमा कर {g_dunga}।",
              "{days} din mein record theek kijiye, phir main usi din {should} jama kar {g_dunga}.",
              "Please correct the record within {days} days, and I will deposit the {should} the same day."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A gas cylinder booked and paid for but never delivered
# --------------------------------------------------------------------------

def b_gas(rng):
    name, g, _ = S.gendered(rng)
    price = rng.choice([850, 900, 950, 1050, 1100])
    extra = rng.choice([50, 100, 150])
    d1, d2 = S.two_dates(rng, 3, 15)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        price=num(price), extra=num(extra), total=num(price + extra),
        consumer=S.numeric_code(rng, 9, [3, 3, 3]), d1=d1, d2=d2,
        phone=S.phone(rng), alt=S.phone(rng),
        boy=S.person(rng, "m"), agency=S.pick(rng, E.SHOP),
        days=small(rng.choice([2, 3, 5])),
        booking=S.numeric_code(rng, 8, [4, 4]), **g)


sc_gas = Scenario(
    "gas_cylinder", "A gas cylinder paid for but not delivered",
    ["utilities", "amounts", "digits", "negation", "condition", "self-correction"],
    b_gas,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, गैस सिलेंडर अभी तक नहीं आया।",
              "{greet}, main {name} {g_bol} {locality} se, gas cylinder abhi tak nahin aaya.",
              "{greet}, this is {name} from {locality}; the gas cylinder has still not come."),
            V("{greet}, {name} {g_bol}, {agency} से सिलेंडर बुक किया था, डिलीवरी नहीं हुई।",
              "{greet}, {name} {g_bol}, {agency} se cylinder book kiya tha, delivery nahin hui.",
              "{greet}, this is {name}; I had booked a cylinder from {agency}, and it has not been delivered."),
        ),
        L(
            V("कंज़्यूमर नंबर {consumer} है, बुकिंग नंबर {booking}।",
              "Consumer number {consumer} hai, booking number {booking}.",
              "The consumer number is {consumer} and the booking number is {booking}."),
            V("बुकिंग {booking} पर है, नहीं नहीं, कंज़्यूमर नंबर {consumer} नोट कीजिए।",
              "Booking {booking} par hai, nahin nahin, consumer number {consumer} note kijiye.",
              "The booking is under {booking} — no, no, please note the consumer number, {consumer}."),
        ),
        L(
            V("मैंने {d1} को बुक किया था और {total} ऑनलाइन भी भर दिए थे।",
              "Maine {d1} ko book kiya tha aur {total} online bhi bhar diye the.",
              "I booked it on {d1} and paid {total} online as well."),
            V("{d1} की बुकिंग है, पैसा {total} उसी दिन कट गया था।",
              "{d1} ki booking hai, paisa {total} usi din kat gaya tha.",
              "The booking is from {d1}, and the {total} was debited the same day."),
        ),
        L(
            V("ऐप में {d2} को डिलीवर दिखा दिया गया, पर सिलेंडर घर नहीं आया।",
              "App mein {d2} ko deliver dikha diya gaya, par cylinder ghar nahin aaya.",
              "The app showed it as delivered on {d2}, but the cylinder never came to the house."),
            V("{d2} को स्टेटस डिलीवर हो गया, जबकि किसी ने घंटी तक नहीं बजाई।",
              "{d2} ko status deliver ho gaya, jabki kisi ne ghanti tak nahin bajaayi.",
              "On {d2} the status changed to delivered, although nobody even rang the bell."),
        ),
        L(
            V("डिलीवरी बॉय {boy} ने ओटीपी फ़ोन पर माँगा था, मैंने नहीं दिया।",
              "Delivery boy {boy} ne OTP phone par maanga tha, maine nahin diya.",
              "The delivery boy, {boy}, asked for the OTP over the phone, and I did not give it."),
            V("न मैंने ओटीपी बताया, न {boy} घर तक आया।",
              "Na maine OTP bataaya, na {boy} ghar tak aaya.",
              "I did not give the OTP, and {boy} never came to the house."),
        ),
        OPT(
            V("सिलेंडर की क़ीमत {price} है, तो ये {extra} अलग से किस बात के?",
              "Cylinder ki keemat {price} hai, to ye {extra} alag se kis baat ke?",
              "The price of the cylinder is {price}, so what is this extra {extra} for?"),
            V("हर बार {extra} ज़्यादा माँगे जाते हैं, रसीद भी नहीं देते।",
              "Har baar {extra} zyaada maange jaate hain, raseed bhi nahin dete.",
              "Every time an extra {extra} is demanded, and no receipt is given either."),
        ),
        OPT(
            V("घर में खाना बनाना रुका हुआ है, {d1} से इंतज़ार कर रहे हैं।",
              "Ghar mein khaana banana ruka hua hai, {d1} se intezaar kar rahe hain.",
              "Cooking at home has stopped; we have been waiting since {d1}."),
            V("{agency} वालों का फ़ोन कोई उठाता ही नहीं, सुबह से मिला {g_raha} हूँ।",
              "{agency} waalon ka phone koi uthaata hi nahin, subah se mila {g_raha} hoon.",
              "Nobody at {agency} picks up the phone; I have been trying since morning."),
        ),
        OPT(
            V("मेरा नंबर {phone} है, और घर पर {alt} भी चलता है।",
              "Mera number {phone} hai, aur ghar par {alt} bhi chalta hai.",
              "My number is {phone}, and {alt} also works at home."),
            V("पता {locality} में है, आपका आदमी पहले भी आ चुका है यहाँ।",
              "Pata {locality} mein hai, aapka aadmi pehle bhi aa chuka hai yahaan.",
              "The address is in {locality}; your man has come here before as well."),
        ),
        L(
            V("अगर {days} दिन में सिलेंडर नहीं आया, तो मुझे {booking} का {total} वापस चाहिए।",
              "Agar {days} din mein cylinder nahin aaya, to mujhe {booking} ka {total} waapas chaahiye.",
              "If the cylinder does not come within {days} days, I want the {total} on {booking} back."),
            V("{days} दिन में डिलीवरी कीजिए, वरना मैं {consumer} के साथ डिस्ट्रिब्यूटर की शिकायत {g_karunga}।",
              "{days} din mein delivery kijiye, warna main {consumer} ke saath distributor ki shikaayat {g_karunga}.",
              "Please deliver within {days} days, otherwise I will complain against the distributor quoting {consumer}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A ration card with a wrong name on it
# --------------------------------------------------------------------------

def b_ration(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        card=S.numeric_code(rng, 10, [4, 3, 3]), d1=d1, d2=d2,
        wife=S.person(rng, "f"), son=S.person(rng, "m"),
        members=small(rng.randrange(3, 9)), kg=small(rng.choice([15, 20, 25, 35])),
        phone=S.phone(rng), dealer=S.person(rng, "m"),
        days=small(rng.choice([7, 10, 15])),
        months=small(rng.choice([2, 3, 4, 6])), **g)


sc_ration = Scenario(
    "ration_card", "A ration card with wrong details",
    ["civic", "rural", "digits", "negation", "condition", "self-correction"],
    b_ration,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {village} से, राशन कार्ड में नाम ठीक करवाना है।",
              "{greet}, main {name} {g_bol} {village} se, ration card mein naam theek karvaana hai.",
              "{greet}, this is {name} from {village}; I need to get a name corrected on my ration card."),
            V("{greet}, {name} {g_bol}, राशन कार्ड को लेकर एक दिक़्क़त है।",
              "{greet}, {name} {g_bol}, ration card ko lekar ek dikkat hai.",
              "{greet}, this is {name}; there is a problem with my ration card."),
        ),
        L(
            V("कार्ड नंबर {card} है, और {members} लोगों का परिवार है।",
              "Card number {card} hai, aur {members} logon ka parivaar hai.",
              "The card number is {card}, and the family has {members} members."),
            V("मेरा कार्ड नंबर {card} है, {village} के डीलर से राशन लेते हैं।",
              "Mera card number {card} hai, {village} ke dealer se raashan lete hain.",
              "My card number is {card}; we take rations from the dealer in {village}."),
        ),
        L(
            V("मेरी पत्नी का नाम {wife} है, पर कार्ड पर कुछ और छपा है।",
              "Meri patni ka naam {wife} hai, par card par kuch aur chhapa hai.",
              "My wife's name is {wife}, but something else is printed on the card."),
            V("कार्ड में {son} का नाम है, नहीं नहीं, {son} का नाम छूट गया है।",
              "Card mein {son} ka naam hai, nahin nahin, {son} ka naam choot gaya hai.",
              "The card has the name {son} — no, no, the name of {son} has been left out."),
        ),
        L(
            V("मैंने {d1} को फ़ॉर्म जमा किया था, रसीद भी मिली थी।",
              "Maine {d1} ko form jama kiya tha, raseed bhi mili thi.",
              "I submitted the form on {d1} and got a receipt as well."),
            V("{d1} को आवेदन दिया था और {d2} को दोबारा जाकर पूछा भी था।",
              "{d1} ko aavedan diya tha aur {d2} ko dobaara jaakar poocha bhi tha.",
              "I gave the application on {d1} and went again on {d2} to ask about it."),
        ),
        L(
            V("इस चक्कर में {months} महीने से {kg} किलो राशन नहीं मिला।",
              "Is chakkar mein {months} mahine se {kg} kilo raashan nahin mila.",
              "Because of all this, we have not received our {kg} kilos of ration for {months} months."),
            V("डीलर {dealer} कहते हैं कि कार्ड सिस्टम में नहीं चढ़ रहा।",
              "Dealer {dealer} kehte hain ki card system mein nahin chadh raha.",
              "The dealer, {dealer}, says the card is not coming up in the system."),
        ),
        OPT(
            V("मैंने {card} के अलावा कोई कार्ड नहीं बनवाया, न ही कहीं और से राशन लिया।",
              "Maine {card} ke alaawa koi card nahin banvaaya, na hi kahin aur se raashan liya.",
              "I have had no card made other than {card}, nor taken rations from anywhere else."),
            V("न मेरा नाम कटा था, न {wife} का, फिर ये गड़बड़ कैसे हुई?",
              "Na mera naam kata tha, na {wife} ka, phir ye gadbad kaise hui?",
              "Neither my name nor that of {wife} was removed, so how did this mix-up happen?"),
        ),
        OPT(
            V("आधार कार्ड और बैंक की कॉपी {d1} को ही लगा दी थी।",
              "Aadhaar card aur bank ki copy {d1} ko hi laga di thi.",
              "I attached the Aadhaar card and bank copy on {d1} itself."),
            V("{son} का स्कूल सर्टिफ़िकेट भी साथ लगाया था, उसमें नाम साफ़ लिखा है।",
              "{son} ka school certificate bhi saath lagaaya tha, usmein naam saaf likha hai.",
              "I also attached the school certificate of {son}, where the name is written clearly."),
        ),
        OPT(
            V("घर में {members} लोग हैं, और राशन {kg} किलो बनता है हर महीने।",
              "Ghar mein {members} log hain, aur raashan {kg} kilo banta hai har mahine.",
              "There are {members} people in the house, and the ration works out to {kg} kilos a month."),
            V("तहसील के चक्कर {d2} से लगा {g_raha} हूँ, हर बार अगली तारीख़ मिल जाती है।",
              "Tehseel ke chakkar {d2} se laga {g_raha} hoon, har baar agli taareekh mil jaati hai.",
              "I have been going round the tehsil office since {d2}, and each time I am given another date."),
        ),
        L(
            V("अगर {days} दिन में नाम ठीक नहीं हुआ, तो मैं एसडीएम साहब से {g_milunga}।",
              "Agar {days} din mein naam theek nahin hua, to main SDM saahab se {g_milunga}.",
              "If the name is not corrected within {days} days, I will go and meet the SDM."),
            V("{days} दिन में सुधार करके {phone} पर मैसेज भिजवा दीजिए।",
              "{days} din mein sudhaar karke {phone} par message bhijva dijiye.",
              "Please make the correction within {days} days and have a message sent to {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A municipal complaint about a street that has not been repaired
# --------------------------------------------------------------------------

def b_municipal(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 15, 50)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        school=S.pick(rng, E.SCHOOL), d1=d1, d2=d2,
        cno=S.alpha_code(rng, 3, 5, [3, 2, 3]),
        phone=S.phone(rng), months=small(rng.choice([2, 3, 4, 6, 8])),
        lights=small(rng.randrange(3, 12)),
        days=small(rng.choice([7, 10, 15])),
        ward=small(rng.randrange(1, 40)),
        officer=S.person(rng), **g)


sc_municipal = Scenario(
    "municipal_complaint", "A street left unrepaired for months",
    ["civic", "dates", "negation", "condition", "self-correction"],
    b_municipal,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, वार्ड नंबर {ward} की शिकायत है।",
              "{greet}, main {name} {g_bol} {locality} se, ward number {ward} ki shikaayat hai.",
              "{greet}, this is {name} from {locality}; this is a complaint about ward number {ward}."),
            V("{greet}, {name} {g_bol}, {city} नगर निगम में शिकायत दर्ज करवानी है।",
              "{greet}, {name} {g_bol}, {city} nagar nigam mein shikaayat darj karvaani hai.",
              "{greet}, this is {name}; I want to register a complaint with the {city} municipal corporation."),
        ),
        L(
            V("हमारी गली {d1} से खुदी पड़ी है, और अब तक नहीं बनी।",
              "Hamaari gali {d1} se khudi padi hai, aur ab tak nahin bani.",
              "Our lane has been dug up since {d1} and has still not been repaired."),
            V("सड़क {d1} को खोदी गई थी, {months} महीने हो गए वैसी ही है।",
              "Sadak {d1} ko khodi gayi thi, {months} mahine ho gaye waisi hi hai.",
              "The road was dug up on {d1}; {months} months have passed and it is just the same."),
        ),
        L(
            V("{locality} की स्ट्रीट लाइट भी बंद हैं, क़रीब {lights} खंभे अंधेरे में हैं।",
              "{locality} ki street light bhi band hain, kareeb {lights} khambe andhere mein hain.",
              "The street lights in {locality} are also off; about {lights} poles are in darkness."),
            V("{lights} लाइटें ख़राब हैं, शाम के बाद निकलना मुश्किल हो जाता है।",
              "{lights} lightein kharaab hain, shaam ke baad nikalna mushkil ho jaata hai.",
              "{lights} lights are out of order, and after dark it becomes difficult to go out."),
        ),
        L(
            V("{school} के बच्चे इसी रास्ते से जाते हैं, वार्ड {ward} में रोज़ गिरते हैं।",
              "{school} ke bachche isi raaste se jaate hain, ward {ward} mein roz girte hain.",
              "The children from {school} go by this very road and fall every day here in ward {ward}."),
            V("एंबुलेंस भी {school} वाले मोड़ तक नहीं आ पाती, {locality} में यही हाल है।",
              "Ambulance bhi {school} waale mod tak nahin aa paati, {locality} mein yahi haal hai.",
              "Even an ambulance cannot reach the turning near {school}; that is the state of {locality}."),
        ),
        L(
            V("मैंने {d2} को ऑनलाइन शिकायत की थी, नंबर {cno} मिला था।",
              "Maine {d2} ko online shikaayat ki thi, number {cno} mila tha.",
              "I complained online on {d2} and was given number {cno}."),
            V("शिकायत नंबर {cno} है, जो {d2} से पेंडिंग दिख रही है।",
              "Shikaayat number {cno} hai, jo {d2} se pending dikh rahi hai.",
              "The complaint number is {cno}, and it has been showing as pending since {d2}."),
        ),
        OPT(
            V("हमने कोई अतिक्रमण नहीं किया, {locality} की ये गली सरकारी ही है।",
              "Humne koi atikraman nahin kiya, {locality} ki ye gali sarkaari hi hai.",
              "We have not encroached on anything; this lane in {locality} is government land."),
            V("न कोई ठेकेदार आया, न {d2} के बाद कोई सामान गिरा।",
              "Na koi thekedaar aaya, na {d2} ke baad koi saamaan gira.",
              "No contractor came, and no material was dropped off after {d2} either."),
        ),
        OPT(
            V("पार्षद {officer} जी को भी बता चुके हैं, उन्होंने फ़ाइल भेजने को कहा था।",
              "Paarshad {officer} ji ko bhi bata chuke hain, unhone file bhejne ko kaha tha.",
              "We have also told the councillor, {officer}, and he said he would send the file."),
            V("वार्ड {ward} के बाक़ी हिस्सों में काम हो चुका है, बस हमारी गली छूटी है।",
              "Ward {ward} ke baaki hisson mein kaam ho chuka hai, bas hamaari gali chhooti hai.",
              "The work has been done in the rest of ward {ward}; only our lane has been left out."),
        ),
        OPT(
            V("बारिश में तो {locality} में पानी भर जाता है, निकलना बंद हो जाता है।",
              "Baarish mein to {locality} mein paani bhar jaata hai, nikalna band ho jaata hai.",
              "In the rain {locality} gets waterlogged, and going out stops altogether."),
            V("{months} महीने में तीन बार आवेदन दे चुके हैं, जवाब एक बार भी नहीं आया।",
              "{months} mahine mein teen baar aavedan de chuke hain, jawaab ek baar bhi nahin aaya.",
              "In {months} months we have given three applications, and not once has a reply come."),
        ),
        L(
            V("अगर {days} दिन में काम शुरू नहीं हुआ, तो हम कमिश्नर ऑफ़िस में धरना देंगे।",
              "Agar {days} din mein kaam shuru nahin hua, to hum commissioner office mein dharna denge.",
              "If the work does not start within {days} days, we will sit in protest at the commissioner's office."),
            V("{days} दिन में जवाब दीजिए और {phone} पर मुझे बता दीजिए।",
              "{days} din mein jawaab dijiye aur {phone} par mujhe bata dijiye.",
              "Please reply within {days} days and let me know on {phone}."),
        ),
    ],
)


SCENARIOS = [sc_power, sc_water, sc_tax, sc_gas, sc_ration, sc_municipal]


# Openers that do not begin with a greeting.
sc_power.lines[0].variants += [
    V("इस बार बिजली का बिल {this} आ गया है, जबकि हर महीने {usual} आता था।",
      "Is baar bijli ka bill {this} aa gaya hai, jabki har mahine {usual} aata tha.",
      "This time the electricity bill has come to {this}, when it used to be {usual} every month."),
    V("{name} {g_bol} {locality} से, कंज़्यूमर नंबर {consumer} पर शिकायत है।",
      "{name} {g_bol} {locality} se, consumer number {consumer} par shikaayat hai.",
      "This is {name} from {locality}; I have a complaint on consumer number {consumer}."),
]

sc_water.lines[0].variants += [
    V("{d1} से हमारी गली में पानी की लाइन फूटी पड़ी है, कोई देखने नहीं आया।",
      "{d1} se hamaari gali mein paani ki line phooti padi hai, koi dekhne nahin aaya.",
      "The water line in our lane has been burst since {d1}, and nobody has come to look."),
    V("{name} {g_bol}, कंज़्यूमर नंबर {consumer} पर पानी की शिकायत दर्ज करवानी है।",
      "{name} {g_bol}, consumer number {consumer} par paani ki shikaayat darj karvaani hai.",
      "This is {name}; I want to register a water complaint on consumer number {consumer}."),
]

sc_tax.lines[0].variants += [
    V("{d1} को आया प्रॉपर्टी टैक्स का नोटिस ग़लत एरिया पर बना है।",
      "{d1} ko aaya property tax ka notice galat area par bana hai.",
      "The property tax notice that came on {d1} has been worked out on the wrong area."),
    V("{name} {g_bol}, प्रॉपर्टी आईडी {prop} पर {demand} की डिमांड आई है।",
      "{name} {g_bol}, property ID {prop} par {demand} ki demand aayi hai.",
      "This is {name}; a demand of {demand} has come on property ID {prop}."),
]

sc_gas.lines[0].variants += [
    V("{d1} को बुक किया सिलेंडर अब तक घर नहीं पहुँचा, और पैसा कट चुका है।",
      "{d1} ko book kiya cylinder ab tak ghar nahin pahuncha, aur paisa kat chuka hai.",
      "The cylinder I booked on {d1} has still not reached the house, and the money has gone."),
    V("{name} {g_bol}, कंज़्यूमर नंबर {consumer} की डिलीवरी अटकी हुई है।",
      "{name} {g_bol}, consumer number {consumer} ki delivery atki hui hai.",
      "This is {name}; the delivery on consumer number {consumer} is stuck."),
]

sc_ration.lines[0].variants += [
    V("कार्ड नंबर {card} पर {months} महीने से राशन नहीं मिल रहा।",
      "Card number {card} par {months} mahine se raashan nahin mil raha.",
      "No ration has come on card number {card} for {months} months."),
    V("{village} से {name} {g_bol}, राशन कार्ड में नाम ग़लत चढ़ा है।",
      "{village} se {name} {g_bol}, ration card mein naam galat chadha hai.",
      "This is {name} from {village}; a name has gone in wrongly on the ration card."),
]

sc_municipal.lines[0].variants += [
    V("वार्ड {ward} की हमारी गली {d1} से खुदी पड़ी है, कोई सुनवाई नहीं।",
      "Ward {ward} ki hamaari gali {d1} se khudi padi hai, koi sunvaai nahin.",
      "Our lane in ward {ward} has been dug up since {d1}, and nobody is listening."),
    V("{name} {g_bol} {locality} से, शिकायत नंबर {cno} पर कुछ नहीं हुआ।",
      "{name} {g_bol} {locality} se, shikaayat number {cno} par kuch nahin hua.",
      "This is {name} from {locality}; nothing has happened on complaint number {cno}."),
]
