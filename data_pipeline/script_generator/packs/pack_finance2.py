# Money beyond the bank counter: SIPs, demat, credit scores, gold loans, committees.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_sip(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), city=S.pick(rng, E.CITY),
        folio=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        instal=rupees(rng.choice([1000, 2000, 2500, 5000])),
        total=rupees(rng.choice([60000, 90000, 140000])),
        fine=rupees(rng.choice([250, 500, 750])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(6, 48)),
        days=small(rng.choice([7, 10, 15])),
        relation=S.pick(rng, E.RELATION_F), **g)


sc_sip = Scenario(
    "sip_debit", "A monthly investment debited twice in one month",
    ["amounts", "numbers", "digits", "dates", "negation", "self-correction"],
    b_sip,
    [
        L(
            V("{greet}, {name} {g_bol}, मासिक निवेश को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, maasik nivesh ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a monthly investment."),
            V("{greet}, मैं {name} {g_bol} {city} से, फ़ोलियो {folio} के बारे में।",
              "{greet}, main {name} {g_bol} {city} se, folio {folio} ke baare mein.",
              "{greet}, this is {name} from {city}, about folio {folio}."),
            V("{d1} को {instal} दो बार कट गए, एक ही महीने में।",
              "{d1} ko {instal} do baar kat gaye, ek hi maheene mein.",
              "On {d1} {instal} was deducted twice, in the same month."),
            V("{name} {g_bol}, {months} महीने से हर महीने {instal} जा रहे हैं।",
              "{name} {g_bol}, {months} mahine se har mahine {instal} ja rahe hain.",
              "This is {name}; {instal} has been going every month for {months} months."),
        ),
        L(
            V("फ़ोलियो संख्या {folio} है और हर किस्त {instal} की है।",
              "Folio sankhya {folio} hai aur har kist {instal} ki hai.",
              "The folio number is {folio} and each instalment is {instal}."),
            V("{folio} में अब तक क़रीब {total} लग चुके हैं।",
              "{folio} mein ab tak kareeb {total} lag chuke hain.",
              "About {total} has gone into {folio} so far."),
        ),
        L(
            V("{bank} के खाते से {d1} को दो बार पैसा निकला है।",
              "{bank} ke khaate se {d1} ko do baar paisa nikla hai.",
              "Money was taken twice from the {bank} account on {d1}."),
            V("{fine} का शुल्क भी लगा, नहीं, सॉरी, वह बाउंस का था।",
              "{fine} ka shulk bhi laga, nahin, sorry, wah bounce ka tha.",
              "A charge of {fine} was levied as well — no, sorry, that was for the bounce."),
        ),
        OPT(
            V("मेरी {relation} की शादी के लिए यही पैसा जोड़ {g_raha} हूँ।",
              "Meri {relation} ki shaadi ke liye yahi paisa jod {g_raha} hoon.",
              "I am saving this money for my {relation}'s wedding."),
            V("{d2} को अगली किस्त जानी है, उससे पहले हिसाब साफ़ हो।",
              "{d2} ko agli kist jaani hai, usse pehle hisaab saaf ho.",
              "The next instalment is due on {d2}; let the accounting be clear before that."),
        ),
        L(
            V("{folio} पर मैंने कभी दो किस्तों का आदेश नहीं दिया।",
              "{folio} par maine kabhi do kiston ka aadesh nahin diya.",
              "I never gave an instruction for two instalments on {folio}."),
            V("न मैंने रक़म बढ़ाई, न {instal} से ज़्यादा कभी भेजा।",
              "Na maine rakam badhaai, na {instal} se zyaada kabhi bheja.",
              "I did not increase the amount, and never sent more than {instal}."),
        ),
        OPT(
            V("{bank} कहता है कि आदेश {folio} की तरफ़ से आया था।",
              "{bank} kehta hai ki aadesh {folio} ki taraf se aaya tha.",
              "{bank} says the instruction came from the {folio} side."),
            V("दोनों एक-दूसरे पर डाल रहे हैं, मेरा पैसा फँसा है।",
              "Donon ek-doosre par daal rahe hain, mera paisa phansa hai.",
              "Each is blaming the other, and my money is stuck."),
        ),
        OPT(
            V("{months} महीने में एक बार भी ऐसी गड़बड़ नहीं हुई थी।",
              "{months} mahine mein ek baar bhi aisi gadbad nahin hui thi.",
              "In {months} months there had never been a mix-up like this."),
            V("खाते में उतना पैसा नहीं था, इसलिए {fine} भी लग गया।",
              "Khaate mein utna paisa nahin tha, isliye {fine} bhi lag gaya.",
              "There was not that much money in the account, so {fine} was charged too."),
        ),
        OPT(
            V("{instal} वापस कर दीजिए, मुझे निवेश बंद नहीं करना।",
              "{instal} waapas kar dijiye, mujhe nivesh band nahin karna.",
              "Please return {instal}; I do not want to stop the investment."),
            V("अगर {folio} में कुछ बदलना है तो मुझसे पूछ लीजिए।",
              "Agar {folio} mein kuch badalna hai to mujhse poochh lijiye.",
              "If anything has to be changed on {folio}, please ask me first."),
        ),
        L(
            V("अगर {days} दिन में {instal} वापस नहीं आए, तो निवेश रोक {g_dunga}।",
              "Agar {days} din mein {instal} waapas nahin aaye, to nivesh rok {g_dunga}.",
              "If {instal} is not returned within {days} days, I will stop the investment."),
            V("अगर {fine} भी वापस हो जाए, तो मुझे कोई शिकायत नहीं रहेगी।",
              "Agar {fine} bhi waapas ho jaaye, to mujhe koi shikaayat nahin rahegi.",
              "If {fine} is refunded too, I will have no complaint left."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {folio} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {folio} par kya hua.",
              "Please tell me on {phone} what has happened on {folio}."),
            V("पैसा वापस आते ही {phone} पर मैसेज भिजवा दीजिए।",
              "Paisa waapas aate hi {phone} par message bhijva dijiye.",
              "As soon as the money comes back, please have a message sent to {phone}."),
        ),
    ])


