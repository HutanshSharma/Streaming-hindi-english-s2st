# Schools, colleges, fees and certificates.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small, weekday


# --------------------------------------------------------------------------
# A school admission and the fee demanded for it
# --------------------------------------------------------------------------

def b_admission(rng):
    name, g, _ = S.gendered(rng)
    adm = rng.randrange(10, 60) * 1000
    tuition = rng.randrange(15, 60) * 100
    told = adm - rng.randrange(3, 15) * 1000
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), child=S.person(rng, "f"),
        cls=small(rng.randrange(1, 13)),
        adm=num(adm), told=num(max(5000, told)), tuition=num(tuition),
        d1=d1, d2=d2, phone=S.phone(rng),
        form=S.alpha_code(rng, 2, 5, [2, 3, 2]),
        days=small(rng.choice([3, 5, 7])),
        principal=S.person(rng), **g)


sc_admission = Scenario(
    "school_admission", "A school admission and the fee demanded",
    ["education", "amounts", "dates", "negation", "condition", "self-correction"],
    b_admission,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {school} में एडमिशन के बारे में पूछना था।",
              "{greet}, main {name} {g_bol}, {school} mein admission ke baare mein poochna tha.",
              "{greet}, this is {name}; I wanted to ask about admission at {school}."),
            V("{greet}, {name} {g_bol} {locality} से, बच्चे का दाख़िला करवाना है।",
              "{greet}, {name} {g_bol} {locality} se, bachche ka daakhila karvaana hai.",
              "{greet}, this is {name} from {locality}; I want to get my child admitted."),
        ),
        L(
            V("बच्चे का नाम {child} है, और क्लास {cls} में एडमिशन चाहिए।",
              "Bachche ka naam {child} hai, aur class {cls} mein admission chaahiye.",
              "The child's name is {child}, and I need admission in class {cls}."),
            V("{child} अभी क्लास {cls} में आ रही है, फ़ॉर्म नंबर {form} है।",
              "{child} abhi class {cls} mein aa rahi hai, form number {form} hai.",
              "{child} is now coming into class {cls}; the form number is {form}."),
        ),
        L(
            V("मुझे {told} बताया गया था, पर अब {adm} माँगे जा रहे हैं।",
              "Mujhe {told} bataaya gaya tha, par ab {adm} maange ja rahe hain.",
              "I was told {told}, but now {adm} is being asked for."),
            V("एडमिशन फ़ीस {told} नहीं, सॉरी, {told} ही बताई गई थी, और लिस्ट में {adm} है।",
              "Admission fees {told} nahin, sorry, {told} hi bataayi gayi thi, aur list mein {adm} hai.",
              "The admission fee is not {told} — sorry, {told} is what I was told — and the list says {adm}."),
        ),
        L(
            V("मासिक फ़ीस {tuition} अलग है, वो मुझे मंज़ूर है।",
              "Maasik fees {tuition} alag hai, wo mujhe manzoor hai.",
              "The monthly fee of {tuition} is separate, and that I accept."),
            V("{tuition} महीने की फ़ीस पर कोई सवाल नहीं, सवाल {adm} पर है।",
              "{tuition} mahine ki fees par koi sawaal nahin, sawaal {adm} par hai.",
              "I have no question about the monthly fee of {tuition}; the question is about the {adm}."),
        ),
        L(
            V("फ़ॉर्म मैंने {d1} को जमा किया था और रसीद भी ली थी।",
              "Form maine {d1} ko jama kiya tha aur raseed bhi li thi.",
              "I submitted the form on {d1} and took a receipt as well."),
            V("{d1} को ही सारे काग़ज़ दे {g_chuka} हूँ, कुछ बाक़ी नहीं है।",
              "{d1} ko hi saare kaagaz de {g_chuka} hoon, kuch baaki nahin hai.",
              "I handed in all the papers on {d1} itself; nothing is pending."),
        ),
        OPT(
            V("न मैंने ट्रांसपोर्ट लिया, न किताबें स्कूल से लेनी हैं, फिर {adm} किस बात के?",
              "Na maine transport liya, na kitaabein school se leni hain, phir {adm} kis baat ke?",
              "I have not taken transport and the books need not come from the school, so what is the {adm} for?"),
            V("{child} का पिछला रिकॉर्ड अच्छा है, और टीसी भी {d1} को लगा दी थी।",
              "{child} ka pichhla record achcha hai, aur TC bhi {d1} ko laga di thi.",
              "{child} has a good previous record, and I attached the transfer certificate on {d1} too."),
        ),
        OPT(
            V("प्रिंसिपल {principal} जी से {d2} को मिला था, उन्होंने देखने को कहा था।",
              "Principal {principal} ji se {d2} ko mila tha, unhone dekhne ko kaha tha.",
              "I met the principal, {principal}, on {d2}, and he said he would look into it."),
            V("{d2} तक सीट पक्की हो जाएगी, ऐसा ऑफ़िस से बताया गया था।",
              "{d2} tak seat pakki ho jaayegi, aisa office se bataaya gaya tha.",
              "The office had said the seat would be confirmed by {d2}."),
        ),
        OPT(
            V("अगर {adm} ही देना है तो कम से कम रसीद पर पूरा लिखा हो।",
              "Agar {adm} hi dena hai to kam se kam raseed par poora likha ho.",
              "If {adm} has to be paid, then at least let it be written in full on the receipt."),
            V("मैं {told} आज ही जमा करने को तैयार हूँ, बाक़ी पर बात कर लीजिए।",
              "Main {told} aaj hi jama karne ko taiyaar hoon, baaki par baat kar lijiye.",
              "I am ready to deposit {told} today itself; please discuss the rest."),
        ),
        L(
            V("अगर {days} दिन में सीट कन्फ़र्म नहीं हुई, तो मैं दूसरा स्कूल देख {g_lunga}।",
              "Agar {days} din mein seat confirm nahin hui, to main doosra school dekh {g_lunga}.",
              "If the seat is not confirmed within {days} days, I will look at another school."),
            V("कृपया {phone} पर बता दीजिए कि {child} का एडमिशन कब तक पक्का होगा।",
              "Kripya {phone} par bata dijiye ki {child} ka admission kab tak pakka hoga.",
              "Please tell me on {phone} by when the admission of {child} will be confirmed."),
        ),
    ],
)


