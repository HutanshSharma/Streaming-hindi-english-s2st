# Health, fifth set: eye surgery, diet plans, blood donation, health checkups.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_eyesurgery(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), insurer=S.pick(rng, E.INSURER),
        city=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_F),
        cost=rupees(rng.choice([24000, 38000, 55000, 78000])),
        advance=rupees(rng.choice([5000, 10000, 15000])),
        uhid=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "subah"),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_eyesurgery = Scenario(
    "eye_surgery", "Booking a cataract operation and settling what it covers",
    ["organisations", "amounts", "times", "digits", "negation", "condition"],
    b_eyesurgery,
    [
        L(
            V("{greet}, {name} {g_bol}, आँख के ऑपरेशन की बात करनी है।",
              "{greet}, {name} {g_bol}, aankh ke operation ki baat karni hai.",
              "{greet}, this is {name}; I want to talk about an eye operation."),
            V("{greet}, मैं {name} {g_bol} {city} से, यूएचआईडी {uhid} है।",
              "{greet}, main {name} {g_bol} {city} se, UHID {uhid} hai.",
              "{greet}, this is {name} from {city}; the UHID is {uhid}."),
            V("मेरी {relation} की आँख का मोतियाबिंद निकलवाना है।",
              "Meri {relation} ki aankh ka motiyaabind nikalvaana hai.",
              "My {relation}'s cataract has to be removed."),
            V("{name} {g_bol}, {cost} का ख़र्च बताया गया था।",
              "{name} {g_bol}, {cost} ka kharch bataaya gaya tha.",
              "This is {name}; a cost of {cost} was quoted."),
        ),
        L(
            V("यूएचआईडी {uhid} है और {d1} को जाँच हो चुकी है।",
              "UHID {uhid} hai aur {d1} ko jaanch ho chuki hai.",
              "The UHID is {uhid} and the examination was done on {d1}."),
            V("{cost} में लेंस और दवा, दोनों शामिल हैं क्या?",
              "{cost} mein lens aur dawa, donon shaamil hain kya?",
              "Does {cost} include both the lens and the medicines?"),
        ),
        L(
            V("{insurer} की पॉलिसी है, कैशलेस हो जाएगा क्या?",
              "{insurer} ki policy hai, cashless ho jaayega kya?",
              "There is a policy with {insurer}; will it be cashless?"),
            V("अगर नहीं, तो {advance} पहले देना पड़ेगा।",
              "Agar nahin, to {advance} pehle dena padega.",
              "If not, {advance} will have to be paid up front."),
        ),
        OPT(
            V("{relation} को अकेले आना-जाना मुश्किल है।",
              "{relation} ko akele aana-jaana mushkil hai.",
              "It is hard for my {relation} to come and go alone."),
            V("{time} का समय मिल जाए, तो मैं साथ आ {g_sakta}।",
              "{time} ka samay mil jaaye, to main saath aa {g_sakta}.",
              "If the slot is at {time}, I can come along."),
        ),
        L(
            V("न कोई और बीमारी है, न कोई दवा चल रही है।",
              "Na koi aur beemaari hai, na koi dawa chal rahi hai.",
              "There is no other illness, and no medication going on."),
            V("शुगर और दबाव, दोनों की जाँच हो चुकी है।",
              "Sugar aur dabaav, donon ki jaanch ho chuki hai.",
              "Both the sugar and the pressure have been checked."),
        ),
        OPT(
            V("कितने दिन रुकना पड़ेगा, यह भी बता दीजिए।",
              "Kitne din rukna padega, yah bhi bata dijiye.",
              "Do tell me how many days the stay will be."),
            V("घर पर देखभाल का इंतज़ाम करना पड़ेगा।",
              "Ghar par dekhbhaal ka intazaam karna padega.",
              "Care will have to be arranged at home."),
        ),
        OPT(
            V("{weeks} हफ़्ते से दिखना कम होता जा रहा है।",
              "{weeks} hafte se dikhna kam hota ja raha hai.",
              "Her sight has been getting worse for {weeks} weeks."),
            V("इसीलिए जल्दी करवाना {g_chahta}।",
              "Isiliye jaldi karvaana {g_chahta}.",
              "That is why I want it done soon."),
        ),
        OPT(
            V("अगर {hospital} में जगह न हो, तो बता दीजिए।",
              "Agar {hospital} mein jagah na ho, to bata dijiye.",
              "If there is no room at {hospital}, please tell me."),
            V("{city} में और भी जगह देख {g_lunga}।",
              "{city} mein aur bhi jagah dekh {g_lunga}.",
              "I will look at other places in {city}."),
        ),
        L(
            V("अगर {days} दिन में तारीख़ नहीं मिली, तो दिक़्क़त बढ़ जाएगी।",
              "Agar {days} din mein taareekh nahin mili, to dikkat badh jaayegi.",
              "If a date does not come within {days} days, the trouble will grow."),
            V("अगर {d2} को हो जाए, तो हम तैयार रहेंगे।",
              "Agar {d2} ko ho jaaye, to hum taiyaar rahenge.",
              "If it can be done on {d2}, we will be ready."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {uhid} पर तारीख़ कब मिलेगी।",
              "Kripya {phone} par bata dijiye ki {uhid} par taareekh kab milegi.",
              "Please tell me on {phone} when a date for {uhid} will come."),
            V("तारीख़ तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Taareekh tay hote hi {phone} par khabar kar dijiye.",
              "As soon as the date is fixed, let me know on {phone}."),
        ),
    ])


