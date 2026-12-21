# Bank counters, third set: lockers, card limits, UPI disputes, cheque stops.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_locker2(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_F),
        rent=rupees(rng.choice([1800, 2600, 4200, 6000])),
        deposit=rupees(rng.choice([15000, 25000, 40000])),
        locker=S.numeric_code(rng, 4, [4], style=st),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 20)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_locker2 = Scenario(
    "locker_access", "A locker that cannot be opened because of a name mismatch",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_locker2,
    [
        L(
            V("{greet}, {name} {g_bol}, लॉकर खुलवाने में दिक़्क़त आ रही है।",
              "{greet}, {name} {g_bol}, locker khulvaane mein dikkat aa rahi hai.",
              "{greet}, this is {name}; there is trouble getting a locker opened."),
            V("{greet}, मैं {name} {g_bol} {locality} से, लॉकर {locker} मेरा है।",
              "{greet}, main {name} {g_bol} {locality} se, locker {locker} mera hai.",
              "{greet}, this is {name} from {locality}; locker {locker} is mine."),
            V("{d1} को शाखा गया था, पर खोलने नहीं दिया गया।",
              "{d1} ko shaakha gaya tha, par kholne nahin diya gaya.",
              "I went to the branch on {d1} and was not allowed to open it."),
            V("{name} {g_bol}, {months} महीने से किराया भर {g_raha} हूँ।",
              "{name} {g_bol}, {months} mahine se kiraaya bhar {g_raha} hoon.",
              "This is {name}; I have been paying rent for {months} months."),
        ),
        L(
            V("लॉकर संख्या {locker} है और खाता {acct} से जुड़ा है।",
              "Locker sankhya {locker} hai aur khaata {acct} se juda hai.",
              "The locker number is {locker} and it is linked to account {acct}."),
            V("सालाना {rent} किराया जाता है, कभी देर नहीं हुई।",
              "Saalaana {rent} kiraaya jaata hai, kabhi der nahin hui.",
              "The rent of {rent} goes annually, and has never been late."),
        ),
        L(
            V("कहा जा रहा है कि नाम की स्पेलिंग मेल नहीं खाती।",
              "Kaha ja raha hai ki naam ki spelling mel nahin khaati.",
              "I am told the spelling of the name does not match."),
            V("वही नाम {acct} पर भी है, जिससे किराया कटता है।",
              "Wahi naam {acct} par bhi hai, jisse kiraaya katta hai.",
              "The same name is on {acct}, from which the rent is deducted."),
        ),
        OPT(
            V("मेरी {relation} के गहने उसी में रखे हैं।",
              "Meri {relation} ke gehne usi mein rakhe hain.",
              "My {relation}'s jewellery is kept in it."),
            V("{d2} को घर में एक समारोह है, उससे पहले चाहिए।",
              "{d2} ko ghar mein ek samaaroh hai, usse pehle chaahiye.",
              "There is a function at home on {d2}, and they are needed before that."),
        ),
        L(
            V("{locker} पर कभी कोई बकाया नहीं रहा।",
              "{locker} par kabhi koi bakaaya nahin raha.",
              "Nothing has ever been outstanding on {locker}."),
            V("न मैंने कभी चाबी खोई, न कोई शिकायत दर्ज हुई।",
              "Na maine kabhi chaabi khoi, na koi shikaayat darj hui.",
              "I have never lost a key, and no complaint has been recorded."),
        ),
        OPT(
            V("आधार और पैन, दोनों दिखा {g_chuka} हूँ।",
              "Aadhaar aur PAN, donon dikha {g_chuka} hoon.",
              "I have shown both the Aadhaar and the PAN."),
            V("दोनों पर नाम एक जैसा ही लिखा है।",
              "Donon par naam ek jaisa hi likha hai.",
              "The name is written the same on both."),
        ),
        OPT(
            V("{bank} की यही शाखा {months} महीने से मेरा काम देख रही है।",
              "{bank} ki yahi shaakha {months} mahine se mera kaam dekh rahi hai.",
              "This same {bank} branch has handled my work for {months} months."),
            V("अचानक यह दिक़्क़त क्यों आई, समझ नहीं आया।",
              "Achaanak yah dikkat kyon aayi, samajh nahin aaya.",
              "Why this trouble has come up suddenly, I do not understand."),
        ),
        OPT(
            V("अगर नाम सुधारना है, तो फ़ॉर्म भर {g_dunga}।",
              "Agar naam sudhaarna hai, to form bhar {g_dunga}.",
              "If the name has to be corrected, I will fill a form."),
            V("पर लॉकर तो खुलवा दीजिए, वह अलग काम है।",
              "Par locker to khulva dijiye, wah alag kaam hai.",
              "But do let the locker be opened; that is a separate matter."),
        ),
        L(
            V("अगर {days} दिन में नहीं खुला, तो मुझे शिकायत करनी पड़ेगी।",
              "Agar {days} din mein nahin khula, to mujhe shikaayat karni padegi.",
              "If it is not opened within {days} days, I will have to complain."),
            V("अगर {d2} से पहले खुल जाए, तो काम बन जाएगा।",
              "Agar {d2} se pehle khul jaaye, to kaam ban jaayega.",
              "If it opens before {d2}, it will work out."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {locker} पर क्या करना होगा।",
              "Kripya {phone} par bata dijiye ki {locker} par kya karna hoga.",
              "Please tell me on {phone} what has to be done about {locker}."),
            V("तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Tay hote hi {phone} par khabar kar dijiye.",
              "As soon as it is settled, let me know on {phone}."),
        ),
    ])


