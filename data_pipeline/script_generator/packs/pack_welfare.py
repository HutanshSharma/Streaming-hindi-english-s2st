# Welfare paperwork: labour card, disability certificate, domicile, widow pension.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_labourcard(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), village=S.pick(rng, E.VILLAGE),
        dept=S.pick(rng, E.DEPARTMENT), job=S.pick(rng, E.JOB_TITLE),
        fee=rupees(rng.choice([20, 50, 100])),
        benefit=rupees(rng.choice([3000, 5000, 8000])),
        ref=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([3, 4, 6])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_labourcard = Scenario(
    "labour_card", "A construction worker card application stuck for months",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_labourcard,
    [
        L(
            V("{greet}, {name} {g_bol}, श्रमिक कार्ड अब तक नहीं बना।",
              "{greet}, {name} {g_bol}, shramik card ab tak nahin bana.",
              "{greet}, this is {name}; the labour card has still not been made."),
            V("{greet}, मैं {name} {g_bol} {village} से, आवेदन {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {village} se, aavedan {ref} mera hai.",
              "{greet}, this is {name} from {village}; application {ref} is mine."),
            V("{d1} को {dept} में आवेदन जमा किया था।",
              "{d1} ko {dept} mein aavedan jama kiya tha.",
              "On {d1} I submitted the application at {dept}."),
            V("{name} {g_bol}, {months} महीने हो गए, कोई जवाब नहीं आया।",
              "{name} {g_bol}, {months} maheene ho gaye, koi jawaab nahin aaya.",
              "This is {name}; {months} months have passed and no reply has come."),
        ),
        L(
            V("आवेदन संख्या {ref} है और {dept} में लगा था।",
              "Aavedan sankhya {ref} hai aur {dept} mein laga tha.",
              "The application number is {ref} and it was filed at {dept}."),
            V("मैं {job} का काम {g_karta} हूँ, {city} में ठेके पर।",
              "Main {job} ka kaam {g_karta} hoon, {city} mein theke par.",
              "I work as a {job}, on contract in {city}."),
        ),
        L(
            V("{fee} का शुल्क भी जमा कर दिया था।",
              "{fee} ka shulk bhi jama kar diya tha.",
              "I had also paid the fee of {fee}."),
            V("ठेकेदार का पत्र और नब्बे दिन का काम का काग़ज़ दोनों दिए थे।",
              "Thekedaar ka patra aur nabbe din ka kaam ka kaagaz donon diye the.",
              "I gave both the contractor letter and the ninety-day work paper."),
        ),
        OPT(
            V("कार्ड बन जाए, तो बच्चों की पढ़ाई के लिए {benefit} मिलता है।",
              "Card ban jaaye, to bachchon ki padhaai ke liye {benefit} milta hai.",
              "Once the card is made, {benefit} comes for the children education."),
            V("इसीलिए बनवाना ज़रूरी है।",
              "Isiliye banvaana zaroori hai.",
              "That is exactly why getting it made matters."),
        ),
        L(
            V("न कोई काग़ज़ बाक़ी है, न कोई हस्ताक्षर छूटा है।",
              "Na koi kaagaz baaki hai, na koi hastaakshar chhoota hai.",
              "No paper is pending and no signature was missed."),
            V("{ref} पर सब जमा दिख रहा है।",
              "{ref} par sab jama dikh raha hai.",
              "Everything shows as submitted on {ref}."),
        ),
        OPT(
            V("दफ़्तर में तीन बार चक्कर लगा {g_chuka} हूँ।",
              "Daftar mein teen baar chakkar laga {g_chuka} hoon.",
              "I have made three trips to the office."),
            V("हर बार कोई न कोई छुट्टी पर रहता है।",
              "Har baar koi na koi chhutti par rehta hai.",
              "Every time somebody or other is on leave."),
        ),
        OPT(
            V("एक दिन की दिहाड़ी छोड़कर आना पड़ता है।",
              "Ek din ki dihaadi chhodkar aana padta hai.",
              "I have to give up a day wage to come."),
            V("इसलिए हर बार आना मुश्किल है।",
              "Isliye har baar aana mushkil hai.",
              "So coming every time is hard."),
        ),
        OPT(
            V("अगर कुछ और काग़ज़ चाहिए, तो {phone} पर बता दीजिए।",
              "Agar kuch aur kaagaz chaahiye, to {phone} par bata dijiye.",
              "If any more papers are needed, tell me on {phone}."),
            V("मैं {d2} को लेकर आ {g_jaunga}।",
              "Main {d2} ko lekar aa {g_jaunga}.",
              "I will bring them on {d2}."),
        ),
        L(
            V("अगर {days} दिन में कार्ड नहीं बना, तो मैं ऊपर शिकायत कर {g_dunga}।",
              "Agar {days} din mein card nahin bana, to main oopar shikaayat kar {g_dunga}.",
              "If the card is not made within {days} days, I will complain higher up."),
            V("अगर {ref} पर मंज़ूरी हो जाए, तो मेरा काम बन जाएगा।",
              "Agar {ref} par manzoori ho jaaye, to mera kaam ban jaayega.",
              "If {ref} is approved, my work is done."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} कहाँ अटका है।",
              "Kripya {phone} par bata dijiye ki {ref} kahaan atka hai.",
              "Please tell me on {phone} where {ref} is stuck."),
            V("कार्ड बन जाए तो {phone} पर ख़बर कर दीजिए।",
              "Card ban jaaye to {phone} par khabar kar dijiye.",
              "Once the card is made, let me know on {phone}."),
        ),
    ])


