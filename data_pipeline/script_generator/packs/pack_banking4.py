# Bank counters, second set: transfers, cheque books, nominees, standing orders.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_transfer(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    amt = rng.choice([35000, 62000, 95000, 140000])
    return dict(
        name=name, bank=S.pick(rng, E.BANK), other=S.pick(rng, E.BANK),
        city=S.pick(rng, E.CITY), receiver=S.person(rng),
        amount=rupees(amt), wrong=rupees(amt - rng.choice([2000, 5000, 9000])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        ref=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([11, 12, 1]), rng.choice([0, 30]), "dopahar"),
        days=small(rng.choice([2, 3, 5, 7])), **g)


sc_transfer = Scenario(
    "transfer_stuck", "Money debited on a transfer that never reached",
    ["amounts", "organisations", "times", "digits", "negation", "self-correction"],
    b_transfer,
    [
        L(
            V("{greet}, {name} {g_bol}, एक ट्रांसफ़र अटक गया है।",
              "{greet}, {name} {g_bol}, ek transfer atak gaya hai.",
              "{greet}, this is {name}; a transfer has got stuck."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को {time} पर {amount} भेजे थे, पहुँचे नहीं।",
              "{d1} ko {time} par {amount} bheje the, pahunche nahin.",
              "On {d1} at {time} I sent {amount}, and it has not arrived."),
            V("{name} {g_bol}, पैसा कट गया पर दूसरी तरफ़ नहीं दिखा।",
              "{name} {g_bol}, paisa kat gaya par doosri taraf nahin dikha.",
              "This is {name}; the money was debited but did not show on the other side."),
        ),
        L(
            V("खाता संख्या {acct} है और संदर्भ {ref} मिला था।",
              "Khaata sankhya {acct} hai aur sandarbh {ref} mila tha.",
              "The account number is {acct} and the reference given was {ref}."),
            V("{amount} {bank} से {other} में भेजे थे।",
              "{amount} {bank} se {other} mein bheje the.",
              "I sent {amount} from {bank} to {other}."),
        ),
        L(
            V("{receiver} कहते हैं कि उनके खाते में कुछ नहीं आया।",
              "{receiver} kehte hain ki unke khaate mein kuch nahin aaya.",
              "{receiver} says nothing has come into their account."),
            V("{wrong} भेजे थे, नहीं, सॉरी, पूरे {amount} गए थे।",
              "{wrong} bheje the, nahin, sorry, poore {amount} gaye the.",
              "I sent {wrong} — no, sorry, the full {amount} went."),
        ),
        OPT(
            V("{d2} को मकान का भुगतान करना है, पैसा उसी के लिए था।",
              "{d2} ko makaan ka bhugtaan karna hai, paisa usi ke liye tha.",
              "A house payment is due on {d2}, and the money was for that."),
            V("अब न मेरे खाते में है, न उनके, यही परेशानी है।",
              "Ab na mere khaate mein hai, na unke, yahi pareshaani hai.",
              "Now it is neither in my account nor theirs, and that is the trouble."),
        ),
        L(
            V("मैंने न खाता संख्या ग़लत डाली, न कोई अंक छूटा।",
              "Maine na khaata sankhya galat daali, na koi ank chhoota.",
              "I did not enter the account number wrongly, and no digit was missed."),
            V("{ref} पर स्थिति अब भी अधूरी दिख रही है।",
              "{ref} par sthiti ab bhi adhoori dikh rahi hai.",
              "The status on {ref} still shows as incomplete."),
        ),
        OPT(
            V("{bank} कहता है कि पैसा {other} को भेज दिया गया।",
              "{bank} kehta hai ki paisa {other} ko bhej diya gaya.",
              "{bank} says the money was sent to {other}."),
            V("{other} कहता है कि उनके पास कुछ पहुँचा ही नहीं।",
              "{other} kehta hai ki unke paas kuch pahuncha hi nahin.",
              "{other} says nothing reached them at all."),
        ),
        OPT(
            V("{time} के बाद से ऐप पर भी कुछ नहीं बदला।",
              "{time} ke baad se app par bhi kuch nahin badla.",
              "Nothing has changed on the app since {time} either."),
            V("शाखा में गया तो कहा गया कि इंतज़ार कीजिए।",
              "Shaakha mein gaya to kaha gaya ki intazaar kijiye.",
              "When I went to the branch, I was told to wait."),
        ),
        OPT(
            V("अगर पैसा वापस आ जाए, तो मैं दोबारा भेज {g_dunga}।",
              "Agar paisa waapas aa jaaye, to main dobaara bhej {g_dunga}.",
              "If the money comes back, I will send it again."),
            V("पर कुछ तो पता चलना चाहिए कि {amount} कहाँ है।",
              "Par kuch to pata chalna chaahiye ki {amount} kahaan hai.",
              "But something should be known about where {amount} is."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं लौटा, तो मैं शिकायत दर्ज करवा {g_dunga}।",
              "Agar {days} din mein paisa nahin lauta, to main shikaayat darj karva {g_dunga}.",
              "If the money does not come back within {days} days, I will register a complaint."),
            V("अगर {ref} पर जाँच हो जाए, तो {d2} से पहले हल निकल आएगा।",
              "Agar {ref} par jaanch ho jaaye, to {d2} se pehle hal nikal aayega.",
              "If {ref} is looked into, a solution will come before {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} का क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} ka kya hua.",
              "Please tell me on {phone} what has happened with {ref}."),
            V("पैसा लौटते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa lautte hi {phone} par khabar kar dijiye.",
              "As soon as the money returns, let me know on {phone}."),
        ),
    ])