def b_cibil(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), other=S.pick(rng, E.BANK),
        city=S.pick(rng, E.CITY), score=small(rng.randrange(620, 790)),
        loan=S.lakh_amount(rng, 5, 30)[0],
        emi=rupees(rng.choice([4500, 7800, 12000])),
        acct=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 26)),
        days=small(rng.choice([15, 21, 30])), **g)


sc_cibil = Scenario(
    "credit_score", "A loan refused over an entry that is not the speaker's",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_cibil,
    [
        L(
            V("{greet}, {name} {g_bol}, अपनी क्रेडिट रिपोर्ट ठीक करवानी है।",
              "{greet}, {name} {g_bol}, apni credit report theek karvaani hai.",
              "{greet}, this is {name}; I need my credit report corrected."),
            V("{greet}, मैं {name} {g_bol} {city} से, स्कोर {score} दिख रहा है।",
              "{greet}, main {name} {g_bol} {city} se, score {score} dikh raha hai.",
              "{greet}, this is {name} from {city}; the score is showing {score}."),
            V("रिपोर्ट में एक खाता {acct} दिख रहा है, जो मेरा है ही नहीं।",
              "Report mein ek khaata {acct} dikh raha hai, jo mera hai hi nahin.",
              "The report shows an account {acct} which is not mine at all."),
            V("{name} {g_bol}, {bank} ने {d1} को लोन मना कर दिया।",
              "{name} {g_bol}, {bank} ne {d1} ko loan mana kar diya.",
              "This is {name}; {bank} refused the loan on {d1}."),
        ),
        L(
            V("स्कोर {score} है और उसी वजह से {loan} का लोन अटका है।",
              "Score {score} hai aur usi wajah se {loan} ka loan atka hai.",
              "The score is {score}, and because of it a loan of {loan} is held up."),
            V("{acct} नाम का खाता रिपोर्ट में चढ़ा है, जिसका मुझसे कोई नाता नहीं।",
              "{acct} naam ka khaata report mein chadha hai, jiska mujhse koi naata nahin.",
              "An account named {acct} appears on the report, and I have no connection with it."),
        ),
        L(
            V("{other} का यह खाता {months} महीने से बक़ाया दिखा रहा है।",
              "{other} ka yah khaata {months} mahine se bakaaya dikha raha hai.",
              "This account with {other} has been showing overdue for {months} months."),
            V("{emi} की किस्त छूटी बताई जा रही है, जो मैंने कभी ली ही नहीं।",
              "{emi} ki kist chhooti bataayi ja rahi hai, jo maine kabhi li hi nahin.",
              "An instalment of {emi} is shown as missed, on a loan I never took."),
        ),
        OPT(
            V("{bank} में मेरा खाता {months} महीने से चल रहा है, सब साफ़ है।",
              "{bank} mein mera khaata {months} mahine se chal raha hai, sab saaf hai.",
              "My account with {bank} has been running for {months} months and is entirely clean."),
            V("{d2} तक लोन मंज़ूर न हुआ, तो मकान का सौदा टूट जाएगा।",
              "{d2} tak loan manzoor na hua, to makaan ka sauda toot jaayega.",
              "If the loan is not sanctioned by {d2}, the house deal will fall through."),
        ),
        L(
            V("मैंने {other} से कभी कोई लोन नहीं लिया, न कोई कार्ड बनवाया।",
              "Maine {other} se kabhi koi loan nahin liya, na koi card banvaaya.",
              "I have never taken a loan from {other}, nor had a card issued."),
            V("{acct} पर मेरे दस्तख़त नहीं हैं, यह जाँच में साफ़ हो जाएगा।",
              "{acct} par mere dastakhat nahin hain, yah jaanch mein saaf ho jaayega.",
              "My signature is not on {acct}, and an inquiry will make that clear."),
        ),
        OPT(
            V("शायद नाम मिलता-जुलता होने से यह गड़बड़ हुई है।",
              "Shaayad naam milta-julta hone se yah gadbad hui hai.",
              "Perhaps the mix-up has happened because the names are similar."),
            V("{city} में मेरे नाम का कोई और भी हो सकता है।",
              "{city} mein mere naam ka koi aur bhi ho sakta hai.",
              "There may well be somebody else with my name in {city}."),
        ),
        OPT(
            V("{other} को {d2} को मेल कर {g_chuka} हूँ, जवाब नहीं आया।",
              "{other} ko {d2} ko mail kar {g_chuka} hoon, jawaab nahin aaya.",
              "I emailed {other} on {d2} and got no reply."),
            V("वहाँ से कहा गया कि रिपोर्ट वाले ही ठीक करेंगे।",
              "Wahaan se kaha gaya ki report waale hi theek karenge.",
              "There I was told only the credit bureau can correct it."),
        ),
        OPT(
            V("{score} से ऊपर होता तो {loan} आसानी से मिल जाता।",
              "{score} se oopar hota to {loan} aasaani se mil jaata.",
              "Had it been above {score}, the {loan} would have come easily."),
            V("हर महीने {emi} भरने की हैसियत है, यह मैं दिखा {g_sakta}।",
              "Har mahine {emi} bharne ki haisiyat hai, yah main dikha {g_sakta}.",
              "I can afford {emi} a month, and I can show that."),
        ),
        L(
            V("अगर {days} दिन में {acct} हटा नहीं, तो सौदा हाथ से निकल जाएगा।",
              "Agar {days} din mein {acct} hata nahin, to sauda haath se nikal jaayega.",
              "If {acct} is not removed within {days} days, the deal will slip away."),
            V("अगर जाँच में {acct} मेरा निकला, तो मैं पूरा पैसा भर {g_dunga}।",
              "Agar jaanch mein {acct} mera nikla, to main poora paisa bhar {g_dunga}.",
              "If the inquiry finds {acct} to be mine, I will pay the whole amount."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {acct} पर क्या कार्रवाई हुई।",
              "Kripya {phone} par bata dijiye ki {acct} par kya kaarvaai hui.",
              "Please tell me on {phone} what action has been taken on {acct}."),
            V("रिपोर्ट सुधरते ही {phone} पर ख़बर कर दीजिए।",
              "Report sudharte hi {phone} par khabar kar dijiye.",
              "As soon as the report is corrected, let me know on {phone}."),
        ),
    ])


