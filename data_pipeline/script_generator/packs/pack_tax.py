# Tax and trade: refunds, registration, shop licences, deductions, mutation.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_refund(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 15, 60)
    amt = rng.choice([8400, 14600, 23000, 31500])
    return dict(
        name=name, bank=S.pick(rng, E.BANK), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY),
        refund=rupees(amt), wrong=rupees(amt - rng.choice([400, 1000, 1600])),
        ack=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        acct=S.numeric_code(rng, 9, [3, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 14)),
        days=small(rng.choice([15, 21, 30])), **g)


sc_refund = Scenario(
    "tax_refund", "An income tax refund that has not been credited",
    ["amounts", "organisations", "digits", "dates", "negation", "self-correction"],
    b_refund,
    [
        L(
            V("{greet}, {name} {g_bol}, आयकर वापसी के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, aaykar waapsi ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about an income tax refund."),
            V("{greet}, मैं {name} {g_bol} {city} से, पावती {ack} के बारे में।",
              "{greet}, main {name} {g_bol} {city} se, paavti {ack} ke baare mein.",
              "{greet}, this is {name} from {city}, about acknowledgement {ack}."),
            V("{d1} को रिटर्न भरा था, {refund} की वापसी बननी थी।",
              "{d1} ko return bhara tha, {refund} ki waapsi banni thi.",
              "I filed the return on {d1}, and a refund of {refund} was due."),
            V("{name} {g_bol}, {months} महीने हो गए, पैसा नहीं आया।",
              "{name} {g_bol}, {months} mahine ho gaye, paisa nahin aaya.",
              "This is {name}; {months} months have passed and the money has not come."),
        ),
        L(
            V("पावती संख्या {ack} है और {refund} की वापसी दिखाई गई है।",
              "Paavti sankhya {ack} hai aur {refund} ki waapsi dikhaayi gayi hai.",
              "The acknowledgement number is {ack} and a refund of {refund} is shown."),
            V("{wrong} दिख रहा था, नहीं, सॉरी, कुल {refund} बनता है।",
              "{wrong} dikh raha tha, nahin, sorry, kul {refund} banta hai.",
              "It showed {wrong} — no, sorry, the total comes to {refund}."),
        ),
        L(
            V("खाता {acct} दिया था, वह {bank} में है और चालू है।",
              "Khaata {acct} diya tha, wah {bank} mein hai aur chaalu hai.",
              "I gave account {acct}; it is with {bank} and is active."),
            V("{bank} कहता है कि उनके पास कोई रक़म नहीं आई।",
              "{bank} kehta hai ki unke paas koi rakam nahin aayi.",
              "{bank} says no amount has reached them."),
        ),
        OPT(
            V("{company} ने जो कर काटा था, वह पूरा जमा हो चुका है।",
              "{company} ne jo kar kaata tha, wah poora jama ho chuka hai.",
              "The tax that {company} deducted has been deposited in full."),
            V("{d2} को मैंने ऑनलाइन शिकायत भी दर्ज करवाई थी।",
              "{d2} ko maine online shikaayat bhi darj karvaayi thi.",
              "On {d2} I also registered a complaint online."),
        ),
        L(
            V("{ack} में न कोई जानकारी ग़लत है, न कोई काग़ज़ कम लगा।",
              "{ack} mein na koi jaankaari galat hai, na koi kaagaz kam laga.",
              "On {ack} no information is wrong and no paper was missing."),
            V("मैंने {acct} के अलावा कोई दूसरा खाता नहीं दिया।",
              "Maine {acct} ke alaawa koi doosra khaata nahin diya.",
              "I gave no account other than {acct}."),
        ),
        OPT(
            V("खाता {acct} आधार से भी जुड़ा हुआ है, यह मैंने देख लिया।",
              "Khaata {acct} aadhaar se bhi juda hua hai, yah maine dekh liya.",
              "Account {acct} is linked to Aadhaar as well; I have checked."),
            V("पोर्टल पर स्थिति {months} महीने से एक जैसी दिख रही है।",
              "Portal par sthiti {months} mahine se ek jaisi dikh rahi hai.",
              "The status on the portal has looked the same for {months} months."),
        ),
        OPT(
            V("{refund} मेरे लिए बड़ी रक़म है, उसी से बच्चों की फ़ीस जानी है।",
              "{refund} mere liye badi rakam hai, usi se bachchon ki fees jaani hai.",
              "{refund} is a large sum for me; the children's fees are to go from it."),
            V("हर साल समय पर रिटर्न {g_bharta} हूँ, कभी देर नहीं की।",
              "Har saal samay par return {g_bharta} hoon, kabhi der nahin ki.",
              "I file the return on time every year and have never been late."),
        ),
        OPT(
            V("अगर खाते में कोई दिक़्क़त है, तो {acct} बदल {g_sakta}।",
              "Agar khaate mein koi dikkat hai, to {acct} badal {g_sakta}.",
              "If there is a problem with the account, I can change {acct}."),
            V("जो भी काग़ज़ चाहिए, {phone} पर बता दीजिए, भेज {g_dunga}।",
              "Jo bhi kaagaz chaahiye, {phone} par bata dijiye, bhej {g_dunga}.",
              "Whatever paper is needed, tell me on {phone} and I will send it."),
        ),
        L(
            V("अगर {days} दिन में {refund} नहीं आया, तो मुझे शिकायत बढ़ानी पड़ेगी।",
              "Agar {days} din mein {refund} nahin aaya, to mujhe shikaayat badhaani padegi.",
              "If {refund} does not come within {days} days, I will have to escalate the complaint."),
            V("अगर {ack} में कोई कमी है, तो {phone} पर बता दीजिए।",
              "Agar {ack} mein koi kami hai, to {phone} par bata dijiye.",
              "If anything is lacking in {ack}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ack} की वापसी कहाँ अटकी है।",
              "Kripya {phone} par bata dijiye ki {ack} ki waapsi kahaan atki hai.",
              "Please tell me on {phone} where the refund for {ack} is held up."),
            V("पैसा आते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa aate hi {phone} par khabar kar dijiye.",
              "As soon as the money comes, let me know on {phone}."),
        ),
    ])


