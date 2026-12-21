# Health, fourth set: physiotherapy, maternity, dental implants, vaccination cards.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_physio(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), locality=S.pick(rng, E.LOCALITY),
        relation=S.pick(rng, E.RELATION_M),
        per=rupees(rng.choice([500, 700, 900, 1200])),
        package=rupees(rng.choice([6000, 9000, 14000])),
        sessions=small(rng.choice([10, 12, 15, 20])),
        done=small(rng.choice([3, 4, 6])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([3, 5, 7])), **g)


sc_physio = Scenario(
    "home_physio", "A paid physiotherapy package whose visits stopped",
    ["amounts", "numbers", "times", "digits", "negation", "condition"],
    b_physio,
    [
        L(
            V("{greet}, {name} {g_bol}, फ़िज़ियो की विज़िट बंद हो गई हैं।",
              "{greet}, {name} {g_bol}, physio ki visit band ho gayi hain.",
              "{greet}, this is {name}; the physiotherapy visits have stopped."),
            V("{greet}, मैं {name} {g_bol} {locality} से, पर्ची {ref} है।",
              "{greet}, main {name} {g_bol} {locality} se, parchi {ref} hai.",
              "{greet}, this is {name} from {locality}; the slip is {ref}."),
            V("{d1} को {package} का पैकेज लिया था।",
              "{d1} ko {package} ka package liya tha.",
              "On {d1} I took a package of {package}."),
            V("{name} {g_bol}, {sessions} में से सिर्फ़ {done} हुई हैं।",
              "{name} {g_bol}, {sessions} mein se sirf {done} hui hain.",
              "This is {name}; of {sessions} sessions only {done} have happened."),
        ),
        L(
            V("पर्ची संख्या {ref} है और {package} पूरे दे {g_chuka} हूँ।",
              "Parchi sankhya {ref} hai aur {package} poore de {g_chuka} hoon.",
              "The slip number is {ref} and I have paid the full {package}."),
            V("एक विज़िट {per} की पड़ती है, कुल {sessions} तय थीं।",
              "Ek visit {per} ki padti hai, kul {sessions} tay theen.",
              "Each visit works out to {per}, and {sessions} were agreed."),
        ),
        L(
            V("मेरे {relation} का घुटना ठीक नहीं हुआ है अब तक।",
              "Mere {relation} ka ghutna theek nahin hua hai ab tak.",
              "My {relation}'s knee has still not got better."),
            V("बीच में विज़िट रुक जाने से फ़ायदा ही नहीं हुआ।",
              "Beech mein visit ruk jaane se faayda hi nahin hua.",
              "With the visits stopping midway, there has been no benefit at all."),
        ),
        OPT(
            V("{hospital} के डॉक्टर ने {sessions} विज़िट लिखी थीं।",
              "{hospital} ke doctor ne {sessions} visit likhi theen.",
              "The doctor at {hospital} prescribed {sessions} visits."),
            V("{d2} को दोबारा दिखाना है, तब तक पूरी होनी चाहिए।",
              "{d2} ko dobaara dikhaana hai, tab tak poori honi chaahiye.",
              "We see the doctor again on {d2}, and they should be complete by then."),
        ),
        L(
            V("मैंने न कोई विज़िट रद्द की, न समय बदलवाया।",
              "Maine na koi visit radd ki, na samay badalvaaya.",
              "I did not cancel a visit, nor have a time changed."),
            V("{time} का समय तय था, हम हमेशा तैयार रहते था।",
              "{time} ka samay tay tha, hum hamesha taiyaar rehte the.",
              "The time of {time} was fixed, and we were always ready."),
        ),
        OPT(
            V("कई दिन तो कोई बताए बिना ही नहीं आया।",
              "Kai din to koi bataaye bina hi nahin aaya.",
              "On several days nobody came without even informing us."),
            V("फ़ोन करने पर कहा जाता है कि स्टाफ़ कम है।",
              "Phone karne par kaha jaata hai ki staff kam hai.",
              "When I ring, I am told they are short of staff."),
        ),
        OPT(
            V("{package} वापस नहीं चाहिए, बस बाक़ी विज़िट हो जाएँ।",
              "{package} waapas nahin chaahiye, bas baaki visit ho jaayen.",
              "I do not want {package} back; the remaining visits just need to happen."),
            V("अगर दूसरा आदमी भेजना हो, तो भी चलेगा।",
              "Agar doosra aadmi bhejna ho, to bhi chalega.",
              "If another person has to be sent, that is fine too."),
        ),
        OPT(
            V("{locality} में आपके लोग रोज़ आते हैं, यह मुझे पता है।",
              "{locality} mein aapke log roz aate hain, yah mujhe pata hai.",
              "I know your people come to {locality} every day."),
            V("फिर हमारे यहाँ क्यों नहीं, यह समझ नहीं आता।",
              "Phir hamaare yahaan kyon nahin, yah samajh nahin aata.",
              "Why not to us, then, I do not understand."),
        ),
        L(
            V("अगर {days} दिन में विज़िट शुरू नहीं हुईं, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein visit shuru nahin hui, to main shikaayat kar {g_dunga}.",
              "If the visits do not resume within {days} days, I will complain."),
            V("अगर {sessions} पूरी हो जाएँ, तो कोई शिकायत नहीं रहेगी।",
              "Agar {sessions} poori ho jaayen, to koi shikaayat nahin rahegi.",
              "If all {sessions} are completed, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("आदमी भेजने से पहले {phone} पर समय बता दीजिए।",
              "Aadmi bhejne se pehle {phone} par samay bata dijiye.",
              "Before sending somebody, tell me the time on {phone}."),
        ),
    ])


