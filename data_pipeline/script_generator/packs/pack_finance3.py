# Money, third set: EMI reschedules, foreclosures, wallets, salary accounts.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_emi_resched(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY), job=S.pick(rng, E.JOB_TITLE),
        emi=rupees(rng.choice([8500, 14000, 22000, 32000])),
        want=rupees(rng.choice([5000, 9000, 14000])),
        outstanding=S.lakh_amount(rng, 2, 12)[0],
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(6, 40)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_emi_resched = Scenario(
    "emi_reschedule", "Asking to lower an instalment after losing a job",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_emi_resched,
    [
        L(
            V("{greet}, {name} {g_bol}, किस्त कम करवानी है।",
              "{greet}, {name} {g_bol}, kist kam karvaani hai.",
              "{greet}, this is {name}; I want the instalment reduced."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को {company} से नौकरी चली गई थी।",
              "{d1} ko {company} se naukri chali gayi thi.",
              "On {d1} I lost my job at {company}."),
            V("{name} {g_bol}, {emi} की किस्त अब भारी पड़ रही है।",
              "{name} {g_bol}, {emi} ki kist ab bhaari pad rahi hai.",
              "This is {name}; the instalment of {emi} is now too heavy."),
        ),
        L(
            V("खाता संख्या {acct} है और किस्त {emi} की है।",
              "Khaata sankhya {acct} hai aur kist {emi} ki hai.",
              "The account number is {acct} and the instalment is {emi}."),
            V("बाक़ी रक़म क़रीब {outstanding} रह गई है।",
              "Baaki rakam kareeb {outstanding} reh gayi hai.",
              "The outstanding amount is about {outstanding}."),
        ),
        L(
            V("{months} महीने से एक भी किस्त नहीं छोड़ी।",
              "{months} mahine se ek bhi kist nahin chhodi.",
              "I have not missed a single instalment in {months} months."),
            V("अगर {want} की हो जाए, तो मैं चलाता रह {g_sakta}।",
              "Agar {want} ki ho jaaye, to main chalaata reh {g_sakta}.",
              "If it becomes {want}, I can keep it going."),
        ),
        OPT(
            V("{job} का काम ढूँढ {g_raha} हूँ, कहीं न कहीं लग जाएगा।",
              "{job} ka kaam dhoondh {g_raha} hoon, kahin na kahin lag jaayega.",
              "I am looking for work as {job} and will find something somewhere."),
            V("{d2} तक कुछ तय हो जाए, तो फिर पूरी किस्त दे {g_dunga}।",
              "{d2} tak kuch tay ho jaaye, to phir poori kist de {g_dunga}.",
              "If something is settled by {d2}, I will pay the full instalment again."),
        ),
        L(
            V("{acct} पर न कोई चूक है, न कोई जुर्माना लगा।",
              "{acct} par na koi chook hai, na koi jurmaana laga.",
              "There is no default on {acct}, and no penalty has been charged."),
            V("न मैं क़र्ज़ से भाग {g_raha} हूँ, बस समय चाहिए।",
              "Na main karz se bhaag {g_raha} hoon, bas samay chaahiye.",
              "I am not running from the debt; I only need time."),
        ),
        OPT(
            V("अगर अवधि बढ़ाकर किस्त कम हो सके, तो वही कर दीजिए।",
              "Agar avadhi badhaakar kist kam ho sake, to wahi kar dijiye.",
              "If extending the term can lower the instalment, please do that."),
            V("ब्याज कुछ ज़्यादा लगे तो भी मंज़ूर है।",
              "Byaaj kuch zyaada lage to bhi manzoor hai.",
              "Even if the interest comes out a little higher, that is acceptable."),
        ),
        OPT(
            V("{bank} से {months} महीने का रिश्ता है।",
              "{bank} se {months} mahine ka rishta hai.",
              "I have been with {bank} for {months} months."),
            V("इतने समय में कभी कोई शिकायत नहीं रही।",
              "Itne samay mein kabhi koi shikaayat nahin rahi.",
              "In all that time there has never been a complaint."),
        ),
        OPT(
            V("जो काग़ज़ चाहिए, मैं {phone} पर भेज {g_dunga}।",
              "Jo kaagaz chaahiye, main {phone} par bhej {g_dunga}.",
              "Whatever papers are needed, I will send to {phone}."),
            V("नौकरी छूटने का पत्र भी मेरे पास है।",
              "Naukri chhootne ka patra bhi mere paas hai.",
              "I have the letter about losing the job as well."),
        ),
        L(
            V("अगर {days} दिन में कुछ तय नहीं हुआ, तो किस्त चूक जाएगी।",
              "Agar {days} din mein kuch tay nahin hua, to kist chook jaayegi.",
              "If nothing is settled within {days} days, the instalment will default."),
            V("अगर {want} पर बात बन जाए, तो मैं {d2} को ही भर {g_dunga}।",
              "Agar {want} par baat ban jaaye, to main {d2} ko hi bhar {g_dunga}.",
              "If it is agreed at {want}, I will pay on {d2} itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {acct} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {acct} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done on {acct}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


def b_foreclose(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), city=S.pick(rng, E.CITY),
        outstanding=S.lakh_amount(rng, 1, 9)[0],
        charge=rupees(rng.choice([4000, 8000, 14000])),
        rate=percent(rng.choice([9, 11, 13])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(8, 40)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_foreclose = Scenario(
    "loan_foreclosure", "Paying off a loan early and querying the charge",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_foreclose,
    [
        L(
            V("{greet}, {name} {g_bol}, लोन एक साथ चुकाना {g_chahta}।",
              "{greet}, {name} {g_bol}, loan ek saath chukaana {g_chahta}.",
              "{greet}, this is {name}; I want to pay off a loan in one go."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} hai.",
              "{greet}, this is {name} from {city}; the account is {acct}."),
            V("बाक़ी रक़म {outstanding} है, वही चुकानी है।",
              "Baaki rakam {outstanding} hai, wahi chukaani hai.",
              "The outstanding is {outstanding}, and that is what I want to clear."),
            V("{name} {g_bol}, {charge} का शुल्क बताया जा रहा है।",
              "{name} {g_bol}, {charge} ka shulk bataaya ja raha hai.",
              "This is {name}; a charge of {charge} is being quoted."),
        ),
        L(
            V("खाता संख्या {acct} है और {months} महीने से चल रहा है।",
              "Khaata sankhya {acct} hai aur {months} mahine se chal raha hai.",
              "The account number is {acct} and it has run for {months} months."),
            V("ब्याज {rate} की दर से लग रहा है।",
              "Byaaj {rate} ki dar se lag raha hai.",
              "Interest is being charged at {rate}."),
        ),
        L(
            V("{d1} को पैसा आ जाएगा, उसी से चुका {g_dunga}।",
              "{d1} ko paisa aa jaayega, usi se chuka {g_dunga}.",
              "Money will come on {d1}, and I will pay from that."),
            V("{charge} किस आधार पर है, यह समझ नहीं आ रहा।",
              "{charge} kis aadhaar par hai, yah samajh nahin aa raha.",
              "On what basis {charge} applies, I do not follow."),
        ),
        OPT(
            V("काग़ज़ पर ऐसा कोई शुल्क नहीं लिखा था।",
              "Kaagaz par aisa koi shulk nahin likha tha.",
              "No such charge was written on the papers."),
            V("लेते समय भी किसी ने नहीं बताया था।",
              "Lete samay bhi kisi ne nahin bataaya tha.",
              "Nobody mentioned it when the loan was taken either."),
        ),
        L(
            V("{acct} पर कभी कोई किस्त नहीं छूटी।",
              "{acct} par kabhi koi kist nahin chhooti.",
              "No instalment has ever been missed on {acct}."),
            V("न कोई जुर्माना लगा, न कोई नोटिस आया।",
              "Na koi jurmaana laga, na koi notice aaya.",
              "No penalty was charged and no notice ever came."),
        ),
        OPT(
            V("{bank} से और भी काम चलता रहेगा।",
              "{bank} se aur bhi kaam chalta rahega.",
              "I will go on doing other business with {bank}."),
            V("इसीलिए बात साफ़ रखना {g_chahta}।",
              "Isiliye baat saaf rakhna {g_chahta}.",
              "That is why I want this kept clear."),
        ),
        OPT(
            V("अगर {charge} नियम में है, तो काग़ज़ पर दिखा दीजिए।",
              "Agar {charge} niyam mein hai, to kaagaz par dikha dijiye.",
              "If {charge} is in the rules, show it to me on paper."),
            V("दिख जाए तो मैं उसी दिन भर {g_dunga}।",
              "Dikh jaaye to main usi din bhar {g_dunga}.",
              "If it is shown, I will pay it that very day."),
        ),
        OPT(
            V("काग़ज़ और अनापत्ति पत्र कब तक मिलेंगे?",
              "Kaagaz aur anaapatti patra kab tak milenge?",
              "By when will the papers and the no-objection letter come?"),
            V("{d2} तक चाहिए, आगे का काम उसी पर टिका है।",
              "{d2} tak chaahiye, aage ka kaam usi par tika hai.",
              "I need them by {d2}; further work depends on them."),
        ),
        L(
            V("अगर {days} दिन में हिसाब नहीं मिला, तो मैं रुक जा {g_jaunga}।",
              "Agar {days} din mein hisaab nahin mila, to main ruk ja {g_jaunga}.",
              "If I do not get the figures within {days} days, I will hold off."),
            V("अगर {outstanding} पर ही हिसाब बने, तो मैं {d1} को भर {g_dunga}।",
              "Agar {outstanding} par hi hisaab bane, to main {d1} ko bhar {g_dunga}.",
              "If the figure is made at {outstanding}, I will pay on {d1}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {acct} पर कुल कितना बनेगा।",
              "Kripya {phone} par bata dijiye ki {acct} par kul kitna banega.",
              "Please tell me on {phone} what the total on {acct} will come to."),
            V("हिसाब तैयार हो तो {phone} पर भिजवा दीजिए।",
              "Hisaab taiyaar ho to {phone} par bhijva dijiye.",
              "If the figures are ready, send them to {phone}."),
        ),
    ])


def b_wallet(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    amt = rng.choice([1200, 2800, 5500, 9000])
    return dict(
        name=name, bank=S.pick(rng, E.BANK), shop=S.pick(rng, E.SHOP),
        city=S.pick(rng, E.CITY),
        amount=rupees(amt), wrong=rupees(amt - rng.choice([200, 400, 800])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        ref=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([12, 1, 2]), rng.choice([0, 30]), "dopahar"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_wallet = Scenario(
    "wallet_balance", "Money loaded into a wallet that never showed up",
    ["amounts", "organisations", "times", "digits", "negation", "self-correction"],
    b_wallet,
    [
        L(
            V("{greet}, {name} {g_bol}, वॉलेट में पैसा नहीं चढ़ा।",
              "{greet}, {name} {g_bol}, wallet mein paisa nahin chadha.",
              "{greet}, this is {name}; money has not been credited to a wallet."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को {time} पर {amount} डाले थे।",
              "{d1} ko {time} par {amount} daale the.",
              "At {time} on {d1} I loaded {amount}."),
            V("{name} {g_bol}, खाते से कट गए, वॉलेट में नहीं दिखे।",
              "{name} {g_bol}, khaate se kat gaye, wallet mein nahin dikhe.",
              "This is {name}; it left the account and did not show in the wallet."),
        ),
        L(
            V("खाता संख्या {acct} है और संदर्भ {ref} मिला था।",
              "Khaata sankhya {acct} hai aur sandarbh {ref} mila tha.",
              "The account number is {acct} and the reference was {ref}."),
            V("{bank} का संदेश भी आया था, वह मेरे पास है।",
              "{bank} ka sandesh bhi aaya tha, wah mere paas hai.",
              "A message from {bank} came too, and I have it."),
        ),
        L(
            V("{shop} में भुगतान करना था, वह भी रुक गया।",
              "{shop} mein bhugtaan karna tha, wah bhi ruk gaya.",
              "A payment at {shop} was due, and that was held up too."),
            V("{wrong} कटे थे, नहीं, सॉरी, पूरे {amount} कटे थे।",
              "{wrong} kate the, nahin, sorry, poore {amount} kate the.",
              "{wrong} was debited — no, sorry, the full {amount} was debited."),
        ),
        OPT(
            V("ऐप पर लेन-देन असफल दिख रहा है।",
              "App par len-den asaphal dikh raha hai.",
              "The transaction shows as failed on the app."),
            V("फिर भी पैसा खाते से चला गया।",
              "Phir bhi paisa khaate se chala gaya.",
              "And yet the money left the account."),
        ),
        L(
            V("मैंने दो बार कोशिश नहीं की, एक ही बार किया था।",
              "Maine do baar koshish nahin ki, ek hi baar kiya tha.",
              "I did not try twice; I did it only once."),
            V("{ref} के अलावा कोई और संदर्भ नहीं है।",
              "{ref} ke alaawa koi aur sandarbh nahin hai.",
              "There is no reference other than {ref}."),
        ),
        OPT(
            V("{bank} कहता है कि पैसा भेज दिया गया।",
              "{bank} kehta hai ki paisa bhej diya gaya.",
              "{bank} says the money was sent."),
            V("वॉलेट वाले कहते हैं कि उन्हें कुछ नहीं मिला।",
              "Wallet waale kehte hain ki unhen kuch nahin mila.",
              "The wallet side says they received nothing."),
        ),
        OPT(
            V("{time} के बाद से ऐप पर कुछ नहीं बदला।",
              "{time} ke baad se app par kuch nahin badla.",
              "Nothing has changed on the app since {time}."),
            V("शिकायत भी दर्ज कर {g_chuka} हूँ।",
              "Shikaayat bhi darj kar {g_chuka} hoon.",
              "I have registered a complaint as well."),
        ),
        OPT(
            V("{amount} बड़ी रक़म नहीं है, पर बात भरोसे की है।",
              "{amount} badi rakam nahin hai, par baat bharose ki hai.",
              "{amount} is not a large sum, but it is a matter of trust."),
            V("अगर ऐसा होता रहा, तो ऐप से लेन-देन बंद कर {g_dunga}।",
              "Agar aisa hota raha, to app se len-den band kar {g_dunga}.",
              "If this keeps happening, I will stop transacting through the app."),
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


def b_salaryacct(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY), job=S.pick(rng, E.JOB_TITLE),
        charge=rupees(rng.choice([300, 590, 850, 1200])),
        balance=rupees(rng.choice([8000, 14000, 22000])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 16)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_salaryacct = Scenario(
    "salary_account", "A salary account charged minimum-balance fees after a job change",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_salaryacct,
    [
        L(
            V("{greet}, {name} {g_bol}, खाते से शुल्क काटा जा रहा है।",
              "{greet}, {name} {g_bol}, khaate se shulk kaata ja raha hai.",
              "{greet}, this is {name}; charges are being deducted from an account."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को {company} छोड़ दी थी, वेतन आना बंद हो गया।",
              "{d1} ko {company} chhod di thi, vetan aana band ho gaya.",
              "I left {company} on {d1}, and the salary stopped coming."),
            V("{name} {g_bol}, तब से हर महीने {charge} कट रहा है।",
              "{name} {g_bol}, tab se har mahine {charge} kat raha hai.",
              "This is {name}; since then {charge} has been deducted every month."),
        ),
        L(
            V("खाता संख्या {acct} है और वेतन खाता था।",
              "Khaata sankhya {acct} hai aur vetan khaata tha.",
              "The account number is {acct} and it was a salary account."),
            V("{months} महीने में कुल कितना कटा, यह भी बता दीजिए।",
              "{months} mahine mein kul kitna kata, yah bhi bata dijiye.",
              "Do tell me how much has been deducted in all over {months} months."),
        ),
        L(
            V("वेतन खाते में न्यूनतम राशि की शर्त नहीं होती।",
              "Vetan khaate mein nyoontam raashi ki shart nahin hoti.",
              "A salary account has no minimum balance condition."),
            V("बदलने की सूचना मुझे कभी नहीं मिली।",
              "Badalne ki soochna mujhe kabhi nahin mili.",
              "I was never informed of any change."),
        ),
        OPT(
            V("खाते में {balance} पड़े हुए हैं, कम नहीं था।",
              "Khaate mein {balance} pade hue hain, kam nahin tha.",
              "There is {balance} lying in the account; it was not low."),
            V("फिर भी शुल्क क्यों लगा, यह समझ नहीं आया।",
              "Phir bhi shulk kyon laga, yah samajh nahin aaya.",
              "Why the charge still applied, I do not understand."),
        ),
        L(
            V("{acct} पर न कोई ऋण है, न कोई विवाद।",
              "{acct} par na koi rin hai, na koi vivaad.",
              "There is no loan on {acct}, and no dispute."),
            V("मैंने खाता बंद करने को भी नहीं कहा था।",
              "Maine khaata band karne ko bhi nahin kaha tha.",
              "I had not asked for the account to be closed either."),
        ),
        OPT(
            V("नई नौकरी में {job} का काम मिल गया है।",
              "Nayi naukri mein {job} ka kaam mil gaya hai.",
              "I have found work as {job} in a new job."),
            V("{d2} से वेतन इसी खाते में आने लगेगा।",
              "{d2} se vetan isi khaate mein aane lagega.",
              "From {d2} the salary will start coming into this same account."),
        ),
        OPT(
            V("{bank} की शाखा में जाकर भी पूछ {g_chuka} हूँ।",
              "{bank} ki shaakha mein jaakar bhi poochh {g_chuka} hoon.",
              "I have been to the {bank} branch and asked as well."),
            V("वहाँ कहा गया कि नियम बदल गए हैं।",
              "Wahaan kaha gaya ki niyam badal gaye hain.",
              "There I was told the rules have changed."),
        ),
        OPT(
            V("अगर नियम बदले हैं, तो सूचना भेजनी चाहिए थी।",
              "Agar niyam badle hain, to soochna bhejni chaahiye thi.",
              "If the rules changed, an intimation should have been sent."),
            V("मुझे न संदेश आया, न कोई पत्र।",
              "Mujhe na sandesh aaya, na koi patra.",
              "I received neither a message nor a letter."),
        ),
        L(
            V("अगर {days} दिन में शुल्क वापस नहीं हुआ, तो मैं खाता बंद करवा {g_dunga}।",
              "Agar {days} din mein shulk waapas nahin hua, to main khaata band karva {g_dunga}.",
              "If the charges are not refunded within {days} days, I will close the account."),
            V("अगर {d2} से वेतन आने लगे, तो खाता वैसे ही चलता रहेगा।",
              "Agar {d2} se vetan aane lage, to khaata waise hi chalta rahega.",
              "If the salary starts from {d2}, the account will carry on as before."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {acct} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {acct} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done on {acct}."),
            V("शुल्क लौटते ही {phone} पर ख़बर कर दीजिए।",
              "Shulk lautte hi {phone} par khabar kar dijiye.",
              "As soon as the charges are refunded, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_emi_resched, sc_foreclose, sc_wallet, sc_salaryacct]
