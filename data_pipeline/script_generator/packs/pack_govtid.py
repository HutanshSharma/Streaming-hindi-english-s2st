# Identity papers: Aadhaar, PAN, birth and income certificates, voter rolls.
#
# Most of the first hundred scenarios are complaints.  These are not: a speaker
# is applying for something, booking a slot or getting a detail corrected before
# it becomes a problem, which puts the verbs in a different place and gives the
# model something other than grievance to listen to.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_aadhaar(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        fee=rupees(rng.choice([50, 100, 125])), d1=d1, d2=d2,
        urn=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        new_phone=S.phone(rng, st), old_phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([7, 10, 15, 30])),
        bank=S.pick(rng, E.BANK), **g)


sc_aadhaar = Scenario(
    "aadhaar_mobile", "Linking a new mobile number to an Aadhaar record",
    ["documents", "digits", "times", "negation", "condition", "self-correction"],
    b_aadhaar,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, आधार में मोबाइल नंबर बदलवाना है।",
              "{greet}, main {name} {g_bol} {locality} se, aadhaar mein mobile number badalvaana hai.",
              "{greet}, this is {name} from {locality}; I need the mobile number changed on my Aadhaar."),
            V("{greet}, {name} {g_bol}, {d1} की अपॉइंटमेंट मिल सकती है क्या?",
              "{greet}, {name} {g_bol}, {d1} ki appointment mil sakti hai kya?",
              "{greet}, this is {name}; could I get an appointment on {d1}?"),
            V("मेरा एनरोलमेंट नंबर {urn} है, उसी पर नंबर अपडेट करवाना है।",
              "Mera enrolment number {urn} hai, usi par number update karvaana hai.",
              "My enrolment number is {urn}, and I need the number updated on it."),
            V("{name} {g_bol}, आधार से जुड़ा पुराना नंबर {old_phone} अब बंद हो चुका है।",
              "{name} {g_bol}, aadhaar se juda puraana number {old_phone} ab band ho chuka hai.",
              "This is {name}; the old number linked to my Aadhaar, {old_phone}, has been closed."),
        ),
        L(
            V("एनरोलमेंट नंबर {urn} है, और अपडेट की फ़ीस {fee} बताई गई है।",
              "Enrolment number {urn} hai, aur update ki fees {fee} bataayi gayi hai.",
              "The enrolment number is {urn}, and I am told the update fee is {fee}."),
            V("पिछली बार {urn} पर पता बदलवाया था, तब {fee} लगे थे।",
              "Pichhli baar {urn} par pata badalvaaya tha, tab {fee} lage the.",
              "Last time I had the address changed on {urn}, it cost {fee}."),
        ),
        L(
            V("नया नंबर {new_phone} जोड़ना है और पुराना {old_phone} हटा दीजिए।",
              "Naya number {new_phone} jodna hai aur puraana {old_phone} hata dijiye.",
              "The new number {new_phone} has to go on, and please remove the old one, {old_phone}."),
            V("नंबर {old_phone} दर्ज है, नहीं, सॉरी, अब {new_phone} चढ़ाना है।",
              "Number {old_phone} darj hai, nahin, sorry, ab {new_phone} chadhaana hai.",
              "The number on record is {old_phone} — no, sorry, it is {new_phone} that has to go on now."),
        ),
        OPT(
            V("{bank} वाले कह रहे हैं कि आधार पर चालू नंबर होना ज़रूरी है।",
              "{bank} waale keh rahe hain ki aadhaar par chaaloo number hona zaroori hai.",
              "The people at {bank} say a working number on the Aadhaar is necessary."),
            V("{d2} को बैंक में ओटीपी न आने की वजह से सारा काम रुक गया।",
              "{d2} ko bank mein OTP na aane ki wajah se saara kaam ruk gaya.",
              "On {d2} the whole thing stopped at the bank because no OTP came."),
        ),
        L(
            V("{urn} में न पता बदलना है, न नाम में सुधार, सिर्फ़ नंबर जोड़ना है।",
              "{urn} mein na pata badalna hai, na naam mein sudhaar, sirf number jodna hai.",
              "On {urn} neither the address nor the name needs changing; only the number has to go on."),
            V("{old_phone} अब मेरे पास नहीं है, इसलिए ओटीपी कहीं नहीं आ रहा।",
              "{old_phone} ab mere paas nahin hai, isliye OTP kahin nahin aa raha.",
              "I no longer have {old_phone}, so the OTP is not reaching me anywhere."),
        ),
        OPT(
            V("{locality} वाला सेवा केंद्र घर के पास है, वहीं का समय दे दीजिए।",
              "{locality} waala seva kendra ghar ke paas hai, wahin ka samay de dijiye.",
              "The service centre at {locality} is near my house; please give me a time there."),
            V("{time} के आसपास का स्लॉट मिल जाए तो छुट्टी नहीं लेनी पड़ेगी।",
              "{time} ke aaspaas ka slot mil jaaye to chhutti nahin leni padegi.",
              "If I can get a slot around {time}, I will not have to take leave."),
        ),
        OPT(
            V("सुना है {city} में यह काम अब ऑनलाइन भी होता है, तरीक़ा नहीं पता।",
              "Suna hai {city} mein yah kaam ab online bhi hota hai, tareeka nahin pata.",
              "I hear this is now done online in {city} too, but I do not know how."),
            V("{fee} ऑनलाइन भर दूँ, या केंद्र पर ही नक़द देना होगा?",
              "{fee} online bhar doon, ya kendra par hi nakad dena hoga?",
              "Should I pay the {fee} online, or will it have to be cash at the centre?"),
        ),
        OPT(
            V("{d1} को साथ में क्या-क्या लाना है, बता दीजिए, एक ही चक्कर लगे।",
              "{d1} ko saath mein kya-kya laana hai, bata dijiye, ek hi chakkar lage.",
              "Please tell me what to bring on {d1}, so it takes only one trip."),
            V("{urn} की रसीद और पुराना कार्ड, दोनों साथ ले {g_jaunga}।",
              "{urn} ki raseed aur puraana card, donon saath le {g_jaunga}.",
              "I will bring both the receipt for {urn} and the old card."),
        ),
        L(
            V("अगर {days} दिन में नंबर नहीं जुड़ा, तो बैंक का सारा काम अटक जाएगा।",
              "Agar {days} din mein number nahin juda, to bank ka saara kaam atak jaayega.",
              "If the number is not linked within {days} days, everything at the bank will be held up."),
            V("अगर {d1} को स्लॉट नहीं है, तो {d2} का दे दीजिए, मैं आ {g_jaunga}।",
              "Agar {d1} ko slot nahin hai, to {d2} ka de dijiye, main aa {g_jaunga}.",
              "If there is no slot on {d1}, give me one on {d2} and I will come."),
        ),
        L(
            V("अपॉइंटमेंट पक्की होते ही {new_phone} पर मैसेज भिजवा दीजिए।",
              "Appointment pakki hote hi {new_phone} par message bhijva dijiye.",
              "As soon as the appointment is confirmed, please have a message sent to {new_phone}."),
            V("कृपया {new_phone} पर बता दीजिए कि {time} वाला स्लॉट मिला या नहीं।",
              "Kripya {new_phone} par bata dijiye ki {time} waala slot mila ya nahin.",
              "Please tell me on {new_phone} whether the slot at {time} is available."),
        ),
    ])