def b_gst(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 30)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY),
        turnover=S.lakh_amount(rng, 18, 60)[0],
        fee=rupees(rng.choice([500, 1000, 1500])),
        arn=S.alpha_code(rng, 2, 10, [2, 5, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([7, 10, 15])),
        company=S.pick(rng, E.COMPANY), **g)


sc_gst = Scenario(
    "gst_registration", "A GST registration stuck on a query about premises",
    ["organisations", "amounts", "places", "digits", "negation", "condition"],
    b_gst,
    [
        L(
            V("{greet}, {name} {g_bol}, जीएसटी पंजीकरण के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, GST panjeekaran ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about a GST registration."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {shop} के नाम से आवेदन है।",
              "{greet}, main {name} {g_bol} {locality} se, {shop} ke naam se aavedan hai.",
              "{greet}, this is {name} from {locality}; the application is in the name of {shop}."),
            V("आवेदन संख्या {arn} है, {weeks} हफ़्ते से अटकी पड़ी है।",
              "Aavedan sankhya {arn} hai, {weeks} hafte se atki padi hai.",
              "The application number is {arn}, and it has been stuck for {weeks} weeks."),
            V("{name} {g_bol}, {d1} को फ़ॉर्म भरा था, अब तक कुछ नहीं हुआ।",
              "{name} {g_bol}, {d1} ko form bhara tha, ab tak kuch nahin hua.",
              "This is {name}; I filled the form on {d1} and nothing has happened yet."),
        ),
        L(
            V("आवेदन {arn} पर दुकान का पता {locality} दिया गया है।",
              "Aavedan {arn} par dukaan ka pata {locality} diya gaya hai.",
              "On application {arn} the shop address given is {locality}."),
            V("{shop} का सालाना कारोबार क़रीब {turnover} का है।",
              "{shop} ka saalaana kaarobaar kareeb {turnover} ka hai.",
              "{shop} has an annual turnover of about {turnover}."),
        ),
        L(
            V("पूछताछ में दुकान का काग़ज़ माँगा गया, वह {d1} को ही लगा दिया था।",
              "Poochhtaachh mein dukaan ka kaagaz maanga gaya, wah {d1} ko hi laga diya tha.",
              "A query asked for the shop papers; I had attached them on {d1} itself."),
            V("बिजली बिल और किरायानामा, दोनों {arn} के साथ लगे हैं।",
              "Bijli bill aur kiraayanaama, donon {arn} ke saath lage hain.",
              "Both the electricity bill and the rent agreement are attached to {arn}."),
        ),
        OPT(
            V("{company} से ऑर्डर मिल रहा है, पर बिना नंबर के बिल नहीं बन सकता।",
              "{company} se order mil raha hai, par bina number ke bill nahin ban sakta.",
              "Orders are coming from {company}, but no bill can be made without the number."),
            V("{d2} तक नंबर न मिला, तो ऑर्डर किसी और को चला जाएगा।",
              "{d2} tak number na mila, to order kisi aur ko chala jaayega.",
              "If the number does not come by {d2}, the order will go to somebody else."),
        ),
        L(
            V("{arn} में न पता ग़लत है, न कोई काग़ज़ नक़ली लगाया गया।",
              "{arn} mein na pata galat hai, na koi kaagaz nakli lagaaya gaya.",
              "On {arn} the address is not wrong, and no false paper has been attached."),
            V("मैंने {shop} के अलावा कहीं और से आवेदन नहीं किया।",
              "Maine {shop} ke alaawa kahin aur se aavedan nahin kiya.",
              "I have not applied from anywhere other than {shop}."),
        ),
        OPT(
            V("{locality} का दफ़्तर कहता है कि फ़ाइल {city} में है।",
              "{locality} ka daftar kehta hai ki file {city} mein hai.",
              "The office in {locality} says the file is in {city}."),
            V("वहाँ से कोई फ़ोन नहीं उठाता, जाना भी मुश्किल है।",
              "Wahaan se koi phone nahin uthaata, jaana bhi mushkil hai.",
              "Nobody there picks up the phone, and going is difficult too."),
        ),
        OPT(
            V("{fee} सलाहकार को भी दे {g_chuka} हूँ, फिर भी काम नहीं हुआ।",
              "{fee} salaahkaar ko bhi de {g_chuka} hoon, phir bhi kaam nahin hua.",
              "I have paid {fee} to a consultant as well, and still the work is not done."),
            V("अगर निरीक्षण करना हो तो दुकान खुली मिलेगी, कभी भी आ जाइए।",
              "Agar nireekshan karna ho to dukaan khuli milegi, kabhi bhi aa jaaiye.",
              "If an inspection is needed, the shop will be open; come any time."),
        ),
        OPT(
            V("{turnover} के कारोबार पर पंजीकरण ज़रूरी है, यह मुझे पता है।",
              "{turnover} ke kaarobaar par panjeekaran zaroori hai, yah mujhe pata hai.",
              "I know registration is required at a turnover of {turnover}."),
            V("इसीलिए ख़ुद आगे बढ़कर आवेदन किया था।",
              "Isiliye khud aage badhkar aavedan kiya tha.",
              "That is exactly why I applied of my own accord."),
        ),
        L(
            V("अगर {days} दिन में नंबर नहीं मिला, तो कारोबार रोकना पड़ेगा।",
              "Agar {days} din mein number nahin mila, to kaarobaar rokna padega.",
              "If the number does not come within {days} days, I will have to stop trading."),
            V("अगर {arn} पर कुछ और चाहिए तो {phone} पर बता दीजिए।",
              "Agar {arn} par kuch aur chaahiye to {phone} par bata dijiye.",
              "If anything more is needed for {arn}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {arn} कब तक निपटेगी।",
              "Kripya {phone} par bata dijiye ki {arn} kab tak niptegi.",
              "Please tell me on {phone} by when {arn} will be settled."),
            V("नंबर जारी होते ही {phone} पर ख़बर कर दीजिए।",
              "Number jaari hote hi {phone} par khabar kar dijiye.",
              "As soon as the number is issued, let me know on {phone}."),
        ),
    ])