# --------------------------------------------------------------------------
# An exam fee paid twice
# --------------------------------------------------------------------------

def b_exam(rng):
    name, g, _ = S.gendered(rng)
    fee = rng.choice([600, 850, 1200, 1500, 2200])
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        fee=num(fee), total=num(fee * 2),
        roll=S.numeric_code(rng, 8, [4, 4]),
        txn=S.numeric_code(rng, 12, [4, 4, 4]), d1=d1, d2=d2,
        bank=S.pick(rng, E.BANK), phone=S.phone(rng),
        subject=S.pick(rng, E.DEPARTMENT),
        days=small(rng.choice([3, 5, 7])),
        cls=small(rng.choice([10, 11, 12])), **g)


sc_exam = Scenario(
    "exam_fee", "An examination fee that got paid twice",
    ["education", "amounts", "digits", "negation", "condition", "self-correction"],
    b_exam,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, परीक्षा फ़ीस दो बार कट गई है।",
              "{greet}, main {name} {g_bol}, pareeksha fees do baar kat gayi hai.",
              "{greet}, this is {name}; the examination fee has been deducted twice."),
            V("{greet}, {name} {g_bol} {city} से, एग्ज़ाम फ़ॉर्म की फ़ीस को लेकर दिक़्क़त है।",
              "{greet}, {name} {g_bol} {city} se, exam form ki fees ko lekar dikkat hai.",
              "{greet}, this is {name} from {city}; there is a problem with the fee for the exam form."),
        ),
        L(
            V("रोल नंबर {roll} है, क्लास {cls} का फ़ॉर्म भरा था।",
              "Roll number {roll} hai, class {cls} ka form bhara tha.",
              "The roll number is {roll}; I filled in the form for class {cls}."),
            V("मेरा रोल नंबर {roll} है, {school} से फ़ॉर्म गया है।",
              "Mera roll number {roll} hai, {school} se form gaya hai.",
              "My roll number is {roll}; the form has gone from {school}."),
        ),
        L(
            V("फ़ीस {fee} थी, पर {d1} को खाते से {total} कट गए।",
              "Fees {fee} thi, par {d1} ko khaate se {total} kat gaye.",
              "The fee was {fee}, but on {d1} the account was debited {total}."),
            V("{total} नहीं, सॉरी, {fee} भरनी थी और {d1} को {total} कट गए, दो बार में।",
              "{total} nahin, sorry, {fee} bharni thi aur {d1} ko {total} kat gaye, do baar mein.",
              "Not {total} — sorry, {fee} was to be paid, and on {d1} {total} went in two goes."),
        ),
        L(
            V("पहली बार {d1} को पेमेंट फ़ेल दिखा, इसलिए दोबारा भरी थी।",
              "Pehli baar {d1} ko payment fail dikha, isliye dobaara bhari thi.",
              "The first time, on {d1}, the payment showed as failed, so I paid again."),
            V("{d1} को स्क्रीन पर एरर आया था, और {d2} को दोनों पेमेंट दिखने लगे।",
              "{d1} ko screen par error aaya tha, aur {d2} ko dono payment dikhne lage.",
              "On {d1} an error came on the screen, and on {d2} both payments started showing."),
        ),
        L(
            V("ट्रांज़ैक्शन नंबर {txn} है, पैसा {bank} से गया था।",
              "Transaction number {txn} hai, paisa {bank} se gaya tha.",
              "The transaction number is {txn}; the money went from {bank}."),
            V("{bank} के स्टेटमेंट में {txn} के साथ दोनों एंट्री दिख रही हैं।",
              "{bank} ke statement mein {txn} ke saath dono entry dikh rahi hain.",
              "In the {bank} statement both entries show, along with {txn}."),
        ),
        OPT(
            V("मैंने दो फ़ॉर्म नहीं भरे, रोल नंबर {roll} पर सिर्फ़ एक ही आवेदन गया था।",
              "Maine do form nahin bhare, roll number {roll} par sirf ek hi aavedan gaya tha.",
              "I did not fill in two forms; only one application went in under roll number {roll}."),
            V("न कोई अतिरिक्त विषय जोड़ा, न {subject} का कोई अलग फ़ॉर्म भरा।",
              "Na koi atirikt vishay joda, na {subject} ka koi alag form bhara.",
              "I added no extra subject, nor did I fill in a separate form for {subject}."),
        ),
        OPT(
            V("{school} के ऑफ़िस में {d2} को दिखाया था, उन्होंने बोर्ड पर डाल दिया।",
              "{school} ke office mein {d2} ko dikhaaya tha, unhone board par daal diya.",
              "I showed it at the {school} office on {d2}, and they put it on the board."),
            V("रसीद दोनों की मेरे पास हैं, {phone} पर भेज {g_sakta}।",
              "Raseed dono ki mere paas hain, {phone} par bhej {g_sakta}.",
              "I have both receipts and can send them from {phone}."),
        ),
        OPT(
            V("क्लास {cls} की परीक्षा नज़दीक है, इसलिए मैं बार-बार दफ़्तर नहीं आ {g_sakta}।",
              "Class {cls} ki pareeksha nazdeek hai, isliye main baar-baar daftar nahin aa {g_sakta}.",
              "The class {cls} examination is near, so I cannot keep coming to the office again and again."),
            V("{fee} का एडमिट कार्ड तो बन गया, बस दूसरा पैसा वापस चाहिए।",
              "{fee} ka admit card to ban gaya, bas doosra paisa waapas chaahiye.",
              "The admit card for the {fee} has been made; I just want the second payment back."),
        ),
        L(
            V("अगर {days} दिन में {fee} वापस नहीं आए, तो मैं लिखित आवेदन {g_dunga}।",
              "Agar {days} din mein {fee} waapas nahin aaye, to main likhit aavedan {g_dunga}.",
              "If the {fee} is not refunded within {days} days, I will put in a written application."),
            V("{days} दिन में रिफ़ंड करके {phone} पर मैसेज भेज दीजिए।",
              "{days} din mein refund karke {phone} par message bhej dijiye.",
              "Please refund it within {days} days and send a message to {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A scholarship that has not been credited
# --------------------------------------------------------------------------

def b_scholarship(rng):
    name, g, _ = S.gendered(rng)
    amount = rng.choice([8000, 12000, 15000, 20000, 25000])
    d1, d2 = S.two_dates(rng, 20, 60)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        village=S.pick(rng, E.VILLAGE), amount=num(amount),
        app=S.alpha_code(rng, 2, 8, [2, 4, 4]), d1=d1, d2=d2,
        bank=S.pick(rng, E.BANK), phone=S.phone(rng),
        cls=small(rng.choice([9, 10, 11, 12])),
        months=small(rng.randrange(2, 13)),
        father=S.person(rng, "m"), days=small(rng.choice([7, 10, 15])),
        income=num(rng.choice([80000, 120000, 150000])), **g)


sc_scholarship = Scenario(
    "scholarship", "A scholarship that has not been credited",
    ["education", "amounts", "digits", "negation", "condition", "self-correction"],
    b_scholarship,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {village} से, छात्रवृत्ति नहीं आई है।",
              "{greet}, main {name} {g_bol} {village} se, chhaatravritti nahin aayi hai.",
              "{greet}, this is {name} from {village}; the scholarship has not come."),
            V("{greet}, {name} {g_bol}, स्कॉलरशिप के पैसे के बारे में पूछना था।",
              "{greet}, {name} {g_bol}, scholarship ke paise ke baare mein poochna tha.",
              "{greet}, this is {name}; I wanted to ask about the scholarship money."),
        ),
        L(
            V("आवेदन नंबर {app} है, और मैं क्लास {cls} में {g_padhta} हूँ।",
              "Aavedan number {app} hai, aur main class {cls} mein {g_padhta} hoon.",
              "The application number is {app}, and I am in class {cls}."),
            V("मेरा एप्लिकेशन {app} है, {school} से फ़ॉर्म भरा था।",
              "Mera application {app} hai, {school} se form bhara tha.",
              "My application is {app}; the form was filled in through {school}."),
        ),
        L(
            V("फ़ॉर्म {d1} को भरा था और स्कूल ने {d2} को वेरिफ़ाई कर दिया था।",
              "Form {d1} ko bhara tha aur school ne {d2} ko verify kar diya tha.",
              "I filled in the form on {d1}, and the school verified it on {d2}."),
            V("{d2} को स्टेटस अप्रूव्ड हो गया था, पर पैसा अब तक नहीं आया।",
              "{d2} ko status approved ho gaya tha, par paisa ab tak nahin aaya.",
              "On {d2} the status became approved, but the money has still not come."),
        ),
        L(
            V("रक़म {amount} की बननी थी, और {d1} को फ़ॉर्म डाले {months} महीने हो गए हैं।",
              "Raqam {amount} ki banni thi, aur {d1} ko form daale {months} mahine ho gaye hain.",
              "The amount was to be {amount}, and {months} months have passed since the form went in on {d1}."),
            V("{amount} नहीं, सॉरी, {d2} को पोर्टल पर {amount} ही लिखा था।",
              "{amount} nahin, sorry, {d2} ko portal par {amount} hi likha tha.",
              "Not {amount} — sorry, on {d2} the portal showed {amount}."),
        ),
        L(
            V("खाता {bank} में है और {name} के नाम पर ही है।",
              "Khaata {bank} mein hai aur {name} ke naam par hi hai.",
              "The account is at {bank} and it is in the name of {name}."),
            V("न खाता बंद है, न {father} जी के नाम पर है, मेरे ही नाम पर है।",
              "Na khaata band hai, na {father} ji ke naam par hai, mere hi naam par hai.",
              "The account is not closed, nor is it in the name of {father}; it is in my own name."),
        ),
        OPT(
            V("आय प्रमाण पत्र {income} का लगाया था, वो भी सही है।",
              "Aay pramaan patra {income} ka lagaaya tha, wo bhi sahi hai.",
              "I attached an income certificate for {income}, and that is correct too."),
            V("जाति और निवास दोनों प्रमाण पत्र {d1} को ही जमा कर दिए थे।",
              "Jaati aur nivaas dono pramaan patra {d1} ko hi jama kar diye the.",
              "I submitted both the caste and residence certificates on {d1} itself."),
        ),
        OPT(
            V("स्कूल वाले कहते हैं कि उनकी तरफ़ से {d2} को ही भेज दिया गया।",
              "School waale kehte hain ki unki taraf se {d2} ko hi bhej diya gaya.",
              "The school says it was sent from their side on {d2} itself."),
            V("{village} के और बच्चों का पैसा आ चुका है, बस मेरा रुका है।",
              "{village} ke aur bachchon ka paisa aa chuka hai, bas mera ruka hai.",
              "The money for other children from {village} has come; only mine is held up."),
        ),
        OPT(
            V("किताबें और फ़ीस इसी {amount} के भरोसे रुकी हुई हैं।",
              "Kitaabein aur fees isi {amount} ke bharose ruki hui hain.",
              "The books and the fee are being held up on the strength of this {amount}."),
            V("अगर कोई काग़ज़ और चाहिए तो {phone} पर बता दीजिए।",
              "Agar koi kaagaz aur chaahiye to {phone} par bata dijiye.",
              "If any other paper is needed, please tell me on {phone}."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं आया, तो मैं ज़िला कार्यालय {g_jaunga}।",
              "Agar {days} din mein paisa nahin aaya, to main zila kaaryaalay {g_jaunga}.",
              "If the money does not come within {days} days, I will go to the district office."),
            V("{days} दिन में स्टेटस ठीक कीजिए और {app} पर अपडेट डाल दीजिए।",
              "{days} din mein status theek kijiye aur {app} par update daal dijiye.",
              "Please correct the status within {days} days and put an update on {app}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A hostel room and the mess charges
# --------------------------------------------------------------------------

def b_hostel(rng):
    name, g, _ = S.gendered(rng)
    hostel_fee = rng.randrange(18, 60) * 1000
    mess = rng.randrange(25, 45) * 100
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        village=S.pick(rng, E.VILLAGE), fee=num(hostel_fee), mess=num(mess),
        room=S.numeric_code(rng, 3), d1=d1, d2=d2,
        warden=S.person(rng), phone=S.phone(rng),
        km=small(rng.choice([25, 40, 60, 90])),
        days=small(rng.choice([3, 5, 7])),
        rcpt=S.alpha_code(rng, 2, 5, [2, 3, 2]),
        months=small(rng.randrange(2, 13)), **g)


sc_hostel = Scenario(
    "hostel_room", "A hostel seat paid for but not allotted",
    ["education", "amounts", "dates", "negation", "condition", "self-correction"],
    b_hostel,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {village} से, हॉस्टल की सीट के बारे में।",
              "{greet}, main {name} {g_bol} {village} se, hostel ki seat ke baare mein.",
              "{greet}, this is {name} from {village}, calling about a hostel seat."),
            V("{greet} {warden} जी, {name} {g_bol}, कमरा अब तक अलॉट नहीं हुआ।",
              "{greet} {warden} ji, {name} {g_bol}, kamra ab tak allot nahin hua.",
              "{greet} {warden}, this is {name}; the room has still not been allotted."),
        ),
        L(
            V("मैंने {d1} को {fee} हॉस्टल फ़ीस जमा कर दी थी।",
              "Maine {d1} ko {fee} hostel fees jama kar di thi.",
              "On {d1} I deposited the hostel fee of {fee}."),
            V("फ़ीस {fee} की थी, रसीद नंबर {rcpt}, तारीख़ {d1}।",
              "Fees {fee} ki thi, raseed number {rcpt}, taareekh {d1}.",
              "The fee was {fee}, receipt number {rcpt}, dated {d1}."),
        ),
        L(
            V("कमरा नंबर {room} मुझे {d2} को मिलना था, पर अब तक नहीं मिला।",
              "Kamra number {room} mujhe {d2} ko milna tha, par ab tak nahin mila.",
              "Room number {room} was to be given to me on {d2}, but it has not been given yet."),
            V("कमरा {room} नहीं, सॉरी, लिस्ट में {room} ही मेरे नाम के आगे लिखा है।",
              "Kamra {room} nahin, sorry, list mein {room} hi mere naam ke aage likha hai.",
              "Not room {room} — sorry, the list does say {room} against my name."),
        ),
        L(
            V("मेस के {mess} हर महीने अलग से लिए जा रहे हैं।",
              "Mess ke {mess} har mahine alag se liye ja rahe hain.",
              "The mess charges of {mess} are being taken separately every month."),
            V("{months} महीने से {mess} दे {g_raha} हूँ, जबकि कमरा मिला ही नहीं।",
              "{months} mahine se {mess} de {g_raha} hoon, jabki kamra mila hi nahin.",
              "For {months} months I have been paying {mess}, although I never got the room."),
        ),
        L(
            V("घर {km} किलोमीटर दूर है, {d1} से रोज़ आना-जाना मुमकिन नहीं है।",
              "Ghar {km} kilometre door hai, {d1} se roz aana-jaana mumkin nahin hai.",
              "Home is {km} kilometres away; since {d1} travelling every day has not been possible."),
            V("न मेरे पास {city} में कोई रिश्तेदार है, न {fee} के बाद इतना किराया दे {g_sakta}।",
              "Na mere paas {city} mein koi rishtedaar hai, na {fee} ke baad itna kiraaya de {g_sakta}.",
              "I have no relatives in {city}, and after paying {fee} I cannot afford that much rent either."),
        ),
        OPT(
            V("मैंने कोई फ़ीस बाक़ी नहीं रखी, {d1} को ही पूरी जमा कर दी थी।",
              "Maine koi fees baaki nahin rakhi, {d1} ko hi poori jama kar di thi.",
              "I have left no fee unpaid; I deposited it in full on {d1}."),
            V("न मैंने कोई नियम तोड़ा, न {warden} जी ने कभी शिकायत की।",
              "Na maine koi niyam toda, na {warden} ji ne kabhi shikaayat ki.",
              "I have broken no rule, and {warden} has never had a complaint."),
        ),
        OPT(
            V("{school} के ऑफ़िस में {d2} को तीन बार चक्कर लगा {g_chuka} हूँ।",
              "{school} ke office mein {d2} ko teen baar chakkar laga {g_chuka} hoon.",
              "I have been round to the {school} office three times since {d2}."),
            V("{km} किलोमीटर रोज़ आने-जाने में पढ़ाई का नुक़सान हो रहा है, क्लास भी छूट रही हैं।",
              "{km} kilometre roz aane-jaane mein padhaai ka nuksaan ho raha hai, class bhi choot rahi hain.",
              "Travelling {km} kilometres every day is costing me my studies, and I am missing classes too."),
        ),
        OPT(
            V("अगर कमरा {room} नहीं मिल सकता, तो कोई और कमरा दे दीजिए।",
              "Agar kamra {room} nahin mil sakta, to koi aur kamra de dijiye.",
              "If room {room} cannot be given, please give me some other room."),
            V("या फिर {fee} वापस कर दीजिए, मैं बाहर कमरा देख {g_lunga}।",
              "Ya phir {fee} waapas kar dijiye, main baahar kamra dekh {g_lunga}.",
              "Or else refund the {fee} and I will look for a room outside."),
        ),
        L(
            V("अगर {days} दिन में कमरा नहीं मिला, तो मैं प्रिंसिपल को लिखित {g_dunga}।",
              "Agar {days} din mein kamra nahin mila, to main principal ko likhit {g_dunga}.",
              "If I do not get a room within {days} days, I will put it in writing to the principal."),
            V("कृपया {phone} पर बता दीजिए कि {d2} के बाद क्या हुआ है।",
              "Kripya {phone} par bata dijiye ki {d2} ke baad kya hua hai.",
              "Please tell me on {phone} what has happened since {d2}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A school bus fee and a route that changed
# --------------------------------------------------------------------------

def b_transport(rng):
    name, g, _ = S.gendered(rng)
    _h = rng.choice([7, 8])
    _m = rng.choice([0, 15, 30])
    fee = rng.randrange(8, 30) * 100
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), child=S.person(rng, "f"), fee=num(fee),
        d1=d1, d2=d2,
        t1=clock(_h, _m, "subah"), t2=clock(_h - 1, _m, "subah"),
        phone=S.phone(rng), driver=S.person(rng, "m"),
        cls=small(rng.randrange(1, 9)),
        km=small(rng.choice([3, 5, 8, 12])),
        days=small(rng.choice([3, 5, 7])),
        route=S.numeric_code(rng, 2), **g)


