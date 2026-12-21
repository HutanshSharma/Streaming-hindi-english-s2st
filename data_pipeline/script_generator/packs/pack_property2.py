# Property, second set: builder delays, society transfers, brokers, lifts, leaks.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_builder(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 20, 90)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), apartment=S.pick(rng, E.APARTMENT),
        city=S.pick(rng, E.CITY), bank=S.pick(rng, E.BANK),
        paid=S.lakh_amount(rng, 15, 60)[0],
        emi=rupees(rng.choice([18000, 26000, 38000, 52000])),
        rent=rupees(rng.choice([12000, 18000, 25000])),
        flat=S.alpha_code(rng, 1, 4, [1, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(6, 40)),
        days=small(rng.choice([15, 21, 30])), **g)


sc_builder = Scenario(
    "builder_delay", "A flat whose possession has slipped by years",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_builder,
    [
        L(
            V("{greet}, {name} {g_bol}, फ़्लैट के क़ब्ज़े को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, flat ke kabze ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about possession of a flat."),
            V("{greet}, मैं {name} {g_bol} {city} से, फ़्लैट {flat} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, flat {flat} mera hai.",
              "{greet}, this is {name} from {city}; flat {flat} is mine."),
            V("{d1} को क़ब्ज़ा मिलना था, {months} महीने बीत गए।",
              "{d1} ko kabza milna tha, {months} mahine beet gaye.",
              "Possession was due on {d1}, and {months} months have gone by."),
            V("{name} {g_bol}, {paid} दे {g_chuka} हूँ, घर अब भी अधूरा है।",
              "{name} {g_bol}, {paid} de {g_chuka} hoon, ghar ab bhi adhoora hai.",
              "This is {name}; I have paid {paid} and the house is still unfinished."),
        ),
        L(
            V("फ़्लैट संख्या {flat} है और {paid} का भुगतान हो चुका है।",
              "Flat sankhya {flat} hai aur {paid} ka bhugtaan ho chuka hai.",
              "The flat number is {flat} and {paid} has been paid."),
            V("{apartment} में ही है, {company} की परियोजना है।",
              "{apartment} mein hi hai, {company} ki pariyojana hai.",
              "It is in {apartment}, a project of {company}."),
        ),
        L(
            V("{bank} की किस्त {emi} हर महीने जा रही है।",
              "{bank} ki kist {emi} har mahine ja rahi hai.",
              "The {bank} instalment of {emi} goes every month."),
            V("ऊपर से {rent} किराया भी दे {g_raha} हूँ, दोहरी मार है।",
              "Oopar se {rent} kiraaya bhi de {g_raha} hoon, dohri maar hai.",
              "On top of that I pay {rent} in rent; it is a double blow."),
        ),
        OPT(
            V("{months} महीने में तीन बार तारीख़ बदली गई है।",
              "{months} mahine mein teen baar taareekh badli gayi hai.",
              "The date has been changed three times in {months} months."),
            V("हर बार कोई नया कारण बता दिया जाता है।",
              "Har baar koi naya kaaran bata diya jaata hai.",
              "Every time some new reason is given."),
        ),
        L(
            V("मैंने न कोई किस्त छोड़ी, न कभी देर से दी।",
              "Maine na koi kist chhodi, na kabhi der se di.",
              "I have not missed an instalment, nor ever paid late."),
            V("{flat} पर जो भी माँगा गया, मैंने समय पर दिया है।",
              "{flat} par jo bhi maanga gaya, maine samay par diya hai.",
              "Whatever was asked for on {flat}, I paid on time."),
        ),
        OPT(
            V("{apartment} में जाकर देखा, अब भी काम चल रहा है।",
              "{apartment} mein jaakar dekha, ab bhi kaam chal raha hai.",
              "I went and looked at {apartment}; work is still going on."),
            V("लिफ़्ट और पानी, दोनों का काम बाक़ी है।",
              "Lift aur paani, donon ka kaam baaki hai.",
              "Both the lift and the water work remain to be done."),
        ),
        OPT(
            V("बच्चों का स्कूल {city} में ही देख {g_chuka} हूँ।",
              "Bachchon ka school {city} mein hi dekh {g_chuka} hoon.",
              "I have already found a school for the children in {city}."),
            V("हर साल टलने से सब योजना बिगड़ जाती है।",
              "Har saal talne se sab yojana bigad jaati hai.",
              "With it slipping every year, all planning falls apart."),
        ),
        OPT(
            V("अगर {d2} तक नहीं मिल सकता, तो साफ़ बता दीजिए।",
              "Agar {d2} tak nahin mil sakta, to saaf bata dijiye.",
              "If it cannot be given by {d2}, say so plainly."),
            V("मुआवज़े की बात भी काग़ज़ में लिखी हुई है।",
              "Muaavze ki baat bhi kaagaz mein likhi hui hai.",
              "Compensation is written into the agreement as well."),
        ),
        L(
            V("अगर {days} दिन में तारीख़ नहीं मिली, तो मैं मंच जा {g_jaunga}।",
              "Agar {days} din mein taareekh nahin mili, to main manch ja {g_jaunga}.",
              "If no date comes within {days} days, I will go to the forum."),
            V("अगर {d2} तक क़ब्ज़ा मिल जाए, तो {rent} बचना शुरू हो जाएगा।",
              "Agar {d2} tak kabza mil jaaye, to {rent} bachna shuru ho jaayega.",
              "If possession comes by {d2}, the {rent} will start being saved."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {flat} कब तक मिलेगा।",
              "Kripya {phone} par bata dijiye ki {flat} kab tak milega.",
              "Please tell me on {phone} by when {flat} will be handed over."),
            V("तारीख़ तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Taareekh tay hote hi {phone} par khabar kar dijiye.",
              "As soon as a date is fixed, let me know on {phone}."),
        ),
    ])