def b_licence(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY),
        fee=rupees(rng.choice([1200, 2500, 4000, 6000])),
        fine=rupees(rng.choice([500, 1000, 2000])),
        app=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.choice([3, 5, 8, 12])),
        days=small(rng.choice([7, 10, 15, 21])),
        ward=small(rng.randrange(2, 55)), **g)


sc_licence = Scenario(
    "trade_licence", "Renewing a shop licence before an inspection",
    ["amounts", "places", "numbers", "digits", "negation", "condition"],
    b_licence,
    [
        L(
            V("{greet}, {name} {g_bol}, दुकान का लाइसेंस नवीनीकरण करवाना है।",
              "{greet}, {name} {g_bol}, dukaan ka licence naveeneekaran karvaana hai.",
              "{greet}, this is {name}; I need the shop licence renewed."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {shop} चलाता हूँ।",
              "{greet}, main {name} {g_bol} {locality} se, {shop} chalaata hoon.",
              "{greet}, this is {name} from {locality}; I run {shop}."),
            V("आवेदन {app} {d1} को दिया था, अब तक कुछ पता नहीं चला।",
              "Aavedan {app} {d1} ko diya tha, ab tak kuch pata nahin chala.",
              "I gave application {app} on {d1} and have heard nothing since."),
            V("{name} {g_bol}, {years} साल से यही दुकान चला {g_raha} हूँ।",
              "{name} {g_bol}, {years} saal se yahi dukaan chala {g_raha} hoon.",
              "This is {name}; I have been running this shop for {years} years."),
        ),
        L(
            V("आवेदन संख्या {app} है और {fee} जमा हो चुके हैं।",
              "Aavedan sankhya {app} hai aur {fee} jama ho chuke hain.",
              "The application number is {app} and {fee} has been paid."),
            V("दुकान वार्ड {ward} में आती है, पता {locality} का है।",
              "Dukaan ward {ward} mein aati hai, pata {locality} ka hai.",
              "The shop falls in ward {ward}, and the address is in {locality}."),
        ),
        L(
            V("{d1} को फ़ीस भरी थी, फिर भी {fine} जुर्माना लगा दिया गया।",
              "{d1} ko fees bhari thi, phir bhi {fine} jurmaana laga diya gaya.",
              "I paid the fee on {d1}, and still a penalty of {fine} was imposed."),
            V("{fine} किस देरी का है, यह कोई बताने को तैयार नहीं।",
              "{fine} kis deri ka hai, yah koi bataane ko taiyaar nahin.",
              "Nobody is willing to say what delay the {fine} is for."),
        ),
        OPT(
            V("{d2} को निरीक्षण होना है, लाइसेंस उससे पहले चाहिए।",
              "{d2} ko nireekshan hona hai, licence usse pehle chaahiye.",
              "There is an inspection on {d2}, and I need the licence before it."),
            V("बिना काग़ज़ के दुकान सील हो सकती है, यही डर है।",
              "Bina kaagaz ke dukaan seal ho sakti hai, yahi dar hai.",
              "Without the papers the shop could be sealed, and that is the worry."),
        ),
        L(
            V("{years} साल में कभी देर से फ़ीस नहीं भरी, रिकॉर्ड देख लीजिए।",
              "{years} saal mein kabhi der se fees nahin bhari, record dekh lijiye.",
              "In {years} years I have never paid the fee late; please look at the record."),
            V("{app} में न कोई काग़ज़ कम है, न कोई जानकारी ग़लत है।",
              "{app} mein na koi kaagaz kam hai, na koi jaankaari galat hai.",
              "On {app} no paper is missing and no information is wrong."),
        ),
        OPT(
            V("वार्ड {ward} के दफ़्तर में तीन बार जा {g_chuka} हूँ।",
              "Ward {ward} ke daftar mein teen baar ja {g_chuka} hoon.",
              "I have been to the ward {ward} office three times."),
            V("हर बार कहा जाता है कि साहब दस्तख़त करेंगे तब होगा।",
              "Har baar kaha jaata hai ki saahab dastakhat karenge tab hoga.",
              "Every time I am told it will happen when the officer signs."),
        ),
        OPT(
            V("{shop} से ही घर चलता है, दुकान बंद हुई तो मुश्किल हो जाएगी।",
              "{shop} se hi ghar chalta hai, dukaan band hui to mushkil ho jaayegi.",
              "The household runs on {shop}; if the shop closes it will be hard."),
            V("{city} में बाक़ी दुकानदारों का काम जल्दी हो गया है।",
              "{city} mein baaki dukaandaaron ka kaam jaldi ho gaya hai.",
              "Other shopkeepers in {city} have had their work done quickly."),
        ),
        OPT(
            V("{fine} भरने को तैयार हूँ, अगर काग़ज़ पर कारण लिख दिया जाए।",
              "{fine} bharne ko taiyaar hoon, agar kaagaz par kaaran likh diya jaaye.",
              "I am willing to pay {fine} if the reason is written on paper."),
            V("अगर और कोई काग़ज़ चाहिए तो {phone} पर बता दीजिए।",
              "Agar aur koi kaagaz chaahiye to {phone} par bata dijiye.",
              "If any other paper is needed, please tell me on {phone}."),
        ),
        L(
            V("अगर {days} दिन में लाइसेंस नहीं मिला, तो {d2} का निरीक्षण भारी पड़ेगा।",
              "Agar {days} din mein licence nahin mila, to {d2} ka nireekshan bhaari padega.",
              "If the licence does not come within {days} days, the inspection on {d2} will go badly."),
            V("अगर {fine} हटा दिया जाए, तो मैं बाक़ी {fee} आज ही भर {g_dunga}।",
              "Agar {fine} hata diya jaaye, to main baaki {fee} aaj hi bhar {g_dunga}.",
              "If {fine} is removed, I will pay the remaining {fee} today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} किस मेज़ पर रुकी है।",
              "Kripya {phone} par bata dijiye ki {app} kis mez par ruki hai.",
              "Please tell me on {phone} at which desk {app} is held up."),
            V("लाइसेंस बनते ही {phone} पर ख़बर कर दीजिए, मैं ले {g_jaunga}।",
              "Licence bante hi {phone} par khabar kar dijiye, main le {g_jaunga}.",
              "As soon as the licence is made, let me know on {phone} and I will collect it."),
        ),
    ])