def b_pan(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, father=S.person(rng, "m"), city=S.pick(rng, E.CITY),
        bank=S.pick(rng, E.BANK), fee=rupees(rng.choice([107, 110, 125])),
        d1=d1, d2=d2, ack=S.numeric_code(rng, 9, [3, 3, 3], style=st),
        pan=S.alpha_code(rng, 3, 4, [3, 4], style=st),
        phone=S.phone(rng, st), days=small(rng.choice([10, 15, 21, 30])),
        weeks=small(rng.randrange(2, 8)), **g)


sc_pan = Scenario(
    "pan_correction", "Getting a surname corrected on a PAN card",
    ["documents", "digits", "dates", "negation", "condition", "self-correction"],
    b_pan,
    [
        L(
            V("{greet}, {name} {g_bol}, पैन कार्ड में नाम की स्पेलिंग ठीक करवानी है।",
              "{greet}, {name} {g_bol}, PAN card mein naam ki spelling theek karvaani hai.",
              "{greet}, this is {name}; I need the spelling of my name corrected on my PAN card."),
            V("{greet}, मैं {name} {g_bol} {city} से, आवेदन {ack} के बारे में पूछना है।",
              "{greet}, main {name} {g_bol} {city} se, aavedan {ack} ke baare mein poochhna hai.",
              "{greet}, this is {name} from {city}; I need to ask about application {ack}."),
            V("पैन नंबर {pan} है और उसी में पिता का नाम ग़लत छपा है।",
              "PAN number {pan} hai aur usi mein pita ka naam galat chhapa hai.",
              "The PAN number is {pan}, and my father's name is printed wrongly on it."),
            V("{d1} को {fee} भर {g_chuka} हूँ, पर अब तक कार्ड नहीं आया।",
              "{d1} ko {fee} bhar {g_chuka} hoon, par ab tak card nahin aaya.",
              "I paid {fee} on {d1}, but the card has still not come."),
        ),
        L(
            V("आवेदन की पावती {ack} है, और फ़ीस {fee} जमा हो चुकी है।",
              "Aavedan ki paavti {ack} hai, aur fees {fee} jama ho chuki hai.",
              "The acknowledgement for the application is {ack}, and the fee of {fee} has been paid."),
            V("{ack} पर {d1} को आवेदन गया था, {fee} उसी दिन कट गए थे।",
              "{ack} par {d1} ko aavedan gaya tha, {fee} usi din kat gaye the.",
              "The application went in on {d1} under {ack}, and {fee} was deducted the same day."),
        ),
        L(
            V("कार्ड पर पिता का नाम {father} है, पर एक अक्षर ग़लत चढ़ा है।",
              "Card par pita ka naam {father} hai, par ek akshar galat chadha hai.",
              "My father's name on the card is {father}, but one letter has gone in wrongly."),
            V("नाम {father} लिखा है, नहीं, सॉरी, स्पेलिंग अलग है, बाक़ी सब ठीक है।",
              "Naam {father} likha hai, nahin, sorry, spelling alag hai, baaki sab theek hai.",
              "The name reads {father} — no, sorry, the spelling is different; everything else is right."),
        ),
        OPT(
            V("{bank} में खाता खुलवाने गया तो नाम न मिलने से फ़ॉर्म लौटा दिया।",
              "{bank} mein khaata khulvaane gaya to naam na milne se form lauta diya.",
              "When I went to open an account at {bank}, the form came back because the name did not match."),
            V("{d2} को मैंने सुधार के लिए मेल किया था, कोई जवाब नहीं आया।",
              "{d2} ko maine sudhaar ke liye mail kiya tha, koi jawaab nahin aaya.",
              "On {d2} I emailed asking for a correction, and no reply came."),
        ),
        L(
            V("{pan} में न पता बदलना है, न जन्मतिथि, सिर्फ़ स्पेलिंग ठीक करनी है।",
              "{pan} mein na pata badalna hai, na janmatithi, sirf spelling theek karni hai.",
              "On {pan} neither the address nor the date of birth needs changing; only the spelling."),
            V("मैंने फ़ॉर्म में कुछ ग़लत नहीं भरा था, {ack} की कॉपी मेरे पास है।",
              "Maine form mein kuch galat nahin bhara tha, {ack} ki copy mere paas hai.",
              "I filled nothing wrongly on the form; I have a copy of {ack}."),
        ),
        OPT(
            V("आधार में नाम सही है, बस {pan} में ही अलग चढ़ गया है।",
              "Aadhaar mein naam sahi hai, bas {pan} mein hi alag chadh gaya hai.",
              "The name is right on the Aadhaar; it is only on {pan} that it has gone in differently."),
            V("{weeks} हफ़्ते हो गए, स्थिति अब भी वही दिख रही है।",
              "{weeks} hafte ho gaye, sthiti ab bhi wahi dikh rahi hai.",
              "It has been {weeks} weeks, and the status still shows the same thing."),
        ),
        OPT(
            V("अगर {ack} पर दोबारा फ़ॉर्म भरना पड़े तो बता दीजिए, मैं भर {g_dunga}।",
              "Agar {ack} par dobaara form bharna pade to bata dijiye, main bhar {g_dunga}.",
              "If the form has to be filled again for {ack}, tell me and I will fill it."),
            V("{fee} दोबारा लगेगी या पहले वाली पावती {ack} से काम चल जाएगा?",
              "{fee} dobaara lagegi ya pehle waali paavti {ack} se kaam chal jaayega?",
              "Will {fee} be charged again, or will the earlier acknowledgement {ack} do?"),
        ),
        OPT(
            V("{city} वाले केंद्र पर जाकर भी करवा {g_sakta}, अगर ज़रूरी हो।",
              "{city} waale kendra par jaakar bhi karva {g_sakta}, agar zaroori ho.",
              "I can also get it done at the centre in {city}, if that is necessary."),
            V("काग़ज़ की कॉपी {phone} पर भेज दूँ या डाक से भिजवानी होगी?",
              "Kaagaz ki copy {phone} par bhej doon ya daak se bhijvaani hogi?",
              "Should I send a copy of the papers to {phone}, or will it have to go by post?"),
        ),
        L(
            V("अगर {days} दिन में कार्ड नहीं आया, तो बैंक का काम रुका रहेगा।",
              "Agar {days} din mein card nahin aaya, to bank ka kaam ruka rahega.",
              "If the card does not come within {days} days, the work at the bank will stay stuck."),
            V("{days} दिन में सुधार हो जाए तो {d2} तक मुझे कार्ड मिल जाएगा।",
              "{days} din mein sudhaar ho jaaye to {d2} tak mujhe card mil jaayega.",
              "If it is corrected within {days} days, I will have the card by {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ack} का क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ack} ka kya hua.",
              "Please tell me on {phone} what has happened with {ack}."),
            V("सुधार होते ही {phone} पर एक मैसेज डलवा दीजिए।",
              "Sudhaar hote hi {phone} par ek message dalva dijiye.",
              "As soon as it is corrected, please have a message sent to {phone}."),
        ),
    ])