def b_upi(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 1, 10)
    amt = rng.choice([1800, 4500, 9200, 16000])
    return dict(
        name=name, bank=S.pick(rng, E.BANK), shop=S.pick(rng, E.SHOP),
        city=S.pick(rng, E.CITY),
        amount=rupees(amt), wrong=rupees(amt - rng.choice([200, 500, 1200])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        ref=S.numeric_code(rng, 12, [4, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([6, 7, 8]), rng.choice([0, 15, 30]), "shaam"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_upi = Scenario(
    "upi_dispute", "A shop payment debited twice on the same bill",
    ["amounts", "organisations", "times", "digits", "negation", "self-correction"],
    b_upi,
    [
        L(
            V("{greet}, {name} {g_bol}, एक भुगतान दो बार कट गया है।",
              "{greet}, {name} {g_bol}, ek bhugtaan do baar kat gaya hai.",
              "{greet}, this is {name}; a payment has been debited twice."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को {time} पर {shop} में {amount} का भुगतान किया था।",
              "{d1} ko {time} par {shop} mein {amount} ka bhugtaan kiya tha.",
              "At {time} on {d1} I paid {amount} at {shop}."),
            V("{name} {g_bol}, पहली बार असफल दिखा, फिर दोबारा किया।",
              "{name} {g_bol}, pehli baar asaphal dikha, phir dobaara kiya.",
              "This is {name}; the first attempt showed as failed, so I tried again."),
        ),
        L(
            V("खाता संख्या {acct} है और संदर्भ {ref} मिला था।",
              "Khaata sankhya {acct} hai aur sandarbh {ref} mila tha.",
              "The account number is {acct} and the reference was {ref}."),
            V("{amount} दो बार कटे हैं, यह {bank} ने भी माना है।",
              "{amount} do baar kate hain, yah {bank} ne bhi maana hai.",
              "{amount} has been debited twice, and {bank} has admitted it."),
        ),
        L(
            V("{shop} कहता है कि उन्हें एक ही बार मिला है।",
              "{shop} kehta hai ki unhen ek hi baar mila hai.",
              "{shop} says they received it only once."),
            V("{wrong} कटे थे, नहीं, सॉरी, पूरे {amount} दो बार गए।",
              "{wrong} kate the, nahin, sorry, poore {amount} do baar gaye.",
              "{wrong} was debited — no, sorry, the full {amount} went twice."),
        ),
        OPT(
            V("ऐप पर एक लेन-देन असफल दिख रहा है, फिर भी पैसा गया।",
              "App par ek len-den asaphal dikh raha hai, phir bhi paisa gaya.",
              "The app shows one transaction as failed, and still the money went."),
            V("बैंक का संदेश दोनों बार आया है, दिखा {g_sakta}।",
              "Bank ka sandesh donon baar aaya hai, dikha {g_sakta}.",
              "The bank's message came both times, and I can show it."),
        ),
        L(
            V("मैंने दो बार भुगतान करने की नीयत से कुछ नहीं किया।",
              "Maine do baar bhugtaan karne ki neeyat se kuch nahin kiya.",
              "I did nothing with any intention of paying twice."),
            V("{ref} के अलावा कोई और संदर्भ मेरे पास नहीं है।",
              "{ref} ke alaawa koi aur sandarbh mere paas nahin hai.",
              "I have no reference other than {ref}."),
        ),
        OPT(
            V("{shop} के मालिक भी मानते हैं कि एक ही बिल था।",
              "{shop} ke maalik bhi maante hain ki ek hi bill tha.",
              "The owner of {shop} also agrees there was only one bill."),
            V("वे पैसा लौटाने को तैयार हैं, पर बैंक से कहने को कहते हैं।",
              "We paisa lautaane ko taiyaar hain, par bank se kehne ko kehte hain.",
              "They are willing to return it, but say to take it up with the bank."),
        ),
        OPT(
            V("{d2} को शिकायत दर्ज करवा {g_chuka} हूँ।",
              "{d2} ko shikaayat darj karva {g_chuka} hoon.",
              "I registered a complaint on {d2}."),
            V("अब तक कोई जवाब नहीं आया।",
              "Ab tak koi jawaab nahin aaya.",
              "No reply has come so far."),
        ),
        OPT(
            V("{amount} मेरे लिए छोटी रक़म नहीं है।",
              "{amount} mere liye chhoti rakam nahin hai.",
              "{amount} is not a small sum for me."),
            V("महीने का हिसाब उसी से बिगड़ जाता है।",
              "Maheene ka hisaab usi se bigad jaata hai.",
              "It throws the month's accounts out."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं लौटा, तो मैं लोकपाल जा {g_jaunga}।",
              "Agar {days} din mein paisa nahin lauta, to main lokpaal ja {g_jaunga}.",
              "If the money does not come back within {days} days, I will go to the ombudsman."),
            V("अगर {ref} पर जाँच हो जाए, तो सब साफ़ हो जाएगा।",
              "Agar {ref} par jaanch ho jaaye, to sab saaf ho jaayega.",
              "If {ref} is looked into, everything will be clear."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hua.",
              "Please tell me on {phone} what has happened with {ref}."),
            V("पैसा लौटते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa lautte hi {phone} par khabar kar dijiye.",
              "As soon as the money returns, let me know on {phone}."),
        ),
    ])


def b_cardlimit(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY), job=S.pick(rng, E.JOB_TITLE),
        limit=rupees(rng.choice([40000, 65000, 90000, 150000])),
        want=rupees(rng.choice([120000, 180000, 250000])),
        salary=rupees(rng.choice([45000, 62000, 85000])),
        last4=S.last4(rng, st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(8, 40)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_cardlimit = Scenario(
    "card_limit", "Asking for a credit limit increase before a big purchase",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_cardlimit,
    [
        L(
            V("{greet}, {name} {g_bol}, कार्ड की सीमा बढ़वानी है।",
              "{greet}, {name} {g_bol}, card ki seema badhvaani hai.",
              "{greet}, this is {name}; I want the card limit increased."),
            V("{greet}, मैं {name} {g_bol} {city} से, कार्ड के आख़िरी अंक {last4} हैं।",
              "{greet}, main {name} {g_bol} {city} se, card ke aakhiri ank {last4} hain.",
              "{greet}, this is {name} from {city}; the last digits of the card are {last4}."),
            V("अभी सीमा {limit} है, {want} करवानी है।",
              "Abhi seema {limit} hai, {want} karvaani hai.",
              "The limit is {limit} now, and I want it made {want}."),
            V("{name} {g_bol}, {months} महीने से यही कार्ड चला {g_raha} हूँ।",
              "{name} {g_bol}, {months} mahine se yahi card chala {g_raha} hoon.",
              "This is {name}; I have been using this card for {months} months."),
        ),
        L(
            V("कार्ड के आख़िरी अंक {last4} हैं और सीमा {limit} है।",
              "Card ke aakhiri ank {last4} hain aur seema {limit} hai.",
              "The last digits of the card are {last4} and the limit is {limit}."),
            V("{company} में {job} हूँ, वेतन {salary} महीने का है।",
              "{company} mein {job} hoon, vetan {salary} maheene ka hai.",
              "I am {job} at {company}, with a salary of {salary} a month."),
        ),
        L(
            V("{d1} को एक बड़ी ख़रीद करनी है, {limit} कम पड़ेगी।",
              "{d1} ko ek badi khareed karni hai, {limit} kam padegi.",
              "A large purchase is due on {d1}, and {limit} will fall short."),
            V("किस्तों में लेना है, इसलिए सीमा चाहिए।",
              "Kiston mein lena hai, isliye seema chaahiye.",
              "It is to be taken on instalments, so the limit is needed."),
        ),
        OPT(
            V("{months} महीने में एक भी भुगतान देर से नहीं किया।",
              "{months} mahine mein ek bhi bhugtaan der se nahin kiya.",
              "In {months} months not one payment has been late."),
            V("हर महीने पूरा बिल {g_chukata} हूँ, कभी किस्त नहीं बनाई।",
              "Har mahine poora bill {g_chukata} hoon, kabhi kist nahin banaai.",
              "I pay the full bill every month and have never rolled it over."),
        ),
        L(
            V("{last4} पर कोई बकाया नहीं है, न कोई विवाद है।",
              "{last4} par koi bakaaya nahin hai, na koi vivaad hai.",
              "There is nothing outstanding on {last4}, and no dispute."),
            V("न कोई दूसरा कार्ड लिया, न कहीं और से कर्ज़ है।",
              "Na koi doosra card liya, na kahin aur se karz hai.",
              "I have taken no other card, and have no loan elsewhere."),
        ),
        OPT(
            V("वेतन {bank} के उसी खाते में आता है।",
              "Vetan {bank} ke usi khaate mein aata hai.",
              "The salary comes into that same {bank} account."),
            V("चाहें तो पर्ची भेज {g_sakta}।",
              "Chaahen to parchi bhej {g_sakta}.",
              "If you wish, I can send the salary slip."),
        ),
        OPT(
            V("{want} न सही, बीच की कोई रक़म भी चल जाएगी।",
              "{want} na sahi, beech ki koi rakam bhi chal jaayegi.",
              "If not {want}, something in between would also do."),
            V("बस {limit} से कुछ ऊपर हो जाए, इतना काफ़ी है।",
              "Bas {limit} se kuch oopar ho jaaye, itna kaafi hai.",
              "Just a little above {limit} would be enough."),
        ),
        OPT(
            V("अगर काग़ज़ चाहिए, तो {phone} पर बता दीजिए।",
              "Agar kaagaz chaahiye, to {phone} par bata dijiye.",
              "If papers are needed, tell me on {phone}."),
            V("आयकर का विवरण भी भेज {g_sakta}।",
              "Aaykar ka vivaran bhi bhej {g_sakta}.",
              "I can send the income tax statement as well."),
        ),
        L(
            V("अगर {days} दिन में सीमा नहीं बढ़ी, तो मुझे नक़द इंतज़ाम करना पड़ेगा।",
              "Agar {days} din mein seema nahin badhi, to mujhe nakad intazaam karna padega.",
              "If the limit is not raised within {days} days, I will have to arrange cash."),
            V("अगर {d2} तक हो जाए, तो मेरा काम बन जाएगा।",
              "Agar {d2} tak ho jaaye, to mera kaam ban jaayega.",
              "If it is done by {d2}, it will work out for me."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {last4} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {last4} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done on {last4}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


def b_chequestop(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), shop=S.pick(rng, E.SHOP),
        city=S.pick(rng, E.CITY),
        amount=rupees(rng.choice([24000, 42000, 68000, 95000])),
        fee=rupees(rng.choice([100, 150, 250])),
        cheque=S.numeric_code(rng, 6, [6], style=st),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_chequestop = Scenario(
    "cheque_stop", "Stopping a cheque after a deal fell through",
    ["amounts", "organisations", "times", "digits", "negation", "condition"],
    b_chequestop,
    [
        L(
            V("{greet}, {name} {g_bol}, एक चेक रुकवाना है।",
              "{greet}, {name} {g_bol}, ek cheque rukvaana hai.",
              "{greet}, this is {name}; I need a cheque stopped."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("चेक संख्या {cheque} है, {amount} का काटा था।",
              "Cheque sankhya {cheque} hai, {amount} ka kaata tha.",
              "The cheque number is {cheque}, drawn for {amount}."),
            V("{name} {g_bol}, सौदा टूट गया है, इसलिए रुकवाना है।",
              "{name} {g_bol}, sauda toot gaya hai, isliye rukvaana hai.",
              "This is {name}; the deal has fallen through, so it must be stopped."),
        ),
        L(
            V("खाता संख्या {acct} है और चेक {cheque} रोकना है।",
              "Khaata sankhya {acct} hai aur cheque {cheque} rokna hai.",
              "The account number is {acct} and cheque {cheque} is to be stopped."),
            V("रक़म {amount} की है, {d1} की तारीख़ पड़ी है।",
              "Rakam {amount} ki hai, {d1} ki taareekh padi hai.",
              "The amount is {amount} and it is dated {d1}."),
        ),
        L(
            V("{shop} को दिया था, पर सामान आया ही नहीं।",
              "{shop} ko diya tha, par saamaan aaya hi nahin.",
              "I gave it to {shop}, but the goods never came."),
            V("अब वे फ़ोन भी नहीं उठा रहे, इसलिए डर लग रहा है।",
              "Ab we phone bhi nahin utha rahe, isliye dar lag raha hai.",
              "Now they do not even answer the phone, which worries me."),
        ),
        OPT(
            V("{d2} को चेक लगने की संभावना है।",
              "{d2} ko cheque lagne ki sambhaavna hai.",
              "The cheque is likely to be presented on {d2}."),
            V("उससे पहले रुक जाना चाहिए, वरना पैसा चला जाएगा।",
              "Usse pehle ruk jaana chaahiye, varna paisa chala jaayega.",
              "It must be stopped before then, or the money will go."),
        ),
        L(
            V("मैंने न कोई शर्त तोड़ी, न भुगतान से मना किया।",
              "Maine na koi shart todi, na bhugtaan se mana kiya.",
              "I broke no condition, and did not refuse payment."),
            V("{shop} ने सामान नहीं दिया, यही पूरी बात है।",
              "{shop} ne saamaan nahin diya, yahi poori baat hai.",
              "{shop} did not deliver the goods; that is the whole matter."),
        ),
        OPT(
            V("{fee} शुल्क लगता है तो लगने दीजिए।",
              "{fee} shulk lagta hai to lagne dijiye.",
              "If a fee of {fee} applies, let it apply."),
            V("{amount} के मुक़ाबले वह कुछ भी नहीं है।",
              "{amount} ke muqaable wah kuch bhi nahin hai.",
              "Against {amount} it is nothing at all."),
        ),
        OPT(
            V("{time} तक शाखा पहुँच {g_sakta}, अगर फ़ॉर्म भरना हो।",
              "{time} tak shaakha pahunch {g_sakta}, agar form bharna ho.",
              "I can reach the branch by {time} if a form has to be filled."),
            V("या ऐप से भी हो जाता है क्या?",
              "Ya app se bhi ho jaata hai kya?",
              "Or can it be done through the app as well?"),
        ),
        OPT(
            V("खाते में पैसा पड़ा है, इसलिए चेक लग ही जाएगा।",
              "Khaate mein paisa pada hai, isliye cheque lag hi jaayega.",
              "There is money in the account, so the cheque will certainly clear."),
            V("इसीलिए जल्दी रुकवाना ज़रूरी है।",
              "Isiliye jaldi rukvaana zaroori hai.",
              "That is exactly why stopping it quickly matters."),
        ),
        L(
            V("अगर {days} दिन में नहीं रुका, तो {amount} हाथ से निकल जाएगा।",
              "Agar {days} din mein nahin ruka, to {amount} haath se nikal jaayega.",
              "If it is not stopped within {days} days, {amount} will be gone."),
            V("अगर आज ही रुक जाए, तो मुझे कोई चिंता नहीं रहेगी।",
              "Agar aaj hi ruk jaaye, to mujhe koi chinta nahin rahegi.",
              "If it is stopped today, I will have nothing to worry about."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {cheque} रुक गया या नहीं।",
              "Kripya {phone} par bata dijiye ki {cheque} ruk gaya ya nahin.",
              "Please tell me on {phone} whether {cheque} has been stopped."),
            V("रुकते ही {phone} पर मैसेज भिजवा दीजिए।",
              "Rukte hi {phone} par message bhijva dijiye.",
              "As soon as it is stopped, have a message sent to {phone}."),
        ),
    ])


SCENARIOS = [sc_locker2, sc_upi, sc_cardlimit, sc_chequestop]