def b_tds(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    cut = rng.choice([12000, 18500, 26000, 34000])
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        job=S.pick(rng, E.JOB_TITLE),
        cut=rupees(cut), shown=rupees(cut - rng.choice([2000, 4000, 6000])),
        rate=percent(rng.choice([10, 20])),
        pan=S.alpha_code(rng, 3, 4, [3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 13)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_tds = Scenario(
    "tds_mismatch", "Tax deducted by an employer but missing from the statement",
    ["amounts", "organisations", "digits", "numbers", "negation", "self-correction"],
    b_tds,
    [
        L(
            V("{greet}, {name} {g_bol}, काटे गए कर को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, kaate gaye kar ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about tax that was deducted."),
            V("{greet}, मैं {name} {g_bol} {city} से, {company} में {job} हूँ।",
              "{greet}, main {name} {g_bol} {city} se, {company} mein {job} hoon.",
              "{greet}, this is {name} from {city}; I am {job} at {company}."),
            V("मेरे पैन {pan} पर {cut} कटा है, पर विवरण में नहीं दिख रहा।",
              "Mere PAN {pan} par {cut} kata hai, par vivaran mein nahin dikh raha.",
              "{cut} has been deducted against my PAN {pan}, but it does not show in the statement."),
            V("{name} {g_bol}, {months} महीने से हर महीने कर कट रहा है।",
              "{name} {g_bol}, {months} mahine se har mahine kar kat raha hai.",
              "This is {name}; tax has been deducted every month for {months} months."),
        ),
        L(
            V("पैन नंबर {pan} है और कुल {cut} काटा जा चुका है।",
              "PAN number {pan} hai aur kul {cut} kaata ja chuka hai.",
              "The PAN number is {pan} and {cut} has been deducted in all."),
            V("{shown} दिख रहा है, नहीं, सॉरी, कटा {cut} है।",
              "{shown} dikh raha hai, nahin, sorry, kata {cut} hai.",
              "{shown} is showing — no, sorry, {cut} is what was deducted."),
        ),
        L(
            V("पर्ची में {rate} की दर से कटौती लिखी है, हर महीने।",
              "Parchi mein {rate} ki dar se katauti likhi hai, har mahine.",
              "The slip shows a deduction at {rate}, every month."),
            V("{company} से {d1} को प्रमाणपत्र माँगा था, अब तक नहीं मिला।",
              "{company} se {d1} ko pramaanpatra maanga tha, ab tak nahin mila.",
              "I asked {company} for the certificate on {d1} and have not got it yet."),
        ),
        OPT(
            V("रिटर्न {d2} तक भरना है, उससे पहले हिसाब ठीक होना चाहिए।",
              "Return {d2} tak bharna hai, usse pehle hisaab theek hona chaahiye.",
              "The return has to be filed by {d2}, and the accounting must be right before that."),
            V("अगर {cut} नहीं दिखा, तो मुझे दोबारा कर भरना पड़ेगा।",
              "Agar {cut} nahin dikha, to mujhe dobaara kar bharna padega.",
              "If {cut} does not show, I will have to pay the tax again."),
        ),
        L(
            V("मैंने {pan} के अलावा कोई दूसरा नंबर कहीं नहीं दिया।",
              "Maine {pan} ke alaawa koi doosra number kahin nahin diya.",
              "I have not given any number other than {pan} anywhere."),
            V("न मैंने कहीं और काम किया, न कोई दूसरी आमदनी है।",
              "Na maine kahin aur kaam kiya, na koi doosri aamdani hai.",
              "I have not worked anywhere else, and I have no other income."),
        ),
        OPT(
            V("{company} का लेखा विभाग कहता है कि जमा हो चुका है।",
              "{company} ka lekha vibhaag kehta hai ki jama ho chuka hai.",
              "The accounts department at {company} says it has been deposited."),
            V("पर पोर्टल पर {months} महीने से कुछ नहीं चढ़ा।",
              "Par portal par {months} mahine se kuch nahin chadha.",
              "But nothing has appeared on the portal for {months} months."),
        ),
        OPT(
            V("हर महीने की पर्ची मेरे पास है, दिखा {g_sakta}।",
              "Har mahine ki parchi mere paas hai, dikha {g_sakta}.",
              "I have every month's slip and can show them."),
            V("{rate} की दर से काटा गया है, यह पर्ची पर साफ़ लिखा है।",
              "{rate} ki dar se kaata gaya hai, yah parchi par saaf likha hai.",
              "It has been deducted at {rate}, and that is clearly written on the slip."),
        ),
        OPT(
            V("{city} में सलाहकार से भी पूछ {g_chuka} हूँ, वे भी यही कहते हैं।",
              "{city} mein salaahkaar se bhi poochh {g_chuka} hoon, we bhi yahi kehte hain.",
              "I have asked a consultant in {city} as well, and he says the same."),
            V("गलती {company} की तरफ़ से हुई लगती है, मेरी नहीं।",
              "Galti {company} ki taraf se hui lagti hai, meri nahin.",
              "The mistake seems to be on {company}'s side, not mine."),
        ),
        L(
            V("अगर {days} दिन में {cut} नहीं चढ़ा, तो मुझे शिकायत दर्ज करवानी पड़ेगी।",
              "Agar {days} din mein {cut} nahin chadha, to mujhe shikaayat darj karvaani padegi.",
              "If {cut} does not appear within {days} days, I will have to register a complaint."),
            V("अगर {pan} पर कुछ गड़बड़ है, तो {phone} पर बता दीजिए।",
              "Agar {pan} par kuch gadbad hai, to {phone} par bata dijiye.",
              "If there is anything wrong with {pan}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {cut} कब तक दिखने लगेगा।",
              "Kripya {phone} par bata dijiye ki {cut} kab tak dikhne lagega.",
              "Please tell me on {phone} by when {cut} will start showing."),
            V("प्रमाणपत्र तैयार हो तो {phone} पर भिजवा दीजिए।",
              "Pramaanpatra taiyaar ho to {phone} par bhijva dijiye.",
              "If the certificate is ready, please send it to {phone}."),
        ),
    ])


def b_mutation(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 20, 70)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        seller=S.person(rng), relation=S.pick(rng, E.RELATION_M),
        price=S.lakh_amount(rng, 6, 40)[0],
        fee=rupees(rng.choice([800, 1500, 2500])),
        khasra=S.numeric_code(rng, 7, [3, 4], style=st),
        app=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 20)),
        days=small(rng.choice([15, 21, 30])), **g)