def b_gold(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY),
        loan=rupees(rng.choice([45000, 70000, 110000, 160000])),
        rate=percent(rng.choice([15, 17, 19, 21])),
        grams=small(rng.choice([18, 24, 32, 40])),
        charge=rupees(rng.choice([800, 1200, 1800])),
        acct=S.numeric_code(rng, 9, [3, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(4, 20)),
        days=small(rng.choice([7, 10, 15])),
        relation=S.pick(rng, E.RELATION_F), **g)


sc_gold = Scenario(
    "gold_loan", "Interest on a gold loan that does not match what was promised",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_gold,
    [
        L(
            V("{greet}, {name} {g_bol}, सोने के लोन का ब्याज पूछना है।",
              "{greet}, {name} {g_bol}, sone ke loan ka byaaj poochhna hai.",
              "{greet}, this is {name}; I want to ask about the interest on a gold loan."),
            V("{greet}, मैं {name} {g_bol} {locality} से, खाता {acct} के बारे में।",
              "{greet}, main {name} {g_bol} {locality} se, khaata {acct} ke baare mein.",
              "{greet}, this is {name} from {locality}, about account {acct}."),
            V("{d1} को {grams} ग्राम गहने रखकर {loan} लिए थे।",
              "{d1} ko {grams} gram gehne rakhkar {loan} liye the.",
              "On {d1} I took {loan} against {grams} grams of jewellery."),
            V("{name} {g_bol}, ब्याज {rate} बताया गया था, अब कुछ और लग रहा है।",
              "{name} {g_bol}, byaaj {rate} bataaya gaya tha, ab kuch aur lag raha hai.",
              "This is {name}; the interest was quoted at {rate}, and now something else is being charged."),
        ),
        L(
            V("खाता संख्या {acct} है और लोन {loan} का है।",
              "Khaata sankhya {acct} hai aur loan {loan} ka hai.",
              "The account number is {acct} and the loan is for {loan}."),
            V("{acct} पर {rate} की दर लिखी थी, काग़ज़ मेरे पास है।",
              "{acct} par {rate} ki dar likhi thi, kaagaz mere paas hai.",
              "The rate written on {acct} was {rate}, and I have the paper."),
        ),
        L(
            V("{months} महीने में ब्याज के अलावा {charge} और जोड़ दिए गए।",
              "{months} mahine mein byaaj ke alaawa {charge} aur jod diye gaye.",
              "In {months} months, {charge} has been added on top of the interest."),
            V("{charge} किस बात का है, यह कोई बताने को तैयार नहीं।",
              "{charge} kis baat ka hai, yah koi bataane ko taiyaar nahin.",
              "Nobody is willing to say what the {charge} is for."),
        ),
        OPT(
            V("गहने मेरी {relation} के हैं, उन्हें वापस लेना ज़रूरी है।",
              "Gehne meri {relation} ke hain, unhen waapas lena zaroori hai.",
              "The jewellery belongs to my {relation}, and getting it back matters."),
            V("{d2} को घर में एक समारोह है, गहने उससे पहले चाहिए।",
              "{d2} ko ghar mein ek samaaroh hai, gehne usse pehle chaahiye.",
              "There is a function at home on {d2}, and the jewellery is needed before it."),
        ),
        L(
            V("{acct} पर मैंने कोई किस्त नहीं छोड़ी, सब समय पर भरी हैं।",
              "{acct} par maine koi kist nahin chhodi, sab samay par bhari hain.",
              "I have not missed an instalment on {acct}; all have been paid on time."),
            V("न मैंने दर बदलवाई, न {rate} से ज़्यादा पर हामी भरी।",
              "Na maine dar badalvaai, na {rate} se zyaada par haami bhari.",
              "I did not have the rate changed, and I agreed to nothing above {rate}."),
        ),
        OPT(
            V("{bank} की {locality} शाखा में दो बार जा {g_chuka} हूँ।",
              "{bank} ki {locality} shaakha mein do baar ja {g_chuka} hoon.",
              "I have been to the {locality} branch of {bank} twice."),
            V("वहाँ कहते हैं कि दर {city} से तय होती है।",
              "Wahaan kehte hain ki dar {city} se tay hoti hai.",
              "There they say the rate is decided from {city}."),
        ),
        OPT(
            V("{grams} ग्राम का वज़न पर्ची पर साफ़ लिखा है।",
              "{grams} gram ka wazan parchi par saaf likha hai.",
              "The weight of {grams} grams is clearly written on the slip."),
            V("गहने सुरक्षित हैं या नहीं, यह भी एक बार देख लीजिए।",
              "Gehne surakshit hain ya nahin, yah bhi ek baar dekh lijiye.",
              "Please also check once whether the jewellery is safe."),
        ),
        OPT(
            V("{loan} चुकाने को तैयार हूँ, बस हिसाब सही बता दीजिए।",
              "{loan} chukaane ko taiyaar hoon, bas hisaab sahi bata dijiye.",
              "I am ready to repay {loan}; just give me the correct accounting."),
            V("अगर {charge} जायज़ है तो काग़ज़ पर दिखा दीजिए।",
              "Agar {charge} jaayaz hai to kaagaz par dikha dijiye.",
              "If {charge} is legitimate, show it to me on paper."),
        ),
        L(
            V("अगर {days} दिन में हिसाब साफ़ नहीं हुआ, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein hisaab saaf nahin hua, to main shikaayat kar {g_dunga}.",
              "If the accounting is not cleared within {days} days, I will complain."),
            V("अगर {rate} पर ही हिसाब बने, तो मैं {d2} को पूरा पैसा जमा कर {g_dunga}।",
              "Agar {rate} par hi hisaab bane, to main {d2} ko poora paisa jama kar {g_dunga}.",
              "If the accounting is done at {rate}, I will pay the whole amount on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {acct} पर कुल कितना बनता है।",
              "Kripya {phone} par bata dijiye ki {acct} par kul kitna banta hai.",
              "Please tell me on {phone} what the total on {acct} comes to."),
            V("हिसाब तैयार होते ही {phone} पर भिजवा दीजिए।",
              "Hisaab taiyaar hote hi {phone} par bhijva dijiye.",
              "As soon as the accounting is ready, please send it to {phone}."),
        ),
    ])


