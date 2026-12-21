# Health, third set: surgery dates, pre-authorisation, second opinions, records.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_surgery(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 35)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        relation=S.pick(rng, E.RELATION_M), medicine=S.pick(rng, E.MEDICINE),
        cost=S.lakh_amount(rng, 1, 6)[0],
        advance=rupees(rng.choice([20000, 35000, 50000])),
        uhid=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "subah"),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_surgery = Scenario(
    "surgery_date", "A surgery date that keeps being pushed back",
    ["organisations", "times", "amounts", "digits", "negation", "condition"],
    b_surgery,
    [
        L(
            V("{greet}, {name} {g_bol}, ऑपरेशन की तारीख़ को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, operation ki taareekh ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a surgery date."),
            V("{greet}, मैं {name} {g_bol} {city} से, यूएचआईडी {uhid} है।",
              "{greet}, main {name} {g_bol} {city} se, UHID {uhid} hai.",
              "{greet}, this is {name} from {city}; the UHID is {uhid}."),
            V("{d1} को ऑपरेशन तय हुआ था, फिर टाल दिया गया।",
              "{d1} ko operation tay hua tha, phir taal diya gaya.",
              "The surgery was fixed for {d1} and then put off."),
            V("{name} {g_bol}, मेरे {relation} को दर्द बढ़ता जा रहा है।",
              "{name} {g_bol}, mere {relation} ko dard badhta ja raha hai.",
              "This is {name}; my {relation}'s pain keeps getting worse."),
        ),
        L(
            V("यूएचआईडी {uhid} है और {hospital} में भर्ती होना है।",
              "UHID {uhid} hai aur {hospital} mein bharti hona hai.",
              "The UHID is {uhid} and the admission is to be at {hospital}."),
            V("{advance} जमा भी करवा {g_chuka} हूँ, रसीद मेरे पास है।",
              "{advance} jama bhi karva {g_chuka} hoon, raseed mere paas hai.",
              "I have also deposited {advance}, and I have the receipt."),
        ),
        L(
            V("{weeks} हफ़्ते से तारीख़ आगे खिसकती जा रही है।",
              "{weeks} hafte se taareekh aage khiskti ja rahi hai.",
              "For {weeks} weeks the date has kept moving further off."),
            V("हर बार कहा जाता है कि डॉक्टर साहब व्यस्त हैं।",
              "Har baar kaha jaata hai ki doctor saahab vyast hain.",
              "Every time I am told the doctor is busy."),
        ),
        OPT(
            V("{medicine} से दर्द कुछ कम रहता है, पर हल नहीं है।",
              "{medicine} se dard kuch kam rehta hai, par hal nahin hai.",
              "{medicine} keeps the pain down somewhat, but it is no solution."),
            V("{d2} तक और इंतज़ार करना ठीक नहीं लगता।",
              "{d2} tak aur intazaar karna theek nahin lagta.",
              "Waiting further until {d2} does not seem right."),
        ),
        L(
            V("सारी जाँचें करवा {g_chuka} हूँ, कोई रिपोर्ट बाक़ी नहीं है।",
              "Saari jaanchen karva {g_chuka} hoon, koi report baaki nahin hai.",
              "I have had all the tests done; no report is pending."),
            V("न कोई काग़ज़ कम है, न {advance} में कोई कमी है।",
              "Na koi kaagaz kam hai, na {advance} mein koi kami hai.",
              "No paper is missing, and nothing is short in {advance}."),
        ),
        OPT(
            V("{time} को भर्ती होने को कहा गया था, हम पहुँच भी गए था।",
              "{time} ko bharti hone ko kaha gaya tha, hum pahunch bhi gaye the.",
              "We were told to be admitted at {time}, and we did get there."),
            V("वहाँ पहुँचकर पता चला कि तारीख़ बदल गई है।",
              "Wahaan pahunchkar pata chala ki taareekh badal gayi hai.",
              "On reaching there we learned the date had changed."),
        ),
        OPT(
            V("घर से {hospital} तक आना-जाना भी आसान नहीं है।",
              "Ghar se {hospital} tak aana-jaana bhi aasaan nahin hai.",
              "Getting to {hospital} and back is not easy either."),
            V("हर बार छुट्टी लेनी पड़ती है, काम का नुक़सान अलग।",
              "Har baar chhutti leni padti hai, kaam ka nuksaan alag.",
              "Leave has to be taken every time, and the loss of work on top."),
        ),
        OPT(
            V("अगर {cost} में कुछ और जुड़ना है, तो पहले बता दीजिए।",
              "Agar {cost} mein kuch aur judna hai, to pehle bata dijiye.",
              "If anything more is to be added to {cost}, tell me beforehand."),
            V("इंतज़ाम करने में हमें भी समय लगता है।",
              "Intazaam karne mein hamein bhi samay lagta hai.",
              "Arranging it takes us time as well."),
        ),
        L(
            V("अगर {days} दिन में तारीख़ नहीं मिली, तो हम कहीं और देखेंगे।",
              "Agar {days} din mein taareekh nahin mili, to hum kahin aur dekhenge.",
              "If a date does not come within {days} days, we will look elsewhere."),
            V("अगर {d2} को भी हो जाए, तो हम तैयार हैं।",
              "Agar {d2} ko bhi ho jaaye, to hum taiyaar hain.",
              "If it can be done even on {d2}, we are ready."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {uhid} पर तारीख़ कब मिलेगी।",
              "Kripya {phone} par bata dijiye ki {uhid} par taareekh kab milegi.",
              "Please tell me on {phone} when a date will come for {uhid}."),
            V("तारीख़ तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Taareekh tay hote hi {phone} par khabar kar dijiye.",
              "As soon as the date is fixed, let me know on {phone}."),
        ),
    ])