def b_maternity(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 60)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), insurer=S.pick(rng, E.INSURER),
        city=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_F),
        package=S.lakh_amount(rng, 1, 4)[0],
        advance=rupees(rng.choice([15000, 25000, 40000])),
        extra=rupees(rng.choice([8000, 14000, 22000])),
        uhid=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days_stay=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_maternity = Scenario(
    "maternity_package", "A maternity package billed above what was quoted",
    ["organisations", "amounts", "numbers", "digits", "negation", "self-correction"],
    b_maternity,
    [
        L(
            V("{greet}, {name} {g_bol}, प्रसव के पैकेज की बात करनी है।",
              "{greet}, {name} {g_bol}, prasav ke package ki baat karni hai.",
              "{greet}, this is {name}; I need to talk about a maternity package."),
            V("{greet}, मैं {name} {g_bol} {city} से, यूएचआईडी {uhid} है।",
              "{greet}, main {name} {g_bol} {city} se, UHID {uhid} hai.",
              "{greet}, this is {name} from {city}; the UHID is {uhid}."),
            V("{d1} को भर्ती हुआ था, {package} का पैकेज बताया गया था।",
              "{d1} ko bharti hua tha, {package} ka package bataaya gaya tha.",
              "Admission was on {d1}, and a package of {package} was quoted."),
            V("{name} {g_bol}, अब बिल उससे कहीं ज़्यादा बना है।",
              "{name} {g_bol}, ab bill usse kahin zyaada bana hai.",
              "This is {name}; now the bill has come far above that."),
        ),
        L(
            V("यूएचआईडी {uhid} है और {package} का पैकेज लिया था।",
              "UHID {uhid} hai aur {package} ka package liya tha.",
              "The UHID is {uhid} and a package of {package} was taken."),
            V("{advance} पहले ही जमा करवा {g_chuka} हूँ।",
              "{advance} pehle hi jama karva {g_chuka} hoon.",
              "I had already deposited {advance}."),
        ),
        L(
            V("अब {extra} और माँगे जा रहे हैं, कारण साफ़ नहीं है।",
              "Ab {extra} aur maange ja rahe hain, kaaran saaf nahin hai.",
              "Now {extra} more is being demanded, and the reason is not clear."),
            V("{extra} कहा था, नहीं, सॉरी, उससे भी कुछ ज़्यादा है।",
              "{extra} kaha tha, nahin, sorry, usse bhi kuch zyaada hai.",
              "{extra} was said — no, sorry, it is somewhat more than that."),
        ),
        OPT(
            V("मेरी {relation} और बच्चा, दोनों ठीक हैं।",
              "Meri {relation} aur bachcha, donon theek hain.",
              "My {relation} and the baby are both well."),
            V("{days_stay} दिन ही रुकना था, उतना ही रुके।",
              "{days_stay} din hi rukna tha, utna hi ruke.",
              "The stay was to be {days_stay} days, and that is all it was."),
        ),
        L(
            V("पैकेज में सब कुछ शामिल बताया गया था।",
              "Package mein sab kuch shaamil bataaya gaya tha.",
              "The package was said to include everything."),
            V("न कोई ऑपरेशन हुआ, न कोई अलग इलाज करना पड़ा।",
              "Na koi operation hua, na koi alag ilaaj karna pada.",
              "There was no operation, and no separate treatment was needed."),
        ),
        OPT(
            V("{insurer} को दावा भेजा था, वह भी अटका हुआ है।",
              "{insurer} ko daava bheja tha, wah bhi atka hua hai.",
              "A claim was sent to {insurer}, and that is stuck as well."),
            V("बिना साफ़ बिल के वे मंज़ूरी नहीं देंगे।",
              "Bina saaf bill ke we manzoori nahin denge.",
              "Without a clear bill they will not approve it."),
        ),
        OPT(
            V("{hospital} में भर्ती से पहले काग़ज़ पर लिखवाया था।",
              "{hospital} mein bharti se pehle kaagaz par likhvaaya tha.",
              "Before admission at {hospital} I had it put in writing."),
            V("वह काग़ज़ अब भी मेरे पास है, दिखा {g_sakta}।",
              "Wah kaagaz ab bhi mere paas hai, dikha {g_sakta}.",
              "I still have that paper and can show it."),
        ),
        OPT(
            V("अगर {extra} जायज़ है, तो ब्योरा दिखा दीजिए।",
              "Agar {extra} jaayaz hai, to byora dikha dijiye.",
              "If {extra} is legitimate, show me the breakdown."),
            V("दिख जाए तो मैं उसी दिन भर {g_dunga}।",
              "Dikh jaaye to main usi din bhar {g_dunga}.",
              "If it is shown, I will pay it that very day."),
        ),
        L(
            V("अगर {days} दिन में हिसाब साफ़ नहीं हुआ, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein hisaab saaf nahin hua, to main shikaayat kar {g_dunga}.",
              "If the account is not cleared within {days} days, I will complain."),
            V("अगर {package} पर ही बिल बने, तो {d2} को निपटा {g_dunga}।",
              "Agar {package} par hi bill bane, to {d2} ko nipta {g_dunga}.",
              "If the bill is made at {package}, I will settle it on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {uhid} पर क्या हिसाब बना।",
              "Kripya {phone} par bata dijiye ki {uhid} par kya hisaab bana.",
              "Please tell me on {phone} what account has been worked out on {uhid}."),
            V("ब्योरा तैयार हो तो {phone} पर भिजवा दीजिए।",
              "Byora taiyaar ho to {phone} par bhijva dijiye.",
              "If the breakdown is ready, send it to {phone}."),
        ),
    ])