def b_dietplan(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        medicine=S.pick(rng, E.MEDICINE),
        fee=rupees(rng.choice([2500, 4000, 6500, 9000])),
        sessions=small(rng.choice([4, 6, 8])),
        done=small(rng.choice([1, 2, 3])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 8)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_dietplan = Scenario(
    "diet_programme", "A paid diet programme that stopped after two sittings",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_dietplan,
    [
        L(
            V("{greet}, {name} {g_bol}, आहार योजना बीच में रुक गई है।",
              "{greet}, {name} {g_bol}, aahaar yojana beech mein ruk gayi hai.",
              "{greet}, this is {name}; a diet programme has stopped midway."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} hai.",
              "{greet}, this is {name} from {city}; the slip is {ref}."),
            V("{d1} को {fee} भरकर योजना ली थी।",
              "{d1} ko {fee} bharkar yojana li thi.",
              "On {d1} I took the programme after paying {fee}."),
            V("{name} {g_bol}, {sessions} में से सिर्फ़ {done} बैठकें हुईं।",
              "{name} {g_bol}, {sessions} mein se sirf {done} baithken hueen.",
              "This is {name}; of {sessions} sittings only {done} happened."),
        ),
        L(
            V("पर्ची संख्या {ref} है और {fee} पूरे दे {g_chuka} हूँ।",
              "Parchi sankhya {ref} hai aur {fee} poore de {g_chuka} hoon.",
              "The slip number is {ref} and I have paid the full {fee}."),
            V("{sessions} बैठकें तय थीं, यह काग़ज़ पर भी लिखा है।",
              "{sessions} baithken tay theen, yah kaagaz par bhi likha hai.",
              "{sessions} sittings were agreed, and it is written on paper."),
        ),
        L(
            V("{months} महीने से कोई फ़ोन नहीं आया, न कोई तारीख़ मिली।",
              "{months} mahine se koi phone nahin aaya, na koi taareekh mili.",
              "For {months} months no call has come and no date has been given."),
            V("बिना मार्गदर्शन के योजना का कोई फ़ायदा नहीं।",
              "Bina maargdarshan ke yojana ka koi faayda nahin.",
              "Without guidance the programme is of no use."),
        ),
        OPT(
            V("{hospital} के डॉक्टर ने ही यह सलाह दी थी।",
              "{hospital} ke doctor ne hi yah salaah di thi.",
              "It was the doctor at {hospital} who advised this."),
            V("{medicine} के साथ आहार भी ठीक रखना ज़रूरी है।",
              "{medicine} ke saath aahaar bhi theek rakhna zaroori hai.",
              "Along with {medicine}, the diet has to be kept right."),
        ),
        L(
            V("मैंने न कोई बैठक छोड़ी, न समय बदलवाया।",
              "Maine na koi baithak chhodi, na samay badalvaaya.",
              "I did not miss a sitting, nor have a time changed."),
            V("{ref} पर सब दर्ज है, देख लीजिए।",
              "{ref} par sab darj hai, dekh lijiye.",
              "Everything is recorded on {ref}; please look."),
        ),
        OPT(
            V("फ़ोन करने पर कहा जाता है कि सलाहकार बदल गई हैं।",
              "Phone karne par kaha jaata hai ki salaahkaar badal gayi hain.",
              "When I ring, I am told the counsellor has changed."),
            V("नई सलाहकार से अब तक बात ही नहीं हुई।",
              "Nayi salaahkaar se ab tak baat hi nahin hui.",
              "I have not even spoken to the new counsellor yet."),
        ),
        OPT(
            V("वज़न फिर बढ़ने लगा है, यह चिंता की बात है।",
              "Wazan phir badhne laga hai, yah chinta ki baat hai.",
              "The weight has started rising again, which is worrying."),
            V("{d2} को दोबारा जाँच है, तब तक सुधार चाहिए।",
              "{d2} ko dobaara jaanch hai, tab tak sudhaar chaahiye.",
              "There is another test on {d2}, and improvement is needed by then."),
        ),
        OPT(
            V("{fee} वापस नहीं चाहिए, बस बाक़ी बैठकें हो जाएँ।",
              "{fee} waapas nahin chaahiye, bas baaki baithken ho jaayen.",
              "I do not want {fee} back; the remaining sittings just need to happen."),
            V("अगर फ़ोन पर ही हो सकें, तो भी चलेगा।",
              "Agar phone par hi ho saken, to bhi chalega.",
              "If they can be done over the phone, that would do too."),
        ),
        L(
            V("अगर {days} दिन में बैठक नहीं मिली, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein baithak nahin mili, to main shikaayat kar {g_dunga}.",
              "If no sitting is arranged within {days} days, I will complain."),
            V("अगर {sessions} पूरी हो जाएँ, तो कोई शिकायत नहीं रहेगी।",
              "Agar {sessions} poori ho jaayen, to koi shikaayat nahin rahegi.",
              "If all {sessions} are completed, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर अगली तारीख़ कब है।",
              "Kripya {phone} par bata dijiye ki {ref} par agli taareekh kab hai.",
              "Please tell me on {phone} when the next date on {ref} is."),
            V("तारीख़ तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Taareekh tay hote hi {phone} par khabar kar dijiye.",
              "As soon as a date is fixed, let me know on {phone}."),
        ),
    ])