def b_birth(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL),
        locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        child=S.person(rng), spouse=S.person(rng, "f"),
        fee=rupees(rng.choice([20, 50, 100])), d1=d1, d2=d2,
        reg=S.numeric_code(rng, 8, [4, 4], style=st),
        ward=small(rng.randrange(2, 60)), phone=S.phone(rng, st),
        days=small(rng.choice([7, 15, 21])),
        school=S.pick(rng, E.SCHOOL), **g)


sc_birth = Scenario(
    "birth_certificate", "Applying for a child's birth certificate",
    ["documents", "names", "dates", "digits", "negation", "condition"],
    b_birth,
    [
        L(
            V("{greet}, {name} {g_bol}, बच्चे का जन्म प्रमाणपत्र बनवाना है।",
              "{greet}, {name} {g_bol}, bachche ka janm pramaanpatra banvaana hai.",
              "{greet}, this is {name}; I need to get a birth certificate made for my child."),
            V("{greet}, मैं {name} {g_bol} {locality} से, रजिस्ट्रेशन {reg} के बारे में।",
              "{greet}, main {name} {g_bol} {locality} se, registration {reg} ke baare mein.",
              "{greet}, this is {name} from {locality}, about registration {reg}."),
            V("{d1} को {hospital} में बच्चे का जन्म हुआ था, पर्चा मेरे पास है।",
              "{d1} ko {hospital} mein bachche ka janm hua tha, parcha mere paas hai.",
              "The child was born at {hospital} on {d1}, and I have the slip."),
            V("{name} {g_bol}, मेरा घर वार्ड {ward} में पड़ता है, प्रमाणपत्र अब तक नहीं बना।",
              "{name} {g_bol}, mera ghar ward {ward} mein padta hai, pramaanpatra ab tak nahin bana.",
              "This is {name}; my house falls under ward {ward}, and the certificate is still not made."),
        ),
        L(
            V("रजिस्ट्रेशन नंबर {reg} है और फ़ीस {fee} जमा कर दी गई है।",
              "Registration number {reg} hai aur fees {fee} jama kar di gayi hai.",
              "The registration number is {reg} and the fee of {fee} has been paid."),
            V("{hospital} ने {reg} दिया था, {fee} वहीं काउंटर पर ले लिए गए।",
              "{hospital} ne {reg} diya tha, {fee} wahin counter par le liye gaye.",
              "{hospital} gave me {reg}, and {fee} was taken at the counter there."),
        ),
        L(
            V("बच्चे का नाम {child} दर्ज करवाना है, माँ का नाम {spouse} है।",
              "Bachche ka naam {child} darj karvaana hai, maan ka naam {spouse} hai.",
              "The child's name to be entered is {child}, and the mother's name is {spouse}."),
            V("{child} नाम रखा है, और जन्म की तारीख़ {d1} ही रहेगी।",
              "{child} naam rakha hai, aur janm ki taareekh {d1} hi rahegi.",
              "We have named the child {child}, and the date of birth will stay {d1}."),
        ),
        OPT(
            V("{school} में दाख़िले के लिए यही प्रमाणपत्र माँगा जा रहा है।",
              "{school} mein daakhile ke liye yahi pramaanpatra maanga ja raha hai.",
              "This is the certificate being asked for at {school} for admission."),
            V("{d2} तक काग़ज़ जमा न हुए तो सीट किसी और को चली जाएगी।",
              "{d2} tak kaagaz jama na hue to seat kisi aur ko chali jaayegi.",
              "If the papers are not submitted by {d2}, the seat will go to somebody else."),
        ),
        L(
            V("वार्ड {ward} के दफ़्तर में न फ़ाइल मिल रही है, न कोई जवाब दे रहा है।",
              "Ward {ward} ke daftar mein na file mil rahi hai, na koi jawaab de raha hai.",
              "At the ward {ward} office the file cannot be found and nobody is answering."),
            V("{reg} पर कोई कमी नहीं बताई गई, फिर भी काम आगे नहीं बढ़ा।",
              "{reg} par koi kami nahin bataayi gayi, phir bhi kaam aage nahin badha.",
              "No shortcoming was pointed out on {reg}, and still the work has not moved."),
        ),
        OPT(
            V("{hospital} से डिस्चार्ज का काग़ज़ भी लगा {g_chuka} हूँ।",
              "{hospital} se discharge ka kaagaz bhi laga {g_chuka} hoon.",
              "I have also attached the discharge paper from {hospital}."),
            V("{reg} के साथ माता-पिता दोनों का आधार और पता जमा हो चुका है।",
              "{reg} ke saath maata-pita donon ka aadhaar aur pata jama ho chuka hai.",
              "Both parents' Aadhaar and address have been submitted along with {reg}."),
        ),
        OPT(
            V("{locality} वाले दफ़्तर में दो बार चक्कर लगा {g_chuka} हूँ।",
              "{locality} waale daftar mein do baar chakkar laga {g_chuka} hoon.",
              "I have already made two trips to the office at {locality}."),
            V("अगर ऑनलाइन निकल सकता है तो {phone} पर लिंक भेज दीजिए।",
              "Agar online nikal sakta hai to {phone} par link bhej dijiye.",
              "If it can be issued online, please send the link to {phone}."),
        ),
        OPT(
            V("नाम की स्पेलिंग {child} ही रहे, बाद में सुधार न करवाना पड़े।",
              "Naam ki spelling {child} hi rahe, baad mein sudhaar na karvaana pade.",
              "Let the spelling stay exactly {child}, so it does not have to be corrected later."),
            V("{city} से बाहर जाना है, इसलिए जल्दी चाहिए।",
              "{city} se baahar jaana hai, isliye jaldi chaahiye.",
              "I have to go out of {city}, so I need it quickly."),
        ),
        L(
            V("अगर {days} दिन में प्रमाणपत्र नहीं मिला, तो दाख़िला छूट जाएगा।",
              "Agar {days} din mein pramaanpatra nahin mila, to daakhila chhoot jaayega.",
              "If the certificate does not come within {days} days, the admission will be missed."),
            V("अगर {reg} में कोई कमी है तो {phone} पर बता दीजिए, आज ही पूरी कर {g_dunga}।",
              "Agar {reg} mein koi kami hai to {phone} par bata dijiye, aaj hi poori kar {g_dunga}.",
              "If anything is missing on {reg}, tell me on {phone} and I will complete it today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d2} तक मिल जाएगा या नहीं।",
              "Kripya {phone} par bata dijiye ki {d2} tak mil jaayega ya nahin.",
              "Please tell me on {phone} whether I will get it by {d2}."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए, मैं ले {g_jaunga}।",
              "Taiyaar hote hi {phone} par khabar kar dijiye, main le {g_jaunga}.",
              "As soon as it is ready, let me know on {phone} and I will collect it."),
        ),
    ])


