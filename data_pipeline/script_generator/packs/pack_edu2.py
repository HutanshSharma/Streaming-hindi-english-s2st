# Education, second set: counselling, coaching, revaluation, transfer, loans.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_counselling(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        other=S.pick(rng, E.CITY), child=S.person(rng),
        rank=S.numeric_code(rng, 5, [5], style=st),
        fee=rupees(rng.choice([5000, 12000, 25000])),
        app=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([9, 10, 11]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([3, 5, 7])),
        marks=small(rng.randrange(72, 96)), **g)


sc_counselling = Scenario(
    "college_counselling", "A counselling seat allotment and the papers for it",
    ["documents", "numbers", "times", "amounts", "negation", "condition"],
    b_counselling,
    [
        L(
            V("{greet}, {name} {g_bol}, काउंसलिंग को लेकर पूछना है।",
              "{greet}, {name} {g_bol}, counselling ko lekar poochhna hai.",
              "{greet}, this is {name}; I want to ask about the counselling."),
            V("{greet}, मैं {name} {g_bol} {city} से, {child} की सीट के बारे में।",
              "{greet}, main {name} {g_bol} {city} se, {child} ki seat ke baare mein.",
              "{greet}, this is {name} from {city}, about {child}'s seat."),
            V("रैंक {rank} आई है, आवेदन संख्या {app} है।",
              "Rank {rank} aayi hai, aavedan sankhya {app} hai.",
              "The rank is {rank}, and the application number is {app}."),
            V("{name} {g_bol}, {d1} को सीट मिली थी, पर काग़ज़ जमा नहीं हो पा रहे।",
              "{name} {g_bol}, {d1} ko seat mili thi, par kaagaz jama nahin ho pa rahe.",
              "This is {name}; the seat came on {d1}, but the papers cannot be submitted."),
        ),
        L(
            V("आवेदन {app} पर रैंक {rank} दर्ज है, यही सही है।",
              "Aavedan {app} par rank {rank} darj hai, yahi sahi hai.",
              "Rank {rank} is recorded on application {app}, and that is correct."),
            V("{rank} पर {school} में सीट मिली है, {d1} को सूचना आई थी।",
              "{rank} par {school} mein seat mili hai, {d1} ko soochna aayi thi.",
              "At rank {rank} a seat came at {school}; the intimation arrived on {d1}."),
        ),
        L(
            V("बारहवीं में {marks} प्रतिशत थे, अंकपत्र भी लगा {g_chuka} हूँ।",
              "Baarahvin mein {marks} pratishat the, ankpatra bhi laga {g_chuka} hoon.",
              "There were {marks} per cent in the twelfth, and I have attached the marksheet."),
            V("{fee} भी {d1} को ही भर दी थी, रसीद मेरे पास है।",
              "{fee} bhi {d1} ko hi bhar di thi, raseed mere paas hai.",
              "I paid {fee} on {d1} itself, and I have the receipt."),
        ),
        OPT(
            V("{child} को {other} जाकर पढ़ना है, वहीं हॉस्टल भी देखा है।",
              "{child} ko {other} jaakar padhna hai, wahin hostel bhi dekha hai.",
              "{child} has to go to {other} to study, and we have looked at a hostel there."),
            V("{d2} तक रिपोर्ट न किया, तो सीट किसी और को चली जाएगी।",
              "{d2} tak report na kiya, to seat kisi aur ko chali jaayegi.",
              "If we do not report by {d2}, the seat will go to somebody else."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई जानकारी ग़लत भरी है।",
              "{app} mein na koi kaagaz kam hai, na koi jaankaari galat bhari hai.",
              "On {app} no paper is missing, and no information is wrongly filled."),
            V("{child} ने कहीं और सीट नहीं ली, {app} ही इकलौता आवेदन है।",
              "{child} ne kahin aur seat nahin li, {app} hi iklauta aavedan hai.",
              "{child} has not taken a seat anywhere else; {app} is the only application."),
        ),
        OPT(
            V("{school} का पोर्टल {days} दिन से खुल ही नहीं रहा।",
              "{school} ka portal {days} din se khul hi nahin raha.",
              "The {school} portal has not been opening for {days} days."),
            V("{time} के बाद कोशिश {g_karta} हूँ, तब भी वही दिक़्क़त आती है।",
              "{time} ke baad koshish {g_karta} hoon, tab bhi wahi dikkat aati hai.",
              "I try after {time}, and the same problem comes up."),
        ),
        OPT(
            V("{city} से {other} जाना है, टिकट भी पहले से करवानी पड़ेगी।",
              "{city} se {other} jaana hai, ticket bhi pehle se karvaani padegi.",
              "We have to travel from {city} to {other}, and the ticket has to be booked in advance."),
            V("अगर तारीख़ बढ़ सकती है तो {phone} पर बता दीजिए।",
              "Agar taareekh badh sakti hai to {phone} par bata dijiye.",
              "If the date can be extended, please tell me on {phone}."),
        ),
        OPT(
            V("{marks} प्रतिशत के बाद भी इतनी भागदौड़ करनी पड़ रही है।",
              "{marks} pratishat ke baad bhi itni bhaagdaud karni pad rahi hai.",
              "Even after {marks} per cent we are having to run around this much."),
            V("{fee} लौटने का सवाल ही नहीं, बस सीट पक्की हो जाए।",
              "{fee} lautne ka sawaal hi nahin, bas seat pakki ho jaaye.",
              "There is no question of {fee} coming back; the seat just needs to be secured."),
        ),
        L(
            V("अगर {days} दिन में काग़ज़ नहीं चढ़े, तो {rank} का कोई फ़ायदा नहीं रहेगा।",
              "Agar {days} din mein kaagaz nahin chadhe, to {rank} ka koi faayda nahin rahega.",
              "If the papers do not go up within {days} days, rank {rank} will count for nothing."),
            V("अगर {app} पर कुछ और चाहिए, तो आज ही बता दीजिए।",
              "Agar {app} par kuch aur chaahiye, to aaj hi bata dijiye.",
              "If anything more is needed for {app}, please tell me today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर क्या करना है।",
              "Kripya {phone} par bata dijiye ki {app} par kya karna hai.",
              "Please tell me on {phone} what is to be done about {app}."),
            V("काग़ज़ चढ़ते ही {phone} पर ख़बर कर दीजिए।",
              "Kaagaz chadhte hi {phone} par khabar kar dijiye.",
              "As soon as the papers go up, let me know on {phone}."),
        ),
    ])


