# Farming, third set: mandi rates, tractor hire, soil tests, warehouse receipts.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_mandi(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        crop=S.pick(rng, E.CROP), shop=S.pick(rng, E.SHOP),
        quintals=small(rng.choice([18, 30, 45, 70])),
        rate=rupees(rng.choice([1850, 2200, 2650, 3100])),
        total=rupees(rng.choice([48000, 72000, 110000])),
        short=rupees(rng.choice([4000, 7000, 12000])),
        slip=S.numeric_code(rng, 7, [3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7])), **g)


sc_mandi = Scenario(
    "mandi_rate", "A mandi sale paid below the posted rate",
    ["amounts", "numbers", "places", "digits", "negation", "self-correction"],
    b_mandi,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, मंडी के भाव की बात है।",
              "{greet}, {name} {g_bol} {village} se, mandi ke bhaav ki baat hai.",
              "{greet}, this is {name} from {village}; this is about the mandi rate."),
            V("{greet}, मैं {name} {g_bol}, पर्ची {slip} मेरी है।",
              "{greet}, main {name} {g_bol}, parchi {slip} meri hai.",
              "{greet}, this is {name}; slip {slip} is mine."),
            V("{d1} को {quintals} क्विंटल {crop} बेची थी।",
              "{d1} ko {quintals} quintal {crop} bechi thi.",
              "On {d1} I sold {quintals} quintals of {crop}."),
            V("{name} {g_bol}, भाव {rate} लिखा था, पैसा कम मिला।",
              "{name} {g_bol}, bhaav {rate} likha tha, paisa kam mila.",
              "This is {name}; the rate posted was {rate}, and less money came."),
        ),
        L(
            V("पर्ची संख्या {slip} है और {quintals} क्विंटल दर्ज है।",
              "Parchi sankhya {slip} hai aur {quintals} quintal darj hai.",
              "The slip number is {slip} and {quintals} quintals are recorded."),
            V("{rate} के हिसाब से कुल {total} बनना चाहिए था।",
              "{rate} ke hisaab se kul {total} banna chaahiye tha.",
              "At {rate} the total should have come to {total}."),
        ),
        L(
            V("पर {short} कम दिया गया, कारण कोई नहीं बताया।",
              "Par {short} kam diya gaya, kaaran koi nahin bataaya.",
              "But {short} less was paid, and no reason was given."),
            V("{short} कम था, नहीं, सॉरी, उससे भी कुछ ज़्यादा कटा था।",
              "{short} kam tha, nahin, sorry, usse bhi kuch zyaada kata tha.",
              "{short} was short — no, sorry, somewhat more than that had been cut."),
        ),
        OPT(
            V("तोल मेरे सामने ही हुआ था, कोई शिकायत नहीं थी।",
              "Tol mere saamne hi hua tha, koi shikaayat nahin thi.",
              "The weighing was done in front of me, and there was no complaint."),
            V("नमी भी ठीक निकली थी, यह उन्होंने माना था।",
              "Nami bhi theek nikli thi, yah unhone maana tha.",
              "The moisture was fine too, and they admitted it."),
        ),
        L(
            V("{crop} साफ़ और सूखी थी, कोई मिलावट नहीं थी।",
              "{crop} saaf aur sookhi thi, koi milaavat nahin thi.",
              "The {crop} was clean and dry; there was no adulteration."),
            V("न बोरे कम थे, न वज़न में कोई गड़बड़।",
              "Na bore kam the, na wazan mein koi gadbad.",
              "The sacks were not short, and there was no error in weight."),
        ),
        OPT(
            V("{village} के और किसानों का भी यही हुआ है।",
              "{village} ke aur kisaanon ka bhi yahi hua hai.",
              "The same has happened to other farmers from {village}."),
            V("सबने मिलकर {d2} को बात की थी।",
              "Sabne milkar {d2} ko baat ki thi.",
              "We all spoke about it together on {d2}."),
        ),
        OPT(
            V("{shop} वाले कहते हैं कि कटौती तुलाई की है।",
              "{shop} waale kehte hain ki katauti tulaai ki hai.",
              "The people at {shop} say the deduction is for weighing."),
            V("पर पर्ची पर ऐसा कुछ नहीं लिखा था।",
              "Par parchi par aisa kuch nahin likha tha.",
              "But nothing of the sort was written on the slip."),
        ),
        OPT(
            V("{total} में से बीज और खाद का ख़र्च निकालना है।",
              "{total} mein se beej aur khaad ka kharch nikaalna hai.",
              "The cost of seed and fertiliser has to come out of {total}."),
            V("{short} कम मिलने से पूरा हिसाब बिगड़ जाता है।",
              "{short} kam milne se poora hisaab bigad jaata hai.",
              "Getting {short} less throws the whole reckoning out."),
        ),
        L(
            V("अगर {days} दिन में बाक़ी नहीं मिला, तो हम सब शिकायत करेंगे।",
              "Agar {days} din mein baaki nahin mila, to hum sab shikaayat karenge.",
              "If the rest does not come within {days} days, we will all complain."),
            V("अगर {rate} पर हिसाब बन जाए, तो कोई झगड़ा नहीं रहेगा।",
              "Agar {rate} par hisaab ban jaaye, to koi jhagda nahin rahega.",
              "If the account is made at {rate}, there will be no quarrel."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {slip} पर क्या हिसाब बना।",
              "Kripya {phone} par bata dijiye ki {slip} par kya hisaab bana.",
              "Please tell me on {phone} what account has been worked out on {slip}."),
            V("पैसा भेजते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa bhejte hi {phone} par khabar kar dijiye.",
              "As soon as the money is sent, let me know on {phone}."),
        ),
    ])