def b_voter(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 30)
    old, new = S.pick(rng, E.LOCALITY), S.pick(rng, E.LOCALITY)
    return dict(
        name=name, old=old, new=new, city=S.pick(rng, E.CITY),
        epic=S.alpha_code(rng, 3, 7, [3, 3, 4], style=st),
        booth=small(rng.randrange(5, 220)), d1=d1, d2=d2,
        phone=S.phone(rng, st), days=small(rng.choice([15, 21, 30, 45])),
        months=small(rng.randrange(2, 11)),
        apartment=S.pick(rng, E.APARTMENT), **g)


sc_voter = Scenario(
    "voter_shift", "Moving a voter record to a new address",
    ["documents", "places", "digits", "dates", "negation", "condition"],
    b_voter,
    [
        L(
            V("{greet}, {name} {g_bol}, वोटर लिस्ट में पता बदलवाना है।",
              "{greet}, {name} {g_bol}, voter list mein pata badalvaana hai.",
              "{greet}, this is {name}; I need my address changed on the voter list."),
            V("{greet}, मैं {name} {g_bol}, {old} से {new} शिफ़्ट हो {g_chuka} हूँ।",
              "{greet}, main {name} {g_bol}, {old} se {new} shift ho {g_chuka} hoon.",
              "{greet}, this is {name}; I have shifted from {old} to {new}."),
            V("मेरा वोटर कार्ड नंबर {epic} है, उसी में सुधार चाहिए।",
              "Mera voter card number {epic} hai, usi mein sudhaar chaahiye.",
              "My voter card number is {epic}, and I need a correction on it."),
            V("{name} {g_bol}, {d1} को फ़ॉर्म भरा था, अब तक कुछ नहीं हुआ।",
              "{name} {g_bol}, {d1} ko form bhara tha, ab tak kuch nahin hua.",
              "This is {name}; I filled the form on {d1} and nothing has happened yet."),
        ),
        L(
            V("कार्ड नंबर {epic} है और अभी बूथ {booth} में नाम चढ़ा है।",
              "Card number {epic} hai aur abhi booth {booth} mein naam chadha hai.",
              "The card number is {epic}, and the name is currently listed at booth {booth}."),
            V("{epic} पर {old} का पुराना पता दर्ज है, वही बदलना है।",
              "{epic} par {old} ka puraana pata darj hai, wahi badalna hai.",
              "The old address at {old} is recorded against {epic}, and that is what has to change."),
        ),
        L(
            V("अब मैं {apartment}, {new} में {months} महीने से रह {g_raha} हूँ।",
              "Ab main {apartment}, {new} mein {months} mahine se reh {g_raha} hoon.",
              "I have been living at {apartment} in {new} for {months} months now."),
            V("{new} का बिजली बिल और किरायानामा, दोनों {d1} को लगा दिए थे।",
              "{new} ka bijli bill aur kiraayanaama, donon {d1} ko laga diye the.",
              "I attached both the electricity bill and the rent agreement for {new} on {d1}."),
        ),
        OPT(
            V("बूथ {booth} अब घर से बहुत दूर पड़ता है, वोट डालना मुश्किल है।",
              "Booth {booth} ab ghar se bahut door padta hai, vote daalna mushkil hai.",
              "Booth {booth} is now very far from the house, which makes voting difficult."),
            V("{d2} को दोबारा फ़ॉर्म भरने को कहा गया, वह भी भर {g_chuka} हूँ।",
              "{d2} ko dobaara form bharne ko kaha gaya, wah bhi bhar {g_chuka} hoon.",
              "On {d2} I was told to fill the form again, and I have done that too."),
        ),
        L(
            V("{epic} में न नाम ग़लत है, न उम्र, सिर्फ़ पता पुराना चढ़ा है।",
              "{epic} mein na naam galat hai, na umar, sirf pata puraana chadha hai.",
              "On {epic} neither the name nor the age is wrong; only the address is the old one."),
            V("मैंने दूसरी जगह कोई नया कार्ड नहीं बनवाया, {epic} ही इकलौता है।",
              "Maine doosri jagah koi naya card nahin banvaaya, {epic} hi iklauta hai.",
              "I have not had a new card made anywhere else; {epic} is the only one."),
        ),
        OPT(
            V("{old} वाले बीएलओ कहते हैं कि फ़ाइल {new} भेज दी गई है।",
              "{old} waale BLO kehte hain ki file {new} bhej di gayi hai.",
              "The BLO at {old} says the file has been sent to {new}."),
            V("{new} वाले कहते हैं कि उन तक कुछ पहुँचा ही नहीं।",
              "{new} waale kehte hain ki un tak kuch pahuncha hi nahin.",
              "The people at {new} say nothing has reached them at all."),
        ),
        OPT(
            V("{city} में इसी पते पर बाक़ी सारे काग़ज़ बन चुके हैं।",
              "{city} mein isi pate par baaki saare kaagaz ban chuke hain.",
              "In {city} all my other papers have been made at this same address."),
            V("अगर बीएलओ को घर आना हो तो {phone} पर समय बता दें।",
              "Agar BLO ko ghar aana ho to {phone} par samay bata den.",
              "If the BLO needs to come home, let me know the time on {phone}."),
        ),
        OPT(
            V("परिवार के बाक़ी लोगों का पता {new} में चढ़ चुका है।",
              "Parivaar ke baaki logon ka pata {new} mein chadh chuka hai.",
              "The rest of the family's address has already been changed to {new}."),
            V("बस मेरा ही नाम {old} में रह गया है, वही हटवाना है।",
              "Bas mera hi naam {old} mein reh gaya hai, wahi hatvaana hai.",
              "Only my name is left at {old}, and that is what has to be removed."),
        ),
        L(
            V("अगर {days} दिन में पता नहीं बदला, तो अगली सूची छूट जाएगी।",
              "Agar {days} din mein pata nahin badla, to agli soochi chhoot jaayegi.",
              "If the address is not changed within {days} days, the next list will be missed."),
            V("अगर {epic} पर कुछ और चाहिए तो {phone} पर बता दीजिए।",
              "Agar {epic} par kuch aur chaahiye to {phone} par bata dijiye.",
              "If anything more is needed for {epic}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि बूथ {booth} से नाम कब हटेगा।",
              "Kripya {phone} par bata dijiye ki booth {booth} se naam kab hatega.",
              "Please tell me on {phone} when the name will be removed from booth {booth}."),
            V("सूची में नाम चढ़ते ही {phone} पर ख़बर कर दीजिए।",
              "Soochi mein naam chadhte hi {phone} par khabar kar dijiye.",
              "As soon as the name goes on the list, let me know on {phone}."),
        ),
    ])