sc_transport = Scenario(
    "school_transport", "A school bus route and fee changed without notice",
    ["education", "times", "amounts", "negation", "condition", "self-correction"],
    b_transport,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {child} के स्कूल बस के बारे में बात करनी है।",
              "{greet}, main {name} {g_bol}, {child} ke school bus ke baare mein baat karni hai.",
              "{greet}, this is {name}; I need to talk about the school bus for {child}."),
            V("{greet}, {name} {g_bol} {locality} से, बस का रूट बदल दिया गया है।",
              "{greet}, {name} {g_bol} {locality} se, bus ka route badal diya gaya hai.",
              "{greet}, this is {name} from {locality}; the bus route has been changed."),
        ),
        L(
            V("{child} क्लास {cls} में पढ़ती है, रूट नंबर {route} था।",
              "{child} class {cls} mein padhti hai, route number {route} tha.",
              "{child} studies in class {cls}, and the route number was {route}."),
            V("रूट {route} पर बस आती थी, {locality} के मोड़ पर रुकती थी।",
              "Route {route} par bus aati thi, {locality} ke mod par rukti thi.",
              "The bus used to come on route {route} and stop at the turning in {locality}."),
        ),
        L(
            V("रूट {route} पर अब पिकअप {t2} कर दिया गया है, पहले {t1} था।",
              "Route {route} par ab pickup {t2} kar diya gaya hai, pehle {t1} tha.",
              "On route {route} the pickup has now been made {t2}; earlier it was {t1}."),
            V("टाइम {t1} नहीं, सॉरी, पहले {t1} ही था और अब रूट {route} पर {t2} कर दिया।",
              "Time {t1} nahin, sorry, pehle {t1} hi tha aur ab route {route} par {t2} kar diya.",
              "The time is not {t1} — sorry, it was {t1} earlier, and on route {route} it is now {t2}."),
        ),
        L(
            V("{cls} क्लास के बच्चे के लिए {t2} बहुत जल्दी है, अंधेरा रहता है।",
              "{cls} class ke bachche ke liye {t2} bahut jaldi hai, andhera rehta hai.",
              "For a child in class {cls}, {t2} is far too early; it is still dark."),
            V("स्टॉप भी {km} किलोमीटर दूर कर दिया, {child} इतना पैदल नहीं जा सकती।",
              "Stop bhi {km} kilometre door kar diya, {child} itna paidal nahin ja sakti.",
              "The stop has also been moved {km} kilometres away; {child} cannot walk that far."),
        ),
        L(
            V("फ़ीस {fee} महीना वैसी ही है, घटाई नहीं गई।",
              "Fees {fee} mahina waisi hi hai, ghataayi nahin gayi.",
              "The fee of {fee} a month is just the same; it has not been reduced."),
            V("न फ़ीस कम हुई, न {d1} से पहले कोई सूचना दी गई।",
              "Na fees kam hui, na {d1} se pehle koi soochna di gayi.",
              "The fee was not reduced, and no notice was given before {d1}."),
        ),
        OPT(
            V("ड्राइवर {driver} जी कहते हैं कि उन्हें ऊपर से ऐसा ही बोला गया है।",
              "Driver {driver} ji kehte hain ki unhein oopar se aisa hi bola gaya hai.",
              "The driver, {driver}, says he has been told this from above."),
            V("{d2} को स्कूल में बात की थी, उन्होंने ट्रांसपोर्ट इंचार्ज पर डाल दिया।",
              "{d2} ko school mein baat ki thi, unhone transport incharge par daal diya.",
              "I spoke at the school on {d2}, and they put it on the transport in-charge."),
        ),
        OPT(
            V("{locality} के और भी बच्चे इसी बस से जाते हैं, सबको दिक़्क़त है।",
              "{locality} ke aur bhi bachche isi bus se jaate hain, sabko dikkat hai.",
              "Other children from {locality} also go by this bus, and everyone is facing difficulty."),
            V("सर्दियों में {t2} पर बच्चे को भेजना ठीक नहीं लगता।",
              "Sardiyon mein {t2} par bachche ko bhejna theek nahin lagta.",
              "In winter it does not feel right to send a child out at {t2}."),
        ),
        OPT(
            V("या तो पुराना स्टॉप लौटाइए, या {fee} में कुछ कम कीजिए।",
              "Ya to purana stop lautaaiye, ya {fee} mein kuch kam kijiye.",
              "Either restore the old stop, or reduce the {fee} a little."),
            V("मैं {fee} देने को तैयार हूँ, बस टाइम {t1} कर दीजिए।",
              "Main {fee} dene ko taiyaar hoon, bas time {t1} kar dijiye.",
              "I am ready to pay the {fee}; just make the time {t1} again."),
        ),
        L(
            V("अगर {days} दिन में रूट ठीक नहीं हुआ, तो मैं बस बंद करवा {g_dunga}।",
              "Agar {days} din mein route theek nahin hua, to main bus band karva {g_dunga}.",
              "If the route is not corrected within {days} days, I will stop using the bus."),
            V("{days} दिन में जवाब दीजिए, {phone} पर कॉल करके बता दीजिए।",
              "{days} din mein jawaab dijiye, {phone} par call karke bata dijiye.",
              "Please reply within {days} days and call {phone} to let me know."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A certificate with a wrong date of birth
# --------------------------------------------------------------------------

def b_certificate(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        child=S.person(rng), d1=d1, d2=d2,
        dob1=S.a_date(rng), dob2=S.a_date(rng),
        roll=S.numeric_code(rng, 8, [4, 4]),
        year=num(rng.randrange(2008, 2016)),
        fee=num(rng.choice([200, 300, 500])), phone=S.phone(rng),
        father=S.person(rng, "m"),
        days=small(rng.choice([7, 10, 15])),
        cls=small(rng.choice([10, 12])), **g)


sc_certificate = Scenario(
    "certificate_correction", "A certificate with the wrong date of birth",
    ["education", "dates", "documents", "negation", "condition", "self-correction"],
    b_certificate,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, सर्टिफ़िकेट में जन्मतिथि ग़लत छपी है।",
              "{greet}, main {name} {g_bol}, certificate mein janmtithi galat chhapi hai.",
              "{greet}, this is {name}; the date of birth is printed wrongly on a certificate."),
            V("{greet}, {name} {g_bol} {city} से, {school} के सर्टिफ़िकेट में सुधार करवाना है।",
              "{greet}, {name} {g_bol} {city} se, {school} ke certificate mein sudhaar karvaana hai.",
              "{greet}, this is {name} from {city}; I need a correction on a certificate from {school}."),
        ),
        L(
            V("रोल नंबर {roll} है, क्लास {cls} की मार्कशीट है।",
              "Roll number {roll} hai, class {cls} ki marksheet hai.",
              "The roll number is {roll}; it is the class {cls} marksheet."),
            V("मार्कशीट {year} की है, रोल नंबर {roll}, नाम {child}।",
              "Marksheet {year} ki hai, roll number {roll}, naam {child}.",
              "The marksheet is from {year}, roll number {roll}, in the name of {child}."),
        ),
        L(
            V("जन्मतिथि {dob1} छपी है, जबकि सही {dob2} है।",
              "Janmtithi {dob1} chhapi hai, jabki sahi {dob2} hai.",
              "The date of birth is printed as {dob1}, whereas the correct one is {dob2}."),
            V("तारीख़ {dob1} नहीं, सॉरी, {dob2} होनी चाहिए थी, आधार में भी यही है।",
              "Taareekh {dob1} nahin, sorry, {dob2} honi chaahiye thi, aadhaar mein bhi yahi hai.",
              "The date is not {dob1} — sorry, it should have been {dob2}, and the Aadhaar says the same."),
        ),
        L(
            V("पिता का नाम {father} है, वो तो ठीक छपा है।",
              "Pita ka naam {father} hai, wo to theek chhapa hai.",
              "The father's name is {father}, and that at least is printed correctly."),
            V("बाक़ी सब ठीक है, सिर्फ़ {dob1} वाली लाइन ग़लत है।",
              "Baaki sab theek hai, sirf {dob1} waali line galat hai.",
              "Everything else is right; only the line with {dob1} is wrong."),
        ),
        L(
            V("मैंने {d1} को सुधार का आवेदन दिया था और {fee} फ़ीस भी जमा की थी।",
              "Maine {d1} ko sudhaar ka aavedan diya tha aur {fee} fees bhi jama ki thi.",
              "I submitted a correction application on {d1} and paid the fee of {fee} as well."),
            V("{d1} से {d2} तक दो बार पूछ {g_chuka} हूँ, कोई जवाब नहीं मिला।",
              "{d1} se {d2} tak do baar pooch {g_chuka} hoon, koi jawaab nahin mila.",
              "Between {d1} and {d2} I have asked twice, and got no reply."),
        ),
        OPT(
            V("जन्म प्रमाण पत्र की कॉपी भी {d1} को लगा दी थी।",
              "Janm pramaan patra ki copy bhi {d1} ko laga di thi.",
              "I attached a copy of the birth certificate on {d1} as well."),
            V("न {school} के रिकॉर्ड में कोई और तारीख़ है, न आधार में, हर जगह {dob2} ही है।",
              "Na {school} ke record mein koi aur taareekh hai, na aadhaar mein, har jagah {dob2} hi hai.",
              "There is no other date in the records of {school} nor on the Aadhaar; everywhere it is {dob2}."),
        ),
        OPT(
            V("नौकरी के फ़ॉर्म में {dob2} ही भरनी है, इसलिए जल्दी चाहिए।",
              "Naukri ke form mein {dob2} hi bharni hai, isliye jaldi chaahiye.",
              "The job form requires {dob2}, which is why I need it quickly."),
            V("पासपोर्ट का काम भी {dob1} की वजह से अटका हुआ है।",
              "Passport ka kaam bhi {dob1} ki wajah se atka hua hai.",
              "The passport work is also held up because of {dob1}."),
        ),
        OPT(
            V("अगर कोई और काग़ज़ चाहिए तो {phone} पर बता दीजिए।",
              "Agar koi aur kaagaz chaahiye to {phone} par bata dijiye.",
              "If any other paper is needed, please tell me on {phone}."),
            V("{fee} और लगती हो तो भी ठीक है, बस सुधार हो जाए।",
              "{fee} aur lagti ho to bhi theek hai, bas sudhaar ho jaaye.",
              "Even if another {fee} is required, that is fine; just let the correction be made."),
        ),
        L(
            V("अगर {days} दिन में सुधरा सर्टिफ़िकेट नहीं मिला, तो मैं बोर्ड ऑफ़िस {g_jaunga}।",
              "Agar {days} din mein sudhra certificate nahin mila, to main board office {g_jaunga}.",
              "If I do not get the corrected certificate within {days} days, I will go to the board office."),
            V("{days} दिन में बता दीजिए कि {roll} पर सुधार कब तक होगा।",
              "{days} din mein bata dijiye ki {roll} par sudhaar kab tak hoga.",
              "Please tell me within {days} days by when the correction on {roll} will be done."),
        ),
    ],
)