def b_tractor_hire(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), crop=S.pick(rng, E.CROP),
        owner=S.person(rng, "m"), reg=S.vehicle_reg(rng, st),
        rate=rupees(rng.choice([700, 950, 1200, 1500])),
        acres=small(rng.choice([3, 5, 8, 12])),
        total=rupees(rng.choice([4800, 7600, 12000])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([6, 7, 8]), rng.choice([0, 30]), "subah"),
        hours=small(rng.choice([4, 6, 8])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_tractor_hire = Scenario(
    "tractor_hire", "Hiring a tractor for ploughing before the sowing window closes",
    ["places", "amounts", "numbers", "times", "negation", "condition"],
    b_tractor_hire,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, ट्रैक्टर चाहिए जुताई के लिए।",
              "{greet}, {name} {g_bol} {village} se, tractor chaahiye jutaai ke liye.",
              "{greet}, this is {name} from {village}; I need a tractor for ploughing."),
            V("{greet}, मैं {name} {g_bol}, {acres} बीघा जुतवाना है।",
              "{greet}, main {name} {g_bol}, {acres} beegha jutvaana hai.",
              "{greet}, this is {name}; {acres} bighas have to be ploughed."),
            V("{d1} को चाहिए, उसके बाद बुवाई का समय निकल जाएगा।",
              "{d1} ko chaahiye, uske baad buvaai ka samay nikal jaayega.",
              "I need it on {d1}; after that the sowing window will close."),
            V("{name} {g_bol}, {rate} प्रति बीघा सुना है।",
              "{name} {g_bol}, {rate} prati beegha suna hai.",
              "This is {name}; I hear it is {rate} a bigha."),
        ),
        L(
            V("{acres} बीघा है और {rate} के हिसाब से {total} बनेगा।",
              "{acres} beegha hai aur {rate} ke hisaab se {total} banega.",
              "It is {acres} bighas, and at {rate} it comes to {total}."),
            V("{d1} को {time} तक गाड़ी खेत पर चाहिए।",
              "{d1} ko {time} tak gaadi khet par chaahiye.",
              "The tractor is needed at the field by {time} on {d1}."),
        ),
        L(
            V("{crop} बोनी है, इसलिए गहरी जुताई चाहिए।",
              "{crop} boni hai, isliye gehri jutaai chaahiye.",
              "{crop} is to be sown, so deep ploughing is needed."),
            V("क़रीब {hours} घंटे का काम रहेगा, उससे ज़्यादा नहीं।",
              "Kareeb {hours} ghante ka kaam rahega, usse zyaada nahin.",
              "It will be about {hours} hours of work, no more."),
        ),
        OPT(
            V("खेत तक रास्ता पक्का है, गाड़ी आसानी से पहुँच जाएगी।",
              "Khet tak raasta pakka hai, gaadi aasaani se pahunch jaayegi.",
              "The track to the field is firm; the tractor will reach easily."),
            V("पानी और छाया का इंतज़ाम वहीं है।",
              "Paani aur chhaaya ka intazaam wahin hai.",
              "Water and shade are available there."),
        ),
        L(
            V("डीज़ल का ख़र्च {total} में शामिल रहेगा न?",
              "Diesel ka kharch {total} mein shaamil rahega na?",
              "Will the diesel cost be included in {total}?"),
            V("न बाद में कुछ और जोड़ा जाए, न भाव बदला जाए।",
              "Na baad mein kuch aur joda jaaye, na bhaav badla jaaye.",
              "Nothing should be added later, and the rate should not change."),
        ),
        OPT(
            V("{owner} के साथ पिछले साल भी काम करवाया था।",
              "{owner} ke saath pichhle saal bhi kaam karvaaya tha.",
              "I had work done with {owner} last year as well."),
            V("तब सब ठीक रहा था, इसीलिए फिर फ़ोन किया।",
              "Tab sab theek raha tha, isiliye phir phone kiya.",
              "Everything was fine then, which is why I rang again."),
        ),
        OPT(
            V("गाड़ी {reg} ही आएगी या कोई और भेजेंगे?",
              "Gaadi {reg} hi aayegi ya koi aur bhejenge?",
              "Will the tractor {reg} come, or will you send another?"),
            V("चालक का नंबर {phone} पर भेज दीजिए।",
              "Chaalak ka number {phone} par bhej dijiye.",
              "Send the driver's number to {phone}."),
        ),
        OPT(
            V("अगर {d1} को न हो सके, तो {d2} का बता दीजिए।",
              "Agar {d1} ko na ho sake, to {d2} ka bata dijiye.",
              "If {d1} is not possible, tell me about {d2}."),
            V("पर उससे आगे बढ़ा तो फ़सल पिछड़ जाएगी।",
              "Par usse aage badha to fasal pichhad jaayegi.",
              "But beyond that the crop will fall behind."),
        ),
        L(
            V("अगर {days} दिन में गाड़ी नहीं मिली, तो मैं कहीं और देख {g_lunga}।",
              "Agar {days} din mein gaadi nahin mili, to main kahin aur dekh {g_lunga}.",
              "If I do not get a tractor within {days} days, I will look elsewhere."),
            V("अगर {rate} पर तय हो जाए, तो मैं {d1} को तैयार रहूँगा।",
              "Agar {rate} par tay ho jaaye, to main {d1} ko taiyaar rahoonga.",
              "If it is settled at {rate}, I will be ready on {d1}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d1} को आ पाएगी या नहीं।",
              "Kripya {phone} par bata dijiye ki {d1} ko aa paayegi ya nahin.",
              "Please tell me on {phone} whether it can come on {d1}."),
            V("गाड़ी चलते ही {phone} पर ख़बर कर दीजिए।",
              "Gaadi chalte hi {phone} par khabar kar dijiye.",
              "As soon as the tractor sets off, let me know on {phone}."),
        ),
    ])


