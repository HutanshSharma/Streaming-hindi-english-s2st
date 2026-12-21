# Village errands, second set: canal water, crop damage, KCC, mandi rates, feed.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_canal(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        crop=S.pick(rng, E.CROP),
        acres=small(rng.choice([3, 5, 8, 12])),
        fee=rupees(rng.choice([800, 1400, 2200])),
        loss=rupees(rng.choice([18000, 30000, 48000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        turns=small(rng.choice([2, 3, 4])),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_canal = Scenario(
    "canal_water", "A canal turn that never came while the crop dried",
    ["places", "numbers", "amounts", "digits", "negation", "condition"],
    b_canal,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, नहर के पानी की शिकायत है।",
              "{greet}, {name} {g_bol} {village} se, nahar ke paani ki shikaayat hai.",
              "{greet}, this is {name} from {village}; I have a complaint about canal water."),
            V("{greet}, मैं {name} {g_bol}, {weeks} हफ़्ते से पानी नहीं मिला।",
              "{greet}, main {name} {g_bol}, {weeks} hafte se paani nahin mila.",
              "{greet}, this is {name}; no water has come for {weeks} weeks."),
            V("{acres} बीघे में {crop} लगी है, सूखने लगी है।",
              "{acres} beeghe mein {crop} lagi hai, sookhne lagi hai.",
              "{crop} is standing in {acres} bighas and has started drying."),
            V("{name} {g_bol}, {d1} को मेरी बारी थी, पानी नहीं आया।",
              "{name} {g_bol}, {d1} ko meri baari thi, paani nahin aaya.",
              "This is {name}; my turn was on {d1} and no water came."),
        ),
        L(
            V("{village} में मेरी {acres} बीघा ज़मीन है, सबसे आख़िर में पड़ती है।",
              "{village} mein meri {acres} beegha zameen hai, sabse aakhir mein padti hai.",
              "I have {acres} bighas in {village}, at the very tail end."),
            V("सिंचाई का {fee} हर साल जमा {g_karta} हूँ, कभी देर नहीं की।",
              "Sinchaai ka {fee} har saal jama {g_karta} hoon, kabhi der nahin ki.",
              "I pay the irrigation charge of {fee} every year and have never been late."),
        ),
        L(
            V("इस मौसम में {turns} बारी मिलनी थीं, एक भी नहीं मिली।",
              "Is mausam mein {turns} baari milni theen, ek bhi nahin mili.",
              "{turns} turns were due this season, and not one has come."),
            V("ऊपर वाले खेतों में पानी रोक लिया जाता है।",
              "Oopar waale kheton mein paani rok liya jaata hai.",
              "The water is held back in the fields upstream."),
        ),
        OPT(
            V("अब तक क़रीब {loss} का नुक़सान हो चुका है।",
              "Ab tak kareeb {loss} ka nuksaan ho chuka hai.",
              "A loss of about {loss} has already been suffered."),
            V("{d2} तक पानी न मिला, तो फ़सल पूरी जाएगी।",
              "{d2} tak paani na mila, to fasal poori jaayegi.",
              "If water does not come by {d2}, the whole crop will go."),
        ),
        L(
            V("मैंने न कभी नहर तोड़ी, न बारी से पहले पानी लिया।",
              "Maine na kabhi nahar todi, na baari se pehle paani liya.",
              "I have never broken the canal, nor taken water before my turn."),
            V("{village} में सबसे पूछ लीजिए, कोई शिकायत नहीं मिलेगी।",
              "{village} mein sabse poochh lijiye, koi shikaayat nahin milegi.",
              "Ask anybody in {village}; you will find no complaint against me."),
        ),
        OPT(
            V("नहर का पानी बीच में ही कहीं निकाल लिया जाता है।",
              "Nahar ka paani beech mein hi kahin nikaal liya jaata hai.",
              "The canal water is drawn off somewhere along the way."),
            V("एक बार कोई देखने आ जाए, तो सब पता चल जाएगा।",
              "Ek baar koi dekhne aa jaaye, to sab pata chal jaayega.",
              "If somebody comes and looks once, everything will be clear."),
        ),
        OPT(
            V("{village} के और किसान भी यही कह रहे हैं।",
              "{village} ke aur kisaan bhi yahi keh rahe hain.",
              "Other farmers in {village} are saying the same."),
            V("सबने मिलकर {d2} को अर्ज़ी भी दी थी।",
              "Sabne milkar {d2} ko arzi bhi di thi.",
              "We all gave a written request together on {d2}."),
        ),
        OPT(
            V("डीज़ल से चलाना अब महँगा पड़ रहा है।",
              "Diesel se chalaana ab mehnga pad raha hai.",
              "Running a pump on diesel has become expensive now."),
            V("एक बीघे में ही {fee} से ज़्यादा लग जाता है।",
              "Ek beeghe mein hi {fee} se zyaada lag jaata hai.",
              "Even one bigha costs more than {fee}."),
        ),
        L(
            V("अगर {days} दिन में पानी नहीं मिला, तो {acres} बीघा बेकार जाएगा।",
              "Agar {days} din mein paani nahin mila, to {acres} beegha bekaar jaayega.",
              "If water does not come within {days} days, {acres} bighas will be wasted."),
            V("अगर एक बारी भी मिल जाए, तो फ़सल बच जाएगी।",
              "Agar ek baari bhi mil jaaye, to fasal bach jaayegi.",
              "If even one turn comes, the crop will be saved."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {ref}."),
            V("पानी छोड़ने से पहले {phone} पर ख़बर कर दीजिए।",
              "Paani chhodne se pehle {phone} par khabar kar dijiye.",
              "Before releasing water, let me know on {phone}."),
        ),
    ])


def b_cropdamage(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        crop=S.pick(rng, E.CROP), insurer=S.pick(rng, E.INSURER),
        acres=small(rng.choice([4, 6, 9, 14])),
        loss=S.lakh_amount(rng, 1, 5)[0],
        paid=rupees(rng.choice([18000, 28000, 42000])),
        app=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 10)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_cropdamage = Scenario(
    "crop_damage", "A hailstorm claim settled at a fraction of the loss",
    ["amounts", "numbers", "organisations", "digits", "negation", "self-correction"],
    b_cropdamage,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, फ़सल बीमे की बात है।",
              "{greet}, {name} {g_bol} {village} se, fasal beeme ki baat hai.",
              "{greet}, this is {name} from {village}; this is about crop insurance."),
            V("{greet}, मैं {name} {g_bol}, दावा {app} पर बात करनी है।",
              "{greet}, main {name} {g_bol}, daava {app} par baat karni hai.",
              "{greet}, this is {name}; I need to talk about claim {app}."),
            V("{d1} को ओले पड़े थे, {acres} बीघा फ़सल बर्बाद हो गई।",
              "{d1} ko ole pade the, {acres} beegha fasal barbaad ho gayi.",
              "Hail fell on {d1} and ruined the crop on {acres} bighas."),
            V("{name} {g_bol}, नुक़सान {loss} का था, मिला सिर्फ़ {paid}।",
              "{name} {g_bol}, nuksaan {loss} ka tha, mila sirf {paid}.",
              "This is {name}; the loss was {loss}, and only {paid} came."),
        ),
        L(
            V("दावा संख्या {app} है और {acres} बीघे का नुक़सान था।",
              "Daava sankhya {app} hai aur {acres} beeghe ka nuksaan tha.",
              "The claim number is {app} and the loss was on {acres} bighas."),
            V("{crop} पूरी तरह बिछ गई थी, कुछ नहीं बचा था।",
              "{crop} poori tarah bichh gayi thi, kuch nahin bacha tha.",
              "The {crop} was completely flattened; nothing was left."),
        ),
        L(
            V("{insurer} ने सिर्फ़ {paid} भेजे, कारण कोई नहीं बताया।",
              "{insurer} ne sirf {paid} bheje, kaaran koi nahin bataaya.",
              "{insurer} sent only {paid} and gave no reason."),
            V("{paid} आए, नहीं, सॉरी, उससे भी कुछ कम आए थे।",
              "{paid} aaye, nahin, sorry, usse bhi kuch kam aaye the.",
              "{paid} came — no, sorry, even less than that had come."),
        ),
        OPT(
            V("पटवारी ने {d1} को ही मौक़े का मुआयना किया था।",
              "Patwaari ne {d1} ko hi mauke ka muaayna kiya tha.",
              "The patwari inspected the spot on {d1} itself."),
            V("उसकी रिपोर्ट में पूरा नुक़सान दर्ज था।",
              "Uski report mein poora nuksaan darj tha.",
              "His report recorded the full loss."),
        ),
        L(
            V("मैंने न प्रीमियम छोड़ा, न कोई जानकारी ग़लत दी।",
              "Maine na premium chhoda, na koi jaankaari galat di.",
              "I did not miss a premium, nor give any wrong information."),
            V("{app} में सारे काग़ज़ समय पर जमा किए थे।",
              "{app} mein saare kaagaz samay par jama kiye the.",
              "All the papers for {app} were submitted on time."),
        ),
        OPT(
            V("{village} के बाक़ी किसानों को भी इतना ही मिला है।",
              "{village} ke baaki kisaanon ko bhi itna hi mila hai.",
              "The other farmers in {village} have got the same little."),
            V("सबका नुक़सान एक जैसा नहीं था, फिर रक़म एक जैसी क्यों?",
              "Sabka nuksaan ek jaisa nahin tha, phir rakam ek jaisi kyon?",
              "Everybody's loss was not the same, so why is the amount the same?"),
        ),
        OPT(
            V("{months} महीने इंतज़ार करने के बाद यह रक़म आई है।",
              "{months} mahine intazaar karne ke baad yah rakam aayi hai.",
              "This amount came after waiting {months} months."),
            V("उतने में तो बीज और खाद का ख़र्च भी नहीं निकला।",
              "Utne mein to beej aur khaad ka kharch bhi nahin nikla.",
              "That did not even cover the cost of seed and fertiliser."),
        ),
        OPT(
            V("अगर दोबारा मुआयना हो, तो मैं खेत दिखा {g_sakta}।",
              "Agar dobaara muaayna ho, to main khet dikha {g_sakta}.",
              "If there is another inspection, I can show the field."),
            V("ठूँठ अब भी खड़े हैं, कोई भी देख {g_sakta} है।",
              "Thoonth ab bhi khade hain, koi bhi dekh {g_sakta} hai.",
              "The stubble is still standing; anybody can see it."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं मिला, तो मैं ऊपर शिकायत कर {g_dunga}।",
              "Agar {days} din mein jawaab nahin mila, to main oopar shikaayat kar {g_dunga}.",
              "If no answer comes within {days} days, I will complain higher up."),
            V("अगर {loss} के हिसाब से बन जाए, तो मुझे कोई शिकायत नहीं रहेगी।",
              "Agar {loss} ke hisaab se ban jaaye, to mujhe koi shikaayat nahin rahegi.",
              "If it is worked out against {loss}, I will have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर हिसाब कैसे बना।",
              "Kripya {phone} par bata dijiye ki {app} par hisaab kaise bana.",
              "Please tell me on {phone} how the figure on {app} was worked out."),
            V("जाँच की तारीख़ तय हो तो {phone} पर बता दीजिए।",
              "Jaanch ki taareekh tay ho to {phone} par bata dijiye.",
              "If a date for inspection is fixed, tell me on {phone}."),
        ),
    ])


