# Sewers, garbage, tankers, solar subsidy, meters and street lights.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small


def b_sewer(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        apt=S.pick(rng, E.APARTMENT), d1=d1, d2=d2,
        cno=S.alpha_code(rng, 3, 5, [3, 2, 3]), phone=S.phone(rng),
        weeks=small(rng.randrange(2, 12)), ward=small(rng.randrange(1, 40)),
        days=small(rng.choice([2, 3, 5])),
        school=S.pick(rng, E.SCHOOL), houses=small(rng.randrange(8, 40)), **g)


sc_sewer = Scenario(
    "sewer_blockage", "A sewer line overflowing into the lane",
    ["civic", "dates", "numbers", "negation", "condition", "self-correction"],
    b_sewer,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, सीवर का पानी गली में भर गया है।",
              "{greet}, main {name} {g_bol} {locality} se, sewer ka paani gali mein bhar gaya hai.",
              "{greet}, this is {name} from {locality}; sewer water has flooded the lane."),
            V("{greet}, {name} {g_bol}, वार्ड {ward} में नाली पूरी तरह जाम है।",
              "{greet}, {name} {g_bol}, ward {ward} mein naali poori tarah jaam hai.",
              "{greet}, this is {name}; the drain in ward {ward} is completely blocked."),
            V("{d1} से {apt} के सामने गंदा पानी खड़ा है, बदबू फैल रही है।",
              "{d1} se {apt} ke saamne ganda paani khada hai, badboo phail rahi hai.",
              "Since {d1} dirty water has been standing in front of {apt}, and the stench is spreading."),
            V("{name} {g_bol}, शिकायत {cno} पर अब तक कोई नहीं आया।",
              "{name} {g_bol}, shikaayat {cno} par ab tak koi nahin aaya.",
              "This is {name}; nobody has come yet on complaint {cno}."),
        ),
        L(
            V("गली {locality} में है, और वार्ड नंबर {ward} में आती है।",
              "Gali {locality} mein hai, aur ward number {ward} mein aati hai.",
              "The lane is in {locality}, and it falls in ward number {ward}."),
            V("{apt} के सामने वाली नाली {d1} से बह रही है।",
              "{apt} ke saamne waali naali {d1} se beh rahi hai.",
              "The drain in front of {apt} has been overflowing since {d1}."),
        ),
        L(
            V("{locality} में क़रीब {houses} घरों का पानी इसी नाली से जाता है।",
              "{locality} mein kareeb {houses} gharon ka paani isi naali se jaata hai.",
              "In {locality} the water from about {houses} houses goes through this one drain."),
            V("संख्या {houses} की नहीं, सॉरी, {houses} घर ही हैं, पर सब परेशान हैं।",
              "Sankhya {houses} ki nahin, sorry, {houses} ghar hi hain, par sab pareshaan hain.",
              "The number is not {houses} — sorry, there are exactly {houses} houses — and all are suffering."),
        ),
        OPT(
            V("{school} के बच्चे इसी रास्ते से गुज़रते हैं, फिसलने का डर रहता है।",
              "{school} ke bachche isi raaste se guzarte hain, phisalne ka dar rehta hai.",
              "The children from {school} pass this way, and there is a fear of slipping."),
            V("बीमारी फैलने का ख़तरा है, {weeks} हफ़्ते से यही हाल है।",
              "Beemaari phailne ka khatra hai, {weeks} hafte se yahi haal hai.",
              "There is a danger of disease spreading; it has been like this for {weeks} weeks."),
        ),
        L(
            V("हमने नाली में कोई कूड़ा नहीं डाला, सफ़ाई हम ख़ुद करवाते हैं।",
              "Humne naali mein koi kooda nahin daala, safaai hum khud karvaate hain.",
              "We have not thrown any rubbish in the drain; we have it cleaned ourselves."),
            V("न कोई निर्माण {d1} के बाद हुआ, न किसी ने लाइन तोड़ी है।",
              "Na koi nirmaan {d1} ke baad hua, na kisi ne line todi hai.",
              "No construction has taken place since {d1}, and nobody has broken the line."),
        ),
        OPT(
            V("{d2} को ऑनलाइन शिकायत की थी, नंबर {cno} मिला था।",
              "{d2} ko online shikaayat ki thi, number {cno} mila tha.",
              "I complained online on {d2} and was given number {cno}."),
            V("{d2} से शिकायत {cno} पेंडिंग दिख रही है, कोई कार्रवाई नहीं हुई।",
              "{d2} se shikaayat {cno} pending dikh rahi hai, koi kaarrvaai nahin hui.",
              "Since {d2} complaint {cno} has shown as pending, with no action taken."),
        ),
        OPT(
            V("सफ़ाई कर्मचारी {d2} को आए थे, ऊपर से देखकर चले गए।",
              "Safaai karmchaari {d2} ko aaye the, oopar se dekhkar chale gaye.",
              "The sanitation workers came on {d2}, looked at it from above and left."),
            V("जेटिंग मशीन मँगवानी पड़ेगी, हाथ से ये जाम नहीं खुलेगा।",
              "Jetting machine mangvaani padegi, haath se ye jaam nahin khulega.",
              "A jetting machine will have to be brought; this blockage will not clear by hand."),
        ),
        OPT(
            V("बारिश आ गई तो {locality} में पानी घरों में घुस जाएगा।",
              "Baarish aa gayi to {locality} mein paani gharon mein ghus jaayega.",
              "If the rains come, the water in {locality} will get into the houses."),
            V("गली के सब लोग मिलकर लिखित आवेदन देने को तैयार हैं।",
              "Gali ke sab log milkar likhit aavedan dene ko taiyaar hain.",
              "Everyone in the lane is ready to give a written application together."),
        ),
        L(
            V("अगर {days} दिन में {cno} पर सफ़ाई नहीं हुई, तो हम नगर निगम में धरना देंगे।",
              "Agar {days} din mein {cno} par safaai nahin hui, to hum nagar nigam mein dharna denge.",
              "If nothing is done on {cno} within {days} days, we will sit in protest at the corporation."),
            V("{days} दिन में वार्ड {ward} में मशीन भेजिए, वरना मुझे कमिश्नर को लिखना पड़ेगा।",
              "{days} din mein ward {ward} mein machine bhejiye, warna mujhe commissioner ko likhna padega.",
              "Please send a machine to ward {ward} within {days} days, otherwise I will have to write to the commissioner."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि आदमी कब आएगा।",
              "Kripya {phone} par bata dijiye ki aadmi kab aayega.",
              "Please tell me on {phone} when someone will come."),
            V("{cno} पर स्टेटस अपडेट करके {phone} पर सूचना दे दीजिए।",
              "{cno} par status update karke {phone} par soochna de dijiye.",
              "Please update the status on {cno} and send word to {phone}."),
        ),
    ],
)