def b_nominee(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY),
        nominee=S.person(rng), relation=S.pick(rng, E.RELATION_F),
        amount=S.lakh_amount(rng, 2, 15)[0],
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        app=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 12)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_nominee = Scenario(
    "nominee_change", "Changing the nominee on a fixed deposit",
    ["names", "amounts", "organisations", "digits", "negation", "condition"],
    b_nominee,
    [
        L(
            V("{greet}, {name} {g_bol}, खाते में नामांकित व्यक्ति बदलवाना है।",
              "{greet}, {name} {g_bol}, khaate mein naamaankit vyakti badalvaana hai.",
              "{greet}, this is {name}; I need to change the nominee on an account."),
            V("{greet}, मैं {name} {g_bol} {locality} से, खाता {acct} है।",
              "{greet}, main {name} {g_bol} {locality} se, khaata {acct} hai.",
              "{greet}, this is {name} from {locality}; the account is {acct}."),
            V("{d1} को फ़ॉर्म जमा किया था, अब तक नहीं बदला।",
              "{d1} ko form jama kiya tha, ab tak nahin badla.",
              "I submitted the form on {d1}, and it has still not been changed."),
            V("{name} {g_bol}, जमा राशि {amount} की है, काम ज़रूरी है।",
              "{name} {g_bol}, jama raashi {amount} ki hai, kaam zaroori hai.",
              "This is {name}; the deposit is {amount}, so this matters."),
        ),
        L(
            V("खाता संख्या {acct} है और आवेदन {app} पर दर्ज है।",
              "Khaata sankhya {acct} hai aur aavedan {app} par darj hai.",
              "The account number is {acct} and it is recorded under application {app}."),
            V("{amount} की सावधि जमा है, {bank} की इसी शाखा में।",
              "{amount} ki saavadhi jama hai, {bank} ki isi shaakha mein.",
              "It is a fixed deposit of {amount}, at this same branch of {bank}."),
        ),
        L(
            V("अब {nominee} का नाम चढ़वाना है, वे मेरी {relation} हैं।",
              "Ab {nominee} ka naam chadhvaana hai, we meri {relation} hain.",
              "Now {nominee}'s name has to go on; she is my {relation}."),
            V("पुराना नाम हटाकर {nominee} का दर्ज कर दीजिए।",
              "Puraana naam hataakar {nominee} ka darj kar dijiye.",
              "Please remove the old name and enter {nominee}'s."),
        ),
        OPT(
            V("{months} महीने से यही कहा जा रहा है कि हो जाएगा।",
              "{months} mahine se yahi kaha ja raha hai ki ho jaayega.",
              "For {months} months I have been told it will be done."),
            V("{d2} को जमा राशि पूरी हो रही है, उससे पहले होना चाहिए।",
              "{d2} ko jama raashi poori ho rahi hai, usse pehle hona chaahiye.",
              "The deposit matures on {d2}, and it should be done before that."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई दस्तख़त छूटा।",
              "{app} mein na koi kaagaz kam hai, na koi dastakhat chhoota.",
              "On {app} no paper is missing and no signature was left out."),
            V("{nominee} का पहचान पत्र भी साथ लगा {g_chuka} हूँ।",
              "{nominee} ka pehchaan patra bhi saath laga {g_chuka} hoon.",
              "I have attached {nominee}'s identity card as well."),
        ),
        OPT(
            V("शाखा में हर बार नया फ़ॉर्म भरने को कहा जाता है।",
              "Shaakha mein har baar naya form bharne ko kaha jaata hai.",
              "At the branch I am asked to fill a new form every time."),
            V("तीन बार भर {g_chuka} हूँ, फिर भी कुछ नहीं हुआ।",
              "Teen baar bhar {g_chuka} hoon, phir bhi kuch nahin hua.",
              "I have filled it three times and still nothing has happened."),
        ),
        OPT(
            V("उम्र हो चली है, इसलिए यह काम निपटा देना {g_chahta}।",
              "Umar ho chali hai, isliye yah kaam nipta dena {g_chahta}.",
              "I am getting on in years, so I want this settled."),
            V("बाद में घरवालों को परेशानी न हो, बस यही सोच है।",
              "Baad mein gharwaalon ko pareshaani na ho, bas yahi soch hai.",
              "The only thought is that the family should not face trouble later."),
        ),
        OPT(
            V("अगर शाखा आना पड़े तो {phone} पर बता दीजिए, आ {g_jaunga}।",
              "Agar shaakha aana pade to {phone} par bata dijiye, aa {g_jaunga}.",
              "If I need to come to the branch, tell me on {phone} and I will come."),
            V("{nominee} को भी साथ ले आ {g_jaunga}, अगर ज़रूरत हो।",
              "{nominee} ko bhi saath le aa {g_jaunga}, agar zaroorat ho.",
              "I will bring {nominee} along as well, if that is needed."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं चढ़ा, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein naam nahin chadha, to main shikaayat kar {g_dunga}.",
              "If the name is not entered within {days} days, I will complain."),
            V("अगर {app} में कोई कमी है, तो {phone} पर बता दीजिए।",
              "Agar {app} mein koi kami hai, to {phone} par bata dijiye.",
              "If anything is lacking in {app}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {acct} पर नाम कब चढ़ेगा।",
              "Kripya {phone} par bata dijiye ki {acct} par naam kab chadhega.",
              "Please tell me on {phone} when the name will go on {acct}."),
            V("काम होते ही {phone} पर ख़बर कर दीजिए।",
              "Kaam hote hi {phone} par khabar kar dijiye.",
              "As soon as it is done, let me know on {phone}."),
        ),
    ])