def b_coaching(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        child=S.person(rng), locality=S.pick(rng, E.LOCALITY),
        fee=rupees(rng.choice([18000, 32000, 45000, 60000])),
        refund=rupees(rng.choice([6000, 12000, 20000])),
        app=S.numeric_code(rng, 7, [3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 11)),
        days=small(rng.choice([10, 15, 21])),
        time=clock(rng.choice([4, 5, 6]), rng.choice([0, 30]), "shaam"), **g)


sc_coaching = Scenario(
    "coaching_refund", "A coaching fee not refunded after leaving the batch",
    ["amounts", "organisations", "times", "digits", "negation", "condition"],
    b_coaching,
    [
        L(
            V("{greet}, {name} {g_bol}, कोचिंग की फ़ीस वापसी को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, coaching ki fees waapsi ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a coaching fee refund."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {child} का दाख़िला था।",
              "{greet}, main {name} {g_bol} {locality} se, {child} ka daakhila tha.",
              "{greet}, this is {name} from {locality}; {child} was enrolled."),
            V("{d1} को {fee} जमा की थी, रसीद संख्या {app} है।",
              "{d1} ko {fee} jama ki thi, raseed sankhya {app} hai.",
              "I paid {fee} on {d1}, and the receipt number is {app}."),
            V("{name} {g_bol}, {months} महीने बाद क्लास छोड़नी पड़ी।",
              "{name} {g_bol}, {months} mahine baad class chhodni padi.",
              "This is {name}; after {months} months we had to leave the classes."),
        ),
        L(
            V("रसीद {app} पर {fee} लिखी है, पूरी एक साथ ली गई थी।",
              "Raseed {app} par {fee} likhi hai, poori ek saath li gayi thi.",
              "The receipt {app} shows {fee}, taken in full at one go."),
            V("{months} महीने की पढ़ाई हुई, उसके हिसाब से {refund} बनते हैं।",
              "{months} mahine ki padhaai hui, uske hisaab se {refund} bante hain.",
              "{months} months of teaching took place, so {refund} is due back."),
        ),
        L(
            V("{child} का {school} में समय बदल गया, इसलिए आना मुश्किल हो गया।",
              "{child} ka {school} mein samay badal gaya, isliye aana mushkil ho gaya.",
              "{child}'s timings at {school} changed, which made coming difficult."),
            V("{time} वाली क्लास में पहुँचना ही नहीं हो पाता था।",
              "{time} waali class mein pahunchna hi nahin ho paata tha.",
              "It simply was not possible to reach the class at {time}."),
        ),
        OPT(
            V("{d1} को ही लिखित सूचना दे {g_chuka} हूँ, कॉपी मेरे पास है।",
              "{d1} ko hi likhit soochna de {g_chuka} hoon, copy mere paas hai.",
              "I gave written notice on {d1} itself, and I have a copy."),
            V("{d2} को दफ़्तर गया तो कहा गया कि नियम में वापसी नहीं है।",
              "{d2} ko daftar gaya to kaha gaya ki niyam mein waapsi nahin hai.",
              "When I went to the office on {d2}, I was told the rules allow no refund."),
        ),
        L(
            V("दाख़िले के समय ऐसा कोई नियम नहीं बताया गया था।",
              "Daakhile ke samay aisa koi niyam nahin bataaya gaya tha.",
              "No such rule was mentioned at the time of admission."),
            V("{app} पर भी कहीं नहीं लिखा कि {fee} वापस नहीं होगी।",
              "{app} par bhi kahin nahin likha ki {fee} waapas nahin hogi.",
              "Nowhere on {app} does it say that {fee} will not be refunded."),
        ),
        OPT(
            V("{child} ने {months} महीने में एक भी क्लास नहीं छोड़ी थी।",
              "{child} ne {months} mahine mein ek bhi class nahin chhodi thi.",
              "{child} did not miss a single class in those {months} months."),
            V("पढ़ाई से कोई शिकायत नहीं, बस समय नहीं मिल पा रहा।",
              "Padhaai se koi shikaayat nahin, bas samay nahin mil pa raha.",
              "There is no complaint about the teaching; it is only the timing."),
        ),
        OPT(
            V("{city} में बाक़ी संस्थान बाक़ी महीनों का पैसा लौटा देते हैं।",
              "{city} mein baaki sansthaan baaki maheenon ka paisa lauta dete hain.",
              "Other institutes in {city} return the money for the remaining months."),
            V("पूरा {fee} नहीं चाहिए, सिर्फ़ {refund} की बात कर {g_raha} हूँ।",
              "Poora {fee} nahin chaahiye, sirf {refund} ki baat kar {g_raha} hoon.",
              "I do not want the whole {fee}; I am only talking about {refund}."),
        ),
        OPT(
            V("अगर पैसा न लौटे तो बैच बदलकर {time} से पहले का दे दीजिए।",
              "Agar paisa na laute to batch badalkar {time} se pehle ka de dijiye.",
              "If the money cannot be returned, change the batch to one before {time}."),
            V("{locality} वाले केंद्र पर भी जगह हो तो चल जाएगा।",
              "{locality} waale kendra par bhi jagah ho to chal jaayega.",
              "If there is room at the centre in {locality}, that would work too."),
        ),
        L(
            V("अगर {days} दिन में {refund} नहीं मिले, तो मैं उपभोक्ता मंच जा {g_jaunga}।",
              "Agar {days} din mein {refund} nahin mile, to main upbhokta manch ja {g_jaunga}.",
              "If I do not get {refund} within {days} days, I will go to the consumer forum."),
            V("अगर बैच बदल जाए, तो मैं {refund} की बात छोड़ {g_dunga}।",
              "Agar batch badal jaaye, to main {refund} ki baat chhod {g_dunga}.",
              "If the batch is changed, I will drop the matter of {refund}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर क्या फ़ैसला हुआ।",
              "Kripya {phone} par bata dijiye ki {app} par kya faisla hua.",
              "Please tell me on {phone} what has been decided on {app}."),
            V("कुछ तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Kuch tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once something is settled, let me know on {phone}."),
        ),
    ])