def b_soiltest(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 40)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        crop=S.pick(rng, E.CROP),
        fee=rupees(rng.choice([50, 100, 200])),
        acres=small(rng.choice([4, 6, 10, 15])),
        app=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_soiltest = Scenario(
    "soil_test", "A soil health report that has not come back",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_soiltest,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, मिट्टी की जाँच का पर्चा चाहिए।",
              "{greet}, {name} {g_bol} {village} se, mitti ki jaanch ka parcha chaahiye.",
              "{greet}, this is {name} from {village}; I need the soil test report."),
            V("{greet}, मैं {name} {g_bol}, आवेदन {app} दिया था।",
              "{greet}, main {name} {g_bol}, aavedan {app} diya tha.",
              "{greet}, this is {name}; I gave application {app}."),
            V("{d1} को नमूना दे {g_chuka} हूँ, {weeks} हफ़्ते हो गए।",
              "{d1} ko namoona de {g_chuka} hoon, {weeks} hafte ho gaye.",
              "I gave the sample on {d1}, and {weeks} weeks have passed."),
            V("{name} {g_bol}, {acres} बीघे की जाँच करवानी थी।",
              "{name} {g_bol}, {acres} beeghe ki jaanch karvaani thi.",
              "This is {name}; the test was for {acres} bighas."),
        ),
        L(
            V("आवेदन संख्या {app} है और {fee} भी जमा कर {g_chuka} हूँ।",
              "Aavedan sankhya {app} hai aur {fee} bhi jama kar {g_chuka} hoon.",
              "The application number is {app} and I have paid {fee} as well."),
            V("{acres} बीघे से नमूने लिए थे, सब अलग-अलग।",
              "{acres} beeghe se namoone liye the, sab alag-alag.",
              "Samples were taken from {acres} bighas, each one separately."),
        ),
        L(
            V("{crop} की बुवाई {d2} को करनी है।",
              "{crop} ki buvaai {d2} ko karni hai.",
              "{crop} has to be sown on {d2}."),
            V("बिना रिपोर्ट के खाद कितनी डालनी है, पता नहीं चलेगा।",
              "Bina report ke khaad kitni daalni hai, pata nahin chalega.",
              "Without the report there is no knowing how much fertiliser to use."),
        ),
        OPT(
            V("पिछली बार ज़्यादा खाद डालने से नुक़सान हुआ था।",
              "Pichhli baar zyaada khaad daalne se nuksaan hua tha.",
              "Last time too much fertiliser caused a loss."),
            V("इसीलिए इस बार पहले जाँच करवाई थी।",
              "Isiliye is baar pehle jaanch karvaai thi.",
              "That is why I had it tested first this time."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न नमूना ख़राब था।",
              "{app} mein na koi kaagaz kam hai, na namoona kharaab tha.",
              "On {app} no paper is missing, and the sample was not spoiled."),
            V("न मैंने कोई जानकारी ग़लत भरी।",
              "Na maine koi jaankaari galat bhari.",
              "Nor did I fill any information wrongly."),
        ),
        OPT(
            V("{city} की प्रयोगशाला में भेजा गया था, यह बताया गया।",
              "{city} ki prayogshaala mein bheja gaya tha, yah bataaya gaya.",
              "It was sent to the laboratory in {city}, as I was told."),
            V("वहाँ से कोई जवाब नहीं आ रहा।",
              "Wahaan se koi jawaab nahin aa raha.",
              "No answer is coming from there."),
        ),
        OPT(
            V("{village} के और किसानों को रिपोर्ट मिल चुकी है।",
              "{village} ke aur kisaanon ko report mil chuki hai.",
              "Other farmers in {village} have received their reports."),
            V("मेरी ही क्यों रुकी है, कोई नहीं बताता।",
              "Meri hi kyon ruki hai, koi nahin bataata.",
              "Why only mine is held up, nobody will say."),
        ),
        OPT(
            V("अगर ऑनलाइन निकल सकती है, तो {phone} पर भेज दीजिए।",
              "Agar online nikal sakti hai, to {phone} par bhej dijiye.",
              "If it can be issued online, send it to {phone}."),
            V("प्रिंट मैं गाँव में ही निकलवा {g_lunga}।",
              "Print main gaanv mein hi nikalva {g_lunga}.",
              "I will get a print taken in the village."),
        ),
        L(
            V("अगर {days} दिन में रिपोर्ट नहीं मिली, तो बुवाई बिना जाँच के करनी पड़ेगी।",
              "Agar {days} din mein report nahin mili, to buvaai bina jaanch ke karni padegi.",
              "If the report does not come within {days} days, I will have to sow without it."),
            V("अगर {d2} से पहले मिल जाए, तो खाद सही मात्रा में डाल {g_dunga}।",
              "Agar {d2} se pehle mil jaaye, to khaad sahi maatra mein daal {g_dunga}.",
              "If it comes before {d2}, I will use the right amount of fertiliser."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} कहाँ तक पहुँची।",
              "Kripya {phone} par bata dijiye ki {app} kahaan tak pahunchi.",
              "Please tell me on {phone} how far {app} has got."),
            V("रिपोर्ट आते ही {phone} पर ख़बर कर दीजिए।",
              "Report aate hi {phone} par khabar kar dijiye.",
              "As soon as the report comes, let me know on {phone}."),
        ),
    ])