sc_mutation = Scenario(
    "property_mutation", "Getting land entered in the buyer's name",
    ["places", "amounts", "names", "digits", "negation", "condition"],
    b_mutation,
    [
        L(
            V("{greet}, {name} {g_bol}, ज़मीन का दाख़िल-ख़ारिज करवाना है।",
              "{greet}, {name} {g_bol}, zameen ka daakhil-khaarij karvaana hai.",
              "{greet}, this is {name}; I need the land mutation done."),
            V("{greet}, मैं {name} {g_bol} {village} से, खसरा {khasra} के बारे में।",
              "{greet}, main {name} {g_bol} {village} se, khasra {khasra} ke baare mein.",
              "{greet}, this is {name} from {village}, about khasra {khasra}."),
            V("{d1} को रजिस्ट्री हुई थी, अब तक नाम नहीं चढ़ा।",
              "{d1} ko registry hui thi, ab tak naam nahin chadha.",
              "The registry was done on {d1}, and the name has still not been entered."),
            V("{name} {g_bol}, आवेदन {app} डाले {months} महीने हो गए।",
              "{name} {g_bol}, aavedan {app} daale {months} mahine ho gaye.",
              "This is {name}; it has been {months} months since I filed application {app}."),
        ),
        L(
            V("खसरा नंबर {khasra} है और आवेदन {app} पर दर्ज है।",
              "Khasra number {khasra} hai aur aavedan {app} par darj hai.",
              "The khasra number is {khasra} and it is recorded under application {app}."),
            V("{app} पर {fee} भी जमा कर दिए गए हैं, रसीद मेरे पास है।",
              "{app} par {fee} bhi jama kar diye gaye hain, raseed mere paas hai.",
              "{fee} has been paid against {app} as well, and I have the receipt."),
        ),
        L(
            V("ज़मीन {seller} से {price} में ख़रीदी थी, सौदा {d1} को हुआ।",
              "Zameen {seller} se {price} mein khareedi thi, sauda {d1} ko hua.",
              "I bought the land from {seller} for {price}, and the deal was on {d1}."),
            V("{seller} के दस्तख़त और गवाह, सब रजिस्ट्री में मौजूद हैं।",
              "{seller} ke dastakhat aur gawaah, sab registry mein maujood hain.",
              "{seller}'s signature and the witnesses are all there in the registry."),
        ),
        OPT(
            V("मेरे {relation} को इसी ज़मीन पर मकान बनवाना है।",
              "Mere {relation} ko isi zameen par makaan banvaana hai.",
              "My {relation} wants to build a house on this very land."),
            V("बिना नाम चढ़े {d2} को नक़्शा पास नहीं होगा।",
              "Bina naam chadhe {d2} ko naksha paas nahin hoga.",
              "Without the name entered, the plan will not be passed on {d2}."),
        ),
        L(
            V("{khasra} पर न कोई मुक़दमा है, न किसी ने आपत्ति दी है।",
              "{khasra} par na koi mukadma hai, na kisi ne aapatti di hai.",
              "There is no case on {khasra}, and nobody has filed an objection."),
            V("{app} में कोई काग़ज़ कम नहीं है, सब {d1} को ही लगा दिए थे।",
              "{app} mein koi kaagaz kam nahin hai, sab {d1} ko hi laga diye the.",
              "No paper is missing from {app}; everything was attached on {d1} itself."),
        ),
        OPT(
            V("{village} के पटवारी कहते हैं कि रिपोर्ट भेज दी गई है।",
              "{village} ke patwaari kehte hain ki report bhej di gayi hai.",
              "The patwari of {village} says the report has been sent."),
            V("तहसील में पूछो तो कहते हैं कि कुछ आया ही नहीं।",
              "Tehsil mein poochho to kehte hain ki kuch aaya hi nahin.",
              "Ask at the tehsil and they say nothing has come at all."),
        ),
        OPT(
            V("{city} तक हर बार आना-जाना भारी पड़ता है।",
              "{city} tak har baar aana-jaana bhaari padta hai.",
              "Coming and going to {city} every time is a burden."),
            V("{price} लगाकर भी ज़मीन काग़ज़ पर मेरी नहीं है।",
              "{price} lagaakar bhi zameen kaagaz par meri nahin hai.",
              "Even after putting in {price}, the land is not mine on paper."),
        ),
        OPT(
            V("{seller} अब गाँव में नहीं रहते, दोबारा बुलाना मुश्किल होगा।",
              "{seller} ab gaanv mein nahin rehte, dobaara bulaana mushkil hoga.",
              "{seller} no longer lives in the village, so calling them again would be hard."),
            V("जो भी काग़ज़ चाहिए, {phone} पर बता दीजिए, मैं ले आ {g_jaunga}।",
              "Jo bhi kaagaz chaahiye, {phone} par bata dijiye, main le aa {g_jaunga}.",
              "Whatever paper is needed, tell me on {phone} and I will bring it."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं चढ़ा, तो मुझे ऊपर जाना पड़ेगा।",
              "Agar {days} din mein naam nahin chadha, to mujhe oopar jaana padega.",
              "If the name is not entered within {days} days, I will have to go higher up."),
            V("अगर {app} में कोई आपत्ति है, तो {d2} से पहले बता दीजिए।",
              "Agar {app} mein koi aapatti hai, to {d2} se pehle bata dijiye.",
              "If there is any objection on {app}, please tell me before {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {khasra} पर क्या अड़चन है।",
              "Kripya {phone} par bata dijiye ki {khasra} par kya adchan hai.",
              "Please tell me on {phone} what the obstacle is on {khasra}."),
            V("नाम चढ़ते ही {phone} पर ख़बर कर दीजिए।",
              "Naam chadhte hi {phone} par khabar kar dijiye.",
              "As soon as the name is entered, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_refund, sc_gst, sc_licence, sc_tds, sc_mutation]