def b_disab(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, city=S.pick(rng, E.CITY), hospital=S.pick(rng, E.HOSPITAL),
        relation=S.pick(rng, E.RELATION_M),
        percent_val=num(rng.choice([40, 50, 60])),
        ref=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        visits=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_disab = Scenario(
    "disability_certificate", "A disability certificate board date never given",
    ["organisations", "numbers", "dates", "digits", "negation", "condition"],
    b_disab,
    [
        L(
            V("{greet}, {name} {g_bol}, दिव्यांगता प्रमाणपत्र के लिए तारीख़ नहीं मिल रही।",
              "{greet}, {name} {g_bol}, divyaangta pramaanpatra ke liye taareekh nahin mil rahi.",
              "{greet}, this is {name}; I cannot get a date for the disability certificate."),
            V("{greet}, मैं {name} {g_bol} {city} से, आवेदन {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, aavedan {ref} mera hai.",
              "{greet}, this is {name} from {city}; application {ref} is mine."),
            V("{d1} को {hospital} में आवेदन किया था।",
              "{d1} ko {hospital} mein aavedan kiya tha.",
              "On {d1} I applied at {hospital}."),
            V("{name} {g_bol}, मेरे {relation} के लिए बनवाना है।",
              "{name} {g_bol}, mere {relation} ke liye banvaana hai.",
              "This is {name}; it has to be made for my {relation}."),
        ),
        L(
            V("आवेदन संख्या {ref} है और {hospital} में लगा था।",
              "Aavedan sankhya {ref} hai aur {hospital} mein laga tha.",
              "The application number is {ref} and it was filed at {hospital}."),
            V("डॉक्टर ने पहले ही {percent_val} प्रतिशत लिखा था।",
              "Doctor ne pehle hi {percent_val} pratishat likha tha.",
              "The doctor had already written {percent_val} per cent."),
        ),
        L(
            V("बोर्ड की बैठक की तारीख़ अब तक नहीं बताई गई।",
              "Board ki baithak ki taareekh ab tak nahin bataayi gayi.",
              "The date of the board sitting has still not been told to me."),
            V("{visits} बार अस्पताल जा {g_chuka} हूँ।",
              "{visits} baar aspataal ja {g_chuka} hoon.",
              "I have been to the hospital {visits} times."),
        ),
        OPT(
            V("चलने में तकलीफ़ है, हर बार लाना मुश्किल होता है।",
              "Chalne mein takleef hai, har baar laana mushkil hota hai.",
              "Walking is difficult, so bringing them each time is hard."),
            V("गाड़ी करके लाना पड़ता है।",
              "Gaadi karke laana padta hai.",
              "A vehicle has to be hired to bring them."),
        ),
        L(
            V("न कोई जाँच बाक़ी है, न कोई रिपोर्ट छूटी है।",
              "Na koi jaanch baaki hai, na koi report chhooti hai.",
              "No test is pending and no report was missed."),
            V("{ref} पर सब काग़ज़ चढ़े हुए हैं।",
              "{ref} par sab kaagaz chadhe hue hain.",
              "All the papers are uploaded on {ref}."),
        ),
        OPT(
            V("प्रमाणपत्र बन जाए, तो बस में छूट मिल जाएगी।",
              "Pramaanpatra ban jaaye, to bus mein chhoot mil jaayegi.",
              "Once the certificate is made, the bus concession will come."),
            V("पेंशन के लिए भी यही काग़ज़ चाहिए।",
              "Pension ke liye bhi yahi kaagaz chaahiye.",
              "The same paper is needed for the pension too."),
        ),
        OPT(
            V("अगर बोर्ड महीने में एक बार बैठता है, तो तारीख़ बता दीजिए।",
              "Agar board maheene mein ek baar baithta hai, to taareekh bata dijiye.",
              "If the board sits once a month, do tell me the date."),
            V("मैं उसी दिन आ {g_jaunga}।",
              "Main usi din aa {g_jaunga}.",
              "I will come on that day."),
        ),
        OPT(
            V("{d2} को स्कूल में काग़ज़ जमा करना है।",
              "{d2} ko school mein kaagaz jama karna hai.",
              "The paper has to be submitted at the school on {d2}."),
            V("उसके बाद छूट नहीं मिलेगी।",
              "Uske baad chhoot nahin milegi.",
              "After that the concession will not be given."),
        ),
        L(
            V("अगर {days} दिन में तारीख़ नहीं मिली, तो मुझे लिखकर देना पड़ेगा।",
              "Agar {days} din mein taareekh nahin mili, to mujhe likhkar dena padega.",
              "If no date comes within {days} days, I will have to put it in writing."),
            V("अगर {ref} पर बैठक तय हो जाए, तो मैं पहुँच {g_jaunga}।",
              "Agar {ref} par baithak tay ho jaaye, to main pahunch {g_jaunga}.",
              "If a sitting is fixed on {ref}, I will be there."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि बोर्ड कब बैठेगा।",
              "Kripya {phone} par bata dijiye ki board kab baithega.",
              "Please tell me on {phone} when the board will sit."),
            V("तारीख़ तय हो जाए तो {phone} पर भेज दीजिए।",
              "Taareekh tay ho jaaye to {phone} par bhej dijiye.",
              "Once a date is fixed, send it to {phone}."),
        ),
    ])


def b_domicile(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 22)
    return dict(
        name=name, city=S.pick(rng, E.CITY), village=S.pick(rng, E.VILLAGE),
        dept=S.pick(rng, E.DEPARTMENT), school=S.pick(rng, E.SCHOOL),
        fee=rupees(rng.choice([30, 50, 80])),
        ref=S.numeric_code(rng, 12, [4, 4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        years=small(rng.choice([12, 15, 20])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_domicile = Scenario(
    "domicile_certificate", "A domicile certificate rejected over an address mismatch",
    ["organisations", "dates", "digits", "numbers", "negation", "condition"],
    b_domicile,
    [
        L(
            V("{greet}, {name} {g_bol}, निवास प्रमाणपत्र का आवेदन लौटा दिया गया।",
              "{greet}, {name} {g_bol}, nivaas pramaanpatra ka aavedan lauta diya gaya.",
              "{greet}, this is {name}; my domicile certificate application has been sent back."),
            V("{greet}, मैं {name} {g_bol} {village} से, आवेदन {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {village} se, aavedan {ref} mera hai.",
              "{greet}, this is {name} from {village}; application {ref} is mine."),
            V("{d1} को {dept} में ऑनलाइन भरा था।",
              "{d1} ko {dept} mein online bhara tha.",
              "On {d1} I filled it online at {dept}."),
            V("{name} {g_bol}, कारण लिखा है कि पता मेल नहीं खा रहा।",
              "{name} {g_bol}, kaaran likha hai ki pata mel nahin kha raha.",
              "This is {name}; the reason given is that the address does not match."),
        ),
        L(
            V("आवेदन संख्या {ref} है और {dept} में लगा था।",
              "Aavedan sankhya {ref} hai aur {dept} mein laga tha.",
              "The application number is {ref} and it was filed at {dept}."),
            V("{fee} का शुल्क भी ऑनलाइन दे दिया था।",
              "{fee} ka shulk bhi online de diya tha.",
              "I had also paid the fee of {fee} online."),
        ),
        L(
            V("मैं {years} साल से {village} में ही रह {g_raha} हूँ।",
              "Main {years} saal se {village} mein hi reh {g_raha} hoon.",
              "I have been living in {village} itself for {years} years."),
            V("बिजली का बिल और राशन कार्ड दोनों वहीं के हैं।",
              "Bijli ka bill aur ration card donon wahin ke hain.",
              "Both the electricity bill and the ration card are from there."),
        ),
        OPT(
            V("पुराने काग़ज़ में गली का नाम दूसरा लिखा है।",
              "Puraane kaagaz mein gali ka naam doosra likha hai.",
              "On the old paper a different lane name is written."),
            V("वह नाम नगरपालिका ने बाद में बदला था।",
              "Wah naam nagarpaalika ne baad mein badla tha.",
              "That name was changed later by the municipality."),
        ),
        L(
            V("न मैंने घर बदला, न पता बदला।",
              "Na maine ghar badla, na pata badla.",
              "I neither moved house nor changed my address."),
            V("{ref} में जो पता भरा है, वही सही है।",
              "{ref} mein jo pata bhara hai, wahi sahi hai.",
              "The address filled in {ref} is the correct one."),
        ),
        OPT(
            V("{school} में दाख़िले के लिए यह काग़ज़ चाहिए।",
              "{school} mein daakhile ke liye yah kaagaz chaahiye.",
              "This paper is needed for admission at {school}."),
            V("{d2} तक जमा करना है।",
              "{d2} tak jama karna hai.",
              "It has to be submitted by {d2}."),
        ),
        OPT(
            V("अगर पटवारी की रिपोर्ट चाहिए, तो मैं ले आ {g_jaunga}।",
              "Agar patwaari ki report chaahiye, to main le aa {g_jaunga}.",
              "If the revenue clerk report is needed, I will bring it."),
            V("उसमें भी वही पता लिखा होगा।",
              "Usmein bhi wahi pata likha hoga.",
              "That will carry the same address too."),
        ),
        OPT(
            V("{city} के दफ़्तर में भी पूछ {g_chuka} हूँ।",
              "{city} ke daftar mein bhi poochh {g_chuka} hoon.",
              "I have asked at the {city} office as well."),
            V("वहाँ कहा गया कि ऑनलाइन ही ठीक होगा।",
              "Wahaan kaha gaya ki online hi theek hoga.",
              "There I was told it will be sorted online only."),
        ),
        L(
            V("अगर {days} दिन में काग़ज़ नहीं बना, तो दाख़िला छूट जाएगा।",
              "Agar {days} din mein kaagaz nahin bana, to daakhila chhoot jaayega.",
              "If the paper is not made within {days} days, the admission will be lost."),
            V("अगर {ref} दोबारा खुल जाए, तो मैं सुधार कर {g_dunga}।",
              "Agar {ref} dobaara khul jaaye, to main sudhaar kar {g_dunga}.",
              "If {ref} is reopened, I will make the correction."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि क्या जोड़ना है।",
              "Kripya {phone} par bata dijiye ki kya jodna hai.",
              "Please tell me on {phone} what has to be added."),
            V("सूची {phone} पर भेज दीजिए तो मैं तैयार कर {g_lunga}।",
              "Soochi {phone} par bhej dijiye to main taiyaar kar {g_lunga}.",
              "Send the list to {phone} and I will get it ready."),
        ),
    ])


def b_widowpen(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 26)
    return dict(
        name=name, city=S.pick(rng, E.CITY), village=S.pick(rng, E.VILLAGE),
        bank=S.pick(rng, E.BANK), dept=S.pick(rng, E.DEPARTMENT),
        amount=rupees(rng.choice([1000, 1500, 2000])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        ref=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([3, 4, 5])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_widowpen = Scenario(
    "family_pension_stop", "A family pension that stopped without notice",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_widowpen,
    [
        L(
            V("{greet}, {name} {g_bol}, पारिवारिक पेंशन अचानक बंद हो गई।",
              "{greet}, {name} {g_bol}, paarivaarik pension achaanak band ho gayi.",
              "{greet}, this is {name}; the family pension has suddenly stopped."),
            V("{greet}, मैं {name} {g_bol} {village} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {village} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {village}; account {acct} is mine."),
            V("{d1} के बाद से कुछ नहीं आया, {months} महीने हो गए।",
              "{d1} ke baad se kuch nahin aaya, {months} maheene ho gaye.",
              "Nothing has come since {d1}, and {months} months have passed."),
            V("{name} {g_bol}, हर महीने {amount} आता था।",
              "{name} {g_bol}, har maheene {amount} aata tha.",
              "This is {name}; {amount} used to come every month."),
        ),
        L(
            V("खाता संख्या {acct} है और {bank} में है।",
              "Khaata sankhya {acct} hai aur {bank} mein hai.",
              "The account number is {acct} and it is at {bank}."),
            V("फ़ाइल संख्या {ref} है, {dept} में लगी है।",
              "File sankhya {ref} hai, {dept} mein lagi hai.",
              "The file number is {ref} and it lies at {dept}."),
        ),
        L(
            V("किसी ने कोई सूचना नहीं भेजी।",
              "Kisi ne koi soochna nahin bheji.",
              "Nobody sent any notice."),
            V("बैंक कहता है कि विभाग से पैसा नहीं आया।",
              "Bank kehta hai ki vibhaag se paisa nahin aaya.",
              "The bank says the money has not come from the department."),
        ),
        OPT(
            V("जीवित होने का प्रमाण {d1} से पहले जमा कर दिया था।",
              "Jeevit hone ka pramaan {d1} se pehle jama kar diya tha.",
              "I had submitted the life certificate before {d1}."),
            V("उसकी रसीद भी मेरे पास है।",
              "Uski raseed bhi mere paas hai.",
              "I have its receipt as well."),
        ),
        L(
            V("न खाता बदला, न गाँव बदला।",
              "Na khaata badla, na gaanv badla.",
              "Neither the account nor the village has changed."),
            V("{acct} वही है जो शुरू से चल रहा है।",
              "{acct} wahi hai jo shuru se chal raha hai.",
              "{acct} is the same one that has run from the start."),
        ),
        OPT(
            V("घर का ख़र्च इसी पेंशन से चलता है।",
              "Ghar ka kharch isi pension se chalta hai.",
              "The household runs on this pension."),
            V("दवा भी इसी से लेती हूँ।",
              "Dawa bhi isi se leti hoon.",
              "I buy my medicines from it too."),
        ),
        OPT(
            V("{dept} के दफ़्तर में दो बार जा {g_chuka} हूँ।",
              "{dept} ke daftar mein do baar ja {g_chuka} hoon.",
              "I have been to the {dept} office twice."),
            V("हर बार कहा जाता है कि सूची बन रही है।",
              "Har baar kaha jaata hai ki soochi ban rahi hai.",
              "Each time I am told the list is being prepared."),
        ),
        OPT(
            V("अगर कोई काग़ज़ दोबारा चाहिए, तो बता दीजिए।",
              "Agar koi kaagaz dobaara chaahiye, to bata dijiye.",
              "If any paper is needed again, do tell me."),
            V("मैं {d2} को लेकर आ {g_jaunga}।",
              "Main {d2} ko lekar aa {g_jaunga}.",
              "I will bring it on {d2}."),
        ),
        L(
            V("अगर {days} दिन में पेंशन नहीं आई, तो मुझे ज़िले में शिकायत करनी पड़ेगी।",
              "Agar {days} din mein pension nahin aayi, to mujhe zile mein shikaayat karni padegi.",
              "If the pension does not come within {days} days, I will have to complain at the district."),
            V("अगर {months} महीने का बकाया एक साथ आ जाए, तो राहत हो जाएगी।",
              "Agar {months} maheene ka bakaaya ek saath aa jaaye, to raahat ho jaayegi.",
              "If the {months} months arrears come together, it will be a relief."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} कहाँ रुका है।",
              "Kripya {phone} par bata dijiye ki {ref} kahaan ruka hai.",
              "Please tell me on {phone} where {ref} is held up."),
            V("पैसा आते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa aate hi {phone} par khabar kar dijiye.",
              "As soon as the money comes, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_labourcard, sc_disab, sc_domicile, sc_widowpen]