def b_warehouse_receipt(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), bank=S.pick(rng, E.BANK),
        city=S.pick(rng, E.CITY), crop=S.pick(rng, E.CROP),
        quintals=small(rng.choice([25, 40, 60, 90])),
        loan=S.lakh_amount(rng, 1, 5)[0],
        rent=rupees(rng.choice([25, 35, 45])),
        slip=S.numeric_code(rng, 7, [3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.choice([3, 4, 6])),
        days=small(rng.choice([10, 15, 21])), **g)


sc_warehouse_receipt = Scenario(
    "warehouse_receipt", "A loan against stored grain held up over the receipt",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_warehouse_receipt,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, भंडारण रसीद पर ऋण चाहिए।",
              "{greet}, {name} {g_bol} {village} se, bhandaaran raseed par rin chaahiye.",
              "{greet}, this is {name} from {village}; I need a loan against a warehouse receipt."),
            V("{greet}, मैं {name} {g_bol}, रसीद {slip} मेरी है।",
              "{greet}, main {name} {g_bol}, raseed {slip} meri hai.",
              "{greet}, this is {name}; receipt {slip} is mine."),
            V("{d1} को {quintals} क्विंटल {crop} रखवाई थी।",
              "{d1} ko {quintals} quintal {crop} rakhvaai thi.",
              "On {d1} I stored {quintals} quintals of {crop}."),
            V("{name} {g_bol}, {bank} में आवेदन दिया, काम नहीं बढ़ा।",
              "{name} {g_bol}, {bank} mein aavedan diya, kaam nahin badha.",
              "This is {name}; I applied at {bank} and nothing has moved."),
        ),
        L(
            V("रसीद संख्या {slip} है और {quintals} क्विंटल दर्ज है।",
              "Raseed sankhya {slip} hai aur {quintals} quintal darj hai.",
              "The receipt number is {slip} and {quintals} quintals are recorded."),
            V("उस पर {loan} तक का ऋण मिल सकता है, ऐसा बताया गया था।",
              "Us par {loan} tak ka rin mil sakta hai, aisa bataaya gaya tha.",
              "I was told a loan of up to {loan} can be had against it."),
        ),
        L(
            V("किराया {rent} प्रति क्विंटल लग रहा है, हर महीने बढ़ रहा है।",
              "Kiraaya {rent} prati quintal lag raha hai, har mahine badh raha hai.",
              "Rent is {rent} a quintal and goes up every month."),
            V("{months} महीने रखने के बाद ब्याज भी बढ़ जाएगा।",
              "{months} mahine rakhne ke baad byaaj bhi badh jaayega.",
              "After {months} months in store, the interest will mount too."),
        ),
        OPT(
            V("बच्चों की फ़ीस {d2} तक भरनी है।",
              "Bachchon ki fees {d2} tak bharni hai.",
              "The children's fees have to be paid by {d2}."),
            V("अभी बेचने पर भाव बहुत कम मिलेगा।",
              "Abhi bechne par bhaav bahut kam milega.",
              "Selling now would fetch a very low rate."),
        ),
        L(
            V("{slip} पर कोई आपत्ति नहीं है, न कोई बकाया है।",
              "{slip} par koi aapatti nahin hai, na koi bakaaya hai.",
              "There is no objection on {slip}, and nothing outstanding."),
            V("न माल किसी और के नाम है, न कोई विवाद है।",
              "Na maal kisi aur ke naam hai, na koi vivaad hai.",
              "The goods are not in anybody else's name, and there is no dispute."),
        ),
        OPT(
            V("{bank} की शाखा में तीन बार जा {g_chuka} हूँ।",
              "{bank} ki shaakha mein teen baar ja {g_chuka} hoon.",
              "I have been to the {bank} branch three times."),
            V("हर बार कोई नया काग़ज़ माँगा जाता है।",
              "Har baar koi naya kaagaz maanga jaata hai.",
              "Every time a new paper is asked for."),
        ),
        OPT(
            V("{city} के गोदाम से भी पत्र लगवा {g_chuka} हूँ।",
              "{city} ke godaam se bhi patra lagva {g_chuka} hoon.",
              "I have had a letter attached from the warehouse in {city} as well."),
            V("उस पर गुणवत्ता भी दर्ज है।",
              "Us par gunvatta bhi darj hai.",
              "The quality is recorded on it too."),
        ),
        OPT(
            V("{loan} से कम भी मिल जाए, तो काम चल जाएगा।",
              "{loan} se kam bhi mil jaaye, to kaam chal jaayega.",
              "Even less than {loan} would do."),
            V("आधी रक़म से फ़ीस तो भर ही जाएगी।",
              "Aadhi rakam se fees to bhar hi jaayegi.",
              "Half the amount would at least cover the fees."),
        ),
        L(
            V("अगर {days} दिन में ऋण नहीं मिला, तो मुझे माल बेचना पड़ेगा।",
              "Agar {days} din mein rin nahin mila, to mujhe maal bechna padega.",
              "If the loan does not come within {days} days, I will have to sell the grain."),
            V("अगर {d2} तक मिल जाए, तो मैं भंडारण जारी रख {g_lunga}।",
              "Agar {d2} tak mil jaaye, to main bhandaaran jaari rakh {g_lunga}.",
              "If it comes by {d2}, I will keep it in store."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {slip} पर क्या अड़चन है।",
              "Kripya {phone} par bata dijiye ki {slip} par kya adchan hai.",
              "Please tell me on {phone} what the obstacle on {slip} is."),
            V("मंज़ूरी मिलते ही {phone} पर ख़बर कर दीजिए।",
              "Manzoori milte hi {phone} par khabar kar dijiye.",
              "As soon as sanction comes, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_mandi, sc_tractor_hire, sc_soiltest, sc_warehouse_receipt]