def b_society(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), city=S.pick(rng, E.CITY),
        seller=S.person(rng), locality=S.pick(rng, E.LOCALITY),
        fee=rupees(rng.choice([15000, 25000, 40000])),
        dues=rupees(rng.choice([8000, 14000, 22000])),
        flat=S.alpha_code(rng, 1, 4, [1, 4], style=st),
        app=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 12)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_society = Scenario(
    "society_transfer", "A flat transfer held up by a society over old dues",
    ["organisations", "amounts", "names", "digits", "negation", "condition"],
    b_society,
    [
        L(
            V("{greet}, {name} {g_bol}, सोसायटी में नाम चढ़वाना है।",
              "{greet}, {name} {g_bol}, society mein naam chadhvaana hai.",
              "{greet}, this is {name}; I need my name entered with the society."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, फ़्लैट {flat} लिया है।",
              "{greet}, main {name} {g_bol} {apartment} se, flat {flat} liya hai.",
              "{greet}, this is {name} from {apartment}; I have bought flat {flat}."),
            V("{d1} को रजिस्ट्री हो चुकी है, अब तबादला बाक़ी है।",
              "{d1} ko registry ho chuki hai, ab tabaadla baaki hai.",
              "The registry was done on {d1}, and only the transfer remains."),
            V("{name} {g_bol}, आवेदन {app} डाले {months} महीने हो गए।",
              "{name} {g_bol}, aavedan {app} daale {months} mahine ho gaye.",
              "This is {name}; it has been {months} months since I filed {app}."),
        ),
        L(
            V("फ़्लैट {flat} है और आवेदन {app} पर दर्ज है।",
              "Flat {flat} hai aur aavedan {app} par darj hai.",
              "The flat is {flat} and it is recorded under application {app}."),
            V("तबादला शुल्क {fee} भी जमा कर {g_chuka} हूँ।",
              "Tabaadla shulk {fee} bhi jama kar {g_chuka} hoon.",
              "I have paid the transfer fee of {fee} as well."),
        ),
        L(
            V("{seller} पर {dues} का पुराना बक़ाया बताया जा रहा है।",
              "{seller} par {dues} ka puraana bakaaya bataaya ja raha hai.",
              "An old due of {dues} is being shown against {seller}."),
            V("वह रक़म मेरी नहीं बनती, सौदा {d1} को हुआ था।",
              "Wah rakam meri nahin banti, sauda {d1} ko hua tha.",
              "That amount is not mine to pay; the deal was on {d1}."),
        ),
        OPT(
            V("{seller} अब {city} में नहीं रहते, संपर्क मुश्किल है।",
              "{seller} ab {city} mein nahin rehte, sampark mushkil hai.",
              "{seller} no longer lives in {city}, so contact is difficult."),
            V("रजिस्ट्री में बक़ाया चुकाने की बात साफ़ लिखी है।",
              "Registry mein bakaaya chukaane ki baat saaf likhi hai.",
              "The registry clearly says who is to clear the dues."),
        ),
        L(
            V("{flat} पर मेरी तरफ़ से कोई रक़म बाक़ी नहीं है।",
              "{flat} par meri taraf se koi rakam baaki nahin hai.",
              "Nothing is outstanding from my side on {flat}."),
            V("मैंने {d1} के बाद का हर शुल्क समय पर दिया है।",
              "Maine {d1} ke baad ka har shulk samay par diya hai.",
              "I have paid every charge since {d1} on time."),
        ),
        OPT(
            V("बिना नाम चढ़े बिजली और पानी भी नाम पर नहीं हो रहा।",
              "Bina naam chadhe bijli aur paani bhi naam par nahin ho raha.",
              "Without the transfer, even the electricity and water cannot be put in my name."),
            V("हर महीने पुराने नाम का बिल आता है।",
              "Har mahine puraane naam ka bill aata hai.",
              "The bill comes in the old name every month."),
        ),
        OPT(
            V("{locality} में बाक़ी लोगों का तबादला जल्दी हो गया।",
              "{locality} mein baaki logon ka tabaadla jaldi ho gaya.",
              "Other people's transfers in {locality} were done quickly."),
            V("मेरी ही फ़ाइल क्यों रुकी है, कोई बताता नहीं।",
              "Meri hi file kyon ruki hai, koi bataata nahin.",
              "Why only my file is held up, nobody says."),
        ),
        OPT(
            V("अगर {dues} सच में बाक़ी है, तो काग़ज़ दिखा दीजिए।",
              "Agar {dues} sach mein baaki hai, to kaagaz dikha dijiye.",
              "If {dues} really is outstanding, show me the paper."),
            V("दिख जाए तो मैं {seller} से वसूल {g_lunga}।",
              "Dikh jaaye to main {seller} se vasool {g_lunga}.",
              "If it is shown, I will recover it from {seller}."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं चढ़ा, तो मैं लिखित शिकायत दे {g_dunga}।",
              "Agar {days} din mein naam nahin chadha, to main likhit shikaayat de {g_dunga}.",
              "If the name is not entered within {days} days, I will give a written complaint."),
            V("अगर {app} पर कुछ और चाहिए, तो {d2} से पहले बता दीजिए।",
              "Agar {app} par kuch aur chaahiye, to {d2} se pehle bata dijiye.",
              "If anything more is needed on {app}, tell me before {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर क्या अड़चन है।",
              "Kripya {phone} par bata dijiye ki {app} par kya adchan hai.",
              "Please tell me on {phone} what the obstacle on {app} is."),
            V("नाम चढ़ते ही {phone} पर ख़बर कर दीजिए।",
              "Naam chadhte hi {phone} par khabar kar dijiye.",
              "As soon as the name is entered, let me know on {phone}."),
        ),
    ])