def b_garbage(rng):
    name, g, _ = S.gendered(rng)
    fee = rng.choice([50, 80, 100, 150])
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        apt=S.pick(rng, E.APARTMENT), fee=num(fee), d1=d1, d2=d2,
        months=small(rng.randrange(2, 10)), ward=small(rng.randrange(1, 40)),
        cno=S.alpha_code(rng, 3, 5, [3, 2, 3]), phone=S.phone(rng),
        days=small(rng.choice([2, 3, 5])),
        total=num(fee * rng.randrange(3, 10)), **g)


sc_garbage = Scenario(
    "garbage_collection", "Rubbish uncollected although the fee is paid",
    ["civic", "amounts", "dates", "negation", "condition", "self-correction"],
    b_garbage,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, कूड़ा उठाने वाली गाड़ी नहीं आ रही।",
              "{greet}, main {name} {g_bol} {locality} se, kooda uthaane waali gaadi nahin aa rahi.",
              "{greet}, this is {name} from {locality}; the rubbish van is not coming."),
            V("{greet}, {name} {g_bol}, वार्ड {ward} में सफ़ाई का कोई इंतज़ाम नहीं है।",
              "{greet}, {name} {g_bol}, ward {ward} mein safaai ka koi intezaam nahin hai.",
              "{greet}, this is {name}; there is no arrangement for cleaning in ward {ward}."),
            V("हर महीने {fee} देने के बाद भी {d1} से कूड़ा नहीं उठा।",
              "Har mahine {fee} dene ke baad bhi {d1} se kooda nahin utha.",
              "Even after paying {fee} every month, the rubbish has not been lifted since {d1}."),
            V("{name} {g_bol}, {apt} के बाहर कूड़े का ढेर लग गया है।",
              "{name} {g_bol}, {apt} ke baahar koode ka dher lag gaya hai.",
              "This is {name}; a heap of rubbish has piled up outside {apt}."),
        ),
        L(
            V("घर {apt} में है, और वार्ड नंबर {ward} में आता है।",
              "Ghar {apt} mein hai, aur ward number {ward} mein aata hai.",
              "The house is in {apt}, and it falls in ward number {ward}."),
            V("{locality} की इस गली में क़रीब सब लोग {fee} देते हैं।",
              "{locality} ki is gali mein kareeb sab log {fee} dete hain.",
              "In this lane in {locality} nearly everyone pays the {fee}."),
        ),
        L(
            V("{months} महीने का {total} मैं दे {g_chuka} हूँ, रसीद भी है।",
              "{months} mahine ka {total} main de {g_chuka} hoon, raseed bhi hai.",
              "I have paid {total} for {months} months, and I have the receipts."),
            V("रक़म {fee} की नहीं, सॉरी, कुल {total} दे {g_chuka} हूँ अब तक।",
              "Raqam {fee} ki nahin, sorry, kul {total} de {g_chuka} hoon ab tak.",
              "The amount is not {fee} — sorry, I have paid {total} in all so far."),
        ),
        OPT(
            V("गाड़ी पहले रोज़ आती थी, {d1} के बाद आना बंद हो गई।",
              "Gaadi pehle roz aati thi, {d1} ke baad aana band ho gayi.",
              "The van used to come daily; after {d1} it stopped coming."),
            V("{d2} को एक बार आई थी, उसके बाद फिर नहीं।",
              "{d2} ko ek baar aayi thi, uske baad phir nahin.",
              "It came once on {d2}, and not again after that."),
        ),
        L(
            V("हमने {apt} में कूड़ा कभी सड़क पर नहीं फेंका, हमेशा डिब्बे में रखा।",
              "Humne {apt} mein kooda kabhi sadak par nahin phenka, hamesha dibbe mein rakha.",
              "In {apt} we have never thrown rubbish on the road; we always keep it in a bin."),
            V("न किसी ने {fee} रुपये रोके, न वार्ड {ward} में कोई और शिकायत है।",
              "Na kisi ne {fee} rupaye roke, na ward {ward} mein koi aur shikaayat hai.",
              "Nobody has withheld the {fee} rupees, and there is no other complaint in ward {ward}."),
        ),
        OPT(
            V("{d2} को निगम में शिकायत दी थी, नंबर {cno} मिला था।",
              "{d2} ko nigam mein shikaayat di thi, number {cno} mila tha.",
              "I gave a complaint at the corporation on {d2} and got number {cno}."),
            V("शिकायत {cno} पर कहा गया था कि गाड़ी कल से आएगी।",
              "Shikaayat {cno} par kaha gaya tha ki gaadi kal se aayegi.",
              "On complaint {cno} I was told the van would come from the next day."),
        ),
        OPT(
            V("कूड़े से कुत्ते और मक्खियाँ बढ़ गई हैं, बच्चे बीमार पड़ रहे हैं।",
              "Koode se kutte aur makkhiyaan badh gayi hain, bachche beemaar pad rahe hain.",
              "The rubbish has brought dogs and flies, and the children are falling ill."),
            V("{apt} के लोग अब {fee} देने से मना कर रहे हैं।",
              "{apt} ke log ab {fee} dene se mana kar rahe hain.",
              "The people in {apt} are now refusing to pay the {fee}."),
        ),
        OPT(
            V("अगर गाड़ी नहीं चल सकती तो कम से कम डिब्बा रखवा दीजिए।",
              "Agar gaadi nahin chal sakti to kam se kam dibba rakhva dijiye.",
              "If the van cannot run, at least have a bin placed here."),
            V("हमें {months} महीने का हिसाब भी चाहिए, कि पैसा कहाँ गया।",
              "Humein {months} mahine ka hisaab bhi chaahiye, ki paisa kahaan gaya.",
              "We also want the accounts for {months} months, showing where the money went."),
        ),
        L(
            V("अगर {days} दिन में गाड़ी नहीं आई, तो हम वार्ड {ward} में {fee} देना बंद कर देंगे।",
              "Agar {days} din mein gaadi nahin aayi, to hum ward {ward} mein {fee} dena band kar denge.",
              "If the van does not come within {days} days, ward {ward} will stop paying the {fee}."),
            V("{days} दिन में {cno} पर सफ़ाई शुरू कीजिए, वरना मुझे ऊपर शिकायत करनी पड़ेगी।",
              "{days} din mein {cno} par safaai shuru kijiye, warna mujhe oopar shikaayat karni padegi.",
              "Please act on {cno} within {days} days, otherwise I will have to complain higher up."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि गाड़ी कब से आएगी।",
              "Kripya {phone} par bata dijiye ki gaadi kab se aayegi.",
              "Please tell me on {phone} from when the van will come."),
            V("{cno} पर कार्रवाई करके {phone} पर सूचना दीजिए।",
              "{cno} par kaarrvaai karke {phone} par soochna dijiye.",
              "Please act on {cno} and send word to {phone}."),
        ),
    ],
)


