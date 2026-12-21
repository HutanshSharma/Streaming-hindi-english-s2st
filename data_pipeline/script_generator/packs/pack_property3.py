# Property, third set: lifts, security, rent agreements, plot boundaries.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_lift(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), company=S.pick(rng, E.COMPANY),
        locality=S.pick(rng, E.LOCALITY), relation=S.pick(rng, E.RELATION_F),
        maint=rupees(rng.choice([2200, 3200, 4500, 6000])),
        amc=rupees(rng.choice([18000, 28000, 42000])),
        floor=small(rng.choice([5, 7, 9, 11])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_lift = Scenario(
    "lift_breakdown", "A lift out of order for weeks in a tall block",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_lift,
    [
        L(
            V("{greet}, {name} {g_bol} {apartment} से, लिफ़्ट बंद पड़ी है।",
              "{greet}, {name} {g_bol} {apartment} se, lift band padi hai.",
              "{greet}, this is {name} from {apartment}; the lift is out of order."),
            V("{greet}, मैं {name} {g_bol}, {floor} मंज़िल पर {g_rehta} हूँ।",
              "{greet}, main {name} {g_bol}, {floor} manzil par {g_rehta} hoon.",
              "{greet}, this is {name}; I live on the {floor} floor."),
            V("{weeks} हफ़्ते से लिफ़्ट नहीं चल रही, कोई देखने नहीं आया।",
              "{weeks} hafte se lift nahin chal rahi, koi dekhne nahin aaya.",
              "The lift has not run for {weeks} weeks and nobody has come to look."),
            V("{name} {g_bol}, {d1} को शिकायत {ref} दर्ज करवाई थी।",
              "{name} {g_bol}, {d1} ko shikaayat {ref} darj karvaayi thi.",
              "This is {name}; I registered complaint {ref} on {d1}."),
        ),
        L(
            V("शिकायत संख्या {ref} है और मैं {floor} मंज़िल पर हूँ।",
              "Shikaayat sankhya {ref} hai aur main {floor} manzil par hoon.",
              "The complaint number is {ref} and I am on the {floor} floor."),
            V("हर महीने {maint} रखरखाव का {g_deta} हूँ, एक बार भी देर नहीं की।",
              "Har mahine {maint} rakhrakhaav ka {g_deta} hoon, ek baar bhi der nahin ki.",
              "I pay {maint} maintenance every month and have never once been late."),
        ),
        L(
            V("मेरी {relation} बुज़ुर्ग हैं, सीढ़ियाँ नहीं चढ़ पातीं।",
              "Meri {relation} buzurg hain, seedhiyaan nahin chadh paatin.",
              "My {relation} is elderly and cannot climb the stairs."),
            V("{weeks} हफ़्ते से वे घर से निकल ही नहीं पाईं।",
              "{weeks} hafte se we ghar se nikal hi nahin paayin.",
              "For {weeks} weeks she has not been able to leave the house at all."),
        ),
        OPT(
            V("{amc} का सालाना अनुबंध है, यह हमें बताया गया था।",
              "{amc} ka saalaana anubandh hai, yah hamein bataaya gaya tha.",
              "There is an annual contract of {amc}; we were told so."),
            V("फिर मरम्मत में इतनी देर क्यों, यह समझ नहीं आता।",
              "Phir marammat mein itni der kyon, yah samajh nahin aata.",
              "Then why the repair is taking so long, I do not understand."),
        ),
        L(
            V("न किसी ने लिफ़्ट में कुछ तोड़ा, न ज़्यादा वज़न डाला।",
              "Na kisi ne lift mein kuch toda, na zyaada wazan daala.",
              "Nobody broke anything in the lift, nor overloaded it."),
            V("{apartment} में सब नियम से चलते हैं।",
              "{apartment} mein sab niyam se chalte hain.",
              "Everyone in {apartment} follows the rules."),
        ),
        OPT(
            V("{company} के आदमी एक बार आए थे, फिर नहीं लौटे।",
              "{company} ke aadmi ek baar aaye the, phir nahin laute.",
              "The men from {company} came once and never returned."),
            V("उन्होंने कहा था कि पुर्ज़ा मँगवाना पड़ेगा।",
              "Unhone kaha tha ki purza mangvaana padega.",
              "They said a part would have to be ordered."),
        ),
        OPT(
            V("{locality} में बाक़ी इमारतों में ऐसा नहीं होता।",
              "{locality} mein baaki imaarton mein aisa nahin hota.",
              "This does not happen in the other buildings in {locality}."),
            V("सामान ऊपर ले जाना भी अब मुश्किल हो गया है।",
              "Saamaan oopar le jaana bhi ab mushkil ho gaya hai.",
              "Even carrying things upstairs has become difficult now."),
        ),
        OPT(
            V("अगर पुर्ज़े का पैसा चाहिए, तो सब मिलकर दे देंगे।",
              "Agar purze ka paisa chaahiye, to sab milkar de denge.",
              "If money for the part is needed, we will all put it in together."),
            V("बस लिफ़्ट चालू हो जाए, इतना काफ़ी है।",
              "Bas lift chaalu ho jaaye, itna kaafi hai.",
              "The lift just needs to run; that is enough."),
        ),
        L(
            V("अगर {days} दिन में लिफ़्ट नहीं चली, तो हम {maint} रोक देंगे।",
              "Agar {days} din mein lift nahin chali, to hum {maint} rok denge.",
              "If the lift does not run within {days} days, we will hold back the {maint}."),
            V("अगर {d2} तक ठीक हो जाए, तो कोई शिकायत नहीं रहेगी।",
              "Agar {d2} tak theek ho jaaye, to koi shikaayat nahin rahegi.",
              "If it is fixed by {d2}, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("आदमी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Aadmi bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending men, let me know on {phone}."),
        ),
    ])


def b_security(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), company=S.pick(rng, E.COMPANY),
        locality=S.pick(rng, E.LOCALITY), gadget=S.pick(rng, E.GADGET),
        maint=rupees(rng.choice([2400, 3400, 4800])),
        value=rupees(rng.choice([12000, 22000, 35000])),
        guards=small(rng.choice([2, 3, 4])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([11, 12, 1]), rng.choice([0, 30]), "raat"),
        days=small(rng.choice([3, 5, 7])), **g)


sc_security = Scenario(
    "society_security", "A theft from a parking area with the gate unmanned",
    ["places", "amounts", "times", "numbers", "negation", "condition"],
    b_security,
    [
        L(
            V("{greet}, {name} {g_bol} {apartment} से, सुरक्षा की शिकायत है।",
              "{greet}, {name} {g_bol} {apartment} se, suraksha ki shikaayat hai.",
              "{greet}, this is {name} from {apartment}; I have a complaint about security."),
            V("{greet}, मैं {name} {g_bol}, {d1} की रात चोरी हो गई।",
              "{greet}, main {name} {g_bol}, {d1} ki raat chori ho gayi.",
              "{greet}, this is {name}; there was a theft on the night of {d1}."),
            V("पार्किंग से {gadget} चोरी हो गया, {time} के आसपास।",
              "Parking se {gadget} chori ho gaya, {time} ke aaspaas.",
              "A {gadget} was stolen from the parking, around {time}."),
            V("{name} {g_bol}, उस समय गेट पर कोई नहीं था।",
              "{name} {g_bol}, us samay gate par koi nahin tha.",
              "This is {name}; there was nobody at the gate at that time."),
        ),
        L(
            V("शिकायत संख्या {ref} है और नुक़सान क़रीब {value} का है।",
              "Shikaayat sankhya {ref} hai aur nuksaan kareeb {value} ka hai.",
              "The complaint number is {ref} and the loss is about {value}."),
            V("हर महीने {maint} देते हैं, उसी में सुरक्षा शामिल है।",
              "Har mahine {maint} dete hain, usi mein suraksha shaamil hai.",
              "We pay {maint} every month, and security is part of it."),
        ),
        L(
            V("{guards} गार्ड होने चाहिए था, एक भी नहीं था।",
              "{guards} guard hone chaahiye the, ek bhi nahin tha.",
              "There should have been {guards} guards, and there was not one."),
            V("कैमरे भी उस तरफ़ के बंद पड़े थे।",
              "Camera bhi us taraf ke band pade the.",
              "The cameras on that side were out of order too."),
        ),
        OPT(
            V("{locality} में पिछले महीने भी एक चोरी हुई थी।",
              "{locality} mein pichhle mahine bhi ek chori hui thi.",
              "There was another theft in {locality} last month."),
            V("तब भी यही कहा गया था कि कैमरे ठीक करवाए जाएँगे।",
              "Tab bhi yahi kaha gaya tha ki camera theek karvaae jaayenge.",
              "Then too we were told the cameras would be repaired."),
        ),
        L(
            V("गाड़ी तय जगह पर ही खड़ी थी, कहीं बाहर नहीं।",
              "Gaadi tay jagah par hi khadi thi, kahin baahar nahin.",
              "The vehicle was parked in its proper place, not outside."),
            V("न ताला खुला था, न कोई लापरवाही हुई।",
              "Na taala khula tha, na koi laaparvaahi hui.",
              "The lock was not open, and there was no carelessness."),
        ),
        OPT(
            V("{company} से ही गार्ड आते हैं, यह मुझे पता है।",
              "{company} se hi guard aate hain, yah mujhe pata hai.",
              "The guards come from {company}, as I know."),
            V("उनकी हाज़िरी का रजिस्टर देखा जा सकता है।",
              "Unki haazri ka register dekha ja sakta hai.",
              "Their attendance register can be looked at."),
        ),
        OPT(
            V("थाने में रिपोर्ट भी दर्ज करवा {g_chuka} हूँ।",
              "Thaane mein report bhi darj karva {g_chuka} hoon.",
              "I have registered a report at the police station as well."),
            V("उन्होंने कैमरे की रिकॉर्डिंग माँगी है।",
              "Unhone camera ki recording maangi hai.",
              "They have asked for the camera recording."),
        ),
        OPT(
            V("{value} की भरपाई नहीं माँग {g_raha}, पर इंतज़ाम ठीक हो।",
              "{value} ki bharpaai nahin maang {g_raha}, par intazaam theek ho.",
              "I am not asking for {value} to be made good, but the arrangement should be right."),
            V("आगे किसी और के साथ ऐसा न हो।",
              "Aage kisi aur ke saath aisa na ho.",
              "It should not happen to somebody else next."),
        ),
        L(
            V("अगर {days} दिन में कैमरे ठीक नहीं हुए, तो हम {maint} रोक देंगे।",
              "Agar {days} din mein camera theek nahin hue, to hum {maint} rok denge.",
              "If the cameras are not fixed within {days} days, we will hold back the {maint}."),
            V("अगर {guards} गार्ड रात में रहने लगें, तो चिंता कम हो जाएगी।",
              "Agar {guards} guard raat mein rehne lagen, to chinta kam ho jaayegi.",
              "If {guards} guards start staying at night, the worry will ease."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {ref}."),
            V("बैठक की तारीख़ तय हो तो {phone} पर बता दीजिए।",
              "Baithak ki taareekh tay ho to {phone} par bata dijiye.",
              "If a date for a meeting is fixed, tell me on {phone}."),
        ),
    ])


def b_rentagree(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), owner=S.person(rng),
        locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        rent=rupees(rng.choice([10000, 15000, 21000, 30000])),
        deposit=rupees(rng.choice([30000, 45000, 63000])),
        fee=rupees(rng.choice([800, 1500, 2500])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.choice([11, 24, 36])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_rentagree = Scenario(
    "rent_agreement", "Getting a rent agreement drawn up and registered",
    ["amounts", "names", "places", "numbers", "negation", "condition"],
    b_rentagree,
    [
        L(
            V("{greet}, {name} {g_bol}, किरायानामा बनवाना है।",
              "{greet}, {name} {g_bol}, kiraayanaama banvaana hai.",
              "{greet}, this is {name}; I need a rent agreement drawn up."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {apartment} में मकान लिया है।",
              "{greet}, main {name} {g_bol} {locality} se, {apartment} mein makaan liya hai.",
              "{greet}, this is {name} from {locality}; I have taken a house in {apartment}."),
            V("{d1} से रहना शुरू करना है, काग़ज़ चाहिए।",
              "{d1} se rehna shuru karna hai, kaagaz chaahiye.",
              "I am to move in from {d1} and need the papers."),
            V("{name} {g_bol}, मकान मालिक {owner} हैं।",
              "{name} {g_bol}, makaan maalik {owner} hain.",
              "This is {name}; the landlord is {owner}."),
        ),
        L(
            V("किराया {rent} महीना तय हुआ है, {months} महीने के लिए।",
              "Kiraaya {rent} maheena tay hua hai, {months} mahine ke liye.",
              "The rent is settled at {rent} a month, for {months} months."),
            V("{deposit} जमानत देनी है, यही बात हुई है।",
              "{deposit} zamaanat deni hai, yahi baat hui hai.",
              "{deposit} is to be given as security; that is what was agreed."),
        ),
        L(
            V("{owner} और मैं, दोनों {d2} को आ सकते हैं।",
              "{owner} aur main, donon {d2} ko aa sakte hain.",
              "{owner} and I can both come on {d2}."),
            V("बनवाने का {fee} कितना लगेगा, यह भी बता दीजिए।",
              "Banvaane ka {fee} kitna lagega, yah bhi bata dijiye.",
              "Do tell me what the {fee} for drawing it up will be."),
        ),
        OPT(
            V("पंजीकरण भी करवाना है, वह अलग से होगा क्या?",
              "Panjeekaran bhi karvaana hai, wah alag se hoga kya?",
              "Registration is also needed; will that be separate?"),
            V("बैंक में पता बदलवाने के लिए यही काग़ज़ चाहिए।",
              "Bank mein pata badalvaane ke liye yahi kaagaz chaahiye.",
              "This is the paper needed to change the address at the bank."),
        ),
        L(
            V("न कोई विवाद है, न कोई शर्त अटकी है।",
              "Na koi vivaad hai, na koi shart atki hai.",
              "There is no dispute and no condition stuck."),
            V("{owner} से सब बात पहले ही तय हो चुकी है।",
              "{owner} se sab baat pehle hi tay ho chuki hai.",
              "Everything has already been settled with {owner}."),
        ),
        OPT(
            V("मकान का बिजली बिल और कर की रसीद, दोनों उनके पास हैं।",
              "Makaan ka bijli bill aur kar ki raseed, donon unke paas hain.",
              "The electricity bill and tax receipt for the house are both with him."),
            V("जो काग़ज़ चाहिए, वे ले आएँगे।",
              "Jo kaagaz chaahiye, we le aayenge.",
              "Whatever papers are needed, he will bring."),
        ),
        OPT(
            V("{city} में इसके लिए कितना समय लगता है?",
              "{city} mein iske liye kitna samay lagta hai?",
              "How long does this take in {city}?"),
            V("{d1} से पहले हो जाए, तो बहुत अच्छा रहेगा।",
              "{d1} se pehle ho jaaye, to bahut achchha rahega.",
              "If it can be done before {d1}, that would be very good."),
        ),
        OPT(
            V("गवाह मैं अपने ले आ {g_jaunga}, अगर ज़रूरत हो।",
              "Gawaah main apne le aa {g_jaunga}, agar zaroorat ho.",
              "I will bring my own witnesses, if they are needed."),
            V("दोनों का आधार और फ़ोटो भी साथ रहेंगे।",
              "Donon ka aadhaar aur photo bhi saath rahenge.",
              "Both our Aadhaar cards and photographs will be along too."),
        ),
        L(
            V("अगर {days} दिन में काग़ज़ नहीं बने, तो {d1} से रहना मुश्किल होगा।",
              "Agar {days} din mein kaagaz nahin bane, to {d1} se rehna mushkil hoga.",
              "If the papers are not made within {days} days, moving in from {d1} will be hard."),
            V("अगर {fee} में सब हो जाए, तो मैं {d2} को आ {g_jaunga}।",
              "Agar {fee} mein sab ho jaaye, to main {d2} ko aa {g_jaunga}.",
              "If everything is covered within {fee}, I will come on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कौन-कौन से काग़ज़ चाहिए।",
              "Kripya {phone} par bata dijiye ki kaun-kaun se kaagaz chaahiye.",
              "Please tell me on {phone} which papers are needed."),
            V("समय तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Samay tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once a time is fixed, let me know on {phone}."),
        ),
    ])


def b_boundary(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        neighbour=S.person(rng),
        feet=small(rng.choice([3, 5, 8, 12])),
        area=small(rng.choice([90, 120, 200, 300])),
        fee=rupees(rng.choice([1500, 2500, 4000])),
        khasra=S.numeric_code(rng, 7, [3, 4], style=st),
        app=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 12)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_boundary = Scenario(
    "plot_boundary", "Asking for a plot to be measured after a boundary dispute",
    ["places", "numbers", "amounts", "digits", "negation", "condition"],
    b_boundary,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, ज़मीन की पैमाइश करवानी है।",
              "{greet}, {name} {g_bol} {village} se, zameen ki paimaaish karvaani hai.",
              "{greet}, this is {name} from {village}; I need land measured."),
            V("{greet}, मैं {name} {g_bol}, खसरा {khasra} मेरा है।",
              "{greet}, main {name} {g_bol}, khasra {khasra} mera hai.",
              "{greet}, this is {name}; khasra {khasra} is mine."),
            V("{neighbour} ने {feet} फ़ुट दीवार आगे बढ़ा दी है।",
              "{neighbour} ne {feet} foot deewaar aage badha di hai.",
              "{neighbour} has moved the wall forward by {feet} feet."),
            V("{name} {g_bol}, {d1} को आवेदन {app} दे {g_chuka} हूँ।",
              "{name} {g_bol}, {d1} ko aavedan {app} de {g_chuka} hoon.",
              "This is {name}; I gave application {app} on {d1}."),
        ),
        L(
            V("खसरा संख्या {khasra} है और आवेदन {app} पर दर्ज है।",
              "Khasra sankhya {khasra} hai aur aavedan {app} par darj hai.",
              "The khasra number is {khasra} and it is recorded under {app}."),
            V("{fee} शुल्क भी जमा कर {g_chuka} हूँ, रसीद मेरे पास है।",
              "{fee} shulk bhi jama kar {g_chuka} hoon, raseed mere paas hai.",
              "I have paid the {fee} as well, and I have the receipt."),
        ),
        L(
            V("मेरी ज़मीन {area} वर्ग गज़ की है, काग़ज़ में यही लिखा है।",
              "Meri zameen {area} varg gaz ki hai, kaagaz mein yahi likha hai.",
              "My land is {area} square yards; that is what the papers say."),
            V("अब नापने पर कम निकल रही है, {feet} फ़ुट का फ़र्क़ है।",
              "Ab naapne par kam nikal rahi hai, {feet} foot ka fark hai.",
              "On measuring it now comes out less, by {feet} feet."),
        ),
        OPT(
            V("{months} महीने से यही चल रहा है, कोई नहीं आया।",
              "{months} mahine se yahi chal raha hai, koi nahin aaya.",
              "This has gone on for {months} months and nobody has come."),
            V("{d2} को मकान बनाना शुरू करना है।",
              "{d2} ko makaan banaana shuru karna hai.",
              "Construction is to start on {d2}."),
        ),
        L(
            V("{neighbour} से हमारा कोई पुराना झगड़ा नहीं है।",
              "{neighbour} se hamaara koi puraana jhagda nahin hai.",
              "We have no old quarrel with {neighbour}."),
            V("न किसी ने कुछ तोड़ा, न कोई बदतमीज़ी हुई।",
              "Na kisi ne kuch toda, na koi badtameezi hui.",
              "Nobody broke anything and there was no rudeness."),
        ),
        OPT(
            V("पटवारी एक बार आकर नाप दें, तो झगड़ा ही ख़त्म हो जाए।",
              "Patwaari ek baar aakar naap den, to jhagda hi khatm ho jaaye.",
              "If the patwari comes once and measures, the dispute will end."),
            V("दोनों तरफ़ के काग़ज़ मौजूद हैं।",
              "Donon taraf ke kaagaz maujood hain.",
              "The papers for both sides are available."),
        ),
        OPT(
            V("{city} के दफ़्तर में दो बार जा {g_chuka} हूँ।",
              "{city} ke daftar mein do baar ja {g_chuka} hoon.",
              "I have been to the office in {city} twice."),
            V("हर बार कहा जाता है कि अमीन का समय नहीं है।",
              "Har baar kaha jaata hai ki ameen ka samay nahin hai.",
              "Every time I am told the surveyor has no time."),
        ),
        OPT(
            V("अगर {fee} और लगे, तो भी मैं देने को तैयार हूँ।",
              "Agar {fee} aur lage, to bhi main dene ko taiyaar hoon.",
              "Even if {fee} more is payable, I am willing to pay."),
            V("मज़दूर और डोरी मैं अपने इंतज़ाम कर {g_dunga}।",
              "Mazdoor aur dori main apne intazaam kar {g_dunga}.",
              "I will arrange the labourers and the measuring line myself."),
        ),
        L(
            V("अगर {days} दिन में पैमाइश नहीं हुई, तो निर्माण रुक जाएगा।",
              "Agar {days} din mein paimaaish nahin hui, to nirmaan ruk jaayega.",
              "If the measurement is not done within {days} days, construction will be held up."),
            V("अगर नाप हो जाए, तो {area} गज़ साफ़ हो जाएगा।",
              "Agar naap ho jaaye, to {area} gaz saaf ho jaayega.",
              "If the measurement is taken, the {area} yards will be clear."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {app} par kab aayenge.",
              "Please tell me on {phone} when you will come for {app}."),
            V("तारीख़ तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Taareekh tay hote hi {phone} par khabar kar dijiye.",
              "As soon as a date is fixed, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_lift, sc_security, sc_rentagree, sc_boundary]