def b_broker(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, broker=S.person(rng), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), apartment=S.pick(rng, E.APARTMENT),
        rent=rupees(rng.choice([11000, 16000, 23000, 32000])),
        commission=rupees(rng.choice([11000, 16000, 23000])),
        asked=rupees(rng.choice([22000, 32000, 46000])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7])), **g)


sc_broker = Scenario(
    "broker_commission", "A broker asking double the agreed commission",
    ["amounts", "names", "places", "digits", "negation", "self-correction"],
    b_broker,
    [
        L(
            V("{greet}, {name} {g_bol}, दलाली को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, dalaali ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about the brokerage."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {apartment} में मकान लिया है।",
              "{greet}, main {name} {g_bol} {locality} se, {apartment} mein makaan liya hai.",
              "{greet}, this is {name} from {locality}; I have taken a house in {apartment}."),
            V("{broker} ने {d1} को सौदा करवाया था।",
              "{broker} ne {d1} ko sauda karvaaya tha.",
              "{broker} arranged the deal on {d1}."),
            V("{name} {g_bol}, अब {asked} माँगे जा रहे हैं।",
              "{name} {g_bol}, ab {asked} maange ja rahe hain.",
              "This is {name}; now {asked} is being demanded."),
        ),
        L(
            V("किराया {rent} तय हुआ था और दलाली एक महीने की।",
              "Kiraaya {rent} tay hua tha aur dalaali ek mahine ki.",
              "The rent settled was {rent} and the brokerage one month's."),
            V("उस हिसाब से {commission} बनते हैं, यही बात हुई थी।",
              "Us hisaab se {commission} bante hain, yahi baat hui thi.",
              "By that reckoning it is {commission}, and that is what was agreed."),
        ),
        L(
            V("अब दोनों तरफ़ से लेने की बात कही जा रही है।",
              "Ab donon taraf se lene ki baat kahi ja rahi hai.",
              "Now there is talk of taking it from both sides."),
            V("{asked} कहा, नहीं, सॉरी, उससे भी कुछ ज़्यादा माँगा गया।",
              "{asked} kaha, nahin, sorry, usse bhi kuch zyaada maanga gaya.",
              "{asked} was said — no, sorry, somewhat more than that was demanded."),
        ),
        OPT(
            V("मकान मालिक से भी उन्होंने अलग से लिया है।",
              "Makaan maalik se bhi unhone alag se liya hai.",
              "They have taken separately from the landlord as well."),
            V("यह बात मुझे बाद में पता चली।",
              "Yah baat mujhe baad mein pata chali.",
              "I came to know of this only later."),
        ),
        L(
            V("मैंने न सौदा बदला, न कोई शर्त तोड़ी।",
              "Maine na sauda badla, na koi shart todi.",
              "I did not change the deal, nor break any condition."),
            V("{d1} को ही करारनामा भी हो गया था।",
              "{d1} ko hi karaarnaama bhi ho gaya tha.",
              "The agreement was signed on {d1} itself."),
        ),
        OPT(
            V("{city} में एक महीने की दलाली ही चलन है।",
              "{city} mein ek mahine ki dalaali hi chalan hai.",
              "One month's brokerage is the custom in {city}."),
            V("और लोगों से पूछ {g_chuka} हूँ, सबने यही बताया।",
              "Aur logon se poochh {g_chuka} hoon, sabne yahi bataaya.",
              "I have asked others and all said the same."),
        ),
        OPT(
            V("{broker} ने कोई रसीद भी नहीं दी थी।",
              "{broker} ne koi raseed bhi nahin di thi.",
              "{broker} did not give any receipt either."),
            V("अब काग़ज़ दिखाने को कहो तो टाल देते हैं।",
              "Ab kaagaz dikhaane ko kaho to taal dete hain.",
              "Now if I ask for papers, they put it off."),
        ),
        OPT(
            V("{commission} मैं आज ही देने को तैयार हूँ।",
              "{commission} main aaj hi dene ko taiyaar hoon.",
              "I am ready to pay {commission} today itself."),
            V("पर {asked} का कोई आधार नहीं बनता।",
              "Par {asked} ka koi aadhaar nahin banta.",
              "But there is no basis for {asked}."),
        ),
        L(
            V("अगर {days} दिन में बात नहीं बनी, तो मैं {rent} रोक {g_dunga}।",
              "Agar {days} din mein baat nahin bani, to main {rent} rok {g_dunga}.",
              "If this is not settled within {days} days, I will hold back the {rent}."),
            V("अगर {commission} पर मान जाएँ, तो मैं {d2} को दे {g_dunga}।",
              "Agar {commission} par maan jaayen, to main {d2} ko de {g_dunga}.",
              "If they agree to {commission}, I will pay on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki kya tay hua.",
              "Please tell me on {phone} what has been settled."),
            V("{broker} से बात करके {phone} पर ख़बर कर दीजिए।",
              "{broker} se baat karke {phone} par khabar kar dijiye.",
              "Speak to {broker} and let me know on {phone}."),
        ),
    ])