def b_checkup(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY),
        package=rupees(rng.choice([1800, 3200, 5000, 7500])),
        tests=small(rng.choice([18, 25, 40, 60])),
        uhid=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([7, 8]), rng.choice([0, 30]), "subah"),
        weeks=small(rng.randrange(2, 7)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_checkup = Scenario(
    "health_checkup", "A full-body checkup whose reports never arrived",
    ["organisations", "amounts", "numbers", "times", "negation", "condition"],
    b_checkup,
    [
        L(
            V("{greet}, {name} {g_bol}, जाँच की रिपोर्ट नहीं मिली।",
              "{greet}, {name} {g_bol}, jaanch ki report nahin mili.",
              "{greet}, this is {name}; the test reports have not come."),
            V("{greet}, मैं {name} {g_bol} {city} से, यूएचआईडी {uhid} है।",
              "{greet}, main {name} {g_bol} {city} se, UHID {uhid} hai.",
              "{greet}, this is {name} from {city}; the UHID is {uhid}."),
            V("{d1} को {time} पर पूरी जाँच करवाई थी।",
              "{d1} ko {time} par poori jaanch karvaai thi.",
              "I had the full checkup at {time} on {d1}."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, कुछ नहीं आया।",
              "{name} {g_bol}, {weeks} hafte ho gaye, kuch nahin aaya.",
              "This is {name}; {weeks} weeks have passed and nothing has come."),
        ),
        L(
            V("यूएचआईडी {uhid} है और {package} का पैकेज लिया था।",
              "UHID {uhid} hai aur {package} ka package liya tha.",
              "The UHID is {uhid} and a package of {package} was taken."),
            V("उसमें {tests} जाँचें शामिल थीं, सब करवा {g_chuka} हूँ।",
              "Usmein {tests} jaanchen shaamil theen, sab karva {g_chuka} hoon.",
              "It included {tests} tests, and I have had them all done."),
        ),
        L(
            V("{company} में जमा करनी है, वे पूछ रहे हैं।",
              "{company} mein jama karni hai, we poochh rahe hain.",
              "They have to be submitted at {company}, and they are asking."),
            V("{d2} तक न दीं, तो बीमा का काम रुक जाएगा।",
              "{d2} tak na deen, to beema ka kaam ruk jaayega.",
              "If they are not given by {d2}, the insurance work will stop."),
        ),
        OPT(
            V("ऐप पर कुछ रिपोर्ट दिख रही हैं, बाक़ी नहीं।",
              "App par kuch report dikh rahi hain, baaki nahin.",
              "Some reports show on the app, and the rest do not."),
            V("जो सबसे ज़रूरी थीं, वही नहीं दिख रहीं।",
              "Jo sabse zaroori theen, wahi nahin dikh raheen.",
              "The ones that mattered most are the ones missing."),
        ),
        L(
            V("मैंने कोई जाँच छोड़ी नहीं, खाली पेट ही आया था।",
              "Maine koi jaanch chhodi nahin, khaali pet hi aaya tha.",
              "I did not skip any test, and came fasting."),
            V("{package} का पूरा भुगतान भी उसी दिन हो गया था।",
              "{package} ka poora bhugtaan bhi usi din ho gaya tha.",
              "The full payment for {package} was made that same day."),
        ),
        OPT(
            V("{hospital} के काउंटर पर दो बार पूछ {g_chuka} हूँ।",
              "{hospital} ke counter par do baar poochh {g_chuka} hoon.",
              "I have asked twice at the {hospital} counter."),
            V("हर बार कहा जाता है कि प्रयोगशाला से आएगी।",
              "Har baar kaha jaata hai ki prayogshaala se aayegi.",
              "Every time I am told it will come from the laboratory."),
        ),
        OPT(
            V("अगर दोबारा नमूना देना हो, तो मैं तैयार हूँ।",
              "Agar dobaara namoona dena ho, to main taiyaar hoon.",
              "If a sample has to be given again, I am willing."),
            V("पर मुझे बता तो दीजिए, इंतज़ार में समय जा रहा है।",
              "Par mujhe bata to dijiye, intazaar mein samay ja raha hai.",
              "But do tell me; time is going by in waiting."),
        ),
        OPT(
            V("{tests} में से कुछ दोबारा करवानी पड़ीं तो ख़र्च बढ़ेगा।",
              "{tests} mein se kuch dobaara karvaani padeen to kharch badhega.",
              "If some of the {tests} have to be repeated, the cost will rise."),
            V("वह ख़र्च मुझ पर नहीं पड़ना चाहिए।",
              "Wah kharch mujh par nahin padna chaahiye.",
              "That cost should not fall on me."),
        ),
        L(
            V("अगर {days} दिन में रिपोर्ट नहीं मिली, तो {d2} निकल जाएगी।",
              "Agar {days} din mein report nahin mili, to {d2} nikal jaayegi.",
              "If the reports do not come within {days} days, {d2} will go past."),
            V("अगर {phone} पर भेज दी जाएँ, तो काम चल जाएगा।",
              "Agar {phone} par bhej di jaayen, to kaam chal jaayega.",
              "If they are sent to {phone}, that will do."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {uhid} की रिपोर्ट कहाँ है।",
              "Kripya {phone} par bata dijiye ki {uhid} ki report kahaan hai.",
              "Please tell me on {phone} where the reports for {uhid} are."),
            V("तैयार होते ही {phone} पर भिजवा दीजिए।",
              "Taiyaar hote hi {phone} par bhijva dijiye.",
              "As soon as they are ready, send them to {phone}."),
        ),
    ])


def b_blooddonate(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), city=S.pick(rng, E.CITY),
        relation=S.pick(rng, E.RELATION_M), company=S.pick(rng, E.COMPANY),
        units=small(rng.choice([2, 3, 4])),
        donors=small(rng.choice([3, 5, 8])),
        charge=rupees(rng.choice([800, 1400, 2200])),
        uhid=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([8, 9, 10]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_blooddonate = Scenario(
    "blood_arrangement", "Arranging blood donors before an operation",
    ["organisations", "numbers", "times", "amounts", "negation", "condition"],
    b_blooddonate,
    [
        L(
            V("{greet}, {name} {g_bol}, ऑपरेशन के लिए ख़ून का इंतज़ाम करना है।",
              "{greet}, {name} {g_bol}, operation ke liye khoon ka intazaam karna hai.",
              "{greet}, this is {name}; blood has to be arranged for an operation."),
            V("{greet}, मैं {name} {g_bol} {city} से, यूएचआईडी {uhid} है।",
              "{greet}, main {name} {g_bol} {city} se, UHID {uhid} hai.",
              "{greet}, this is {name} from {city}; the UHID is {uhid}."),
            V("{d1} को मेरे {relation} का ऑपरेशन है।",
              "{d1} ko mere {relation} ka operation hai.",
              "My {relation}'s operation is on {d1}."),
            V("{name} {g_bol}, {units} यूनिट की ज़रूरत बताई गई है।",
              "{name} {g_bol}, {units} unit ki zaroorat bataai gayi hai.",
              "This is {name}; {units} units are said to be needed."),
        ),
        L(
            V("यूएचआईडी {uhid} है और {units} यूनिट चाहिए।",
              "UHID {uhid} hai aur {units} unit chaahiye.",
              "The UHID is {uhid} and {units} units are needed."),
            V("{donors} लोग देने को तैयार हैं, सब {city} में ही हैं।",
              "{donors} log dene ko taiyaar hain, sab {city} mein hi hain.",
              "{donors} people are willing to donate, and all are here in {city}."),
        ),
        L(
            V("{d1} से पहले {time} तक सब पहुँच जाएँगे।",
              "{d1} se pehle {time} tak sab pahunch jaayenge.",
              "Everyone will reach by {time} before {d1}."),
            V("{charge} शुल्क लगता है, ऐसा सुना है।",
              "{charge} shulk lagta hai, aisa suna hai.",
              "I hear a charge of {charge} applies."),
        ),
        OPT(
            V("{hospital} में ही भर्ती हैं, वहीं देना होगा।",
              "{hospital} mein hi bharti hain, wahin dena hoga.",
              "He is admitted at {hospital}, so it will have to be given there."),
            V("अगर कहीं और देना हो, तो वह भी बता दीजिए।",
              "Agar kahin aur dena ho, to wah bhi bata dijiye.",
              "If it has to be given elsewhere, do tell me."),
        ),
        L(
            V("{donors} में से किसी को कोई बीमारी नहीं है।",
              "{donors} mein se kisi ko koi beemaari nahin hai.",
              "None of the {donors} has any illness."),
            V("न किसी ने हाल में ख़ून दिया, न कोई दवा चल रही है।",
              "Na kisi ne haal mein khoon diya, na koi dawa chal rahi hai.",
              "None has donated recently, and none is on medication."),
        ),
        OPT(
            V("{company} के साथी हैं, सब छुट्टी लेकर आ जाएँगे।",
              "{company} ke saathi hain, sab chhutti lekar aa jaayenge.",
              "They are colleagues from {company} and will all take leave to come."),
            V("उन्हें पहले से बता देना पड़ेगा।",
              "Unhen pehle se bata dena padega.",
              "They will have to be told in advance."),
        ),
        OPT(
            V("जाँच में कितना समय लगेगा, यह भी बता दीजिए।",
              "Jaanch mein kitna samay lagega, yah bhi bata dijiye.",
              "Do tell me how long the screening will take."),
            V("उसी हिसाब से सबका समय तय कर {g_lunga}।",
              "Usi hisaab se sabka samay tay kar {g_lunga}.",
              "I will fix everyone's timing accordingly."),
        ),
        OPT(
            V("अगर {units} से ज़्यादा चाहिए, तो और लोग भी मिल जाएँगे।",
              "Agar {units} se zyaada chaahiye, to aur log bhi mil jaayenge.",
              "If more than {units} units are needed, more people can be found."),
            V("{d2} तक बता दीजिए, तो इंतज़ाम हो जाएगा।",
              "{d2} tak bata dijiye, to intazaam ho jaayega.",
              "Tell me by {d2} and it will be arranged."),
        ),
        L(
            V("अगर {days} दिन में इंतज़ाम नहीं हुआ, तो ऑपरेशन टल जाएगा।",
              "Agar {days} din mein intazaam nahin hua, to operation tal jaayega.",
              "If it is not arranged within {days} days, the operation will be put off."),
            V("अगर {time} तक सब हो जाए, तो {d1} को दिक़्क़त नहीं होगी।",
              "Agar {time} tak sab ho jaaye, to {d1} ko dikkat nahin hogi.",
              "If everything is done by {time}, there will be no trouble on {d1}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {uhid} पर क्या करना है।",
              "Kripya {phone} par bata dijiye ki {uhid} par kya karna hai.",
              "Please tell me on {phone} what is to be done on {uhid}."),
            V("समय तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Samay tay hote hi {phone} par khabar kar dijiye.",
              "As soon as a time is fixed, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_eyesurgery, sc_dietplan, sc_checkup, sc_blooddonate]