def b_reval(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        roll=S.numeric_code(rng, 8, [4, 4], style=st),
        fee=rupees(rng.choice([600, 1000, 1500])),
        marks=small(rng.randrange(28, 48)),
        expected=small(rng.randrange(55, 78)),
        subject=S.pick(rng, E.DEPARTMENT),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_reval = Scenario(
    "exam_revaluation", "A revaluation result that has not come",
    ["numbers", "amounts", "organisations", "digits", "negation", "self-correction"],
    b_reval,
    [
        L(
            V("{greet}, {name} {g_bol}, पुनर्मूल्यांकन के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, punarmoolyaankan ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about a revaluation."),
            V("{greet}, मैं {name} {g_bol} {city} से, रोल नंबर {roll} है।",
              "{greet}, main {name} {g_bol} {city} se, roll number {roll} hai.",
              "{greet}, this is {name} from {city}; the roll number is {roll}."),
            V("{d1} को {fee} भरकर आवेदन किया था, अब तक नतीजा नहीं आया।",
              "{d1} ko {fee} bharkar aavedan kiya tha, ab tak nateeja nahin aaya.",
              "I applied on {d1} after paying {fee}, and no result has come yet."),
            V("{name} {g_bol}, {subject} में {marks} अंक आए हैं, यह ठीक नहीं लगता।",
              "{name} {g_bol}, {subject} mein {marks} ank aaye hain, yah theek nahin lagta.",
              "This is {name}; {marks} marks came in {subject}, which does not seem right."),
        ),
        L(
            V("रोल नंबर {roll} है और {subject} का पेपर दोबारा देखना है।",
              "Roll number {roll} hai aur {subject} ka paper dobaara dekhna hai.",
              "The roll number is {roll} and the {subject} paper is to be looked at again."),
            V("{fee} {d1} को ही जमा हो गई थी, रसीद मेरे पास है।",
              "{fee} {d1} ko hi jama ho gayi thi, raseed mere paas hai.",
              "{fee} was paid on {d1} itself, and I have the receipt."),
        ),
        L(
            V("बाक़ी विषयों में {expected} के आसपास अंक हैं, सिर्फ़ यही कम है।",
              "Baaki vishayon mein {expected} ke aaspaas ank hain, sirf yahi kam hai.",
              "In the other subjects the marks are around {expected}; only this one is low."),
            V("{marks} अंक दिखे थे, नहीं, सॉरी, उससे भी एक कम लिखा है।",
              "{marks} ank dikhe the, nahin, sorry, usse bhi ek kam likha hai.",
              "{marks} marks showed — no, sorry, it is written as one less than that."),
        ),
        OPT(
            V("{school} में अगले साल का दाख़िला इसी पर टिका है।",
              "{school} mein agle saal ka daakhila isi par tika hai.",
              "Next year's admission at {school} depends on this."),
            V("{d2} तक नतीजा न आया, तो फ़ॉर्म भरने का मौक़ा निकल जाएगा।",
              "{d2} tak nateeja na aaya, to form bharne ka mauka nikal jaayega.",
              "If the result does not come by {d2}, the chance to fill the form will be gone."),
        ),
        L(
            V("{roll} पर न कोई नक़ल का मामला है, न कोई रोक लगी है।",
              "{roll} par na koi nakal ka maamla hai, na koi rok lagi hai.",
              "There is no cheating case on {roll}, and no hold placed on it."),
            V("मैंने परीक्षा पूरी दी थी, एक भी प्रश्न छोड़ा नहीं था।",
              "Maine pareeksha poori di thi, ek bhi prashn chhoda nahin tha.",
              "I sat the whole examination and did not leave a single question."),
        ),
        OPT(
            V("{weeks} हफ़्ते से पोर्टल पर वही स्थिति दिख रही है।",
              "{weeks} hafte se portal par wahi sthiti dikh rahi hai.",
              "The same status has been showing on the portal for {weeks} weeks."),
            V("{city} के दफ़्तर में पूछा तो ऑनलाइन देखने को कह दिया।",
              "{city} ke daftar mein poochha to online dekhne ko kah diya.",
              "When I asked at the office in {city}, they told me to look online."),
        ),
        OPT(
            V("उत्तर पुस्तिका की कॉपी भी माँगी थी, वह भी नहीं मिली।",
              "Uttar pustika ki copy bhi maangi thi, wah bhi nahin mili.",
              "I had asked for a copy of the answer sheet too, and did not get that either."),
            V("अगर {fee} और लगेगी तो बता दीजिए, भर {g_dunga}।",
              "Agar {fee} aur lagegi to bata dijiye, bhar {g_dunga}.",
              "If another {fee} has to be paid, tell me and I will pay it."),
        ),
        OPT(
            V("{subject} मेरा सबसे अच्छा विषय रहा है, इसीलिए हैरानी हुई।",
              "{subject} mera sabse achchha vishay raha hai, isiliye hairaani hui.",
              "{subject} has always been my best subject, which is why I was surprised."),
            V("कक्षा में भी हमेशा {expected} से ऊपर आते रहे हैं।",
              "Kaksha mein bhi hamesha {expected} se oopar aate rahe hain.",
              "In class too the marks have always been above {expected}."),
        ),
        L(
            V("अगर {days} दिन में नतीजा नहीं आया, तो साल ख़राब हो जाएगा।",
              "Agar {days} din mein nateeja nahin aaya, to saal kharaab ho jaayega.",
              "If the result does not come within {days} days, the year will be wasted."),
            V("अगर {roll} पर कुछ अड़चन है, तो {phone} पर बता दीजिए।",
              "Agar {roll} par kuch adchan hai, to {phone} par bata dijiye.",
              "If there is any obstacle on {roll}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {roll} का नतीजा कब आएगा।",
              "Kripya {phone} par bata dijiye ki {roll} ka nateeja kab aayega.",
              "Please tell me on {phone} when the result for {roll} will come."),
            V("नतीजा आते ही {phone} पर ख़बर कर दीजिए।",
              "Nateeja aate hi {phone} par khabar kar dijiye.",
              "As soon as the result comes, let me know on {phone}."),
        ),
    ])


def b_tc(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), other=S.pick(rng, E.SCHOOL),
        city=S.pick(rng, E.CITY), child=S.person(rng),
        dues=rupees(rng.choice([2400, 4800, 7200])),
        fee=rupees(rng.choice([200, 500, 800])),
        app=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        cls=small(rng.randrange(4, 12)),
        days=small(rng.choice([5, 7, 10])),
        weeks=small(rng.randrange(2, 7)), **g)