def b_leak(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), neighbour=S.person(rng),
        locality=S.pick(rng, E.LOCALITY),
        cost=rupees(rng.choice([6000, 12000, 20000, 32000])),
        maint=rupees(rng.choice([2200, 3200, 4500])),
        flat=S.alpha_code(rng, 1, 4, [1, 4], style=st),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_leak = Scenario(
    "ceiling_leak", "Water from an upstairs flat ruining a ceiling",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_leak,
    [
        L(
            V("{greet}, {name} {g_bol}, छत से पानी टपक रहा है।",
              "{greet}, {name} {g_bol}, chhat se paani tapak raha hai.",
              "{greet}, this is {name}; water is dripping from the ceiling."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, फ़्लैट {flat} में {g_rehta} हूँ।",
              "{greet}, main {name} {g_bol} {apartment} se, flat {flat} mein {g_rehta} hoon.",
              "{greet}, this is {name} from {apartment}; I live in flat {flat}."),
            V("{weeks} हफ़्ते से ऊपर वाले फ़्लैट से पानी आ रहा है।",
              "{weeks} hafte se oopar waale flat se paani aa raha hai.",
              "For {weeks} weeks water has been coming from the flat above."),
            V("{name} {g_bol}, {d1} को शिकायत {ref} दे {g_chuka} हूँ।",
              "{name} {g_bol}, {d1} ko shikaayat {ref} de {g_chuka} hoon.",
              "This is {name}; I gave complaint {ref} on {d1}."),
        ),
        L(
            V("शिकायत संख्या {ref} है और फ़्लैट {flat} की बात है।",
              "Shikaayat sankhya {ref} hai aur flat {flat} ki baat hai.",
              "The complaint number is {ref} and it concerns flat {flat}."),
            V("हर महीने {maint} रखरखाव का {g_deta} हूँ, एक बार भी देर नहीं की।",
              "Har mahine {maint} rakhrakhaav ka {g_deta} hoon, ek baar bhi der nahin ki.",
              "I pay {maint} maintenance every month and have never once been late."),
        ),
        L(
            V("{neighbour} के फ़्लैट से ही रिसाव है, यह साफ़ दिखता है।",
              "{neighbour} ke flat se hi risaav hai, yah saaf dikhta hai.",
              "The leak is clearly from {neighbour}'s flat."),
            V("उनसे कहा भी, पर वे ठीक करवाने को तैयार नहीं।",
              "Unse kaha bhi, par we theek karvaane ko taiyaar nahin.",
              "I spoke to them, but they are not willing to get it fixed."),
        ),
        OPT(
            V("दीवार का प्लास्टर गिरने लगा है, रंग भी ख़राब हो गया।",
              "Deewaar ka plaster girne laga hai, rang bhi kharaab ho gaya.",
              "The plaster has started falling and the paint is ruined."),
            V("मरम्मत में क़रीब {cost} लगेंगे, यह मिस्त्री ने बताया।",
              "Marammat mein kareeb {cost} lagenge, yah mistri ne bataaya.",
              "The repair will cost about {cost}, the mason told me."),
        ),
        L(
            V("मेरे फ़्लैट में कोई रिसाव नहीं है, यह जाँच लीजिए।",
              "Mere flat mein koi risaav nahin hai, yah jaanch lijiye.",
              "There is no leak in my flat; please check that."),
            V("न मैंने कोई तोड़-फोड़ करवाई, न कुछ बदलवाया।",
              "Na maine koi tod-phod karvaai, na kuch badalvaaya.",
              "I have had no breaking done, nor changed anything."),
        ),
        OPT(
            V("{locality} में बरसात शुरू होने वाली है, तब और बिगड़ेगा।",
              "{locality} mein barsaat shuru hone waali hai, tab aur bigdega.",
              "The rains are about to start in {locality}, and it will get worse."),
            V("बिजली के तार भी उसी दीवार में हैं।",
              "Bijli ke taar bhi usi deewaar mein hain.",
              "The electrical wiring runs through that same wall."),
        ),
        OPT(
            V("सोसायटी को {d2} को भी याद दिला {g_chuka} हूँ।",
              "Society ko {d2} ko bhi yaad dila {g_chuka} hoon.",
              "I reminded the society on {d2} as well."),
            V("हर बार कहा जाता है कि दोनों आपस में बात कर लें।",
              "Har baar kaha jaata hai ki donon aapas mein baat kar len.",
              "Every time I am told the two of us should talk it out."),
        ),
        OPT(
            V("{cost} मैं भर {g_dunga}, अगर रिसाव पहले बंद हो जाए।",
              "{cost} main bhar {g_dunga}, agar risaav pehle band ho jaaye.",
              "I will pay {cost} myself, if the leak is stopped first."),
            V("वरना रंग करवाने का कोई फ़ायदा नहीं।",
              "Varna rang karvaane ka koi faayda nahin.",
              "Otherwise there is no point painting it."),
        ),
        L(
            V("अगर {days} दिन में रिसाव बंद नहीं हुआ, तो मैं {maint} रोक {g_dunga}।",
              "Agar {days} din mein risaav band nahin hua, to main {maint} rok {g_dunga}.",
              "If the leak is not stopped within {days} days, I will hold back the {maint}."),
            V("अगर {neighbour} मरम्मत करवा दें, तो बात यहीं ख़त्म हो जाएगी।",
              "Agar {neighbour} marammat karva den, to baat yahin khatm ho jaayegi.",
              "If {neighbour} gets the repair done, the matter will end here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {ref}."),
            V("मिस्त्री भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Mistri bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending a mason, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_builder, sc_society, sc_broker, sc_leak]