def b_preauth(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), insurer=S.pick(rng, E.INSURER),
        city=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_F),
        claim=S.lakh_amount(rng, 1, 7)[0],
        approved=rupees(rng.choice([30000, 55000, 85000])),
        policy=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([1, 2, 3]), rng.choice([0, 30]), "dopahar"),
        hours=small(rng.choice([6, 12, 24])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_preauth = Scenario(
    "cashless_preauth", "A cashless approval stuck while a patient waits",
    ["organisations", "amounts", "times", "digits", "negation", "condition"],
    b_preauth,
    [
        L(
            V("{greet}, {name} {g_bol}, कैशलेस मंज़ूरी अटकी हुई है।",
              "{greet}, {name} {g_bol}, cashless manzoori atki hui hai.",
              "{greet}, this is {name}; a cashless approval is stuck."),
            V("{greet}, मैं {name} {g_bol} {hospital} से बोल रहा।",
              "{greet}, main {name} {g_bol} {hospital} se bol raha.",
              "{greet}, this is {name}, calling from {hospital}."),
            V("पॉलिसी {policy} है, {d1} से मरीज़ भर्ती है।",
              "Policy {policy} hai, {d1} se mareez bharti hai.",
              "The policy is {policy}, and the patient has been admitted since {d1}."),
            V("{name} {g_bol}, {hours} घंटे से कोई जवाब नहीं आया।",
              "{name} {g_bol}, {hours} ghante se koi jawaab nahin aaya.",
              "This is {name}; no reply has come for {hours} hours."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और दावा {claim} का भेजा गया था।",
              "Policy sankhya {policy} hai aur daava {claim} ka bheja gaya tha.",
              "The policy number is {policy} and a claim for {claim} was sent."),
            V("{hospital} ने {d1} को ही काग़ज़ भेज दिए थे।",
              "{hospital} ne {d1} ko hi kaagaz bhej diye the.",
              "{hospital} sent the papers on {d1} itself."),
        ),
        L(
            V("अब तक सिर्फ़ {approved} मंज़ूर हुआ है, बाक़ी रुका है।",
              "Ab tak sirf {approved} manzoor hua hai, baaki ruka hai.",
              "So far only {approved} has been approved and the rest is held up."),
            V("बिना मंज़ूरी के अस्पताल छुट्टी नहीं दे रहा।",
              "Bina manzoori ke aspataal chhutti nahin de raha.",
              "Without approval the hospital will not discharge."),
        ),
        OPT(
            V("मेरी {relation} भर्ती हैं, हालत अब ठीक है।",
              "Meri {relation} bharti hain, haalat ab theek hai.",
              "My {relation} is admitted, and is now stable."),
            V("{time} तक छुट्टी मिल सकती थी, पर काग़ज़ अटके हैं।",
              "{time} tak chhutti mil sakti thi, par kaagaz atke hain.",
              "Discharge could have come by {time}, but the papers are stuck."),
        ),
        L(
            V("{policy} पर कोई प्रीमियम बाक़ी नहीं है, सब समय पर भरा है।",
              "{policy} par koi premium baaki nahin hai, sab samay par bhara hai.",
              "No premium is outstanding on {policy}; all has been paid on time."),
            V("न कोई पुरानी बीमारी छिपाई, न कोई जानकारी ग़लत दी।",
              "Na koi puraani beemaari chhupaai, na koi jaankaari galat di.",
              "No old illness was concealed, and no wrong information was given."),
        ),
        OPT(
            V("{insurer} के नंबर पर कई बार फ़ोन कर {g_chuka} हूँ।",
              "{insurer} ke number par kai baar phone kar {g_chuka} hoon.",
              "I have rung {insurer}'s number several times."),
            V("हर बार कहा जाता है कि फ़ाइल जाँच में है।",
              "Har baar kaha jaata hai ki file jaanch mein hai.",
              "Every time I am told the file is under review."),
        ),
        OPT(
            V("अस्पताल का कमरा भी रोज़ का ख़र्च बढ़ा रहा है।",
              "Aspataal ka kamra bhi roz ka kharch badha raha hai.",
              "The hospital room is adding to the cost every day."),
            V("देर होने से {claim} और बढ़ जाएगा।",
              "Der hone se {claim} aur badh jaayega.",
              "With the delay, {claim} will only grow."),
        ),
        OPT(
            V("अगर कोई काग़ज़ चाहिए, तो {phone} पर बता दीजिए।",
              "Agar koi kaagaz chaahiye, to {phone} par bata dijiye.",
              "If any paper is needed, tell me on {phone}."),
            V("अस्पताल से तुरंत भिजवा {g_dunga}।",
              "Aspataal se turant bhijva {g_dunga}.",
              "I will have it sent from the hospital at once."),
        ),
        L(
            V("अगर {days} दिन में मंज़ूरी नहीं मिली, तो हमें नक़द भरना पड़ेगा।",
              "Agar {days} din mein manzoori nahin mili, to hamein nakad bharna padega.",
              "If approval does not come within {days} days, we will have to pay cash."),
            V("अगर {claim} मंज़ूर हो जाए, तो {d2} को छुट्टी हो जाएगी।",
              "Agar {claim} manzoor ho jaaye, to {d2} ko chhutti ho jaayegi.",
              "If {claim} is approved, discharge can happen on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {policy} पर क्या फ़ैसला हुआ।",
              "Kripya {phone} par bata dijiye ki {policy} par kya faisla hua.",
              "Please tell me on {phone} what has been decided on {policy}."),
            V("मंज़ूरी मिलते ही {phone} पर ख़बर कर दीजिए।",
              "Manzoori milte hi {phone} par khabar kar dijiye.",
              "As soon as approval comes, let me know on {phone}."),
        ),
    ])


def b_record(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), insurer=S.pick(rng, E.INSURER),
        city=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_M),
        charge=rupees(rng.choice([300, 500, 800])),
        uhid=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 20)),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_record = Scenario(
    "medical_records", "Getting discharge papers copied for an insurance claim",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_record,
    [
        L(
            V("{greet}, {name} {g_bol}, पुराने इलाज के काग़ज़ चाहिए।",
              "{greet}, {name} {g_bol}, puraane ilaaj ke kaagaz chaahiye.",
              "{greet}, this is {name}; I need the papers from an old treatment."),
            V("{greet}, मैं {name} {g_bol} {city} से, यूएचआईडी {uhid} है।",
              "{greet}, main {name} {g_bol} {city} se, UHID {uhid} hai.",
              "{greet}, this is {name} from {city}; the UHID is {uhid}."),
            V("{d1} को {hospital} में भर्ती था, उसी की नक़ल चाहिए।",
              "{d1} ko {hospital} mein bharti tha, usi ki nakal chaahiye.",
              "I was admitted at {hospital} on {d1}, and I need a copy of that."),
            V("{name} {g_bol}, {insurer} को दावे के लिए भेजना है।",
              "{name} {g_bol}, {insurer} ko daave ke liye bhejna hai.",
              "This is {name}; it has to go to {insurer} for a claim."),
        ),
        L(
            V("यूएचआईडी {uhid} है और भर्ती {d1} को हुई थी।",
              "UHID {uhid} hai aur bharti {d1} ko hui thi.",
              "The UHID is {uhid} and the admission was on {d1}."),
            V("{charge} शुल्क भी दे {g_chuka} हूँ, रसीद मेरे पास है।",
              "{charge} shulk bhi de {g_chuka} hoon, raseed mere paas hai.",
              "I have paid the {charge} fee as well, and I have the receipt."),
        ),
        L(
            V("{weeks} हफ़्ते से काग़ज़ों का इंतज़ार कर {g_raha} हूँ।",
              "{weeks} hafte se kaagazon ka intazaar kar {g_raha} hoon.",
              "I have been waiting for the papers for {weeks} weeks."),
            V("हर बार कहा जाता है कि रिकॉर्ड विभाग से आएगा।",
              "Har baar kaha jaata hai ki record vibhaag se aayega.",
              "Every time I am told it will come from the records department."),
        ),
        OPT(
            V("{insurer} ने {d2} तक काग़ज़ माँगे हैं।",
              "{insurer} ne {d2} tak kaagaz maange hain.",
              "{insurer} has asked for the papers by {d2}."),
            V("उसके बाद दावा अपने आप बंद हो जाएगा।",
              "Uske baad daava apne aap band ho jaayega.",
              "After that the claim will close automatically."),
        ),
        L(
            V("{uhid} पर कोई बिल बाक़ी नहीं है, सब चुका {g_chuka} हूँ।",
              "{uhid} par koi bill baaki nahin hai, sab chuka {g_chuka} hoon.",
              "No bill is outstanding on {uhid}; I have paid everything."),
            V("न कोई दावा पहले किया, न कोई काग़ज़ खोया।",
              "Na koi daava pehle kiya, na koi kaagaz khoya.",
              "I have made no claim before, and lost no paper."),
        ),
        OPT(
            V("मेरे {relation} का इलाज {months} महीने चला था।",
              "Mere {relation} ka ilaaj {months} mahine chala tha.",
              "My {relation}'s treatment went on for {months} months."),
            V("उसके सारे बिल एक साथ जमा करने हैं।",
              "Uske saare bill ek saath jama karne hain.",
              "All those bills have to be submitted together."),
        ),
        OPT(
            V("अगर डाक से भेजना हो, तो पता दर्ज करवा {g_dunga}।",
              "Agar daak se bhejna ho, to pata darj karva {g_dunga}.",
              "If it is to go by post, I will have the address recorded."),
            V("या मैं ख़ुद आकर ले {g_jaunga}, जो ठीक लगे।",
              "Ya main khud aakar le {g_jaunga}, jo theek lage.",
              "Or I will come and collect it myself, whichever suits."),
        ),
        OPT(
            V("{charge} और लगे तो भी ठीक है, काम हो जाना चाहिए।",
              "{charge} aur lage to bhi theek hai, kaam ho jaana chaahiye.",
              "Even if {charge} more is payable that is fine; it just needs doing."),
            V("{city} से बार-बार आना मुश्किल पड़ता है।",
              "{city} se baar-baar aana mushkil padta hai.",
              "Coming from {city} again and again is difficult."),
        ),
        L(
            V("अगर {days} दिन में नक़ल नहीं मिली, तो दावा छूट जाएगा।",
              "Agar {days} din mein nakal nahin mili, to daava chhoot jaayega.",
              "If the copy does not come within {days} days, the claim will be lost."),
            V("अगर {d2} से पहले मिल जाए, तो काम बन जाएगा।",
              "Agar {d2} se pehle mil jaaye, to kaam ban jaayega.",
              "If I get it before {d2}, it will work out."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {uhid} की नक़ल कब मिलेगी।",
              "Kripya {phone} par bata dijiye ki {uhid} ki nakal kab milegi.",
              "Please tell me on {phone} when the copy for {uhid} will come."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए।",
              "Taiyaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is ready, let me know on {phone}."),
        ),
    ])