sc_tc = Scenario(
    "transfer_certificate", "A school transfer certificate held back over dues",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_tc,
    [
        L(
            V("{greet}, {name} {g_bol}, स्थानांतरण प्रमाणपत्र चाहिए।",
              "{greet}, {name} {g_bol}, sthaanaantaran pramaanpatra chaahiye.",
              "{greet}, this is {name}; I need a transfer certificate."),
            V("{greet}, मैं {name} {g_bol} {city} से, {child} कक्षा {cls} में थी।",
              "{greet}, main {name} {g_bol} {city} se, {child} kaksha {cls} mein thi.",
              "{greet}, this is {name} from {city}; {child} was in class {cls}."),
            V("{d1} को आवेदन {app} दिया था, अब तक कुछ नहीं मिला।",
              "{d1} ko aavedan {app} diya tha, ab tak kuch nahin mila.",
              "I gave application {app} on {d1} and have received nothing yet."),
            V("{name} {g_bol}, {other} में दाख़िला हो चुका है, काग़ज़ रुका है।",
              "{name} {g_bol}, {other} mein daakhila ho chuka hai, kaagaz ruka hai.",
              "This is {name}; admission at {other} is done, and only the paper is held up."),
        ),
        L(
            V("आवेदन संख्या {app} है और {fee} भी जमा कर दिए थे।",
              "Aavedan sankhya {app} hai aur {fee} bhi jama kar diye the.",
              "The application number is {app} and {fee} was paid as well."),
            V("{child} कक्षा {cls} तक {school} में ही पढ़ी है।",
              "{child} kaksha {cls} tak {school} mein hi padhi hai.",
              "{child} studied at {school} right up to class {cls}."),
        ),
        L(
            V("{dues} बक़ाया बताया जा रहा है, जो मेरे हिसाब से भरा जा चुका है।",
              "{dues} bakaaya bataaya ja raha hai, jo mere hisaab se bhara ja chuka hai.",
              "{dues} is being shown as outstanding, which by my account has been paid."),
            V("{dues} की रसीद मेरे पास है, {d1} को ही दी गई थी।",
              "{dues} ki raseed mere paas hai, {d1} ko hi di gayi thi.",
              "I have the receipt for {dues}; it was issued on {d1} itself."),
        ),
        OPT(
            V("{other} वाले {d2} तक काग़ज़ माँग रहे हैं।",
              "{other} waale {d2} tak kaagaz maang rahe hain.",
              "The people at {other} want the paper by {d2}."),
            V("बिना प्रमाणपत्र के {child} की पढ़ाई रुकी हुई है।",
              "Bina pramaanpatra ke {child} ki padhaai ruki hui hai.",
              "Without the certificate, {child}'s schooling is at a standstill."),
        ),
        L(
            V("{school} की कोई किताब या सामान हमारे पास नहीं रह गया।",
              "{school} ki koi kitaab ya saamaan hamaare paas nahin reh gaya.",
              "No book or property of {school} is left with us."),
            V("न कोई फ़ीस बाक़ी है, न पुस्तकालय का कुछ लौटाना है।",
              "Na koi fees baaki hai, na pustakaalay ka kuch lautaana hai.",
              "No fee is outstanding, and nothing is to be returned to the library."),
        ),
        OPT(
            V("{weeks} हफ़्ते से दफ़्तर के चक्कर लगा {g_raha} हूँ।",
              "{weeks} hafte se daftar ke chakkar laga {g_raha} hoon.",
              "I have been making trips to the office for {weeks} weeks."),
            V("हर बार कहा जाता है कि प्रधानाचार्य के दस्तख़त बाक़ी हैं।",
              "Har baar kaha jaata hai ki pradhaanaachaary ke dastakhat baaki hain.",
              "Every time I am told the principal's signature is still pending."),
        ),
        OPT(
            V("{city} से बाहर जाना है, इसलिए जल्दी की ज़रूरत है।",
              "{city} se baahar jaana hai, isliye jaldi ki zaroorat hai.",
              "We have to move out of {city}, so there is some urgency."),
            V("{child} का एक साल पहले ही निकल चुका है।",
              "{child} ka ek saal pehle hi nikal chuka hai.",
              "{child} has already lost one year."),
        ),
        OPT(
            V("अगर {dues} सच में बाक़ी है, तो काग़ज़ पर दिखा दीजिए।",
              "Agar {dues} sach mein baaki hai, to kaagaz par dikha dijiye.",
              "If {dues} really is outstanding, show it to me on paper."),
            V("दिख जाए तो मैं आज ही {dues} भर {g_dunga}।",
              "Dikh jaaye to main aaj hi {dues} bhar {g_dunga}.",
              "If it is shown, I will pay {dues} today itself."),
        ),
        L(
            V("अगर {days} दिन में प्रमाणपत्र नहीं मिला, तो दाख़िला रद्द हो जाएगा।",
              "Agar {days} din mein pramaanpatra nahin mila, to daakhila radd ho jaayega.",
              "If the certificate does not come within {days} days, the admission will be cancelled."),
            V("अगर {app} पर कोई आपत्ति है, तो {phone} पर बता दीजिए।",
              "Agar {app} par koi aapatti hai, to {phone} par bata dijiye.",
              "If there is any objection on {app}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} कब तक बनेगा।",
              "Kripya {phone} par bata dijiye ki {app} kab tak banega.",
              "Please tell me on {phone} by when {app} will be ready."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए, मैं ले {g_jaunga}।",
              "Taiyaar hote hi {phone} par khabar kar dijiye, main le {g_jaunga}.",
              "As soon as it is ready, let me know on {phone} and I will collect it."),
        ),
    ])