def b_implant(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        quote=rupees(rng.choice([28000, 42000, 60000, 85000])),
        paid=rupees(rng.choice([12000, 20000, 35000])),
        sittings=small(rng.choice([3, 4, 5])),
        done=small(rng.choice([1, 2])),
        uhid=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 10)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_implant = Scenario(
    "dental_implant", "A dental treatment left half done after part payment",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_implant,
    [
        L(
            V("{greet}, {name} {g_bol}, दाँत का इलाज अधूरा पड़ा है।",
              "{greet}, {name} {g_bol}, daant ka ilaaj adhoora pada hai.",
              "{greet}, this is {name}; a dental treatment is lying half done."),
            V("{greet}, मैं {name} {g_bol} {city} से, यूएचआईडी {uhid} है।",
              "{greet}, main {name} {g_bol} {city} se, UHID {uhid} hai.",
              "{greet}, this is {name} from {city}; the UHID is {uhid}."),
            V("{d1} को शुरू हुआ था, {months} महीने हो गए।",
              "{d1} ko shuru hua tha, {months} mahine ho gaye.",
              "It began on {d1}, and {months} months have passed."),
            V("{name} {g_bol}, {sittings} में से सिर्फ़ {done} हुई हैं।",
              "{name} {g_bol}, {sittings} mein se sirf {done} hui hain.",
              "This is {name}; of {sittings} sittings only {done} have happened."),
        ),
        L(
            V("यूएचआईडी {uhid} है और कुल {quote} तय हुआ था।",
              "UHID {uhid} hai aur kul {quote} tay hua tha.",
              "The UHID is {uhid} and the total settled was {quote}."),
            V("{paid} मैं पहले ही दे {g_chuka} हूँ, रसीद मेरे पास है।",
              "{paid} main pehle hi de {g_chuka} hoon, raseed mere paas hai.",
              "I have already paid {paid}, and I have the receipt."),
        ),
        L(
            V("बीच में छोड़ देने से खाना खाना मुश्किल हो गया है।",
              "Beech mein chhod dene se khaana khaana mushkil ho gaya hai.",
              "With it left halfway, eating has become difficult."),
            V("हर बार नई तारीख़ दी जाती है, काम आगे नहीं बढ़ता।",
              "Har baar nayi taareekh di jaati hai, kaam aage nahin badhta.",
              "A new date is given every time, and the work does not move."),
        ),
        OPT(
            V("{hospital} में डॉक्टर बदल गए हैं, यह बताया गया था।",
              "{hospital} mein doctor badal gaye hain, yah bataaya gaya tha.",
              "I was told the doctor at {hospital} has changed."),
            V("नए डॉक्टर पूरा इलाज दोबारा शुरू करने को कह रहे हैं।",
              "Naye doctor poora ilaaj dobaara shuru karne ko keh rahe hain.",
              "The new doctor wants to start the whole treatment again."),
        ),
        L(
            V("मैंने न कोई बैठक छोड़ी, न समय बदलवाया।",
              "Maine na koi baithak chhodi, na samay badalvaaya.",
              "I did not miss a sitting, nor have a time changed."),
            V("{uhid} पर सब कुछ दर्ज है, देख लीजिए।",
              "{uhid} par sab kuch darj hai, dekh lijiye.",
              "Everything is recorded on {uhid}; please look."),
        ),
        OPT(
            V("दोबारा शुरू करने पर {quote} फिर से लगेगा क्या?",
              "Dobaara shuru karne par {quote} phir se lagega kya?",
              "If it is started again, will {quote} be charged afresh?"),
            V("{paid} का क्या होगा, यह भी बता दीजिए।",
              "{paid} ka kya hoga, yah bhi bata dijiye.",
              "Do tell me what will happen to {paid} as well."),
        ),
        OPT(
            V("{d2} को घर में एक कार्यक्रम है, उससे पहले पूरा हो जाए।",
              "{d2} ko ghar mein ek kaaryakram hai, usse pehle poora ho jaaye.",
              "There is a function at home on {d2}; let it be finished before that."),
            V("ऐसे अधूरे दाँत के साथ जाना अच्छा नहीं लगता।",
              "Aise adhoore daant ke saath jaana achchha nahin lagta.",
              "Going like this with the work half done does not feel right."),
        ),
        OPT(
            V("अगर {city} में किसी और डॉक्टर से करवाना हो, तो बता दीजिए।",
              "Agar {city} mein kisi aur doctor se karvaana ho, to bata dijiye.",
              "If it has to be done by another doctor in {city}, tell me."),
            V("पर काग़ज़ और {paid} का हिसाब साफ़ होना चाहिए।",
              "Par kaagaz aur {paid} ka hisaab saaf hona chaahiye.",
              "But the papers and the account for {paid} must be clear."),
        ),
        L(
            V("अगर {days} दिन में बैठक नहीं मिली, तो मैं कहीं और करवा {g_lunga}।",
              "Agar {days} din mein baithak nahin mili, to main kahin aur karva {g_lunga}.",
              "If I do not get a sitting within {days} days, I will have it done elsewhere."),
            V("अगर {sittings} पूरी हो जाएँ, तो मैं बाक़ी पैसा दे {g_dunga}।",
              "Agar {sittings} poori ho jaayen, to main baaki paisa de {g_dunga}.",
              "If all {sittings} are completed, I will pay the rest."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {uhid} पर अगली तारीख़ कब है।",
              "Kripya {phone} par bata dijiye ki {uhid} par agli taareekh kab hai.",
              "Please tell me on {phone} when the next date on {uhid} is."),
            V("तारीख़ तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Taareekh tay hote hi {phone} par khabar kar dijiye.",
              "As soon as a date is fixed, let me know on {phone}."),
        ),
    ])