def b_tanker(rng):
    name, g, _ = S.gendered(rng)
    fee = rng.choice([400, 500, 600, 800])
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        apt=S.pick(rng, E.APARTMENT), fee=num(fee), d1=d1, d2=d2,
        booking=S.numeric_code(rng, 8, [4, 4]), phone=S.phone(rng),
        days=small(rng.choice([1, 2, 3])),
        time=clock(rng.choice([7, 8, 9, 10]), rng.choice([0, 30]), "subah"),
        litres=num(rng.choice([2000, 3000, 5000])),
        driver=S.person(rng, "m"), **g)


sc_tanker = Scenario(
    "water_tanker", "A water tanker booked and paid for but never sent",
    ["civic", "amounts", "times", "negation", "condition", "self-correction"],
    b_tanker,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, पानी का टैंकर बुक किया था।",
              "{greet}, main {name} {g_bol} {locality} se, paani ka tanker book kiya tha.",
              "{greet}, this is {name} from {locality}; I had booked a water tanker."),
            V("{greet}, {name} {g_bol}, {apt} में पानी बिल्कुल ख़त्म हो गया है।",
              "{greet}, {name} {g_bol}, {apt} mein paani bilkul khatam ho gaya hai.",
              "{greet}, this is {name}; the water in {apt} has run out completely."),
            V("बुकिंग {booking} पर {fee} भर {g_chuka} हूँ, टैंकर अब तक नहीं आया।",
              "Booking {booking} par {fee} bhar {g_chuka} hoon, tanker ab tak nahin aaya.",
              "I have paid {fee} on booking {booking}, and the tanker has still not come."),
            V("{name} {g_bol}, {d1} को टैंकर आना था, आज तक नहीं आया।",
              "{name} {g_bol}, {d1} ko tanker aana tha, aaj tak nahin aaya.",
              "This is {name}; the tanker was to come on {d1} and has not come to this day."),
        ),
        L(
            V("बुकिंग नंबर {booking} है, और पता {apt}, {locality} है।",
              "Booking number {booking} hai, aur pata {apt}, {locality} hai.",
              "The booking number is {booking}, and the address is {apt}, {locality}."),
            V("{litres} लीटर का टैंकर बुक किया था, {fee} ऑनलाइन भी भर दिए।",
              "{litres} litre ka tanker book kiya tha, {fee} online bhi bhar diye.",
              "I booked a {litres}-litre tanker and paid the {fee} online as well."),
        ),
        L(
            V("{d1} को {time} तक आना था, पर कोई नहीं आया।",
              "{d1} ko {time} tak aana tha, par koi nahin aaya.",
              "It was to arrive by {time} on {d1}, but nobody came."),
            V("समय {time} का नहीं, सॉरी, {time} ही तय था, और वो निकल गया।",
              "Samay {time} ka nahin, sorry, {time} hi tay tha, aur wo nikal gaya.",
              "The time was not {time} — sorry, {time} was what was fixed, and it has gone by."),
        ),
        OPT(
            V("ड्राइवर {driver} का नंबर दिया गया था, वो फ़ोन नहीं उठाते।",
              "Driver {driver} ka number diya gaya tha, wo phone nahin uthaate.",
              "The number of the driver, {driver}, was given, and he does not answer."),
            V("{driver} जी ने {d2} को कहा था कि शाम तक पहुँचा देंगे।",
              "{driver} ji ne {d2} ko kaha tha ki shaam tak pahunchaa denge.",
              "{driver} said on {d2} that he would deliver it by evening."),
        ),
        L(
            V("मैंने बुकिंग कैंसल नहीं की, और न ही {d1} के बाद कोई दूसरी की।",
              "Maine booking cancel nahin ki, aur na hi {d1} ke baad koi doosri ki.",
              "I did not cancel the booking, nor did I make another after {d1}."),
            V("न {booking} पर कोई पैसा बाक़ी है, न पता ग़लत दिया गया है।",
              "Na {booking} par koi paisa baaki hai, na pata galat diya gaya hai.",
              "No money is outstanding on {booking}, and the address given is not wrong."),
        ),
        OPT(
            V("घर में बुज़ुर्ग और बच्चे हैं, पीने का पानी भी ख़रीदना पड़ रहा है।",
              "Ghar mein buzurg aur bachche hain, peene ka paani bhi khareedna pad raha hai.",
              "There are elderly people and children at home, and we are having to buy drinking water too."),
            V("{apt} के बाक़ी घरों में भी {d1} से यही हाल है।",
              "{apt} ke baaki gharon mein bhi {d1} se yahi haal hai.",
              "The other houses in {apt} have been in the same state since {d1}."),
        ),
        OPT(
            V("या तो आज ही टैंकर भेजिए, या {fee} वापस कर दीजिए।",
              "Ya to aaj hi tanker bhejiye, ya {fee} waapas kar dijiye.",
              "Either send the tanker today, or refund the {fee}."),
            V("{litres} लीटर पूरा चाहिए, आधा टैंकर नहीं चलेगा।",
              "{litres} litre poora chaahiye, aadha tanker nahin chalega.",
              "I need the full {litres} litres; half a tanker will not do."),
        ),
        OPT(
            V("{locality} तक गाड़ी आसानी से आ जाती है, रास्ता चौड़ा है।",
              "{locality} tak gaadi aasaani se aa jaati hai, raasta chauda hai.",
              "A vehicle reaches {locality} easily; the road is wide."),
            V("आने से पहले {phone} पर कॉल करवा दीजिएगा, मैं नीचे आ {g_jaunga}।",
              "Aane se pehle {phone} par call karva dijiyega, main neeche aa {g_jaunga}.",
              "Please have someone call {phone} before coming and I will come downstairs."),
        ),
        L(
            V("अगर {days} दिन में टैंकर नहीं आया, तो मैं {booking} का {fee} वापस माँग {g_lunga}।",
              "Agar {days} din mein tanker nahin aaya, to main {booking} ka {fee} waapas maang {g_lunga}.",
              "If the tanker does not come within {days} days, I will ask for the {fee} on {booking} back."),
            V("{days} दिन में {booking} पर टैंकर भेजिए, वरना मुझे निगम में शिकायत करनी पड़ेगी।",
              "{days} din mein {booking} par tanker bhejiye, warna mujhe nigam mein shikaayat karni padegi.",
              "Please send the tanker on {booking} within {days} days, otherwise I will have to complain to the corporation."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि टैंकर कब निकलेगा।",
              "Kripya {phone} par bata dijiye ki tanker kab niklega.",
              "Please tell me on {phone} when the tanker will set out."),
            V("{booking} का स्टेटस {phone} पर भेज दीजिए।",
              "{booking} ka status {phone} par bhej dijiye.",
              "Please send the status of {booking} to {phone}."),
        ),
    ],
)