def b_income(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, child=S.person(rng), village=S.pick(rng, E.VILLAGE),
        city=S.pick(rng, E.CITY), school=S.pick(rng, E.SCHOOL),
        income=rupees(rng.choice([48000, 72000, 96000, 120000])),
        fee=rupees(rng.choice([30, 40, 60])), d1=d1, d2=d2,
        app=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        phone=S.phone(rng, st), days=small(rng.choice([7, 10, 15, 21])),
        job=S.pick(rng, E.JOB_TITLE), **g)


sc_income = Scenario(
    "income_certificate", "An income certificate needed for a scholarship",
    ["documents", "amounts", "dates", "digits", "negation", "condition"],
    b_income,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, आय प्रमाणपत्र बनवाना है।",
              "{greet}, {name} {g_bol} {village} se, aay pramaanpatra banvaana hai.",
              "{greet}, this is {name} from {village}; I need an income certificate made."),
            V("{greet}, मैं {name} {g_bol}, आवेदन {app} की स्थिति पूछनी थी।",
              "{greet}, main {name} {g_bol}, aavedan {app} ki sthiti poochhni thi.",
              "{greet}, this is {name}; I wanted to ask about the status of application {app}."),
            V("{d1} को {fee} भरकर फ़ॉर्म जमा किया था, रसीद मेरे पास है।",
              "{d1} ko {fee} bharkar form jama kiya tha, raseed mere paas hai.",
              "I submitted the form on {d1} after paying {fee}, and I have the receipt."),
            V("{child} की छात्रवृत्ति के लिए यह प्रमाणपत्र {d2} तक चाहिए।",
              "{child} ki chhaatravritti ke liye yah pramaanpatra {d2} tak chaahiye.",
              "This certificate is needed by {d2} for {child}'s scholarship."),
        ),
        L(
            V("आवेदन संख्या {app} है, और {fee} उसी दिन जमा हो गए थे।",
              "Aavedan sankhya {app} hai, aur {fee} usi din jama ho gaye the.",
              "The application number is {app}, and {fee} was paid the same day."),
            V("{app} पर {d1} को फ़ॉर्म चढ़ा था, तब से कोई ख़बर नहीं।",
              "{app} par {d1} ko form chadha tha, tab se koi khabar nahin.",
              "The form went in under {app} on {d1}, and there has been no word since."),
        ),
        L(
            V("साल भर की आमदनी {income} है, मैं {job} का काम {g_karta} हूँ।",
              "Saal bhar ki aamdani {income} hai, main {job} ka kaam {g_karta} hoon.",
              "The yearly income is {income}; I work as {job}."),
            V("आमदनी {income} के क़रीब बैठती है, खेती से अलग कुछ नहीं है।",
              "Aamdani {income} ke kareeb baithti hai, kheti se alag kuch nahin hai.",
              "The income works out to around {income}; there is nothing apart from farming."),
        ),
        OPT(
            V("{school} वालों ने कहा है कि बिना इसके फ़ॉर्म नहीं लेंगे।",
              "{school} waalon ne kaha hai ki bina iske form nahin lenge.",
              "The people at {school} have said they will not take the form without it."),
            V("{d2} आख़िरी तारीख़ है, उसके बाद छात्रवृत्ति नहीं मिलेगी।",
              "{d2} aakhiri taareekh hai, uske baad chhaatravritti nahin milegi.",
              "{d2} is the last date; after that the scholarship will not be given."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई जानकारी ग़लत भरी है।",
              "{app} mein na koi kaagaz kam hai, na koi jaankaari galat bhari hai.",
              "On {app} no paper is missing, and no information has been filled wrongly."),
            V("मैंने {income} से ज़्यादा कहीं कुछ नहीं दिखाया, सब सही है।",
              "Maine {income} se zyaada kahin kuch nahin dikhaaya, sab sahi hai.",
              "I have shown nothing more than {income} anywhere; it is all correct."),
        ),
        OPT(
            V("{village} के पटवारी ने रिपोर्ट लगा दी है, यह उन्होंने बताया।",
              "{village} ke patwaari ne report laga di hai, yah unhone bataaya.",
              "The patwari at {village} has filed the report; he told me so himself."),
            V("तहसील में {app} की फ़ाइल किसके पास है, कोई बता नहीं पा रहा।",
              "Tehsil mein {app} ki file kiske paas hai, koi bata nahin pa raha.",
              "Nobody can say who is holding the file for {app} at the tehsil."),
        ),
        OPT(
            V("{city} तक आने-जाने में पूरा दिन लग जाता है।",
              "{city} tak aane-jaane mein poora din lag jaata hai.",
              "Going to {city} and back takes a whole day."),
            V("अगर ऑनलाइन निकल जाए तो {phone} पर भेज दीजिए।",
              "Agar online nikal jaaye to {phone} par bhej dijiye.",
              "If it can be issued online, please send it to {phone}."),
        ),
        OPT(
            V("{child} की पढ़ाई इसी छात्रवृत्ति पर टिकी है।",
              "{child} ki padhaai isi chhaatravritti par tiki hai.",
              "{child}'s studies depend on this scholarship."),
            V("पिछले साल भी {app} जैसा ही फ़ॉर्म भरा था, तब जल्दी बन गया था।",
              "Pichhle saal bhi {app} jaisa hi form bhara tha, tab jaldi ban gaya tha.",
              "Last year I filled a form just like {app}, and it was made quickly then."),
        ),
        L(
            V("अगर {days} दिन में प्रमाणपत्र नहीं बना, तो {d2} निकल जाएगी।",
              "Agar {days} din mein pramaanpatra nahin bana, to {d2} nikal jaayegi.",
              "If the certificate is not made within {days} days, {d2} will go past."),
            V("अगर {app} पर कुछ और लगाना है तो {phone} पर बता दीजिए।",
              "Agar {app} par kuch aur lagaana hai to {phone} par bata dijiye.",
              "If anything more has to be attached to {app}, tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} कब तक तैयार होगा।",
              "Kripya {phone} par bata dijiye ki {app} kab tak taiyaar hoga.",
              "Please tell me on {phone} by when {app} will be ready."),
            V("बन जाए तो {phone} पर ख़बर कर दीजिए, मैं ले {g_jaunga}।",
              "Ban jaaye to {phone} par khabar kar dijiye, main le {g_jaunga}.",
              "Once it is made, let me know on {phone} and I will collect it."),
        ),
    ])


