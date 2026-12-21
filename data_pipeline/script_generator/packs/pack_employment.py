# Offers, salaries, provident fund and leaving a job.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small, weekday


# --------------------------------------------------------------------------
# Negotiating an offer letter
# --------------------------------------------------------------------------

def b_offer(rng):
    name, g, _ = S.gendered(rng)
    offered = rng.randrange(8, 30)
    discussed = offered + rng.randrange(1, 5)
    middle = offered + max(1, (discussed - offered) // 2)
    d1, d2 = S.two_dates(rng, 25, 60)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        role=S.pick(rng, E.JOB_TITLE), hr=S.person(rng, "f"),
        offered=num(offered * 100000), discussed=num(discussed * 100000),
        middle=num(middle * 100000), bonus=num(rng.choice([25000, 50000, 75000, 100000])),
        d1=d1, d2=d2, notice=small(rng.choice([30, 60, 90])),
        day=weekday(rng.randrange(0, 5)), phone=S.phone(rng),
        old_co=S.pick(rng, E.COMPANY), **g)


sc_offer = Scenario(
    "job_offer", "Negotiating an offer letter",
    ["employment", "amounts", "dates", "negation", "condition", "self-correction"],
    b_offer,
    [
        L(
            V("हैलो मैम, मैं {name} {g_bol}, आपने जो ऑफ़र लेटर भेजा था उसके बारे में।",
              "Hello ma'am, main {name} {g_bol}, aapne jo offer letter bheja tha uske baare mein.",
              "Hello ma'am, this is {name}, calling about the offer letter you sent."),
            V("{greet} {hr} जी, {name} {g_bol}, {company} के ऑफ़र पर बात करनी थी।",
              "{greet} {hr} ji, {name} {g_bol}, {company} ke offer par baat karni thi.",
              "{greet} {hr}, this is {name}; I wanted to discuss the offer from {company}."),
        ),
        L(
            V("उसमें सीटीसी {offered} लिखा है, जबकि इंटरव्यू में {discussed} की बात हुई थी।",
              "Usmein CTC {offered} likha hai, jabki interview mein {discussed} ki baat hui thi.",
              "It says a CTC of {offered}, whereas {discussed} was discussed in the interview."),
            V("लेटर में {offered} है, सॉरी, {offered} ही छपा है, और तय {discussed} हुआ था।",
              "Letter mein {offered} hai, sorry, {offered} hi chhapa hai, aur tay {discussed} hua tha.",
              "The letter says {offered} — sorry, {offered} is what is printed — and {discussed} had been agreed."),
        ),
        L(
            V("पद {role} का है, और काम {city} ऑफ़िस से होगा।",
              "Pad {role} ka hai, aur kaam {city} office se hoga.",
              "The post is that of {role}, and the work will be from the {city} office."),
            V("{role} की भूमिका के लिए {discussed} बाज़ार के हिसाब से ठीक है।",
              "{role} ki bhoomika ke liye {discussed} baazaar ke hisaab se theek hai.",
              "For the role of {role}, {discussed} is fair by market standards."),
        ),
        L(
            V("जॉइनिंग डेट {d1} डाली है, पर मेरा नोटिस पीरियड {notice} दिन का है।",
              "Joining date {d1} daali hai, par mera notice period {notice} din ka hai.",
              "The joining date has been put as {d1}, but my notice period is {notice} days."),
            V("मतलब मैं {d1} तक नहीं, {d2} से ही जॉइन कर {g_paunga}।",
              "Matlab main {d1} tak nahin, {d2} se hi join kar {g_paunga}.",
              "That means I will not be able to join by {d1}, only from {d2}."),
        ),
        L(
            V("अगर सैलरी {middle} तक भी हो जाए, तो मैं ये ऑफ़र एक्सेप्ट कर {g_lunga}।",
              "Agar salary {middle} tak bhi ho jaaye, to main ye offer accept kar {g_lunga}.",
              "If the salary can even reach {middle}, I will accept this offer."),
            V("मुझे {discussed} की ही ज़िद नहीं है, {middle} पर भी बात बन सकती है।",
              "Mujhe {discussed} ki hi zid nahin hai, {middle} par bhi baat ban sakti hai.",
              "I am not insisting on {discussed}; it can work out at {middle} as well."),
        ),
        OPT(
            V("रीलोकेशन के लिए जो {bonus} का बोनस बोला गया था, वो भी लेटर में नहीं है।",
              "Relocation ke liye jo {bonus} ka bonus bola gaya tha, wo bhi letter mein nahin hai.",
              "The relocation bonus of {bonus} that was mentioned is not in the letter either."),
            V("न {bonus} का ज़िक्र है, न कोई जॉइनिंग बोनस लिखा है।",
              "Na {bonus} ka zikr hai, na koi joining bonus likha hai.",
              "There is no mention of the {bonus}, nor is any joining bonus written."),
        ),
        OPT(
            V("{old_co} में मेरा रिज़ाइन {d1} से पहले देना पड़ेगा, इसलिए जल्दी है।",
              "{old_co} mein mera resign {d1} se pehle dena padega, isliye jaldi hai.",
              "I will have to resign at {old_co} before {d1}, which is why I am in a hurry."),
            V("{notice} दिन का नोटिस {old_co} में तय है, उसे कम नहीं करवा {g_sakta}।",
              "{notice} din ka notice {old_co} mein tay hai, use kam nahin karva {g_sakta}.",
              "The {notice}-day notice at {old_co} is fixed; I cannot get it reduced."),
        ),
        OPT(
            V("{role} की बाक़ी शर्तें मुझे ठीक लग रही हैं, सिर्फ़ ये दो बातें देख लीजिए।",
              "{role} ki baaki shartein mujhe theek lag rahi hain, sirf ye do baatein dekh lijiye.",
              "The other terms for the {role} post look fine to me; please just look at these two points."),
            V("{company} में काम करने का मन है, इसलिए खुलकर बात कर {g_raha} हूँ।",
              "{company} mein kaam karne ka man hai, isliye khulkar baat kar {g_raha} hoon.",
              "I do want to work at {company}, which is why I am speaking openly."),
        ),
        L(
            V("कुड यू प्लीज़ सेंड अ रिवाइज़्ड लेटर बाय {day}?",
              "Could you please send a revised letter by {day}?",
              "Could you please send a revised letter by {day}?"),
            V("{day} तक रिवाइज़्ड लेटर {phone} पर भेज दीजिए, तो मैं साइन कर {g_dunga}।",
              "{day} tak revised letter {phone} par bhej dijiye, to main sign kar {g_dunga}.",
              "If you send the revised letter to {phone} by {day}, I will sign it."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A salary that has not been credited
# --------------------------------------------------------------------------

def b_salary(rng):
    name, g, _ = S.gendered(rng)
    sal = rng.randrange(14, 60) * 1000
    got = int(sal * rng.choice([0.5, 0.6, 0.7]) // 500) * 500
    d1, d2 = S.two_dates(rng, 5, 20)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        hr=S.person(rng), role=S.pick(rng, E.JOB_TITLE),
        sal=num(sal), got=num(got), left=num(sal - got),
        d1=d1, d2=d2, emp=S.alpha_code(rng, 2, 5, [2, 3, 2]),
        bank=S.pick(rng, E.BANK), phone=S.phone(rng),
        days=small(rng.choice([3, 5, 7])),
        months=small(rng.randrange(2, 13)),
        emi=num(rng.randrange(6, 25) * 1000), **g)


sc_salary = Scenario(
    "salary_credit", "A salary credited short, and late",
    ["employment", "amounts", "dates", "negation", "condition", "self-correction"],
    b_salary,
    [
        L(
            V("{greet} {hr} जी, मैं {name} {g_bol}, सैलरी को लेकर बात करनी थी।",
              "{greet} {hr} ji, main {name} {g_bol}, salary ko lekar baat karni thi.",
              "{greet} {hr}, this is {name}; I wanted to talk about my salary."),
            V("{greet}, {name} {g_bol}, {company} में {role} के पद पर काम {g_karta} हूँ।",
              "{greet}, {name} {g_bol}, {company} mein {role} ke pad par kaam {g_karta} hoon.",
              "{greet}, this is {name}; I work at {company} as a {role}."),
        ),
        L(
            V("मेरा एम्प्लॉई कोड {emp} है, और सैलरी {sal} महीना है।",
              "Mera employee code {emp} hai, aur salary {sal} mahina hai.",
              "My employee code is {emp}, and the salary is {sal} a month."),
            V("कोड {emp} है, नहीं नहीं, एम्प्लॉई आईडी {emp} है, {sal} की सैलरी बनती है।",
              "Code {emp} hai, nahin nahin, employee ID {emp} hai, {sal} ki salary banti hai.",
              "The code is {emp} — no, no, the employee ID is {emp}, and the salary comes to {sal}."),
        ),
        L(
            V("इस महीने {d1} को सिर्फ़ {got} आए, बाक़ी {left} नहीं आए।",
              "Is mahine {d1} ko sirf {got} aaye, baaki {left} nahin aaye.",
              "This month only {got} came on {d1}; the remaining {left} did not come."),
            V("{bank} वाले खाते में {got} ही क्रेडिट हुआ, जबकि {sal} बनता है।",
              "{bank} waale khaate mein {got} hi credit hua, jabki {sal} banta hai.",
              "Only {got} was credited into the {bank} account, whereas {sal} is due."),
        ),
        L(
            V("सैलरी हर महीने की पहली तारीख़ को आनी चाहिए, पर {d1} को आई।",
              "Salary har mahine ki pehli taareekh ko aani chaahiye, par {d1} ko aayi.",
              "The salary should come on the first of every month, but it came on {d1}."),
            V("{months} महीने से यही हो रहा है, हर बार देर और हर बार कम।",
              "{months} mahine se yahi ho raha hai, har baar der aur har baar kam.",
              "This has been happening for {months} months — late every time and short every time."),
        ),
        L(
            V("मैंने न कोई बिना बताए छुट्टी ली, न {company} से कोई एडवांस लिया था।",
              "Maine na koi bina bataaye chhutti li, na {company} se koi advance liya tha.",
              "I have not taken leave without informing, nor have I taken any advance from {company}."),
            V("न मेरी कोई छुट्टी कटी थी, न {d2} तक कोई नोटिस मिला था।",
              "Na meri koi chhutti kati thi, na {d2} tak koi notice mila tha.",
              "None of my leave was deducted, and I received no notice up to {d2} either."),
        ),
        OPT(
            V("मेरी {emi} की किश्त हर महीने पाँच तारीख़ को कटती है।",
              "Meri {emi} ki kisht har mahine paanch taareekh ko katti hai.",
              "My instalment of {emi} is deducted on the fifth of every month."),
            V("सैलरी लेट होने से {emi} बाउंस हो गई, उसका चार्ज अलग लगा।",
              "Salary late hone se {emi} bounce ho gayi, uska charge alag laga.",
              "Because the salary was late, the {emi} bounced and I was charged for that separately."),
        ),
        OPT(
            V("सैलरी स्लिप भी {d2} से नहीं मिली, मेल पर कुछ नहीं आया।",
              "Salary slip bhi {d2} se nahin mili, mail par kuch nahin aaya.",
              "I have not received a salary slip since {d2} either; nothing came by email."),
            V("{d2} को अकाउंट्स में पूछा था, उन्होंने {hr} जी पर डाल दिया।",
              "{d2} ko accounts mein poocha tha, unhone {hr} ji par daal diya.",
              "I asked in accounts on {d2}, and they put it on {hr}."),
        ),
        OPT(
            V("मुझे {left} के साथ पिछले महीने का हिसाब भी चाहिए।",
              "Mujhe {left} ke saath pichhle mahine ka hisaab bhi chaahiye.",
              "Along with the {left}, I also want last month's account."),
            V("{company} में काम पूरा कर {g_raha} हूँ, तो पैसा भी समय पर मिलना चाहिए।",
              "{company} mein kaam poora kar {g_raha} hoon, to paisa bhi samay par milna chaahiye.",
              "I am doing my work fully at {company}, so the money should come on time as well."),
        ),
        L(
            V("अगर {days} दिन में {left} नहीं आया, तो मुझे लिखित शिकायत देनी पड़ेगी।",
              "Agar {days} din mein {left} nahin aaya, to mujhe likhit shikaayat deni padegi.",
              "If the {left} does not come within {days} days, I will have to give a written complaint."),
            V("{days} दिन में पूरा {sal} भेजिए और {phone} पर बता दीजिए।",
              "{days} din mein poora {sal} bhejiye aur {phone} par bata dijiye.",
              "Please send the full {sal} within {days} days and tell me on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A provident fund withdrawal stuck in process
# --------------------------------------------------------------------------

def b_pf(rng):
    name, g, _ = S.gendered(rng)
    amount = rng.randrange(40, 400) * 1000
    d1, d2 = S.two_dates(rng, 15, 50)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        amount=num(amount), wamount=num(amount + rng.choice([-20, -10, 10, 20]) * 1000),
        uan=S.numeric_code(rng, 12, [4, 4, 4]),
        claim=S.alpha_code(rng, 2, 8, [2, 4, 4]), d1=d1, d2=d2,
        years=small(rng.choice([3, 4, 5, 7, 9])), phone=S.phone(rng),
        bank=S.pick(rng, E.BANK), hr=S.person(rng),
        days=small(rng.choice([7, 10, 15])),
        father=S.person(rng, "m"), **g)


sc_pf = Scenario(
    "pf_withdrawal", "A provident fund claim stuck in process",
    ["employment", "amounts", "digits", "negation", "condition", "self-correction"],
    b_pf,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, पीएफ़ का पैसा निकालने की बात करनी थी।",
              "{greet}, main {name} {g_bol}, PF ka paisa nikaalne ki baat karni thi.",
              "{greet}, this is {name}; I wanted to talk about withdrawing my provident fund."),
            V("{greet}, {name} {g_bol} {city} से, मेरा पीएफ़ क्लेम अटका हुआ है।",
              "{greet}, {name} {g_bol} {city} se, mera PF claim atka hua hai.",
              "{greet}, this is {name} from {city}; my PF claim is stuck."),
        ),
        L(
            V("यूएएन नंबर {uan} है, और क्लेम आईडी {claim}।",
              "UAN number {uan} hai, aur claim ID {claim}.",
              "The UAN number is {uan}, and the claim ID is {claim}."),
            V("मेरा यूएएन {uan} है, क्लेम {d1} को लगाया था।",
              "Mera UAN {uan} hai, claim {d1} ko lagaaya tha.",
              "My UAN is {uan}, and I filed the claim on {d1}."),
        ),
        L(
            V("मैंने {company} में {years} साल काम किया था, और {amount} जमा है।",
              "Maine {company} mein {years} saal kaam kiya tha, aur {amount} jama hai.",
              "I worked at {company} for {years} years, and {amount} is deposited."),
            V("बैलेंस {wamount} दिख रहा है, नहीं, {amount} ही है, पासबुक में देखा है।",
              "Balance {wamount} dikh raha hai, nahin, {amount} hi hai, passbook mein dekha hai.",
              "The balance shows {wamount} — no, it is {amount}; I have seen it in the passbook."),
        ),
        L(
            V("{d2} को क्लेम रिजेक्ट हो गया, कारण लिखा था नाम में अंतर है।",
              "{d2} ko claim reject ho gaya, kaaran likha tha naam mein antar hai.",
              "On {d2} the claim was rejected, with the reason given as a difference in the name."),
            V("कारण में {father} जी का नाम मेल न खाना बताया गया है।",
              "Kaaran mein {father} ji ka naam mel na khaana bataaya gaya hai.",
              "The reason given is that the name {father} does not match."),
        ),
        L(
            V("मेरा नाम हर जगह {name} ही है, आधार में भी यही है।",
              "Mera naam har jagah {name} hi hai, aadhaar mein bhi yahi hai.",
              "My name is {name} everywhere, and it is the same on my Aadhaar."),
            V("न मैंने नाम बदला, न कोई दूसरा खाता जोड़ा {bank} के अलावा।",
              "Na maine naam badla, na koi doosra khaata joda {bank} ke alaawa.",
              "I did not change my name, nor did I link any account other than the one at {bank}."),
        ),
        OPT(
            V("{company} के एचआर {hr} जी ने कहा था कि उनकी तरफ़ से सब क्लियर है।",
              "{company} ke HR {hr} ji ne kaha tha ki unki taraf se sab clear hai.",
              "The HR at {company}, {hr}, said that everything is clear from their side."),
            V("एग्ज़िट डेट भी {d1} को अपडेट हो चुकी है, वो दिक़्क़त नहीं है।",
              "Exit date bhi {d1} ko update ho chuki hai, wo dikkat nahin hai.",
              "The exit date was also updated on {d1}, so that is not the problem."),
        ),
        OPT(
            V("केवाईसी {bank} के खाते से पहले ही जुड़ी हुई है।",
              "KYC {bank} ke khaate se pehle hi judi hui hai.",
              "The KYC is already linked to the {bank} account."),
            V("घर में ज़रूरत है, इसलिए {amount} जल्दी चाहिए।",
              "Ghar mein zaroorat hai, isliye {amount} jaldi chaahiye.",
              "There is a need at home, so I need the {amount} quickly."),
        ),
        OPT(
            V("अगर कोई काग़ज़ और चाहिए तो बता दीजिए, मैं {phone} पर भेज {g_dunga}।",
              "Agar koi kaagaz aur chaahiye to bata dijiye, main {phone} par bhej {g_dunga}.",
              "If any other paper is needed, please tell me and I will send it from {phone}."),
            V("{claim} पर स्टेटस अभी भी अंडर प्रोसेस दिख रहा है।",
              "{claim} par status abhi bhi under process dikh raha hai.",
              "The status on {claim} still shows as under process."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं आया, तो मैं पीएफ़ ऑफ़िस में {g_jaunga}।",
              "Agar {days} din mein paisa nahin aaya, to main PF office mein {g_jaunga}.",
              "If the money does not come within {days} days, I will go to the PF office."),
            V("{days} दिन में क्लेम दोबारा लगवा दीजिए और {phone} पर बता दीजिए।",
              "{days} din mein claim dobaara lagva dijiye aur {phone} par bata dijiye.",
              "Please have the claim filed again within {days} days and tell me on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A relieving letter and full and final settlement
# --------------------------------------------------------------------------

def b_relieving(rng):
    name, g, _ = S.gendered(rng)
    dues = rng.randrange(15, 120) * 1000
    d1, d2 = S.two_dates(rng, 20, 60)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), new_co=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY), hr=S.person(rng), role=S.pick(rng, E.JOB_TITLE),
        dues=num(dues), leaves=small(rng.choice([8, 12, 15, 20])),
        d1=d1, d2=d2, emp=S.alpha_code(rng, 2, 5, [2, 3, 2]),
        notice=small(rng.choice([30, 60, 90])), phone=S.phone(rng),
        weeks=small(rng.randrange(2, 14)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_relieving = Scenario(
    "relieving_letter", "A relieving letter and final settlement held up",
    ["employment", "amounts", "dates", "negation", "condition", "self-correction"],
    b_relieving,
    [
        L(
            V("{greet} {hr} जी, मैं {name} {g_bol}, रिलीविंग लेटर के बारे में पूछना था।",
              "{greet} {hr} ji, main {name} {g_bol}, relieving letter ke baare mein poochna tha.",
              "{greet} {hr}, this is {name}; I wanted to ask about my relieving letter."),
            V("{greet}, {name} {g_bol}, {company} से {d1} को रिलीव {g_hua} {g_tha}।",
              "{greet}, {name} {g_bol}, {company} se {d1} ko relieve {g_hua} {g_tha}.",
              "{greet}, this is {name}; I was relieved from {company} on {d1}."),
        ),
        L(
            V("मेरा एम्प्लॉई कोड {emp} था, पद {role} का।",
              "Mera employee code {emp} tha, pad {role} ka.",
              "My employee code was {emp}, and the post was {role}."),
            V("कोड {emp} है, और मैंने पूरा {notice} दिन का नोटिस दिया था।",
              "Code {emp} hai, aur maine poora {notice} din ka notice diya tha.",
              "The code is {emp}, and I served the full {notice} days of notice."),
        ),
        L(
            V("{d1} को मेरा आख़िरी दिन था, और {weeks} हफ़्ते हो चुके हैं।",
              "{d1} ko mera aakhiri din tha, aur {weeks} hafte ho chuke hain.",
              "{d1} was my last day, and {weeks} weeks have passed since."),
            V("आख़िरी दिन {d2} था, सॉरी, {d1} था, और अब तक कुछ नहीं मिला।",
              "Aakhiri din {d2} tha, sorry, {d1} tha, aur ab tak kuch nahin mila.",
              "My last day was {d2} — sorry, it was {d1} — and nothing has come so far."),
        ),
        L(
            V("फ़ुल एंड फ़ाइनल में {dues} बनते हैं, जिसमें {leaves} छुट्टियों का पैसा भी है।",
              "Full and final mein {dues} bante hain, jismein {leaves} chhuttiyon ka paisa bhi hai.",
              "The full and final comes to {dues}, which includes the money for {leaves} days of leave."),
            V("{leaves} बची छुट्टियों के साथ कुल {dues} मिलना चाहिए।",
              "{leaves} bachi chhuttiyon ke saath kul {dues} milna chaahiye.",
              "With {leaves} days of unused leave, a total of {dues} should come."),
        ),
        L(
            V("मैंने कंपनी का कोई सामान नहीं रखा, लैपटॉप {d1} को ही जमा कर दिया था।",
              "Maine company ka koi saamaan nahin rakha, laptop {d1} ko hi jama kar diya tha.",
              "I have kept nothing belonging to the company; I handed in the laptop on {d1} itself."),
            V("न कोई एडवांस बाक़ी है, न {company} का कोई काम अधूरा छोड़ा।",
              "Na koi advance baaki hai, na {company} ka koi kaam adhoora chhoda.",
              "No advance is outstanding, and I left no work at {company} unfinished."),
        ),
        OPT(
            V("{new_co} में जॉइनिंग के लिए रिलीविंग लेटर माँगा जा रहा है।",
              "{new_co} mein joining ke liye relieving letter maanga ja raha hai.",
              "{new_co} is asking for the relieving letter for my joining."),
            V("{new_co} वाले {d2} तक काग़ज़ चाहते हैं, वरना ऑफ़र रुक जाएगा।",
              "{new_co} waale {d2} tak kaagaz chaahte hain, warna offer ruk jaayega.",
              "{new_co} wants the papers by {d2}, otherwise the offer will be held up."),
        ),
        OPT(
            V("एक्सपीरियंस लेटर भी साथ में चाहिए, {role} का ज़िक्र उसमें होना चाहिए।",
              "Experience letter bhi saath mein chaahiye, {role} ka zikr usmein hona chaahiye.",
              "I also need the experience letter, and it should mention {role}."),
            V("फ़ॉर्म सोलह भी {d2} तक मिल जाए तो अच्छा रहेगा।",
              "Form solah bhi {d2} tak mil jaaye to achcha rahega.",
              "It would be good if Form 16 also comes by {d2}."),
        ),
        OPT(
            V("मैंने {hr} जी को दो बार मेल किया, जवाब नहीं आया।",
              "Maine {hr} ji ko do baar mail kiya, jawaab nahin aaya.",
              "I emailed {hr} twice, and no reply came."),
            V("{company} में सब ठीक से छोड़कर {g_gaya} हूँ, तो ये देरी समझ नहीं आ रही।",
              "{company} mein sab theek se chhodkar {g_gaya} hoon, to ye deri samajh nahin aa rahi.",
              "I left everything in order at {company}, so I cannot understand this delay."),
        ),
        L(
            V("अगर {days} दिन में लेटर और {dues} नहीं मिले, तो मुझे श्रम विभाग में जाना पड़ेगा।",
              "Agar {days} din mein letter aur {dues} nahin mile, to mujhe shram vibhaag mein jaana padega.",
              "If the letter and the {dues} do not come within {days} days, I will have to go to the labour department."),
            V("{days} दिन में काग़ज़ {phone} पर भेज दीजिए, बाक़ी बाद में देख लेंगे।",
              "{days} din mein kaagaz {phone} par bhej dijiye, baaki baad mein dekh lenge.",
              "Please send the papers to {phone} within {days} days; we can look at the rest later."),
        ),
    ],
)


# --------------------------------------------------------------------------
# Rescheduling an interview
# --------------------------------------------------------------------------

def b_interview(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 2, 10)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        hr=S.person(rng), role=S.pick(rng, E.JOB_TITLE),
        d1=d1, d2=d2,
        t1=clock(rng.choice([10, 11, 12]), rng.choice([0, 15, 30]), "subah"),
        t2=clock(rng.choice([2, 3, 4]), rng.choice([0, 30]), "dopahar"),
        phone=S.phone(rng), locality=S.pick(rng, E.LOCALITY),
        years=small(rng.choice([2, 3, 5, 7])),
        days=small(rng.choice([1, 2, 3])),
        ref=S.alpha_code(rng, 2, 5, [2, 3, 2]), **g)


sc_interview = Scenario(
    "interview_reschedule", "Rescheduling an interview",
    ["employment", "times", "dates", "negation", "condition", "self-correction"],
    b_interview,
    [
        L(
            V("{greet} {hr} जी, मैं {name} {g_bol}, इंटरव्यू की तारीख़ के बारे में।",
              "{greet} {hr} ji, main {name} {g_bol}, interview ki taareekh ke baare mein.",
              "{greet} {hr}, this is {name}, calling about the interview date."),
            V("{greet}, {name} {g_bol}, {company} में {role} के इंटरव्यू के लिए कॉल आया था।",
              "{greet}, {name} {g_bol}, {company} mein {role} ke interview ke liye call aaya tha.",
              "{greet}, this is {name}; I had a call for an interview at {company} for the post of {role}."),
        ),
        L(
            V("मेरा रेफ़रेंस नंबर {ref} है, मेल भी {d1} को आया था।",
              "Mera reference number {ref} hai, mail bhi {d1} ko aaya tha.",
              "My reference number is {ref}, and the email came on {d1}."),
            V("{ref} वाला आवेदन मेरा ही है, {years} साल का अनुभव है मेरे पास।",
              "{ref} waala aavedan mera hi hai, {years} saal ka anubhav hai mere paas.",
              "The application under {ref} is mine; I have {years} years of experience."),
        ),
        L(
            V("इंटरव्यू {d1} को {t1} का रखा गया है, {locality} वाले ऑफ़िस में।",
              "Interview {d1} ko {t1} ka rakha gaya hai, {locality} waale office mein.",
              "The interview has been fixed for {d1} at {t1}, at the office in {locality}."),
            V("टाइम {t2} नहीं, सॉरी, {t1} दिया गया है, तारीख़ {d1}।",
              "Time {t2} nahin, sorry, {t1} diya gaya hai, taareekh {d1}.",
              "The time is not {t2} — sorry, {t1} has been given, on {d1}."),
        ),
        L(
            V("मुश्किल ये है कि उस दिन मेरी {years} घंटे की ड्यूटी है, छुट्टी नहीं मिल सकती।",
              "Mushkil ye hai ki us din meri {years} ghante ki duty hai, chhutti nahin mil sakti.",
              "The difficulty is that I have a {years}-hour duty that day and cannot get leave."),
            V("{d1} को मैं {city} से बाहर {g_rahunga}, इसलिए पहुँच नहीं {g_paunga}।",
              "{d1} ko main {city} se baahar {g_rahunga}, isliye pahunch nahin {g_paunga}.",
              "On {d1} I will be out of {city}, so I will not be able to reach."),
        ),
        L(
            V("क्या आप {d2} को {t2} का टाइम दे सकते हैं?",
              "Kya aap {d2} ko {t2} ka time de sakte hain?",
              "Could you give me a slot on {d2} at {t2}?"),
            V("अगर {d2} मुश्किल है, तो उसके बाद किसी भी दिन {t2} ठीक रहेगा।",
              "Agar {d2} mushkil hai, to uske baad kisi bhi din {t2} theek rahega.",
              "If {d2} is difficult, then {t2} on any day after that would be fine."),
        ),
        OPT(
            V("मैं इंटरव्यू टालना नहीं {g_chahta}, बस {d1} की तारीख़ की दिक़्क़त है।",
              "Main interview taalna nahin {g_chahta}, bas {d1} ki taareekh ki dikkat hai.",
              "I do not want to put off the interview; it is only the date of {d1} that is a problem."),
            V("न मेरी तरफ़ से कोई शर्त है, न {role} को लेकर कोई दुविधा।",
              "Na meri taraf se koi shart hai, na {role} ko lekar koi duvidha.",
              "There is no condition from my side, and no hesitation about the post of {role}."),
        ),
        OPT(
            V("ऑनलाइन इंटरव्यू भी चलेगा, तो मैं {d1} को ही {t1} दे {g_sakta}।",
              "Online interview bhi chalega, to main {d1} ko hi {t1} de {g_sakta}.",
              "An online interview would also do, in which case I can manage {t1} on {d1} itself."),
            V("{locality} का ऑफ़िस घर से दूर है, इसलिए सुबह का टाइम मुश्किल है।",
              "{locality} ka office ghar se door hai, isliye subah ka time mushkil hai.",
              "The office in {locality} is far from home, so a morning slot is difficult."),
        ),
        OPT(
            V("मेरे सारे सर्टिफ़िकेट तैयार हैं, {ref} के साथ मेल भी कर {g_dunga}।",
              "Mere saare certificate taiyaar hain, {ref} ke saath mail bhi kar {g_dunga}.",
              "All my certificates are ready; I will email them along with {ref}."),
            V("{company} में काम करने में मेरी पूरी दिलचस्पी है।",
              "{company} mein kaam karne mein meri poori dilchaspi hai.",
              "I am fully interested in working at {company}."),
        ),
        L(
            V("अगर {days} दिन में नई तारीख़ नहीं मिली, तो मैं मान {g_lunga} कि मौक़ा निकल गया।",
              "Agar {days} din mein nayi taareekh nahin mili, to main maan {g_lunga} ki mauka nikal gaya.",
              "If a new date is not given within {days} days, I will take it that the opportunity has gone."),
            V("कृपया {phone} पर कन्फ़र्म कर दीजिए कि {d2} को आना है या नहीं।",
              "Kripya {phone} par confirm kar dijiye ki {d2} ko aana hai ya nahin.",
              "Please confirm on {phone} whether I should come on {d2} or not."),
        ),
    ],
)


# --------------------------------------------------------------------------
# Overtime that was never paid
# --------------------------------------------------------------------------

def b_overtime(rng):
    name, g, _ = S.gendered(rng)
    hours = rng.randrange(20, 80)
    rate = rng.choice([80, 100, 120, 150])
    d1, d2 = S.two_dates(rng, 20, 55)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        hr=S.person(rng), supervisor=S.person(rng, "m"),
        hours=small(hours), rate=num(rate), total=num(hours * rate),
        d1=d1, d2=d2, emp=S.alpha_code(rng, 2, 5, [2, 3, 2]),
        phone=S.phone(rng), shift=small(rng.choice([8, 9, 10, 11, 12])),
        days=small(rng.choice([5, 7, 10])),
        months=small(rng.randrange(2, 13)), **g)


sc_overtime = Scenario(
    "overtime_pay", "Overtime worked but never paid",
    ["employment", "amounts", "numbers", "negation", "condition", "self-correction"],
    b_overtime,
    [
        L(
            V("{greet} {hr} जी, मैं {name} {g_bol}, ओवरटाइम के पैसे की बात करनी थी।",
              "{greet} {hr} ji, main {name} {g_bol}, overtime ke paise ki baat karni thi.",
              "{greet} {hr}, this is {name}; I wanted to talk about the overtime money."),
            V("{greet}, {name} {g_bol}, {company} में एम्प्लॉई कोड {emp} है मेरा।",
              "{greet}, {name} {g_bol}, {company} mein employee code {emp} hai mera.",
              "{greet}, this is {name}; my employee code at {company} is {emp}."),
        ),
        L(
            V("मैंने {months} महीने में {hours} घंटे ओवरटाइम किया है।",
              "Maine {months} mahine mein {hours} ghante overtime kiya hai.",
              "Over {months} months I have worked {hours} hours of overtime."),
            V("{hours} घंटे नहीं, सॉरी, {hours} ही बनते हैं, रजिस्टर में दर्ज हैं।",
              "{hours} ghante nahin, sorry, {hours} hi bante hain, register mein darj hain.",
              "Not {hours} hours — sorry, it does come to {hours}, and they are entered in the register."),
        ),
        L(
            V("रेट {rate} रुपये प्रति घंटा तय था, यानी कुल {total} बनता है।",
              "Rate {rate} rupaye prati ghanta tay tha, yaani kul {total} banta hai.",
              "The rate agreed was {rate} rupees an hour, so the total comes to {total}."),
            V("{rate} के हिसाब से {total} मिलना चाहिए था, पर कुछ नहीं आया।",
              "{rate} ke hisaab se {total} milna chaahiye tha, par kuch nahin aaya.",
              "At {rate} an hour, {total} should have come, but nothing has."),
        ),
        L(
            V("ड्यूटी {shift} घंटे की है, उसके बाद का सारा समय ऊपर का है।",
              "Duty {shift} ghante ki hai, uske baad ka saara samay oopar ka hai.",
              "The duty is {shift} hours; everything beyond that is extra."),
            V("{d1} से {d2} तक लगभग रोज़ ही देर तक रुकना पड़ा।",
              "{d1} se {d2} tak lagbhag roz hi der tak rukna pada.",
              "From {d1} to {d2} I had to stay late almost every day."),
        ),
        L(
            V("सुपरवाइज़र {supervisor} जी ने हर दिन की एंट्री ख़ुद साइन की है।",
              "Supervisor {supervisor} ji ne har din ki entry khud sign ki hai.",
              "The supervisor, {supervisor}, signed each day's entry himself."),
            V("न मैंने कोई घंटा बढ़ाकर लिखा, न {supervisor} जी ने कभी आपत्ति की।",
              "Na maine koi ghanta badhaakar likha, na {supervisor} ji ne kabhi aapatti ki.",
              "I did not write up any extra hours, and {supervisor} never raised an objection."),
        ),
        OPT(
            V("पिछली बार तक ओवरटाइम सैलरी के साथ ही आ जाता था, {months} महीने से नहीं आया।",
              "Pichhli baar tak overtime salary ke saath hi aa jaata tha, {months} mahine se nahin aaya.",
              "Until last time the overtime used to come with the salary; for {months} months it has not."),
            V("{months} महीने से एक रुपया भी ओवरटाइम का नहीं हुआ।",
              "{months} mahine se ek rupaya bhi overtime ka nahin hua.",
              "For {months} months not one rupee of overtime has come."),
        ),
        OPT(
            V("बाक़ी साथियों का भी यही हाल है, सबका {total} के आसपास बकाया है।",
              "Baaki saathiyon ka bhi yahi haal hai, sabka {total} ke aaspaas bakaaya hai.",
              "It is the same for my colleagues; each is owed around {total}."),
            V("मुझे रजिस्टर की कॉपी चाहिए, {d1} से {d2} तक की।",
              "Mujhe register ki copy chaahiye, {d1} se {d2} tak ki.",
              "I want a copy of the register, from {d1} to {d2}."),
        ),
        OPT(
            V("{total} के भरोसे पर घर का ख़र्च चलाया था, इसलिए अब दिक़्क़त हो रही है।",
              "{total} ke bharose par ghar ka kharch chalaaya tha, isliye ab dikkat ho rahi hai.",
              "I ran the household expecting the {total}, which is why I am in difficulty now."),
            V("अगर पूरा {total} एक साथ मुश्किल है, तो दो किश्तों में दे दीजिए।",
              "Agar poora {total} ek saath mushkil hai, to do kishton mein de dijiye.",
              "If the whole {total} at once is difficult, give it in two instalments."),
        ),
        L(
            V("अगर {days} दिन में {total} नहीं मिला, तो मैं श्रम विभाग में शिकायत {g_karunga}।",
              "Agar {days} din mein {total} nahin mila, to main shram vibhaag mein shikaayat {g_karunga}.",
              "If the {total} does not come within {days} days, I will complain to the labour department."),
            V("{days} दिन में हिसाब करके {phone} पर बता दीजिए।",
              "{days} din mein hisaab karke {phone} par bata dijiye.",
              "Please work out the account within {days} days and tell me on {phone}."),
        ),
    ],
)


SCENARIOS = [sc_offer, sc_salary, sc_pf, sc_relieving, sc_interview,
             sc_overtime]


# Openers that do not begin with a greeting.
sc_offer.lines[0].variants += [
    V("{company} के ऑफ़र लेटर में सीटीसी {offered} लिखा है, जो तय बात नहीं थी।",
      "{company} ke offer letter mein CTC {offered} likha hai, jo tay baat nahin thi.",
      "The offer letter from {company} says a CTC of {offered}, which is not what was agreed."),
    V("{name} {g_bol}, {role} के ऑफ़र पर दो बातें साफ़ करनी थीं।",
      "{name} {g_bol}, {role} ke offer par do baatein saaf karni theen.",
      "This is {name}; I wanted to clear up two things about the offer for {role}."),
]

sc_salary.lines[0].variants += [
    V("एम्प्लॉई कोड {emp} पर इस बार सिर्फ़ {got} आए, पूरी सैलरी नहीं।",
      "Employee code {emp} par is baar sirf {got} aaye, poori salary nahin.",
      "Only {got} came against employee code {emp} this time, not the full salary."),
    V("{name} {g_bol}, {months} महीने से सैलरी देर से और कम आ रही है।",
      "{name} {g_bol}, {months} mahine se salary der se aur kam aa rahi hai.",
      "This is {name}; for {months} months the salary has come late and short."),
]

sc_pf.lines[0].variants += [
    V("यूएएन {uan} पर लगाया क्लेम {d2} को रिजेक्ट हो गया है।",
      "UAN {uan} par lagaaya claim {d2} ko reject ho gaya hai.",
      "The claim filed on UAN {uan} was rejected on {d2}."),
    V("{name} {g_bol}, {company} में {years} साल का पीएफ़ अटका हुआ है।",
      "{name} {g_bol}, {company} mein {years} saal ka PF atka hua hai.",
      "This is {name}; {years} years of provident fund from {company} is stuck."),
]

sc_relieving.lines[0].variants += [
    V("{d1} को रिलीव हुए {weeks} हफ़्ते हो गए, और काग़ज़ नहीं मिले।",
      "{d1} ko relieve hue {weeks} hafte ho gaye, aur kaagaz nahin mile.",
      "It is {weeks} weeks since I was relieved on {d1}, and the papers have not come."),
    V("{name} {g_bol}, एम्प्लॉई कोड {emp} का फ़ुल एंड फ़ाइनल बाक़ी है।",
      "{name} {g_bol}, employee code {emp} ka full and final baaki hai.",
      "This is {name}; the full and final settlement for employee code {emp} is still pending."),
]

sc_interview.lines[0].variants += [
    V("रेफ़रेंस {ref} पर {d1} का इंटरव्यू आया है, उसी की तारीख़ बदलवानी थी।",
      "Reference {ref} par {d1} ka interview aaya hai, usi ki taareekh badalvaani thi.",
      "An interview on {d1} has come against reference {ref}, and I wanted to change that date."),
    V("{name} {g_bol}, {company} के {role} वाले इंटरव्यू के बारे में।",
      "{name} {g_bol}, {company} ke {role} waale interview ke baare mein.",
      "This is {name}, about the interview at {company} for the {role} post."),
]

sc_overtime.lines[0].variants += [
    V("एम्प्लॉई कोड {emp} पर {hours} घंटे ओवरटाइम का पैसा नहीं आया।",
      "Employee code {emp} par {hours} ghante overtime ka paisa nahin aaya.",
      "The money for {hours} hours of overtime has not come against employee code {emp}."),
    V("{name} {g_bol}, {months} महीने से ओवरटाइम का हिसाब नहीं हुआ।",
      "{name} {g_bol}, {months} mahine se overtime ka hisaab nahin hua.",
      "This is {name}; the overtime has not been accounted for in {months} months."),
]