SCENARIOS = [sc_admission, sc_exam, sc_scholarship, sc_hostel, sc_transport,
             sc_certificate]


# Openers that do not begin with a greeting.
sc_admission.lines[0].variants += [
    V("{child} के एडमिशन के लिए अब {adm} माँगे जा रहे हैं, बात {told} की हुई थी।",
      "{child} ke admission ke liye ab {adm} maange ja rahe hain, baat {told} ki hui thi.",
      "Now {adm} is being asked for the admission of {child}, when {told} had been agreed."),
    V("{name} {g_bol}, {school} में क्लास {cls} का दाख़िला करवाना है।",
      "{name} {g_bol}, {school} mein class {cls} ka daakhila karvaana hai.",
      "This is {name}; I want to get an admission in class {cls} at {school}."),
]

sc_exam.lines[0].variants += [
    V("रोल नंबर {roll} की परीक्षा फ़ीस {d1} को दो बार कट गई।",
      "Roll number {roll} ki pareeksha fees {d1} ko do baar kat gayi.",
      "The examination fee for roll number {roll} was deducted twice on {d1}."),
    V("{name} {g_bol}, {school} के एग्ज़ाम फ़ॉर्म की फ़ीस वापस चाहिए।",
      "{name} {g_bol}, {school} ke exam form ki fees waapas chaahiye.",
      "This is {name}; I want a refund of the exam form fee at {school}."),
]