def b_solar(rng):
    name, g, _ = S.gendered(rng)
    cost = rng.randrange(40, 200) * 1000
    subsidy = int(cost * rng.choice([0.2, 0.3, 0.4]) // 1000) * 1000
    d1, d2 = S.two_dates(rng, 20, 60)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        cost=num(cost), subsidy=num(subsidy), d1=d1, d2=d2,
        app=S.alpha_code(rng, 2, 7, [2, 3, 4]), phone=S.phone(rng),
        months=small(rng.randrange(3, 14)),
        bank=S.pick(rng, E.BANK), consumer=S.numeric_code(rng, 7, [3, 4]),
        days=small(rng.choice([7, 10, 15])),
        company=S.pick(rng, E.COMPANY), kw=small(rng.choice([2, 3, 5])), **g)


sc_solar = Scenario(
    "solar_subsidy", "A rooftop solar subsidy that never arrived",
    ["civic", "amounts", "dates", "negation", "condition", "self-correction"],
    b_solar,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, सोलर पैनल की सब्सिडी अब तक नहीं आई।",
              "{greet}, main {name} {g_bol}, solar panel ki subsidy ab tak nahin aayi.",
              "{greet}, this is {name}; the subsidy for solar panels has still not come."),
            V("{greet}, {name} {g_bol} {locality} से, छत पर सोलर लगवाया था।",
              "{greet}, {name} {g_bol} {locality} se, chhat par solar lagvaaya tha.",
              "{greet}, this is {name} from {locality}; I had solar panels installed on the roof."),
            V("आवेदन {app} पर {subsidy} की सब्सिडी बननी थी।",
              "Aavedan {app} par {subsidy} ki subsidy banni thi.",
              "A subsidy of {subsidy} was due on application {app}."),
            V("{name} {g_bol}, {months} महीने से सब्सिडी का इंतज़ार कर {g_raha} हूँ।",
              "{name} {g_bol}, {months} mahine se subsidy ka intezaar kar {g_raha} hoon.",
              "This is {name}; I have been waiting for the subsidy for {months} months."),
        ),
        L(
            V("आवेदन नंबर {app} है, और कंज़्यूमर नंबर {consumer}।",
              "Aavedan number {app} hai, aur consumer number {consumer}.",
              "The application number is {app}, and the consumer number is {consumer}."),
            V("{kw} किलोवाट का सिस्टम {company} से लगवाया था।",
              "{kw} kilowatt ka system {company} se lagvaaya tha.",
              "I had a {kw} kilowatt system installed by {company}."),
        ),
        L(
            V("पूरा ख़र्चा {cost} का आया, जिसमें {subsidy} सरकार से मिलनी थी।",
              "Poora kharcha {cost} ka aaya, jismein {subsidy} sarkaar se milni thi.",
              "The whole cost came to {cost}, of which {subsidy} was to come from the government."),
            V("रक़म {subsidy} की नहीं, सॉरी, ख़र्चा {cost} था और सब्सिडी {subsidy}।",
              "Raqam {subsidy} ki nahin, sorry, kharcha {cost} tha aur subsidy {subsidy}.",
              "The amount is not {subsidy} — sorry, the cost was {cost} and the subsidy {subsidy}."),
        ),
        OPT(
            V("सिस्टम {d1} को लग गया था, और मीटर भी बदल दिया गया था।",
              "System {d1} ko lag gaya tha, aur meter bhi badal diya gaya tha.",
              "The system was installed on {d1}, and the meter was changed as well."),
            V("{d2} को विभाग के आदमी आकर जाँच भी कर गए थे।",
              "{d2} ko vibhaag ke aadmi aakar jaanch bhi kar gaye the.",
              "On {d2} the department's men came and carried out an inspection too."),
        ),
        L(
            V("मैंने सारे काग़ज़ {d1} को ही जमा कर दिए थे, कुछ बाक़ी नहीं रखा।",
              "Maine saare kaagaz {d1} ko hi jama kar diye the, kuch baaki nahin rakha.",
              "I submitted all the papers on {d1} itself and left nothing pending."),
            V("न {consumer} पर कोई बिल बाक़ी है, न {app} में कोई कमी बताई गई।",
              "Na {consumer} par koi bill baaki hai, na {app} mein koi kami bataayi gayi.",
              "No bill is outstanding on {consumer}, and no shortcoming was pointed out in {app}."),
        ),
        OPT(
            V("{company} वाले कहते हैं कि उनका काम {d1} को ही पूरा हो गया।",
              "{company} waale kehte hain ki unka kaam {d1} ko hi poora ho gaya.",
              "{company} says their work was completed on {d1} itself."),
            V("पोर्टल पर {app} का स्टेटस अब भी अंडर प्रोसेस दिख रहा है।",
              "Portal par {app} ka status ab bhi under process dikh raha hai.",
              "On the portal the status of {app} still shows as under process."),
        ),
        OPT(
            V("पैसा {bank} वाले खाते में आना है, डिटेल फ़ॉर्म में दी हुई है।",
              "Paisa {bank} waale khaate mein aana hai, detail form mein di hui hai.",
              "The money has to come into the {bank} account; the details are on the form."),
            V("{cost} में से {subsidy} के भरोसे ही मैंने ये काम करवाया था।",
              "{cost} mein se {subsidy} ke bharose hi maine ye kaam karvaaya tha.",
              "Out of the {cost}, it was on the strength of the {subsidy} that I had this done."),
        ),
        OPT(
            V("अगर कोई काग़ज़ बाक़ी है तो {phone} पर बता दीजिए।",
              "Agar koi kaagaz baaki hai to {phone} par bata dijiye.",
              "If any paper is pending, please tell me on {phone}."),
            V("बिजली का बिल तो घट गया, पर {subsidy} के बिना हिसाब नहीं बैठता।",
              "Bijli ka bill to ghat gaya, par {subsidy} ke bina hisaab nahin baithta.",
              "The electricity bill has come down, but without the {subsidy} the sums do not work out."),
        ),
        L(
            V("अगर {days} दिन में {subsidy} नहीं आई, तो मैं विभाग में शिकायत {g_karunga}।",
              "Agar {days} din mein {subsidy} nahin aayi, to main vibhaag mein shikaayat {g_karunga}.",
              "If the {subsidy} does not come within {days} days, I will complain to the department."),
            V("{days} दिन में {app} निपटाइए, वरना मुझे अफ़सर से मिलना पड़ेगा।",
              "{days} din mein {app} niptaaiye, warna mujhe afsar se milna padega.",
              "Please settle {app} within {days} days, otherwise I will have to meet the officer."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} कहाँ अटका है।",
              "Kripya {phone} par bata dijiye ki {app} kahaan atka hai.",
              "Please tell me on {phone} where {app} is stuck."),
            V("पैसा आते ही {phone} पर मैसेज भिजवा दीजिए।",
              "Paisa aate hi {phone} par message bhijva dijiye.",
              "As soon as the money comes, please have a message sent to {phone}."),
        ),
    ],
)