def b_marriage(rng):
    name, g, gender = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 15, 60)
    spouse = S.person(rng, "f" if gender == "m" else "m")
    return dict(
        name=name, spouse=spouse, city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY),
        witness=S.person(rng), relative=S.pick(rng, E.RELATION_M),
        fee=rupees(rng.choice([100, 250, 500])), d1=d1, d2=d2,
        app=S.numeric_code(rng, 8, [4, 4], style=st),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        phone=S.phone(rng, st), days=small(rng.choice([10, 15, 30])),
        weeks=small(rng.randrange(2, 9)), **g)


sc_marriage = Scenario(
    "marriage_registration", "Booking a slot to register a marriage",
    ["documents", "names", "times", "dates", "negation", "condition"],
    b_marriage,
    [
        L(
            V("{greet}, {name} {g_bol}, विवाह पंजीकरण की अपॉइंटमेंट चाहिए।",
              "{greet}, {name} {g_bol}, vivaah panjeekaran ki appointment chaahiye.",
              "{greet}, this is {name}; I need an appointment for marriage registration."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {d2} का समय मिल सकता है?",
              "{greet}, main {name} {g_bol} {locality} se, {d2} ka samay mil sakta hai?",
              "{greet}, this is {name} from {locality}; could I get a time on {d2}?"),
            V("हमारी शादी {d1} को हुई थी, अब पंजीकरण करवाना है।",
              "Hamaari shaadi {d1} ko hui thi, ab panjeekaran karvaana hai.",
              "Our marriage took place on {d1}, and now it has to be registered."),
            V("{name} {g_bol}, आवेदन {app} भर {g_chuka} हूँ, तारीख़ नहीं मिल रही।",
              "{name} {g_bol}, aavedan {app} bhar {g_chuka} hoon, taareekh nahin mil rahi.",
              "This is {name}; I have filled application {app} but cannot get a date."),
        ),
        L(
            V("आवेदन संख्या {app} है और फ़ीस {fee} ऑनलाइन भर दी गई है।",
              "Aavedan sankhya {app} hai aur fees {fee} online bhar di gayi hai.",
              "The application number is {app} and the fee of {fee} has been paid online."),
            V("{app} पर {fee} कट चुके हैं, पर स्लॉट अब तक नहीं खुला।",
              "{app} par {fee} kat chuke hain, par slot ab tak nahin khula.",
              "{fee} has been deducted against {app}, but no slot has opened yet."),
        ),
        L(
            V("पति-पत्नी के नाम {name} और {spouse} हैं, दोनों साथ आएँगे।",
              "Pati-patni ke naam {name} aur {spouse} hain, donon saath aayenge.",
              "The names are {name} and {spouse}, and we will both come together."),
            V("दूसरा नाम {spouse} है, और शादी की तारीख़ {d1} ही रहेगी।",
              "Doosra naam {spouse} hai, aur shaadi ki taareekh {d1} hi rahegi.",
              "The other name is {spouse}, and the date of marriage will stay {d1}."),
        ),
        OPT(
            V("गवाह के तौर पर {witness} आएँगे, उनका आधार भी साथ होगा।",
              "Gawaah ke taur par {witness} aayenge, unka aadhaar bhi saath hoga.",
              "{witness} will come as a witness, and will bring their Aadhaar as well."),
            V("मेरे {relative} भी साथ आ सकते हैं, अगर दो गवाह चाहिए।",
              "Mere {relative} bhi saath aa sakte hain, agar do gawaah chaahiye.",
              "My {relative} can come along too, if two witnesses are needed."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई नाम ग़लत चढ़ा है।",
              "{app} mein na koi kaagaz kam hai, na koi naam galat chadha hai.",
              "On {app} no paper is missing, and no name has gone in wrongly."),
            V("हमने कहीं और आवेदन नहीं किया, {app} ही इकलौता है।",
              "Humne kahin aur aavedan nahin kiya, {app} hi iklauta hai.",
              "We have not applied anywhere else; {app} is the only one."),
        ),
        OPT(
            V("{weeks} हफ़्ते से पोर्टल पर कोई तारीख़ खुल ही नहीं रही।",
              "{weeks} hafte se portal par koi taareekh khul hi nahin rahi.",
              "For {weeks} weeks no date has opened on the portal at all."),
            V("{locality} वाले दफ़्तर में पूछा तो ऑनलाइन देखने को कह दिया।",
              "{locality} waale daftar mein poochha to online dekhne ko kah diya.",
              "When I asked at the office in {locality}, they told me to look online."),
        ),
        OPT(
            V("{time} के आसपास का समय मिल जाए तो दोनों पहुँच जाएँगे।",
              "{time} ke aaspaas ka samay mil jaaye to donon pahunch jaayenge.",
              "If we can get a time around {time}, both of us will get there."),
            V("{city} से बाहर रहते हैं, इसलिए तारीख़ पहले से पता होनी चाहिए।",
              "{city} se baahar rehte hain, isliye taareekh pehle se pata honi chaahiye.",
              "We live outside {city}, so we need to know the date in advance."),
        ),
        OPT(
            V("शादी का कार्ड और फ़ोटो, दोनों {app} के साथ लगा दिए हैं।",
              "Shaadi ka card aur photo, donon {app} ke saath laga diye hain.",
              "The wedding card and the photographs are both attached to {app}."),
            V("अगर और कोई काग़ज़ चाहिए तो {phone} पर बता दीजिए।",
              "Agar aur koi kaagaz chaahiye to {phone} par bata dijiye.",
              "If any other paper is needed, please tell me on {phone}."),
        ),
        L(
            V("अगर {days} दिन में तारीख़ नहीं मिली, तो वीज़ा का काम रुक जाएगा।",
              "Agar {days} din mein taareekh nahin mili, to visa ka kaam ruk jaayega.",
              "If we do not get a date within {days} days, the visa work will be held up."),
            V("अगर {d2} को जगह नहीं है, तो उसके बाद की कोई तारीख़ दे दीजिए।",
              "Agar {d2} ko jagah nahin hai, to uske baad ki koi taareekh de dijiye.",
              "If there is no room on {d2}, please give us any date after that."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर कब बुलाया जाएगा।",
              "Kripya {phone} par bata dijiye ki {app} par kab bulaaya jaayega.",
              "Please tell me on {phone} when we will be called for {app}."),
            V("तारीख़ तय होते ही {phone} पर मैसेज करवा दीजिए।",
              "Taareekh tay hote hi {phone} par message karva dijiye.",
              "As soon as the date is fixed, please have a message sent to {phone}."),
        ),
    ])