def b_vaccard(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), school=S.pick(rng, E.SCHOOL),
        city=S.pick(rng, E.CITY), child=S.person(rng),
        fee=rupees(rng.choice([100, 200, 400])),
        uhid=S.numeric_code(rng, 8, [4, 4], style=st),
        doses=small(rng.choice([3, 4, 5])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_vaccard = Scenario(
    "vaccination_record", "A child's vaccination card with doses missing from it",
    ["organisations", "numbers", "amounts", "digits", "negation", "condition"],
    b_vaccard,
    [
        L(
            V("{greet}, {name} {g_bol}, टीकाकरण कार्ड में एंट्री नहीं चढ़ी।",
              "{greet}, {name} {g_bol}, teekaakaran card mein entry nahin chadhi.",
              "{greet}, this is {name}; entries are missing from a vaccination card."),
            V("{greet}, मैं {name} {g_bol} {city} से, यूएचआईडी {uhid} है।",
              "{greet}, main {name} {g_bol} {city} se, UHID {uhid} hai.",
              "{greet}, this is {name} from {city}; the UHID is {uhid}."),
            V("{child} के {doses} टीके लग चुके हैं, कार्ड पर कम दिख रहे हैं।",
              "{child} ke {doses} teeke lag chuke hain, card par kam dikh rahe hain.",
              "{child} has had {doses} doses, and fewer show on the card."),
            V("{name} {g_bol}, {school} में दाख़िले के लिए यही माँगा जा रहा है।",
              "{name} {g_bol}, {school} mein daakhile ke liye yahi maanga ja raha hai.",
              "This is {name}; this is what is being asked for admission at {school}."),
        ),
        L(
            V("यूएचआईडी {uhid} है और सारे टीके {hospital} में लगे थे।",
              "UHID {uhid} hai aur saare teeke {hospital} mein lage the.",
              "The UHID is {uhid} and all the doses were given at {hospital}."),
            V("{d1} को आख़िरी टीका लगा था, पर्ची भी मिली थी।",
              "{d1} ko aakhiri teeka laga tha, parchi bhi mili thi.",
              "The last dose was on {d1}, and a slip was given."),
        ),
        L(
            V("{doses} में से दो ही कार्ड पर चढ़े हैं, बाक़ी नहीं।",
              "{doses} mein se do hi card par chadhe hain, baaki nahin.",
              "Only two of the {doses} appear on the card; the rest do not."),
            V("पर्चियाँ मेरे पास हैं, सब दिखा {g_sakta}।",
              "Parchiyaan mere paas hain, sab dikha {g_sakta}.",
              "I have the slips and can show all of them."),
        ),
        OPT(
            V("{school} में {d2} तक काग़ज़ जमा करने हैं।",
              "{school} mein {d2} tak kaagaz jama karne hain.",
              "The papers have to be submitted at {school} by {d2}."),
            V("उसके बाद सीट किसी और को चली जाएगी।",
              "Uske baad seat kisi aur ko chali jaayegi.",
              "After that the seat will go to somebody else."),
        ),
        L(
            V("{child} का एक भी टीका छूटा नहीं है।",
              "{child} ka ek bhi teeka chhoota nahin hai.",
              "{child} has not missed a single dose."),
            V("न कभी तारीख़ टाली, न कोई टीका बाहर से लगवाया।",
              "Na kabhi taareekh taali, na koi teeka baahar se lagvaaya.",
              "No date was ever put off, and no dose was given outside."),
        ),
        OPT(
            V("{hospital} के रिकॉर्ड में सब दर्ज होगा, देख लीजिए।",
              "{hospital} ke record mein sab darj hoga, dekh lijiye.",
              "It will all be recorded in {hospital}'s register; please look."),
            V("{weeks} हफ़्ते से इसी के लिए चक्कर लगा {g_raha} हूँ।",
              "{weeks} hafte se isi ke liye chakkar laga {g_raha} hoon.",
              "I have been going round for this for {weeks} weeks."),
        ),
        OPT(
            V("{fee} और लगे तो भी ठीक है, कार्ड सही हो जाए।",
              "{fee} aur lage to bhi theek hai, card sahi ho jaaye.",
              "Even if {fee} more is payable that is fine, so long as the card is right."),
            V("नया कार्ड बना दीजिए, पुराना मैं जमा कर {g_dunga}।",
              "Naya card bana dijiye, puraana main jama kar {g_dunga}.",
              "Make a new card, and I will hand in the old one."),
        ),
        OPT(
            V("ऑनलाइन भी देखा, वहाँ भी वही दिख रहा है।",
              "Online bhi dekha, wahaan bhi wahi dikh raha hai.",
              "I looked online too, and it shows the same there."),
            V("कहीं न कहीं एंट्री छूट गई है, यही लगता है।",
              "Kahin na kahin entry chhoot gayi hai, yahi lagta hai.",
              "An entry has been missed somewhere, it seems."),
        ),
        L(
            V("अगर {days} दिन में कार्ड ठीक नहीं हुआ, तो दाख़िला छूट जाएगा।",
              "Agar {days} din mein card theek nahin hua, to daakhila chhoot jaayega.",
              "If the card is not corrected within {days} days, the admission will be lost."),
            V("अगर {d2} से पहले बन जाए, तो काम हो जाएगा।",
              "Agar {d2} se pehle ban jaaye, to kaam ho jaayega.",
              "If it is made before {d2}, it will work out."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {uhid} पर कब ठीक होगा।",
              "Kripya {phone} par bata dijiye ki {uhid} par kab theek hoga.",
              "Please tell me on {phone} when it will be corrected on {uhid}."),
            V("सुधार होते ही {phone} पर ख़बर कर दीजिए।",
              "Sudhaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is corrected, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_physio, sc_maternity, sc_implant, sc_vaccard]