def b_eduloan(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), school=S.pick(rng, E.SCHOOL),
        city=S.pick(rng, E.CITY), child=S.person(rng),
        loan=S.lakh_amount(rng, 3, 15)[0],
        rate=percent(rng.choice([17, 19, 21, 23])),
        fee=rupees(rng.choice([85000, 120000, 160000])),
        app=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 10)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_eduloan = Scenario(
    "education_loan", "An education loan held up past the fee deadline",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_eduloan,
    [
        L(
            V("{greet}, {name} {g_bol}, शिक्षा ऋण के बारे में बात करनी है।",
              "{greet}, {name} {g_bol}, shiksha rin ke baare mein baat karni hai.",
              "{greet}, this is {name}; I need to talk about an education loan."),
            V("{greet}, मैं {name} {g_bol} {city} से, आवेदन {app} के बारे में।",
              "{greet}, main {name} {g_bol} {city} se, aavedan {app} ke baare mein.",
              "{greet}, this is {name} from {city}, about application {app}."),
            V("{d1} को {loan} का आवेदन दिया था, {weeks} हफ़्ते हो गए।",
              "{d1} ko {loan} ka aavedan diya tha, {weeks} hafte ho gaye.",
              "I applied for {loan} on {d1}, and {weeks} weeks have passed."),
            V("{name} {g_bol}, {child} का दाख़िला {school} में हो चुका है।",
              "{name} {g_bol}, {child} ka daakhila {school} mein ho chuka hai.",
              "This is {name}; {child}'s admission at {school} is done."),
        ),
        L(
            V("आवेदन {app} है और रक़म {loan} की माँगी गई है।",
              "Aavedan {app} hai aur rakam {loan} ki maangi gayi hai.",
              "The application is {app} and the amount asked for is {loan}."),
            V("{school} की फ़ीस {fee} है, जो {d2} तक जमा करनी है।",
              "{school} ki fees {fee} hai, jo {d2} tak jama karni hai.",
              "The fee at {school} is {fee}, to be paid by {d2}."),
        ),
        L(
            V("ब्याज {rate} बताया गया था, वही काग़ज़ पर भी लिखा है।",
              "Byaaj {rate} bataaya gaya tha, wahi kaagaz par bhi likha hai.",
              "The interest was quoted at {rate}, and that is what is written on the paper too."),
            V("{bank} की शाखा में {d1} को सारे काग़ज़ दे {g_chuka} हूँ।",
              "{bank} ki shaakha mein {d1} ko saare kaagaz de {g_chuka} hoon.",
              "I handed over all the papers at the {bank} branch on {d1}."),
        ),
        OPT(
            V("{d2} तक फ़ीस न गई, तो {child} की सीट चली जाएगी।",
              "{d2} tak fees na gayi, to {child} ki seat chali jaayegi.",
              "If the fee does not go by {d2}, {child}'s seat will be lost."),
            V("{school} वाले रोज़ फ़ोन कर रहे हैं, जवाब नहीं बनता।",
              "{school} waale roz phone kar rahe hain, jawaab nahin banta.",
              "The people at {school} ring every day, and I have no answer to give."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई जानकारी छिपाई गई।",
              "{app} mein na koi kaagaz kam hai, na koi jaankaari chhupaayi gayi.",
              "On {app} no paper is missing, and nothing has been concealed."),
            V("मैंने {bank} के अलावा कहीं और आवेदन नहीं किया।",
              "Maine {bank} ke alaawa kahin aur aavedan nahin kiya.",
              "I have not applied anywhere other than {bank}."),
        ),
        OPT(
            V("शाखा कहती है कि फ़ाइल {city} के दफ़्तर में है।",
              "Shaakha kehti hai ki file {city} ke daftar mein hai.",
              "The branch says the file is at the office in {city}."),
            V("वहाँ से कोई सीधा जवाब नहीं मिल रहा।",
              "Wahaan se koi seedha jawaab nahin mil raha.",
              "No straight answer is coming from there."),
        ),
        OPT(
            V("{loan} से कम भी चल जाएगा, अगर पहली किस्त निकल जाए।",
              "{loan} se kam bhi chal jaayega, agar pehli kist nikal jaaye.",
              "Even less than {loan} will do, if the first instalment comes through."),
            V("{fee} का आधा भी {d2} तक चला जाए तो सीट बच जाएगी।",
              "{fee} ka aadha bhi {d2} tak chala jaaye to seat bach jaayegi.",
              "Even half of {fee} reaching by {d2} would save the seat."),
        ),
        OPT(
            V("ज़मानत के काग़ज़ भी तैयार हैं, जब कहें ले आ {g_jaunga}।",
              "Zamaanat ke kaagaz bhi taiyaar hain, jab kahen le aa {g_jaunga}.",
              "The security papers are ready too; I will bring them whenever you say."),
            V("{rate} पर कोई मोल-भाव नहीं कर {g_raha}, बस पैसा चाहिए।",
              "{rate} par koi mol-bhaav nahin kar {g_raha}, bas paisa chaahiye.",
              "I am not haggling over {rate}; I just need the money."),
        ),
        L(
            V("अगर {days} दिन में मंज़ूरी नहीं मिली, तो साल बेकार चला जाएगा।",
              "Agar {days} din mein manzoori nahin mili, to saal bekaar chala jaayega.",
              "If sanction does not come within {days} days, the year will be wasted."),
            V("अगर {app} पर कोई कमी है, तो {phone} पर बता दीजिए।",
              "Agar {app} par koi kami hai, to {phone} par bata dijiye.",
              "If anything is lacking on {app}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} कहाँ तक पहुँची।",
              "Kripya {phone} par bata dijiye ki {app} kahaan tak pahunchi.",
              "Please tell me on {phone} how far {app} has got."),
            V("मंज़ूरी मिलते ही {phone} पर ख़बर कर दीजिए।",
              "Manzoori milte hi {phone} par khabar kar dijiye.",
              "As soon as sanction comes, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_counselling, sc_coaching, sc_reval, sc_tc, sc_eduloan]