def b_dl(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        fee=rupees(rng.choice([200, 350, 600, 1000])), d1=d1, d2=d2,
        dl=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        app=S.numeric_code(rng, 8, [4, 4], style=st),
        time=clock(rng.choice([9, 10, 11]), rng.choice([0, 30]), "subah"),
        phone=S.phone(rng, st), days=small(rng.choice([7, 10, 15, 30])),
        company=S.pick(rng, E.COMPANY), **g)


sc_dl = Scenario(
    "licence_renewal", "Renewing a driving licence and booking the slot",
    ["documents", "digits", "times", "amounts", "negation", "condition"],
    b_dl,
    [
        L(
            V("{greet}, {name} {g_bol}, ड्राइविंग लाइसेंस का नवीनीकरण करवाना है।",
              "{greet}, {name} {g_bol}, driving licence ka naveeneekaran karvaana hai.",
              "{greet}, this is {name}; I need to get my driving licence renewed."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {d1} का स्लॉट चाहिए था।",
              "{greet}, main {name} {g_bol} {locality} se, {d1} ka slot chaahiye tha.",
              "{greet}, this is {name} from {locality}; I wanted a slot on {d1}."),
            V("मेरा लाइसेंस नंबर {dl} है और वह {d1} को ख़त्म हो रहा है।",
              "Mera licence number {dl} hai aur wah {d1} ko khatm ho raha hai.",
              "My licence number is {dl} and it expires on {d1}."),
            V("{name} {g_bol}, आवेदन {app} पर {fee} भर {g_chuka} हूँ।",
              "{name} {g_bol}, aavedan {app} par {fee} bhar {g_chuka} hoon.",
              "This is {name}; I have paid {fee} against application {app}."),
        ),
        L(
            V("लाइसेंस नंबर {dl} है, और आवेदन {app} पर दर्ज हो चुका है।",
              "Licence number {dl} hai, aur aavedan {app} par darj ho chuka hai.",
              "The licence number is {dl}, and it has gone on record under application {app}."),
            V("{app} पर {fee} कट गए, पर स्लॉट की कोई तारीख़ नहीं दिखी।",
              "{app} par {fee} kat gaye, par slot ki koi taareekh nahin dikhi.",
              "{fee} was deducted against {app}, but no slot date showed up."),
        ),
        L(
            V("{dl} पर पता पुराना चढ़ा है, उसे भी {locality} करवाना है।",
              "{dl} par pata puraana chadha hai, use bhi {locality} karvaana hai.",
              "The address on {dl} is the old one, and that has to be changed to {locality} as well."),
            V("सिर्फ़ तारीख़ बढ़वानी है, {dl} में और कोई बदलाव नहीं चाहिए।",
              "Sirf taareekh badhvaani hai, {dl} mein aur koi badlaav nahin chaahiye.",
              "Only the date has to be extended; no other change is needed on {dl}."),
        ),
        OPT(
            V("{company} में गाड़ी चलाने का काम है, लाइसेंस रुका तो नौकरी अटकेगी।",
              "{company} mein gaadi chalaane ka kaam hai, licence ruka to naukri atkegi.",
              "My work at {company} is driving, so if the licence is held up the job suffers."),
            V("{d2} से नई ड्यूटी शुरू हो रही है, उससे पहले चाहिए।",
              "{d2} se nayi duty shuru ho rahi hai, usse pehle chaahiye.",
              "A new duty starts from {d2}, and I need it before then."),
        ),
        L(
            V("{dl} पर न कोई चालान बक़ाया है, न कोई मुक़दमा दर्ज है।",
              "{dl} par na koi chaalaan bakaaya hai, na koi mukadma darj hai.",
              "There is no pending challan on {dl}, and no case registered either."),
            V("{app} में सारे काग़ज़ लग चुके हैं, कुछ भी कम नहीं है।",
              "{app} mein saare kaagaz lag chuke hain, kuch bhi kam nahin hai.",
              "All the papers are attached to {app}; nothing at all is missing."),
        ),
        OPT(
            V("सुना है {dl} जैसा नवीनीकरण अब आधार से घर बैठे भी हो जाता है।",
              "Suna hai {dl} jaisa naveeneekaran ab aadhaar se ghar baithe bhi ho jaata hai.",
              "I hear a renewal like {dl} can now be done from home with Aadhaar."),
            V("अगर ऐसा है तो {app} पर वही तरीक़ा लगा दीजिए।",
              "Agar aisa hai to {app} par wahi tareeka laga dijiye.",
              "If that is so, please apply the same method to {app}."),
        ),
        OPT(
            V("{time} वाला स्लॉट मिल जाए तो दफ़्तर से आधे दिन में लौट आऊँगा।",
              "{time} waala slot mil jaaye to daftar se aadhe din mein laut aaoonga.",
              "If I get the slot at {time}, I can be back from the office in half a day."),
            V("{city} के केंद्र पर भीड़ बहुत रहती है, इसलिए समय पक्का चाहिए।",
              "{city} ke kendra par bheed bahut rehti hai, isliye samay pakka chaahiye.",
              "The centre in {city} is very crowded, so I need the time confirmed."),
        ),
        OPT(
            V("मेडिकल सर्टिफ़िकेट भी {d1} से पहले बनवा {g_lunga}।",
              "Medical certificate bhi {d1} se pehle banva {g_lunga}.",
              "I will get the medical certificate made before {d1} as well."),
            V("{fee} की रसीद साथ ले {g_jaunga}, अगर वहाँ माँगी जाए।",
              "{fee} ki raseed saath le {g_jaunga}, agar wahaan maangi jaaye.",
              "I will take the receipt for {fee} along, in case it is asked for there."),
        ),
        L(
            V("अगर {days} दिन में नवीनीकरण नहीं हुआ, तो गाड़ी चलाना बंद करना पड़ेगा।",
              "Agar {days} din mein naveeneekaran nahin hua, to gaadi chalaana band karna padega.",
              "If the renewal is not done within {days} days, I will have to stop driving."),
            V("अगर {d1} को जगह न हो, तो {d2} का स्लॉट दे दीजिए।",
              "Agar {d1} ko jagah na ho, to {d2} ka slot de dijiye.",
              "If there is no room on {d1}, please give me a slot on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर कब आना है।",
              "Kripya {phone} par bata dijiye ki {app} par kab aana hai.",
              "Please tell me on {phone} when I am to come for {app}."),
            V("स्लॉट तय होते ही {phone} पर मैसेज भिजवा दीजिए।",
              "Slot tay hote hi {phone} par message bhijva dijiye.",
              "As soon as the slot is fixed, please have a message sent to {phone}."),
        ),
    ])


SCENARIOS = [sc_aadhaar, sc_pan, sc_birth, sc_voter, sc_income, sc_marriage,
             sc_dl]