def b_standing(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), insurer=S.pick(rng, E.INSURER),
        city=S.pick(rng, E.CITY),
        instal=rupees(rng.choice([1500, 2400, 3800, 5500])),
        fine=rupees(rng.choice([200, 350, 590])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(4, 30)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_standing = Scenario(
    "standing_order", "A standing instruction that keeps failing",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_standing,
    [
        L(
            V("{greet}, {name} {g_bol}, एक स्थायी निर्देश ठीक नहीं चल रहा।",
              "{greet}, {name} {g_bol}, ek sthaayi nirdesh theek nahin chal raha.",
              "{greet}, this is {name}; a standing instruction is not working properly."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} hai.",
              "{greet}, this is {name} from {city}; the account is {acct}."),
            V("हर महीने {instal} {insurer} को जाना चाहिए, नहीं जा रहा।",
              "Har mahine {instal} {insurer} ko jaana chaahiye, nahin ja raha.",
              "{instal} should go to {insurer} every month, and it is not going."),
            V("{name} {g_bol}, {d1} को किस्त फिर से रुक गई।",
              "{name} {g_bol}, {d1} ko kist phir se ruk gayi.",
              "This is {name}; the instalment failed again on {d1}."),
        ),
        L(
            V("खाता संख्या {acct} है और निर्देश {ref} पर दर्ज है।",
              "Khaata sankhya {acct} hai aur nirdesh {ref} par darj hai.",
              "The account number is {acct} and the instruction is recorded under {ref}."),
            V("{months} महीने से हर महीने {instal} जाना तय हुआ था।",
              "{months} mahine se har mahine {instal} jaana tay hua tha.",
              "For {months} months it was arranged that {instal} would go each month."),
        ),
        L(
            V("{d1} को खाते में पैसा था, फिर भी किस्त नहीं गई।",
              "{d1} ko khaate mein paisa tha, phir bhi kist nahin gayi.",
              "There was money in the account on {d1}, and still the instalment did not go."),
            V("ऊपर से {fine} जुर्माना भी काट लिया गया।",
              "Oopar se {fine} jurmaana bhi kaat liya gaya.",
              "On top of that, a penalty of {fine} was deducted."),
        ),
        OPT(
            V("{insurer} कहता है कि उनके पास कुछ नहीं आया।",
              "{insurer} kehta hai ki unke paas kuch nahin aaya.",
              "{insurer} says nothing reached them."),
            V("अगर {d2} तक किस्त न गई, तो पॉलिसी बंद हो जाएगी।",
              "Agar {d2} tak kist na gayi, to policy band ho jaayegi.",
              "If the instalment does not go by {d2}, the policy will lapse."),
        ),
        L(
            V("मैंने न निर्देश रद्द किया, न खाते में पैसा कम रखा।",
              "Maine na nirdesh radd kiya, na khaate mein paisa kam rakha.",
              "I did not cancel the instruction, nor let the balance run short."),
            V("{ref} अब भी चालू दिख रहा है, यह मैंने देख लिया।",
              "{ref} ab bhi chaalu dikh raha hai, yah maine dekh liya.",
              "{ref} still shows as active; I have checked."),
        ),
        OPT(
            V("{months} महीने में तीन बार ऐसा हो चुका है।",
              "{months} mahine mein teen baar aisa ho chuka hai.",
              "This has happened three times in {months} months."),
            V("हर बार {fine} अलग से कट जाता है।",
              "Har baar {fine} alag se kat jaata hai.",
              "Each time {fine} is deducted separately."),
        ),
        OPT(
            V("शाखा में पूछा तो कहा गया कि सिस्टम की दिक़्क़त है।",
              "Shaakha mein poochha to kaha gaya ki system ki dikkat hai.",
              "When I asked at the branch, I was told it is a system problem."),
            V("पर जुर्माना तो मुझसे ही लिया जा रहा है।",
              "Par jurmaana to mujhse hi liya ja raha hai.",
              "But the penalty is being taken from me all the same."),
        ),
        OPT(
            V("अगर निर्देश दोबारा लगाना हो, तो मैं फ़ॉर्म भर {g_dunga}।",
              "Agar nirdesh dobaara lagaana ho, to main form bhar {g_dunga}.",
              "If the instruction has to be set up again, I will fill the form."),
            V("पर {fine} वापस होना चाहिए, वह मेरी ग़लती नहीं थी।",
              "Par {fine} waapas hona chaahiye, wah meri galti nahin thi.",
              "But {fine} should be refunded; that was not my fault."),
        ),
        L(
            V("अगर {days} दिन में ठीक नहीं हुआ, तो मैं निर्देश बंद करवा {g_dunga}।",
              "Agar {days} din mein theek nahin hua, to main nirdesh band karva {g_dunga}.",
              "If it is not fixed within {days} days, I will have the instruction cancelled."),
            V("अगर {instal} {d2} से पहले चली जाए, तो पॉलिसी बच जाएगी।",
              "Agar {instal} {d2} se pehle chali jaaye, to policy bach jaayegi.",
              "If {instal} goes before {d2}, the policy will be saved."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया गया।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya gaya.",
              "Please tell me on {phone} what has been done about {ref}."),
            V("किस्त जाते ही {phone} पर ख़बर कर दीजिए।",
              "Kist jaate hi {phone} par khabar kar dijiye.",
              "As soon as the instalment goes, let me know on {phone}."),
        ),
    ])