sc_scholarship.lines[0].variants += [
    V("आवेदन {app} पर छात्रवृत्ति का {amount} अब तक नहीं आया।",
      "Aavedan {app} par chhaatravritti ka {amount} ab tak nahin aaya.",
      "The scholarship of {amount} on application {app} has still not come."),
    V("{village} से {name} {g_bol}, क्लास {cls} की स्कॉलरशिप रुकी हुई है।",
      "{village} se {name} {g_bol}, class {cls} ki scholarship ruki hui hai.",
      "This is {name} from {village}; the class {cls} scholarship is held up."),
]

sc_hostel.lines[0].variants += [
    V("रसीद {rcpt} पर {fee} जमा है, और कमरा अब तक नहीं मिला।",
      "Raseed {rcpt} par {fee} jama hai, aur kamra ab tak nahin mila.",
      "The fee of {fee} is deposited on receipt {rcpt}, and I still have no room."),
    V("{village} से {name} {g_bol}, {school} के हॉस्टल की सीट चाहिए थी।",
      "{village} se {name} {g_bol}, {school} ke hostel ki seat chaahiye thi.",
      "This is {name} from {village}; I needed a hostel seat at {school}."),
]

sc_transport.lines[0].variants += [
    V("रूट {route} की बस का टाइम {t1} से {t2} कर दिया गया है।",
      "Route {route} ki bus ka time {t1} se {t2} kar diya gaya hai.",
      "The timing of the bus on route {route} has been moved from {t1} to {t2}."),
    V("{name} {g_bol}, {child} की स्कूल बस को लेकर दिक़्क़त है।",
      "{name} {g_bol}, {child} ki school bus ko lekar dikkat hai.",
      "This is {name}; there is a problem with the school bus for {child}."),
]

sc_certificate.lines[0].variants += [
    V("रोल नंबर {roll} की मार्कशीट पर जन्मतिथि {dob1} ग़लत छपी है।",
      "Roll number {roll} ki marksheet par janmtithi {dob1} galat chhapi hai.",
      "On the marksheet for roll number {roll}, the date of birth is wrongly printed as {dob1}."),
    V("{name} {g_bol}, {school} के सर्टिफ़िकेट में एक सुधार करवाना है।",
      "{name} {g_bol}, {school} ke certificate mein ek sudhaar karvaana hai.",
      "This is {name}; I need a correction on a certificate from {school}."),
]