def b_kcc(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), village=S.pick(rng, E.VILLAGE),
        city=S.pick(rng, E.CITY), crop=S.pick(rng, E.CROP),
        limit=S.lakh_amount(rng, 1, 6)[0],
        rate=percent(rng.choice([7, 9, 11])),
        acres=small(rng.choice([4, 6, 10, 15])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 12)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_kcc = Scenario(
    "farm_credit", "A crop loan limit not renewed before sowing",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_kcc,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, किसान कार्ड की बात है।",
              "{greet}, {name} {g_bol} {village} se, kisaan card ki baat hai.",
              "{greet}, this is {name} from {village}; this is about the farm credit card."),
            V("{greet}, मैं {name} {g_bol}, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol}, khaata {acct} mera hai.",
              "{greet}, this is {name}; account {acct} is mine."),
            V("{d1} को नवीनीकरण के लिए काग़ज़ दिए थे।",
              "{d1} ko naveeneekaran ke liye kaagaz diye the.",
              "I gave the papers for renewal on {d1}."),
            V("{name} {g_bol}, बुवाई का समय निकला जा रहा है।",
              "{name} {g_bol}, buvaai ka samay nikla ja raha hai.",
              "This is {name}; the sowing season is slipping away."),
        ),
        L(
            V("खाता संख्या {acct} है और सीमा {limit} की है।",
              "Khaata sankhya {acct} hai aur seema {limit} ki hai.",
              "The account number is {acct} and the limit is {limit}."),
            V("{acres} बीघे पर {crop} बोनी है, उसी के लिए चाहिए।",
              "{acres} beeghe par {crop} boni hai, usi ke liye chaahiye.",
              "{crop} has to be sown on {acres} bighas, and it is needed for that."),
        ),
        L(
            V("ब्याज {rate} है, वही पहले से चल रहा है।",
              "Byaaj {rate} hai, wahi pehle se chal raha hai.",
              "The interest is {rate}, as it has been all along."),
            V("पिछला पूरा चुका {g_chuka} हूँ, कुछ बाक़ी नहीं है।",
              "Pichhla poora chuka {g_chuka} hoon, kuch baaki nahin hai.",
              "I have repaid the last one in full; nothing is outstanding."),
        ),
        OPT(
            V("बीज और खाद {d2} तक लेने हैं, उसके बाद देर हो जाएगी।",
              "Beej aur khaad {d2} tak lene hain, uske baad der ho jaayegi.",
              "Seed and fertiliser have to be bought by {d2}, after which it will be late."),
            V("बाज़ार से उधार लेना पड़ा, तो ब्याज बहुत ज़्यादा लगेगा।",
              "Baazaar se udhaar lena pada, to byaaj bahut zyaada lagega.",
              "If I have to borrow from the market, the interest will be very high."),
        ),
        L(
            V("{acct} पर कभी कोई किस्त नहीं छूटी, रिकॉर्ड देख लीजिए।",
              "{acct} par kabhi koi kist nahin chhooti, record dekh lijiye.",
              "No instalment has ever been missed on {acct}; please look at the record."),
            V("न कोई काग़ज़ कम है, न ज़मीन पर कोई विवाद है।",
              "Na koi kaagaz kam hai, na zameen par koi vivaad hai.",
              "No paper is missing, and there is no dispute over the land."),
        ),
        OPT(
            V("{bank} की शाखा में {months} महीने से चक्कर लगा {g_raha} हूँ।",
              "{bank} ki shaakha mein {months} mahine se chakkar laga {g_raha} hoon.",
              "I have been going round the {bank} branch for {months} months."),
            V("हर बार कहा जाता है कि {city} से मंज़ूरी आएगी।",
              "Har baar kaha jaata hai ki {city} se manzoori aayegi.",
              "Every time I am told approval will come from {city}."),
        ),
        OPT(
            V("{village} के बाक़ी किसानों का नवीनीकरण हो चुका है।",
              "{village} ke baaki kisaanon ka naveeneekaran ho chuka hai.",
              "The other farmers in {village} have had theirs renewed."),
            V("मेरी ही फ़ाइल कहाँ अटकी है, कोई नहीं बताता।",
              "Meri hi file kahaan atki hai, koi nahin bataata.",
              "Where my file is stuck, nobody will say."),
        ),
        OPT(
            V("अगर {limit} से कम भी मिल जाए, तो काम चल जाएगा।",
              "Agar {limit} se kam bhi mil jaaye, to kaam chal jaayega.",
              "Even less than {limit} would do."),
            V("आधी रक़म से बीज तो आ ही जाएगा।",
              "Aadhi rakam se beej to aa hi jaayega.",
              "Half the amount would at least buy the seed."),
        ),
        L(
            V("अगर {days} दिन में मंज़ूरी नहीं मिली, तो बुवाई छूट जाएगी।",
              "Agar {days} din mein manzoori nahin mili, to buvaai chhoot jaayegi.",
              "If approval does not come within {days} days, the sowing will be missed."),
            V("अगर {d2} तक पैसा मिल जाए, तो {acres} बीघा बो {g_dunga}।",
              "Agar {d2} tak paisa mil jaaye, to {acres} beegha bo {g_dunga}.",
              "If the money comes by {d2}, I will sow {acres} bighas."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {acct} पर कब तक होगा।",
              "Kripya {phone} par bata dijiye ki {acct} par kab tak hoga.",
              "Please tell me on {phone} by when it will be done on {acct}."),
            V("मंज़ूरी मिलते ही {phone} पर ख़बर कर दीजिए।",
              "Manzoori milte hi {phone} par khabar kar dijiye.",
              "As soon as approval comes, let me know on {phone}."),
        ),
    ])