def b_statement(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY),
        charge=rupees(rng.choice([100, 150, 250])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        app=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.choice([6, 12, 18, 24])),
        days=small(rng.choice([3, 5, 7, 10])), **g)


sc_statement = Scenario(
    "account_statement", "A stamped statement needed for a loan application",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_statement,
    [
        L(
            V("{greet}, {name} {g_bol}, खाते का विवरण चाहिए।",
              "{greet}, {name} {g_bol}, khaate ka vivaran chaahiye.",
              "{greet}, this is {name}; I need an account statement."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} hai.",
              "{greet}, this is {name} from {city}; the account is {acct}."),
            V("{d1} को आवेदन {app} दिया था, अब तक नहीं मिला।",
              "{d1} ko aavedan {app} diya tha, ab tak nahin mila.",
              "I gave application {app} on {d1} and have not received it yet."),
            V("{name} {g_bol}, {months} महीने का विवरण चाहिए, मुहर लगा हुआ।",
              "{name} {g_bol}, {months} mahine ka vivaran chaahiye, muhar laga hua.",
              "This is {name}; I need {months} months of statement, stamped."),
        ),
        L(
            V("खाता संख्या {acct} है और आवेदन {app} पर दर्ज है।",
              "Khaata sankhya {acct} hai aur aavedan {app} par darj hai.",
              "The account number is {acct} and it is recorded under {app}."),
            V("{months} महीने का चाहिए, {charge} शुल्क भी दे {g_chuka} हूँ।",
              "{months} mahine ka chaahiye, {charge} shulk bhi de {g_chuka} hoon.",
              "I need {months} months of it, and I have paid the {charge} fee."),
        ),
        L(
            V("{company} में लोन के लिए यही काग़ज़ माँगा जा रहा है।",
              "{company} mein loan ke liye yahi kaagaz maanga ja raha hai.",
              "This is the paper being asked for at {company} for a loan."),
            V("बिना मुहर वाला विवरण वे नहीं लेते।",
              "Bina muhar waala vivaran we nahin lete.",
              "They do not accept a statement without a stamp."),
        ),
        OPT(
            V("ऐप से निकाला था, पर उस पर मुहर नहीं लगती।",
              "App se nikaala tha, par us par muhar nahin lagti.",
              "I took one from the app, but that carries no stamp."),
            V("{d2} तक जमा करना है, उसके बाद आवेदन रद्द हो जाएगा।",
              "{d2} tak jama karna hai, uske baad aavedan radd ho jaayega.",
              "It has to be submitted by {d2}, after which the application lapses."),
        ),
        L(
            V("{acct} पर न कोई रोक है, न कोई बक़ाया है।",
              "{acct} par na koi rok hai, na koi bakaaya hai.",
              "There is no hold on {acct} and nothing outstanding."),
            V("{app} में सारी जानकारी सही भरी है, कुछ छूटा नहीं।",
              "{app} mein saari jaankaari sahi bhari hai, kuch chhoota nahin.",
              "All the information on {app} is correctly filled; nothing was left out."),
        ),
        OPT(
            V("शाखा में तीन बार जा {g_chuka} हूँ, हर बार कल कहा जाता है।",
              "Shaakha mein teen baar ja {g_chuka} hoon, har baar kal kaha jaata hai.",
              "I have been to the branch three times, and each time am told tomorrow."),
            V("{charge} तो उसी दिन काट लिया गया था।",
              "{charge} to usi din kaat liya gaya tha.",
              "The {charge} was deducted that very day."),
        ),
        OPT(
            V("अगर डाक से भेजना हो, तो पता मेरे खाते में दर्ज है।",
              "Agar daak se bhejna ho, to pata mere khaate mein darj hai.",
              "If it is to go by post, the address is on my account record."),
            V("या मैं ख़ुद आकर ले {g_jaunga}, जो आपको ठीक लगे।",
              "Ya main khud aakar le {g_jaunga}, jo aapko theek lage.",
              "Or I will come and collect it myself, whichever suits you."),
        ),
        OPT(
            V("{months} महीने से कम का चले, तो वह भी बता दीजिए।",
              "{months} mahine se kam ka chale, to wah bhi bata dijiye.",
              "If fewer than {months} months will do, tell me that too."),
            V("{company} ने यही अवधि माँगी है, इसलिए पूछ {g_raha} हूँ।",
              "{company} ne yahi avadhi maangi hai, isliye poochh {g_raha} hoon.",
              "{company} asked for exactly this period, which is why I ask."),
        ),
        L(
            V("अगर {days} दिन में विवरण नहीं मिला, तो लोन छूट जाएगा।",
              "Agar {days} din mein vivaran nahin mila, to loan chhoot jaayega.",
              "If the statement does not come within {days} days, the loan will be lost."),
            V("अगर {d2} से पहले मिल जाए, तो काम बन जाएगा।",
              "Agar {d2} se pehle mil jaaye, to kaam ban jaayega.",
              "If I get it before {d2}, it will work out."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} कब तक तैयार होगा।",
              "Kripya {phone} par bata dijiye ki {app} kab tak taiyaar hoga.",
              "Please tell me on {phone} by when {app} will be ready."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए।",
              "Taiyaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is ready, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_transfer, sc_nominee, sc_standing, sc_statement]