def b_second(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), other=S.pick(rng, E.HOSPITAL),
        city=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_F),
        medicine=S.pick(rng, E.MEDICINE),
        fee=rupees(rng.choice([600, 900, 1500, 2200])),
        cost=S.lakh_amount(rng, 1, 5)[0],
        uhid=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_second = Scenario(
    "second_opinion", "Booking a second opinion before agreeing to surgery",
    ["organisations", "times", "amounts", "digits", "negation", "condition"],
    b_second,
    [
        L(
            V("{greet}, {name} {g_bol}, दूसरी राय लेने के लिए समय चाहिए।",
              "{greet}, {name} {g_bol}, doosri raay lene ke liye samay chaahiye.",
              "{greet}, this is {name}; I need an appointment for a second opinion."),
            V("{greet}, मैं {name} {g_bol} {city} से, {d1} का समय मिल सकता है?",
              "{greet}, main {name} {g_bol} {city} se, {d1} ka samay mil sakta hai?",
              "{greet}, this is {name} from {city}; could I get a time on {d1}?"),
            V("{other} में ऑपरेशन की सलाह दी गई है, पर मन नहीं मान रहा।",
              "{other} mein operation ki salaah di gayi hai, par man nahin maan raha.",
              "Surgery has been advised at {other}, but I am not convinced."),
            V("{name} {g_bol}, मेरी {relation} की तबीयत की बात है।",
              "{name} {g_bol}, meri {relation} ki tabiyat ki baat hai.",
              "This is {name}; it is about my {relation}'s health."),
        ),
        L(
            V("{other} की यूएचआईडी {uhid} है, सारी रिपोर्ट साथ हैं।",
              "{other} ki UHID {uhid} hai, saari report saath hain.",
              "The UHID at {other} is {uhid}, and I have all the reports."),
            V("{cost} का ख़र्च बताया गया था, इसलिए सोच {g_raha} हूँ।",
              "{cost} ka kharch bataaya gaya tha, isliye soch {g_raha} hoon.",
              "A cost of {cost} was quoted, which is why I am thinking it over."),
        ),
        L(
            V("{time} के आसपास का समय मिल जाए तो ठीक रहेगा।",
              "{time} ke aaspaas ka samay mil jaaye to theek rahega.",
              "A time around {time} would suit."),
            V("परामर्श का {fee} लगता है, ऐसा सुना है।",
              "Paraamarsh ka {fee} lagta hai, aisa suna hai.",
              "I hear the consultation is {fee}."),
        ),
        OPT(
            V("अभी {medicine} चल रही है, उससे कुछ आराम है।",
              "Abhi {medicine} chal rahi hai, usse kuch aaraam hai.",
              "{medicine} is being taken now and gives some relief."),
            V("{d2} तक फ़ैसला करना है, {other} वाले इंतज़ार कर रहे हैं।",
              "{d2} tak faisla karna hai, {other} waale intazaar kar rahe hain.",
              "A decision has to be made by {d2}; the people at {other} are waiting."),
        ),
        L(
            V("न मुझे {other} पर कोई शक है, न कोई शिकायत है।",
              "Na mujhe {other} par koi shak hai, na koi shikaayat hai.",
              "I have no doubt about {other}, and no complaint."),
            V("बस इतना बड़ा फ़ैसला एक राय पर नहीं लेना चाहता।",
              "Bas itna bada faisla ek raay par nahin lena chaahta.",
              "I just do not want to take so large a decision on one opinion."),
        ),
        OPT(
            V("सारी जाँचें {uhid} पर हो चुकी हैं, दोबारा करवानी पड़ेंगी क्या?",
              "Saari jaanchen {uhid} par ho chuki hain, dobaara karvaani padengi kya?",
              "All the tests are already done under {uhid}; will they have to be repeated?"),
            V("अगर पुरानी रिपोर्ट चल जाए, तो ख़र्च बच जाएगा।",
              "Agar puraani report chal jaaye, to kharch bach jaayega.",
              "If the old reports will do, the expense will be saved."),
        ),
        OPT(
            V("{hospital} का नाम किसी ने बताया था, इसलिए फ़ोन किया।",
              "{hospital} ka naam kisi ne bataaya tha, isliye phone kiya.",
              "Somebody mentioned {hospital}'s name, which is why I rang."),
            V("{city} में और कहीं जाने का समय नहीं है।",
              "{city} mein aur kahin jaane ka samay nahin hai.",
              "There is no time to go anywhere else in {city}."),
        ),
        OPT(
            V("{relation} को ज़्यादा देर बैठना मुश्किल होता है।",
              "{relation} ko zyaada der baithna mushkil hota hai.",
              "My {relation} finds it hard to sit for long."),
            V("अगर समय पक्का मिल जाए, तो इंतज़ार नहीं करना पड़ेगा।",
              "Agar samay pakka mil jaaye, to intazaar nahin karna padega.",
              "If the time is confirmed, we will not have to wait."),
        ),
        L(
            V("अगर {days} दिन में समय नहीं मिला, तो {d2} निकल जाएगी।",
              "Agar {days} din mein samay nahin mila, to {d2} nikal jaayegi.",
              "If no time comes within {days} days, {d2} will go past."),
            V("अगर {d1} को समय मिल जाए, तो हम रिपोर्ट लेकर आ जाएँगे।",
              "Agar {d1} ko samay mil jaaye, to hum report lekar aa jaayenge.",
              "If we get a time on {d1}, we will come with the reports."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d1} को समय मिलेगा या नहीं।",
              "Kripya {phone} par bata dijiye ki {d1} ko samay milega ya nahin.",
              "Please tell me on {phone} whether a time is available on {d1}."),
            V("समय तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Samay tay hote hi {phone} par khabar kar dijiye.",
              "As soon as the time is fixed, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_surgery, sc_preauth, sc_record, sc_second]