def b_meter(rng):
    name, g, _ = S.gendered(rng)
    reading = rng.randrange(3000, 20000)
    bill = rng.randrange(8, 60) * 100
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        reading=num(reading), bill=num(bill), d1=d1, d2=d2,
        consumer=S.numeric_code(rng, 7, [3, 4]), phone=S.phone(rng),
        months=small(rng.randrange(2, 10)),
        cno=S.alpha_code(rng, 2, 5, [2, 3, 2]),
        days=small(rng.choice([5, 7, 10])),
        officer=S.person(rng, "m"), **g)


sc_meter = Scenario(
    "meter_replacement", "A faulty meter the department will not change",
    ["utilities", "numbers", "dates", "negation", "condition", "self-correction"],
    b_meter,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, बिजली का मीटर ख़राब है।",
              "{greet}, main {name} {g_bol} {locality} se, bijli ka meter kharaab hai.",
              "{greet}, this is {name} from {locality}; the electricity meter is faulty."),
            V("{greet}, {name} {g_bol}, मीटर बदलवाने के लिए {months} महीने से कह {g_raha} हूँ।",
              "{greet}, {name} {g_bol}, meter badalvaane ke liye {months} mahine se keh {g_raha} hoon.",
              "{greet}, this is {name}; I have been asking for {months} months to have the meter changed."),
            V("कंज़्यूमर नंबर {consumer} है, और मीटर {d1} से तेज़ चल रहा है।",
              "Consumer number {consumer} hai, aur meter {d1} se tez chal raha hai.",
              "The consumer number is {consumer}, and the meter has been running fast since {d1}."),
            V("{name} {g_bol}, मीटर की रीडिंग अपने आप बढ़ती जा रही है।",
              "{name} {g_bol}, meter ki reading apne aap badhti ja rahi hai.",
              "This is {name}; the meter reading keeps rising by itself."),
        ),
        L(
            V("कंज़्यूमर नंबर {consumer} है, घर {locality} में है।",
              "Consumer number {consumer} hai, ghar {locality} mein hai.",
              "The consumer number is {consumer}, and the house is in {locality}."),
            V("मीटर में अभी रीडिंग {reading} दिख रही है।",
              "Meter mein abhi reading {reading} dikh rahi hai.",
              "The meter is currently showing a reading of {reading}."),
        ),
        L(
            V("पहले बिल {bill} आता था, अब {months} महीने से दोगुना आ रहा है।",
              "Pehle bill {bill} aata tha, ab {months} mahine se doguna aa raha hai.",
              "The bill used to be {bill}; for {months} months it has been coming double."),
            V("रीडिंग {reading} की नहीं, सॉरी, {reading} ही है, पर इतनी बिजली जली नहीं।",
              "Reading {reading} ki nahin, sorry, {reading} hi hai, par itni bijli jali nahin.",
              "The reading is not {reading} — sorry, it is {reading} — but that much power was not used."),
        ),
        OPT(
            V("घर में सिर्फ़ पंखे, बल्ब और फ़्रिज हैं, और कुछ नहीं।",
              "Ghar mein sirf pankhe, balb aur fridge hain, aur kuch nahin.",
              "The house has only fans, bulbs and a fridge, nothing else."),
            V("{d2} को मैंने सब कुछ बंद करके देखा, मीटर फिर भी चलता रहा।",
              "{d2} ko maine sab kuch band karke dekha, meter phir bhi chalta raha.",
              "On {d2} I switched everything off and watched; the meter still kept running."),
        ),
        L(
            V("मैंने मीटर से कोई छेड़छाड़ नहीं की, सील आज भी वैसी ही है।",
              "Maine meter se koi chhedchhaad nahin ki, seal aaj bhi waisi hi hai.",
              "I have not tampered with the meter; the seal is still just as it was."),
            V("न {consumer} पर कोई बकाया है, न कभी बिल देर से भरा है।",
              "Na {consumer} par koi bakaaya hai, na kabhi bill der se bhara hai.",
              "Nothing is outstanding on {consumer}, and I have never paid a bill late."),
        ),
        OPT(
            V("{d2} को शिकायत दर्ज करवाई थी, नंबर {cno} मिला था।",
              "{d2} ko shikaayat darj karvaayi thi, number {cno} mila tha.",
              "I registered a complaint on {d2} and was given number {cno}."),
            V("शिकायत {cno} पर जेई साहब आए थे, पर मीटर नहीं बदला।",
              "Shikaayat {cno} par JE saahab aaye the, par meter nahin badla.",
              "On complaint {cno} the junior engineer came, but the meter was not changed."),
        ),
        OPT(
            V("अधिकारी {officer} जी ने कहा था कि टेस्टिंग के लिए भेजेंगे।",
              "Adhikaari {officer} ji ne kaha tha ki testing ke liye bhejenge.",
              "The officer, {officer}, said it would be sent for testing."),
            V("अगर टेस्टिंग में मीटर सही निकला तो मैं ख़र्चा दे {g_dunga}।",
              "Agar testing mein meter sahi nikla to main kharcha de {g_dunga}.",
              "If the meter turns out to be correct on testing, I will pay the cost."),
        ),
        OPT(
            V("हर महीने इतना बिल भरना मेरे बस की बात नहीं है।",
              "Har mahine itna bill bharna mere bas ki baat nahin hai.",
              "Paying such a bill every month is beyond my means."),
            V("पड़ोस में सबका बिल {bill} के आसपास ही आता है।",
              "Pados mein sabka bill {bill} ke aaspaas hi aata hai.",
              "Everyone in the neighbourhood gets a bill of around {bill}."),
        ),
        L(
            V("अगर {days} दिन में {consumer} का मीटर नहीं बदला, तो मैं विद्युत लोकपाल {g_jaunga}।",
              "Agar {days} din mein {consumer} ka meter nahin badla, to main vidyut lokpal {g_jaunga}.",
              "If the meter on {consumer} is not changed within {days} days, I will go to the electricity ombudsman."),
            V("{days} दिन में {cno} पर टेस्टिंग करवाइए, वरना मुझे आगे शिकायत करनी पड़ेगी।",
              "{days} din mein {cno} par testing karvaaiye, warna mujhe aage shikaayat karni padegi.",
              "Please have it tested under {cno} within {days} days, otherwise I will have to complain further."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि आदमी कब आएगा।",
              "Kripya {phone} par bata dijiye ki aadmi kab aayega.",
              "Please tell me on {phone} when someone will come."),
            V("{cno} पर कार्रवाई करके {phone} पर सूचना दीजिए।",
              "{cno} par kaarrvaai karke {phone} par soochna dijiye.",
              "Please act on {cno} and send word to {phone}."),
        ),
    ],
)