def b_feed(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), village=S.pick(rng, E.VILLAGE),
        city=S.pick(rng, E.CITY),
        bags=small(rng.choice([10, 15, 20, 30])),
        rate=rupees(rng.choice([1150, 1320, 1480, 1650])),
        total=rupees(rng.choice([14000, 22000, 32000])),
        cattle=small(rng.choice([4, 6, 9, 12])),
        litres=small(rng.choice([25, 40, 60])),
        bill=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7])), **g)


sc_feed = Scenario(
    "cattle_feed", "Cattle feed of poor quality cutting the milk yield",
    ["amounts", "numbers", "places", "digits", "negation", "condition"],
    b_feed,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, चारे की शिकायत है।",
              "{greet}, {name} {g_bol} {village} se, chaare ki shikaayat hai.",
              "{greet}, this is {name} from {village}; I have a complaint about the feed."),
            V("{greet}, मैं {name} {g_bol}, {d1} को {bags} बोरे लिए थे।",
              "{greet}, main {name} {g_bol}, {d1} ko {bags} bore liye the.",
              "{greet}, this is {name}; I took {bags} sacks on {d1}."),
            V("बिल संख्या {bill} है, भाव {rate} प्रति बोरा था।",
              "Bill sankhya {bill} hai, bhaav {rate} prati bora tha.",
              "The bill number is {bill}, and the rate was {rate} a sack."),
            V("{name} {g_bol}, उसके बाद से दूध कम हो गया है।",
              "{name} {g_bol}, uske baad se doodh kam ho gaya hai.",
              "This is {name}; since then the milk has dropped."),
        ),
        L(
            V("बिल {bill} पर {bags} बोरे लिखे हैं, कुल {total} दिए थे।",
              "Bill {bill} par {bags} bore likhe hain, kul {total} diye the.",
              "Bill {bill} shows {bags} sacks, and {total} was paid in all."),
            V("घर में {cattle} जानवर हैं, सबको यही चारा दिया था।",
              "Ghar mein {cattle} jaanwar hain, sabko yahi chaara diya tha.",
              "There are {cattle} animals at home, and all were given this feed."),
        ),
        L(
            V("पहले रोज़ {litres} लीटर दूध होता था, अब आधा रह गया।",
              "Pehle roz {litres} litre doodh hota tha, ab aadha reh gaya.",
              "Earlier there were {litres} litres of milk a day; now it is half."),
            V("बोरों में भूसा ज़्यादा और दाना कम निकला।",
              "Boron mein bhoosa zyaada aur daana kam nikla.",
              "The sacks turned out to have more chaff and less grain."),
        ),
        OPT(
            V("दो जानवरों ने तो खाना ही छोड़ दिया था।",
              "Do jaanwaron ne to khaana hi chhod diya tha.",
              "Two of the animals stopped eating altogether."),
            V("डॉक्टर ने भी चारा बदलने की सलाह दी है।",
              "Doctor ne bhi chaara badalne ki salaah di hai.",
              "The vet has also advised changing the feed."),
        ),
        L(
            V("मैंने न बोरे भीगने दिए, न पुराना चारा मिलाया।",
              "Maine na bore bheegne diye, na puraana chaara milaaya.",
              "I did not let the sacks get wet, nor mix in old feed."),
            V("{bill} वाले बोरे सीलबंद ही खोले थे।",
              "{bill} waale bore seelband hi khole the.",
              "The sacks from {bill} were opened sealed."),
        ),
        OPT(
            V("{village} के और लोगों ने भी यही बोरे लिए थे।",
              "{village} ke aur logon ne bhi yahi bore liye the.",
              "Others in {village} took the same sacks as well."),
            V("उनका भी यही कहना है, दूध सबका कम हुआ है।",
              "Unka bhi yahi kehna hai, doodh sabka kam hua hai.",
              "They say the same; everyone's milk has dropped."),
        ),
        OPT(
            V("{total} मेरे लिए बड़ी रक़म है, घर इसी दूध पर चलता है।",
              "{total} mere liye badi rakam hai, ghar isi doodh par chalta hai.",
              "{total} is a large sum for me, and the house runs on this milk."),
            V("रोज़ का नुक़सान अलग से हो रहा है।",
              "Roz ka nuksaan alag se ho raha hai.",
              "There is a daily loss on top of that."),
        ),
        OPT(
            V("बचे हुए बोरे मेरे पास हैं, जाँच करवा लीजिए।",
              "Bache hue bore mere paas hain, jaanch karva lijiye.",
              "I still have the remaining sacks; have them tested."),
            V("अगर जाँच में ठीक निकले, तो मैं कुछ नहीं कहूँगा।",
              "Agar jaanch mein theek nikle, to main kuch nahin kahoonga.",
              "If they test out fine, I will say nothing more."),
        ),
        L(
            V("अगर {days} दिन में बदले नहीं गए, तो मैं {city} में शिकायत कर {g_dunga}।",
              "Agar {days} din mein badle nahin gaye, to main {city} mein shikaayat kar {g_dunga}.",
              "If they are not replaced within {days} days, I will complain in {city}."),
            V("अगर बाक़ी बोरे बदल दीजिए, तो बात यहीं ख़त्म हो जाएगी।",
              "Agar baaki bore badal dijiye, to baat yahin khatm ho jaayegi.",
              "If the remaining sacks are replaced, the matter will end here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {bill} पर क्या करेंगे।",
              "Kripya {phone} par bata dijiye ki {bill} par kya karenge.",
              "Please tell me on {phone} what you will do about {bill}."),
            V("{shop} से कोई आए तो {phone} पर पहले ख़बर कर दीजिए।",
              "{shop} se koi aaye to {phone} par pehle khabar kar dijiye.",
              "If somebody comes from {shop}, let me know on {phone} first."),
        ),
    ])


SCENARIOS = [sc_canal, sc_cropdamage, sc_kcc, sc_feed]