def b_committee(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, organiser=S.person(rng), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY),
        instal=rupees(rng.choice([2000, 3000, 5000])),
        payout=rupees(rng.choice([60000, 90000, 150000])),
        short=rupees(rng.choice([5000, 8000, 12000])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        members=small(rng.choice([15, 20, 24, 30])),
        months=small(rng.randrange(5, 24)),
        days=small(rng.choice([7, 10, 15])),
        shop=S.pick(rng, E.SHOP), **g)


sc_committee = Scenario(
    "committee_payout", "A neighbourhood savings committee paying out short",
    ["amounts", "names", "numbers", "digits", "negation", "self-correction"],
    b_committee,
    [
        L(
            V("{greet}, {name} {g_bol}, कमेटी के पैसे को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, committee ke paise ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about the committee money."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {organiser} की कमेटी में हूँ।",
              "{greet}, main {name} {g_bol} {locality} se, {organiser} ki committee mein hoon.",
              "{greet}, this is {name} from {locality}; I am in {organiser}'s committee."),
            V("{months} महीने से हर महीने {instal} जमा कर {g_raha} हूँ।",
              "{months} mahine se har mahine {instal} jama kar {g_raha} hoon.",
              "I have been paying {instal} every month for {months} months."),
            V("{name} {g_bol}, {d1} को मेरी बारी थी, पर पूरा पैसा नहीं मिला।",
              "{name} {g_bol}, {d1} ko meri baari thi, par poora paisa nahin mila.",
              "This is {name}; my turn was on {d1}, but I did not get the full amount."),
        ),
        L(
            V("कमेटी में {members} लोग हैं और हर किस्त {instal} की है।",
              "Committee mein {members} log hain aur har kist {instal} ki hai.",
              "There are {members} people in the committee and each instalment is {instal}."),
            V("मेरी बारी पर {payout} मिलने थे, यही तय हुआ था।",
              "Meri baari par {payout} milne the, yahi tay hua tha.",
              "{payout} was to come on my turn; that was what was settled."),
        ),
        L(
            V("{d1} को {short} कम दिए गए, कारण कोई नहीं बताया गया।",
              "{d1} ko {short} kam diye gaye, kaaran koi nahin bataaya gaya.",
              "On {d1} I was given {short} less, and no reason was offered."),
            V("{short} कम थे, नहीं, सॉरी, उससे भी कुछ ज़्यादा कटा था।",
              "{short} kam the, nahin, sorry, usse bhi kuch zyaada kata tha.",
              "{short} was short — no, sorry, a little more than that had been cut."),
        ),
        OPT(
            V("{shop} का किराया {d2} को देना है, पैसा उसी के लिए था।",
              "{shop} ka kiraaya {d2} ko dena hai, paisa usi ke liye tha.",
              "The rent for {shop} is due on {d2}, and the money was for that."),
            V("अब {short} कहीं और से जुटाना पड़ेगा, यही मुश्किल है।",
              "Ab {short} kahin aur se jutaana padega, yahi mushkil hai.",
              "Now {short} has to be arranged from somewhere else, and that is the difficulty."),
        ),
        L(
            V("मैंने {months} महीने में एक भी किस्त नहीं छोड़ी।",
              "Maine {months} mahine mein ek bhi kist nahin chhodi.",
              "I have not missed a single instalment in {months} months."),
            V("न मैंने देर से दिया, न {instal} से कम कभी भरा।",
              "Na maine der se diya, na {instal} se kam kabhi bhara.",
              "I never paid late, and never paid less than {instal}."),
        ),
        OPT(
            V("{organiser} कहते हैं कि दो लोगों ने पैसा नहीं दिया।",
              "{organiser} kehte hain ki do logon ne paisa nahin diya.",
              "{organiser} says two people have not paid."),
            V("पर मेरी बारी का नुक़सान मुझ पर क्यों डाला जाए?",
              "Par meri baari ka nuksaan mujh par kyon daala jaaye?",
              "But why should the loss on my turn be put on me?"),
        ),
        OPT(
            V("{locality} में सब एक-दूसरे को जानते हैं, बात बिगाड़नी नहीं है।",
              "{locality} mein sab ek-doosre ko jaante hain, baat bigaadni nahin hai.",
              "Everyone knows everyone in {locality}, and I do not want to spoil things."),
            V("{members} लोगों के सामने हिसाब रख दिया जाए तो सब साफ़ हो जाए।",
              "{members} logon ke saamne hisaab rakh diya jaaye to sab saaf ho jaaye.",
              "If the accounts are put before all {members} people, everything would be clear."),
        ),
        OPT(
            V("{payout} की रसीद भी नहीं दी गई, बस पैसा हाथ में दे दिया।",
              "{payout} ki raseed bhi nahin di gayi, bas paisa haath mein de diya.",
              "No receipt was given for {payout} either; the money was just handed over."),
            V("कॉपी में सारी किस्तें लिखी हैं, वह दिखा {g_sakta}।",
              "Copy mein saari kisten likhi hain, wah dikha {g_sakta}.",
              "All the instalments are written in the book, and I can show it."),
        ),
        L(
            V("अगर {days} दिन में {short} नहीं मिले, तो मैं कमेटी छोड़ {g_dunga}।",
              "Agar {days} din mein {short} nahin mile, to main committee chhod {g_dunga}.",
              "If I do not get {short} within {days} days, I will leave the committee."),
            V("अगर बाक़ी {members} लोग राज़ी हों, तो हिसाब दोबारा देख लिया जाए।",
              "Agar baaki {members} log raazi hon, to hisaab dobaara dekh liya jaaye.",
              "If the other {members} people agree, let the accounts be looked at again."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {short} कब तक मिलेंगे।",
              "Kripya {phone} par bata dijiye ki {short} kab tak milenge.",
              "Please tell me on {phone} by when I will get {short}."),
            V("{organiser} से बात करके {phone} पर ख़बर कर दीजिए।",
              "{organiser} se baat karke {phone} par khabar kar dijiye.",
              "Speak to {organiser} and let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_sip, sc_cibil, sc_gold, sc_committee]