def b_streetlight(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        school=S.pick(rng, E.SCHOOL), d1=d1, d2=d2,
        poles=small(rng.randrange(3, 18)), ward=small(rng.randrange(1, 40)),
        cno=S.alpha_code(rng, 3, 5, [3, 2, 3]), phone=S.phone(rng),
        months=small(rng.randrange(2, 10)),
        days=small(rng.choice([3, 5, 7])),
        officer=S.person(rng),
        time=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "raat"), **g)


sc_streetlight = Scenario(
    "street_light", "A lane left dark for months",
    ["civic", "numbers", "times", "negation", "condition", "self-correction"],
    b_streetlight,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, गली की लाइटें बंद पड़ी हैं।",
              "{greet}, main {name} {g_bol} {locality} se, gali ki lightein band padi hain.",
              "{greet}, this is {name} from {locality}; the lights in our lane are out."),
            V("{greet}, {name} {g_bol}, वार्ड {ward} में {months} महीने से अंधेरा है।",
              "{greet}, {name} {g_bol}, ward {ward} mein {months} mahine se andhera hai.",
              "{greet}, this is {name}; ward {ward} has been in darkness for {months} months."),
            V("{poles} खंभों की लाइटें {d1} से नहीं जल रहीं।",
              "{poles} khambhon ki lightein {d1} se nahin jal raheen.",
              "The lights on {poles} poles have not been working since {d1}."),
            V("{name} {g_bol}, शाम {time} के बाद निकलना मुश्किल हो जाता है।",
              "{name} {g_bol}, shaam {time} ke baad nikalna mushkil ho jaata hai.",
              "This is {name}; after {time} in the evening it becomes difficult to go out."),
        ),
        L(
            V("गली {locality} में है, और वार्ड {ward} में आती है।",
              "Gali {locality} mein hai, aur ward {ward} mein aati hai.",
              "The lane is in {locality} and falls in ward {ward}."),
            V("{locality} की मुख्य सड़क से {school} तक पूरा रास्ता अंधेरे में है।",
              "{locality} ki mukhya sadak se {school} tak poora raasta andhere mein hai.",
              "From the main road of {locality} up to {school}, the whole way is in darkness."),
        ),
        L(
            V("{locality} में कुल {poles} खंभे हैं, और एक पर भी लाइट नहीं जलती।",
              "{locality} mein kul {poles} khambhe hain, aur ek par bhi light nahin jalti.",
              "There are {poles} poles in all in {locality}, and not one light works."),
            V("संख्या {poles} की नहीं, सॉरी, वार्ड {ward} की इस गली में {poles} ही खंभे हैं।",
              "Sankhya {poles} ki nahin, sorry, ward {ward} ki is gali mein {poles} hi khambhe hain.",
              "The number is not {poles} — sorry, this lane in ward {ward} has exactly {poles} poles."),
        ),
        OPT(
            V("{school} के बच्चे शाम की क्लास से इसी रास्ते लौटते हैं।",
              "{school} ke bachche shaam ki class se isi raaste lautte hain.",
              "The children from {school} come back along this road from evening classes."),
            V("{time} के बाद औरतों का अकेले निकलना ठीक नहीं लगता।",
              "{time} ke baad auraton ka akele nikalna theek nahin lagta.",
              "After {time} it does not feel safe for women to go out alone."),
        ),
        L(
            V("हमने {ward} में कभी कोई तार नहीं खींचा, न किसी खंभे से कनेक्शन लिया।",
              "Humne {ward} mein kabhi koi taar nahin kheencha, na kisi khambhe se connection liya.",
              "In ward {ward} we have never pulled a wire, nor taken a connection from any pole."),
            V("न {ward} में कोई बकाया है, न {poles} में से कोई लाइट तोड़ी गई है।",
              "Na {ward} mein koi bakaaya hai, na {poles} mein se koi light todi gayi hai.",
              "Nothing is outstanding in {ward}, and not one of the {poles} lights has been broken."),
        ),
        OPT(
            V("{d2} को ऑनलाइन शिकायत दी थी, नंबर {cno} मिला था।",
              "{d2} ko online shikaayat di thi, number {cno} mila tha.",
              "I complained online on {d2} and was given number {cno}."),
            V("{d2} से शिकायत {cno} खुली पड़ी है, कोई नहीं आया।",
              "{d2} se shikaayat {cno} khuli padi hai, koi nahin aaya.",
              "Since {d2} complaint {cno} has stayed open, and nobody has come."),
        ),
        OPT(
            V("पार्षद {officer} जी को भी बता {g_chuka} हूँ, उन्होंने फ़ाइल भेजने को कहा।",
              "Paarshad {officer} ji ko bhi bata {g_chuka} hoon, unhone file bhejne ko kaha.",
              "I have told the councillor, {officer}, as well, and he said he would send the file."),
            V("वार्ड {ward} के बाक़ी हिस्सों में लाइटें लग चुकी हैं।",
              "Ward {ward} ke baaki hisson mein lightein lag chuki hain.",
              "Lights have already been fitted in the other parts of ward {ward}."),
        ),
        OPT(
            V("अंधेरे की वजह से दो बार चोरी भी हो चुकी है।",
              "Andhere ki wajah se do baar chori bhi ho chuki hai.",
              "Because of the darkness there have already been two thefts."),
            V("अगर बल्ब की कमी है तो बता दीजिए, हम ख़ुद ख़रीद लेंगे।",
              "Agar balb ki kami hai to bata dijiye, hum khud khareed lenge.",
              "If there is a shortage of bulbs, tell us and we will buy them ourselves."),
        ),
        L(
            V("अगर {days} दिन में {cno} पर लाइटें नहीं जलीं, तो हम निगम में आवेदन देंगे।",
              "Agar {days} din mein {cno} par lightein nahin jaleen, to hum nigam mein aavedan denge.",
              "If the lights are not working on {cno} within {days} days, we will apply to the corporation."),
            V("{days} दिन में {poles} खंभों के लिए आदमी भेजिए, वरना मुझे ऊपर शिकायत करनी पड़ेगी।",
              "{days} din mein {poles} khambhon ke liye aadmi bhejiye, warna mujhe oopar shikaayat karni padegi.",
              "Please send someone for the {poles} poles within {days} days, otherwise I will complain higher up."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि काम कब शुरू होगा।",
              "Kripya {phone} par bata dijiye ki kaam kab shuru hoga.",
              "Please tell me on {phone} when the work will begin."),
            V("{cno} पर कार्रवाई करके {phone} पर सूचना भिजवा दीजिए।",
              "{cno} par kaarrvaai karke {phone} par soochna bhijva dijiye.",
              "Please act on {cno} and have word sent to {phone}."),
        ),
    ],
)


SCENARIOS = [sc_sewer, sc_garbage, sc_tanker, sc_solar, sc_meter,
             sc_streetlight]
