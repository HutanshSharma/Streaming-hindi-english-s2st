# DTH, blocked SIMs, OTPs, app subscriptions and returned routers.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small


def b_dth(rng):
    name, g, _ = S.gendered(rng)
    pack = rng.choice([299, 399, 499, 599, 699])
    paid = pack + rng.randrange(1, 6) * 100
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), pack=num(pack), paid=num(paid),
        extra=num(paid - pack), d1=d1, d2=d2,
        cust=S.numeric_code(rng, 10, [4, 3, 3]), phone=S.phone(rng),
        days=small(rng.choice([2, 3, 5])),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        channels=small(rng.choice([80, 120, 150, 200])), **g)


sc_dth = Scenario(
    "dth_recharge", "A television recharge that took the money and stopped the channels",
    ["telecom", "amounts", "digits", "negation", "condition", "self-correction"],
    b_dth,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, रिचार्ज के बाद भी टीवी नहीं चल रहा।",
              "{greet}, main {name} {g_bol}, recharge ke baad bhi TV nahin chal raha.",
              "{greet}, this is {name}; the television is not working even after a recharge."),
            V("{greet}, {name} {g_bol} {locality} से, {telecom} का डीटीएच बंद पड़ा है।",
              "{greet}, {name} {g_bol} {locality} se, {telecom} ka DTH band pada hai.",
              "{greet}, this is {name} from {locality}; the {telecom} dish connection is dead."),
            V("कस्टमर आईडी {cust} पर {d1} को {paid} का रिचार्ज किया था।",
              "Customer ID {cust} par {d1} ko {paid} ka recharge kiya tha.",
              "I did a recharge of {paid} on customer ID {cust} on {d1}."),
            V("{name} {g_bol}, {d1} से सारे चैनल बंद हैं और पैसा कट चुका है।",
              "{name} {g_bol}, {d1} se saare channel band hain aur paisa kat chuka hai.",
              "This is {name}; all the channels have been off since {d1} and the money has gone."),
        ),
        L(
            V("कस्टमर आईडी {cust} है, और पैक {pack} महीने का चल रहा था।",
              "Customer ID {cust} hai, aur pack {pack} mahine ka chal raha tha.",
              "The customer ID is {cust}, and a {pack} monthly pack was running."),
            V("{channels} चैनल वाला पैक लिया था, जो {pack} का बनता है।",
              "{channels} channel waala pack liya tha, jo {pack} ka banta hai.",
              "I had taken the {channels}-channel pack, which comes to {pack}."),
        ),
        L(
            V("{d1} को {paid} कट गए, यानी {extra} पैक से ज़्यादा।",
              "{d1} ko {paid} kat gaye, yaani {extra} pack se zyaada.",
              "On {d1} {paid} was deducted, which is {extra} more than the pack."),
            V("रक़म {pack} की नहीं, सॉरी, {paid} कटी है, और चैनल फिर भी बंद हैं।",
              "Raqam {pack} ki nahin, sorry, {paid} kati hai, aur channel phir bhi band hain.",
              "The amount was not {pack} — sorry, {paid} was taken — and the channels are still off."),
        ),
        OPT(
            V("स्क्रीन पर अब भी रिचार्ज करने का मैसेज आ रहा है।",
              "Screen par ab bhi recharge karne ka message aa raha hai.",
              "The screen still shows a message asking me to recharge."),
            V("{d2} को सेट टॉप बॉक्स बंद करके चालू भी किया, कुछ नहीं हुआ।",
              "{d2} ko set top box band karke chaalu bhi kiya, kuch nahin hua.",
              "On {d2} I switched the set-top box off and on as well, and nothing happened."),
        ),
        L(
            V("मैंने पैक बदला नहीं, और न ही {d1} के बाद कोई चैनल हटाया।",
              "Maine pack badla nahin, aur na hi {d1} ke baad koi channel hataaya.",
              "I did not change the pack, nor did I remove any channel after {d1}."),
            V("न कोई बकाया था, न {cust} पर कोई शिकायत दर्ज थी।",
              "Na koi bakaaya tha, na {cust} par koi shikaayat darj thi.",
              "Nothing was outstanding, and no complaint was registered on {cust}."),
        ),
        OPT(
            V("{d2} को कस्टमर केयर पर बात की थी, नंबर {cno} मिला था।",
              "{d2} ko customer care par baat ki thi, number {cno} mila tha.",
              "I spoke to customer care on {d2} and was given number {cno}."),
            V("शिकायत {cno} पर कहा गया था चौबीस घंटे में ठीक हो जाएगा।",
              "Shikaayat {cno} par kaha gaya tha chaubees ghante mein theek ho jaayega.",
              "On complaint {cno} I was told it would be fixed within twenty-four hours."),
        ),
        OPT(
            V("घर में बुज़ुर्ग हैं, उनका सारा दिन टीवी पर ही कटता है।",
              "Ghar mein buzurg hain, unka saara din TV par hi katta hai.",
              "There are elderly people at home who spend the whole day watching television."),
            V("{extra} जो ज़्यादा कटे हैं, वो भी वापस होने चाहिए।",
              "{extra} jo zyaada kate hain, wo bhi waapas hone chaahiye.",
              "The {extra} that was taken over and above should also come back."),
        ),
        OPT(
            V("अगर बॉक्स ख़राब है तो आदमी भेजिए, मैं घर पर {g_rahunga}।",
              "Agar box kharaab hai to aadmi bhejiye, main ghar par {g_rahunga}.",
              "If the box is faulty, send someone; I will be at home."),
            V("{locality} में आपके लोग रोज़ आते हैं, एक चक्कर यहाँ भी लगवा दीजिए।",
              "{locality} mein aapke log roz aate hain, ek chakkar yahaan bhi lagva dijiye.",
              "Your people come to {locality} every day; please have them call here too."),
        ),
        L(
            V("अगर {days} दिन में {cust} पर चैनल चालू नहीं हुए, तो मैं कनेक्शन कटवा {g_dunga}।",
              "Agar {days} din mein {cust} par channel chaalu nahin hue, to main connection katva {g_dunga}.",
              "If the channels on {cust} are not restored within {days} days, I will have the connection cancelled."),
            V("{days} दिन में {paid} वापस कीजिए, वरना मैं शिकायत दर्ज {g_karunga}।",
              "{days} din mein {paid} waapas kijiye, warna main shikaayat darj {g_karunga}.",
              "Please refund the {paid} within {days} days, otherwise I will register a complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {cust} पर क्या दिक़्क़त है।",
              "Kripya {phone} par bata dijiye ki {cust} par kya dikkat hai.",
              "Please tell me on {phone} what the problem on {cust} is."),
            V("ठीक होते ही मुझे {phone} पर मैसेज कर दीजिए।",
              "Theek hote hi mujhe {phone} par message kar dijiye.",
              "As soon as it is fixed, please send me a message on {phone}."),
        ),
    ],
)


def b_sim_block(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), city=S.pick(rng, E.CITY),
        shop=S.pick(rng, E.SHOP), d1=d1, d2=d2,
        phone=S.phone(rng), alt=S.phone(rng),
        bank=S.pick(rng, E.BANK), days=small(rng.choice([1, 2, 3])),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        years=small(rng.choice([3, 5, 8, 12])), **g)


sc_sim_block = Scenario(
    "sim_blocked", "A number blocked without warning",
    ["telecom", "digits", "dates", "negation", "condition", "self-correction"],
    b_sim_block,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, मेरा नंबर अचानक बंद कर दिया गया है।",
              "{greet}, main {name} {g_bol}, mera number achaanak band kar diya gaya hai.",
              "{greet}, this is {name}; my number has suddenly been blocked."),
            V("{greet}, {name} {g_bol} {city} से, {telecom} ने मेरी सिम बंद कर दी है।",
              "{greet}, {name} {g_bol} {city} se, {telecom} ne meri SIM band kar di hai.",
              "{greet}, this is {name} from {city}; {telecom} has blocked my SIM."),
            V("{d1} से नंबर {phone} बिल्कुल नहीं चल रहा, न कॉल न मैसेज।",
              "{d1} se number {phone} bilkul nahin chal raha, na call na message.",
              "Since {d1} number {phone} has not worked at all — no calls, no messages."),
            V("{name} {g_bol}, {years} साल पुराना नंबर बिना बताए बंद कर दिया गया।",
              "{name} {g_bol}, {years} saal purana number bina bataaye band kar diya gaya.",
              "This is {name}; a {years}-year-old number has been blocked without any warning."),
        ),
        L(
            V("नंबर {phone} है, और {years} साल से मेरे ही नाम पर है।",
              "Number {phone} hai, aur {years} saal se mere hi naam par hai.",
              "The number is {phone}, and it has been in my own name for {years} years."),
            V("सिम {shop} से ली थी, और सारे काग़ज़ वहीं जमा किए थे।",
              "SIM {shop} se li thi, aur saare kaagaz wahin jama kiye the.",
              "I took the SIM from {shop} and submitted all the papers there."),
        ),
        L(
            V("{d1} को एक मैसेज आया कि वेरिफ़िकेशन अधूरा है, और नंबर बंद हो गया।",
              "{d1} ko ek message aaya ki verification adhoora hai, aur number band ho gaya.",
              "On {d1} a message came saying verification was incomplete, and the number went dead."),
            V("तारीख़ {d2} की नहीं, सॉरी, {d1} को ही बंद हुआ था, याद है मुझे।",
              "Taareekh {d2} ki nahin, sorry, {d1} ko hi band hua tha, yaad hai mujhe.",
              "The date was not {d2} — sorry, it went dead on {d1}; I remember it."),
        ),
        OPT(
            V("मेरा आधार और फ़ोटो {shop} पर पहले से ही लगे हुए हैं।",
              "Mera aadhaar aur photo {shop} par pehle se hi lage hue hain.",
              "My Aadhaar and photograph are already on file at {shop}."),
            V("{d2} को मैं दोबारा {shop} गया था और काग़ज़ फिर से दिए।",
              "{d2} ko main dobaara {shop} gaya tha aur kaagaz phir se diye.",
              "On {d2} I went to {shop} again and gave the papers a second time."),
        ),
        L(
            V("मैंने न कोई ग़लत कॉल की, न {d1} के बाद किसी को सिम दी।",
              "Maine na koi galat call ki, na {d1} ke baad kisi ko SIM di.",
              "I made no improper calls, nor did I give the SIM to anyone after {d1}."),
            V("न सिम किसी और के नाम है, न {shop} पर {d2} तक कोई शिकायत आई है।",
              "Na SIM kisi aur ke naam hai, na {shop} par {d2} tak koi shikaayat aayi hai.",
              "The SIM is not in anyone else's name, and no complaint reached {shop} about it up to {d2}."),
        ),
        OPT(
            V("इसी नंबर पर {bank} का ओटीपी आता है, पैसे निकालना भी बंद हो गया।",
              "Isi number par {bank} ka OTP aata hai, paise nikaalna bhi band ho gaya.",
              "The {bank} OTP comes to this very number, so even withdrawing money has stopped."),
            V("{bank} में यही नंबर रजिस्टर्ड है, बदलवाना भी आसान नहीं।",
              "{bank} mein yahi number registered hai, badalvaana bhi aasaan nahin.",
              "This same number is registered with {bank}, and changing it is not easy either."),
        ),
        OPT(
            V("{d2} को कस्टमर केयर पर बात की, कंप्लेंट नंबर {cno} मिला।",
              "{d2} ko customer care par baat ki, complaint number {cno} mila.",
              "I spoke to customer care on {d2} and got complaint number {cno}."),
            V("शिकायत {cno} पर अभी तक कोई जवाब नहीं आया।",
              "Shikaayat {cno} par abhi tak koi jawaab nahin aaya.",
              "No reply has come on complaint {cno} so far."),
        ),
        OPT(
            V("घर में सबके पास यही नंबर है, कोई मुझसे संपर्क नहीं कर पा रहा।",
              "Ghar mein sabke paas yahi number hai, koi mujhse sampark nahin kar pa raha.",
              "Everyone at home has this number, and nobody is able to reach me."),
            V("फ़िलहाल {alt} पर बात हो सकती है, पर वो मेरा नंबर नहीं है।",
              "Filhaal {alt} par baat ho sakti hai, par wo mera number nahin hai.",
              "For now I can be reached on {alt}, but that is not my own number."),
        ),
        L(
            V("अगर {days} दिन में नंबर चालू नहीं हुआ, तो मैं ट्राई में शिकायत {g_karunga}।",
              "Agar {days} din mein number chaalu nahin hua, to main TRAI mein shikaayat {g_karunga}.",
              "If the number is not restored within {days} days, I will complain to TRAI."),
            V("{days} दिन में {cno} पर सिम चालू कीजिए, वरना मुझे आगे जाना पड़ेगा।",
              "{days} din mein {cno} par SIM chaalu kijiye, warna mujhe aage jaana padega.",
              "Please restore the SIM under {cno} within {days} days, otherwise I will take it further."),
        ),
        L(
            V("कृपया {alt} पर बता दीजिए कि और क्या करना है।",
              "Kripya {alt} par bata dijiye ki aur kya karna hai.",
              "Please tell me on {alt} what else needs to be done."),
            V("चालू होते ही {alt} पर एक मैसेज भिजवा दीजिए।",
              "Chaalu hote hi {alt} par ek message bhijva dijiye.",
              "As soon as it is restored, please have a message sent to {alt}."),
        ),
    ],
)


def b_otp(rng):
    name, g, _ = S.gendered(rng)
    d1 = S.a_date(rng)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), bank=S.pick(rng, E.BANK),
        city=S.pick(rng, E.CITY), d1=d1, d2=S.a_date(rng),
        phone=S.phone(rng), alt=S.phone(rng),
        amt=num(rng.randrange(2, 80) * 1000),
        time=clock(rng.choice([9, 10, 11, 5, 6]), rng.choice([0, 15, 30]),
                   rng.choice(["subah", "shaam"])),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]), phone2=S.phone(rng),
        days=small(rng.choice([1, 2, 3])),
        hours=small(rng.choice([24, 48])), **g)


sc_otp = Scenario(
    "otp_not_received", "Messages, and the one-time passwords with them, stopped coming",
    ["telecom", "digits", "times", "negation", "condition", "self-correction"],
    b_otp,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, मेरे नंबर पर ओटीपी आना बंद हो गया है।",
              "{greet}, main {name} {g_bol}, mere number par OTP aana band ho gaya hai.",
              "{greet}, this is {name}; OTPs have stopped coming to my number."),
            V("{greet}, {name} {g_bol} {city} से, {telecom} पर मैसेज नहीं आ रहे।",
              "{greet}, {name} {g_bol} {city} se, {telecom} par message nahin aa rahe.",
              "{greet}, this is {name} from {city}; messages are not coming on {telecom}."),
            V("नंबर {phone} पर {d1} से एक भी बैंक मैसेज नहीं आया।",
              "Number {phone} par {d1} se ek bhi bank message nahin aaya.",
              "Not a single bank message has come to number {phone} since {d1}."),
            V("{name} {g_bol}, {bank} का ओटीपी न आने से पेमेंट अटक गई है।",
              "{name} {g_bol}, {bank} ka OTP na aane se payment atak gayi hai.",
              "This is {name}; a payment is stuck because the {bank} OTP does not arrive."),
        ),
        L(
            V("नंबर {phone} है, और कॉल ठीक चल रही हैं, सिर्फ़ मैसेज नहीं आते।",
              "Number {phone} hai, aur call theek chal rahi hain, sirf message nahin aate.",
              "The number is {phone}; calls work fine, only messages do not arrive."),
            V("{phone} पर आउटगोइंग मैसेज जाते हैं, पर आने वाले नहीं आते।",
              "{phone} par outgoing message jaate hain, par aane waale nahin aate.",
              "Outgoing messages go from {phone}, but incoming ones do not arrive."),
        ),
        L(
            V("{d1} को {time} मैंने {amt} की पेमेंट करनी थी, ओटीपी ही नहीं आया।",
              "{d1} ko {time} maine {amt} ki payment karni thi, OTP hi nahin aaya.",
              "On {d1} at {time} I had to make a payment of {amt}, and no OTP came at all."),
            V("रक़म {amt} की थी, और {time} तक इंतज़ार करने पर भी कुछ नहीं आया।",
              "Raqam {amt} ki thi, aur {time} tak intezaar karne par bhi kuch nahin aaya.",
              "The amount was {amt}, and even waiting till {time} nothing arrived."),
        ),
        OPT(
            V("मैंने फ़ोन बंद करके चालू किया, सिम भी निकालकर लगाई।",
              "Maine phone band karke chaalu kiya, SIM bhi nikaalkar lagaayi.",
              "I switched the phone off and on, and took the SIM out and put it back."),
            V("{d2} को दूसरे फ़ोन में सिम डालकर देखी, तब भी मैसेज नहीं आए।",
              "{d2} ko doosre phone mein SIM daalkar dekhi, tab bhi message nahin aaye.",
              "On {d2} I tried the SIM in another phone, and even then no messages came."),
        ),
        L(
            V("मैंने कोई डीएनडी चालू नहीं करवाया, और न कोई सर्विस बंद कराई।",
              "Maine koi DND chaalu nahin karvaaya, aur na koi service band karaayi.",
              "I did not activate any DND, nor did I have any service stopped."),
            V("न {phone} पर कोई बकाया है, न कोई पैक ख़त्म हुआ है।",
              "Na {phone} par koi bakaaya hai, na koi pack khatam hua hai.",
              "Nothing is outstanding on {phone}, and no pack has expired."),
        ),
        OPT(
            V("{d2} को कस्टमर केयर ने {hours} घंटे का समय माँगा था।",
              "{d2} ko customer care ne {hours} ghante ka samay maanga tha.",
              "On {d2} customer care asked for {hours} hours."),
            V("शिकायत नंबर {cno} है, और उस पर भी कुछ नहीं हुआ।",
              "Shikaayat number {cno} hai, aur us par bhi kuch nahin hua.",
              "The complaint number is {cno}, and nothing has happened on that either."),
        ),
        OPT(
            V("{bank} वाले कहते हैं कि उनकी तरफ़ से मैसेज भेजा जा चुका है।",
              "{bank} waale kehte hain ki unki taraf se message bheja ja chuka hai.",
              "{bank} says the message has already been sent from their side."),
            V("दूसरे नंबर {alt} पर वही ओटीपी ठीक आ जाता है।",
              "Doosre number {alt} par wahi OTP theek aa jaata hai.",
              "On the other number, {alt}, the same OTP arrives perfectly well."),
        ),
        OPT(
            V("ज़रूरी पेमेंट रुकी हुई हैं, {amt} का काम अटका पड़ा है।",
              "Zaroori payment ruki hui hain, {amt} ka kaam atka pada hai.",
              "Important payments are held up; work worth {amt} is stuck."),
            V("जब तक ठीक न हो, मुझे {phone2} पर कॉल कर लीजिएगा।",
              "Jab tak theek na ho, mujhe {phone2} par call kar lijiyega.",
              "Until it is fixed, please call me on {phone2}."),
        ),
        L(
            V("अगर {days} दिन में {phone} पर मैसेज चालू नहीं हुए, तो मैं नंबर पोर्ट करवा {g_lunga}।",
              "Agar {days} din mein {phone} par message chaalu nahin hue, to main number port karva {g_lunga}.",
              "If messages do not start on {phone} within {days} days, I will have the number ported."),
            V("{days} दिन में {cno} पर ठीक कीजिए, वरना मैं ट्राई में शिकायत {g_karunga}।",
              "{days} din mein {cno} par theek kijiye, warna main TRAI mein shikaayat {g_karunga}.",
              "Please fix it under {cno} within {days} days, otherwise I will complain to TRAI."),
        ),
        L(
            V("कृपया {phone2} पर बता दीजिए कि दिक़्क़त क्या है।",
              "Kripya {phone2} par bata dijiye ki dikkat kya hai.",
              "Please tell me on {phone2} what the problem is."),
            V("{cno} पर स्टेटस अपडेट करके मुझे {phone2} पर बताइएगा।",
              "{cno} par status update karke mujhe {phone2} par bataaiyega.",
              "Please update the status on {cno} and tell me on {phone2}."),
        ),
    ],
)


def b_app_sub(rng):
    name, g, _ = S.gendered(rng)
    per_month = rng.choice([99, 149, 199, 299, 499])
    months = rng.randrange(3, 12)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, city=S.pick(rng, E.CITY), bank=S.pick(rng, E.BANK),
        per_month=num(per_month), months=small(months),
        total=num(per_month * months), d1=d1, d2=d2,
        last4=S.numeric_code(rng, 4), phone=S.phone(rng),
        company=S.pick(rng, E.COMPANY),
        days=small(rng.choice([3, 5, 7])),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]), **g)


sc_app_sub = Scenario(
    "app_subscription", "An app subscription that renews itself every month",
    ["telecom", "amounts", "digits", "negation", "condition", "self-correction"],
    b_app_sub,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, एक ऐप हर महीने अपने आप पैसे काट रहा है।",
              "{greet}, main {name} {g_bol}, ek app har mahine apne aap paise kaat raha hai.",
              "{greet}, this is {name}; an app is deducting money by itself every month."),
            V("{greet}, {name} {g_bol} {city} से, {bank} के कार्ड से सब्सक्रिप्शन कट रहा है।",
              "{greet}, {name} {g_bol} {city} se, {bank} ke card se subscription kat raha hai.",
              "{greet}, this is {name} from {city}; a subscription is being charged to a {bank} card."),
            V("कार्ड {last4} से हर महीने {per_month} कट जाते हैं, और मैंने कभी हाँ नहीं कहा।",
              "Card {last4} se har mahine {per_month} kat jaate hain, aur maine kabhi haan nahin kaha.",
              "{per_month} goes from card {last4} every month, and I never agreed to it."),
            V("{name} {g_bol}, {months} महीने से एक ही ऐप का पैसा कट रहा है।",
              "{name} {g_bol}, {months} mahine se ek hi app ka paisa kat raha hai.",
              "This is {name}; money for one app has been going out for {months} months."),
        ),
        L(
            V("कार्ड के आख़िरी चार अंक {last4} हैं, और कटौती {per_month} की है।",
              "Card ke aakhiri chaar ank {last4} hain, aur katauti {per_month} ki hai.",
              "The last four digits of the card are {last4}, and the deduction is {per_month}."),
            V("{d1} से शुरू हुआ था, और हर महीने की उसी तारीख़ को कटता है।",
              "{d1} se shuru hua tha, aur har mahine ki usi taareekh ko katta hai.",
              "It started on {d1}, and it is deducted on the same date every month."),
        ),
        L(
            V("{months} महीने में कुल {total} जा चुके हैं।",
              "{months} mahine mein kul {total} ja chuke hain.",
              "Over {months} months, {total} has gone in all."),
            V("रक़म {per_month} की नहीं, सॉरी, हर महीने {per_month} ही कटती है, कुल {total}।",
              "Raqam {per_month} ki nahin, sorry, har mahine {per_month} hi katti hai, kul {total}.",
              "The amount is not {per_month} — sorry, {per_month} is deducted each month, {total} in all."),
        ),
        OPT(
            V("मैंने एक बार फ़्री ट्रायल लिया था, उसी के बाद से कटना शुरू हुआ।",
              "Maine ek baar free trial liya tha, usi ke baad se katna shuru hua.",
              "I once took a free trial, and the deductions began after that."),
            V("{d1} को कहीं नहीं लिखा था कि अपने आप रिन्यू होगा।",
              "{d1} ko kahin nahin likha tha ki apne aap renew hoga.",
              "Nowhere on {d1} did it say that it would renew by itself."),
        ),
        L(
            V("मैंने ऐप कब का हटा दिया, फिर भी पैसा कटता रहा।",
              "Maine app kab ka hata diya, phir bhi paisa katta raha.",
              "I removed the app long ago, and still the money kept going."),
            V("न मैंने कोई प्लान लिया, न {last4} पर कोई और सब्सक्रिप्शन है।",
              "Na maine koi plan liya, na {last4} par koi aur subscription hai.",
              "I took no plan, and there is no other subscription on {last4}."),
        ),
        OPT(
            V("{d2} को बैंक में बात की थी, उन्होंने ऐप वालों से कहने को कहा।",
              "{d2} ko bank mein baat ki thi, unhone app waalon se kehne ko kaha.",
              "I spoke to the bank on {d2}, and they told me to speak to the app people."),
            V("शिकायत नंबर {cno} है, {d2} से खुली पड़ी है।",
              "Shikaayat number {cno} hai, {d2} se khuli padi hai.",
              "The complaint number is {cno}; it has been open since {d2}."),
        ),
        OPT(
            V("ऐप में कहीं रद्द करने का बटन ही नहीं मिलता।",
              "App mein kahin radd karne ka button hi nahin milta.",
              "There is no cancel button to be found anywhere in the app."),
            V("{company} के नाम से स्टेटमेंट में एंट्री आती है, और कुछ नहीं लिखा होता।",
              "{company} ke naam se statement mein entry aati hai, aur kuch nahin likha hota.",
              "The entry comes in the statement under the name {company}, with nothing else written."),
        ),
        OPT(
            V("पहले ये कटौती बंद कीजिए, फिर {total} की बात कीजिए।",
              "Pehle ye katauti band kijiye, phir {total} ki baat kijiye.",
              "First stop this deduction, then let us talk about the {total}."),
            V("कम से कम पिछले {months} महीने का पैसा तो वापस होना चाहिए।",
              "Kam se kam pichhle {months} mahine ka paisa to waapas hona chaahiye.",
              "At the very least the money for the last {months} months should come back."),
        ),
        L(
            V("अगर {days} दिन में कटौती बंद नहीं हुई, तो मैं कार्ड ही बंद करवा {g_dunga}।",
              "Agar {days} din mein katauti band nahin hui, to main card hi band karva {g_dunga}.",
              "If the deduction does not stop within {days} days, I will have the card itself closed."),
            V("{days} दिन में {total} लौटाइए, वरना मैं शिकायत दर्ज {g_karunga}।",
              "{days} din mein {total} lautaaiye, warna main shikaayat darj {g_karunga}.",
              "Please return the {total} within {days} days, otherwise I will register a complaint."),
        ),
        L(
            V("कृपया {phone} पर कन्फ़र्मेशन भेज दीजिए कि सब्सक्रिप्शन बंद हो गया।",
              "Kripya {phone} par confirmation bhej dijiye ki subscription band ho gaya.",
              "Please send confirmation to {phone} that the subscription has been stopped."),
            V("{cno} पर स्टेटस अपडेट करके {phone} पर बता दीजिए।",
              "{cno} par status update karke {phone} par bata dijiye.",
              "Please update the status on {cno} and let me know on {phone}."),
        ),
    ],
)


def b_router(rng):
    name, g, _ = S.gendered(rng)
    deposit = rng.choice([1000, 1500, 2000, 2500])
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), deposit=num(deposit),
        d1=d1, d2=d2, uid=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        phone=S.phone(rng), tech=S.person(rng, "m"),
        weeks=small(rng.randrange(2, 12)),
        days=small(rng.choice([5, 7, 10])),
        bank=S.pick(rng, E.BANK), **g)


sc_router = Scenario(
    "router_deposit", "A router returned, with the deposit still not refunded",
    ["telecom", "amounts", "dates", "negation", "condition", "self-correction"],
    b_router,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, राउटर लौटा {g_chuka} हूँ पर डिपॉज़िट नहीं मिला।",
              "{greet}, main {name} {g_bol}, router lauta {g_chuka} hoon par deposit nahin mila.",
              "{greet}, this is {name}; I have returned the router but not received the deposit."),
            V("{greet}, {name} {g_bol} {locality} से, {telecom} का कनेक्शन बंद करवाया था।",
              "{greet}, {name} {g_bol} {locality} se, {telecom} ka connection band karvaaya tha.",
              "{greet}, this is {name} from {locality}; I had the {telecom} connection cancelled."),
            V("यूज़र आईडी {uid} पर {deposit} का डिपॉज़िट बाक़ी है।",
              "User ID {uid} par {deposit} ka deposit baaki hai.",
              "A deposit of {deposit} is still due on user ID {uid}."),
            V("{name} {g_bol}, {d1} को राउटर जमा किया था, रसीद भी ली थी।",
              "{name} {g_bol}, {d1} ko router jama kiya tha, raseed bhi li thi.",
              "This is {name}; I handed in the router on {d1} and took a receipt."),
        ),
        L(
            V("यूज़र आईडी {uid} थी, और कनेक्शन {locality} में लगा था।",
              "User ID {uid} thi, aur connection {locality} mein laga tha.",
              "The user ID was {uid}, and the connection was installed in {locality}."),
            V("{d1} को कनेक्शन लेते समय {deposit} सिक्योरिटी के तौर पर लिए गए थे।",
              "{d1} ko connection lete samay {deposit} security ke taur par liye gaye the.",
              "When the connection was taken on {d1}, {deposit} was collected as security."),
        ),
        L(
            V("राउटर मैंने {d1} को आपके आदमी {tech} को सौंप दिया था।",
              "Router maine {d1} ko aapke aadmi {tech} ko saunp diya tha.",
              "I handed the router to your man {tech} on {d1}."),
            V("तारीख़ {d2} की नहीं, सॉरी, {d1} को ही दिया था, रसीद पर यही लिखा है।",
              "Taareekh {d2} ki nahin, sorry, {d1} ko hi diya tha, raseed par yahi likha hai.",
              "The date was not {d2} — sorry, I gave it on {d1}, and the receipt says so."),
        ),
        OPT(
            V("तब से {weeks} हफ़्ते हो गए, और {deposit} अब तक नहीं आया।",
              "Tab se {weeks} hafte ho gaye, aur {deposit} ab tak nahin aaya.",
              "{weeks} weeks have passed since, and the {deposit} has still not come."),
            V("हर बार कहा जाता है कि प्रोसेस में है, {d2} को भी यही सुना।",
              "Har baar kaha jaata hai ki process mein hai, {d2} ko bhi yahi suna.",
              "Each time I am told it is in process; I heard the same on {d2}."),
        ),
        L(
            V("राउटर बिल्कुल ठीक हालत में लौटाया था, उसमें कोई टूट-फूट नहीं थी।",
              "Router bilkul theek haalat mein lautaaya tha, usmein koi toot-phoot nahin thi.",
              "I returned the router in perfectly good condition, with nothing broken."),
            V("न मेरा कोई बिल बाक़ी था, न {uid} पर कोई बकाया है।",
              "Na mera koi bill baaki tha, na {uid} par koi bakaaya hai.",
              "No bill of mine was pending, and nothing is outstanding on {uid}."),
        ),
        OPT(
            V("{tech} जी ने ख़ुद कहा था कि दो हफ़्ते में पैसा आ जाएगा।",
              "{tech} ji ne khud kaha tha ki do hafte mein paisa aa jaayega.",
              "{tech} himself said the money would come within two weeks."),
            V("{tech} जी का फ़ोन भी अब नहीं उठता, {d2} से यही हाल है।",
              "{tech} ji ka phone bhi ab nahin uthta, {d2} se yahi haal hai.",
              "{tech} does not answer his phone any more either; it has been so since {d2}."),
        ),
        OPT(
            V("पैसा {bank} वाले खाते में आना है, डिटेल {d1} को दे {g_chuka} हूँ।",
              "Paisa {bank} waale khaate mein aana hai, detail {d1} ko de {g_chuka} hoon.",
              "The money has to come into the {bank} account; I gave the details on {d1}."),
            V("अगर कोई फ़ॉर्म बाक़ी है तो {phone} पर बता दीजिए, आज ही भर {g_dunga}।",
              "Agar koi form baaki hai to {phone} par bata dijiye, aaj hi bhar {g_dunga}.",
              "If any form is pending, tell me on {phone} and I will fill it in today."),
        ),
        OPT(
            V("रसीद मेरे पास है, उस पर {d1} और {tech} दोनों का नाम है।",
              "Raseed mere paas hai, us par {d1} aur {tech} dono ka naam hai.",
              "I have the receipt, and it carries both the date {d1} and the name {tech}."),
            V("{deposit} कोई बड़ी रक़म नहीं है, पर ये तरीक़ा ठीक नहीं है।",
              "{deposit} koi badi raqam nahin hai, par ye tareeka theek nahin hai.",
              "{deposit} is not a large sum, but this way of doing things is not right."),
        ),
        L(
            V("अगर {days} दिन में {deposit} नहीं आया, तो मैं उपभोक्ता फ़ोरम {g_jaunga}।",
              "Agar {days} din mein {deposit} nahin aaya, to main upbhokta forum {g_jaunga}.",
              "If the {deposit} does not come within {days} days, I will go to the consumer forum."),
            V("{days} दिन में {uid} का पैसा भेजिए, वरना मुझे लिखित शिकायत देनी पड़ेगी।",
              "{days} din mein {uid} ka paisa bhejiye, warna mujhe likhit shikaayat deni padegi.",
              "Please send the money for {uid} within {days} days, otherwise I will have to give a written complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {uid} पर कितना बाक़ी दिख रहा है।",
              "Kripya {phone} par bata dijiye ki {uid} par kitna baaki dikh raha hai.",
              "Please tell me on {phone} how much is showing as due on {uid}."),
            V("पैसा भेजते ही {phone} पर मैसेज कर दीजिए।",
              "Paisa bhejte hi {phone} par message kar dijiye.",
              "As soon as the money is sent, please message {phone}."),
        ),
    ],
)


def b_misuse(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), city=S.pick(rng, E.CITY),
        d1=d1, d2=d2, phone=S.phone(rng), alt=S.phone(rng),
        calls=small(rng.randrange(8, 40)),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        days=small(rng.choice([2, 3, 5])),
        shop=S.pick(rng, E.SHOP), company=S.pick(rng, E.COMPANY),
        time=clock(rng.choice([10, 11, 1, 2]), rng.choice([0, 30]), "raat"), **g)


sc_misuse = Scenario(
    "number_misuse", "Someone else is using the number for their calls",
    ["telecom", "digits", "times", "negation", "condition", "self-correction"],
    b_misuse,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, मेरे नंबर का कोई और इस्तेमाल कर रहा है।",
              "{greet}, main {name} {g_bol}, mere number ka koi aur istemaal kar raha hai.",
              "{greet}, this is {name}; somebody else is using my number."),
            V("{greet}, {name} {g_bol} {city} से, {telecom} के नंबर पर गड़बड़ है।",
              "{greet}, {name} {g_bol} {city} se, {telecom} ke number par gadbad hai.",
              "{greet}, this is {name} from {city}; there is something wrong with a {telecom} number."),
            V("नंबर {phone} से ऐसी कॉल जा रही हैं जो मैंने की ही नहीं।",
              "Number {phone} se aisi call ja rahi hain jo maine ki hi nahin.",
              "Calls are going from number {phone} that I never made."),
            V("{name} {g_bol}, {d1} से मेरे नंबर पर लोग शिकायत करने लगे हैं।",
              "{name} {g_bol}, {d1} se mere number par log shikaayat karne lage hain.",
              "This is {name}; since {d1} people have started complaining about my number."),
        ),
        L(
            V("नंबर {phone} है, और वो मेरे ही नाम पर है।",
              "Number {phone} hai, aur wo mere hi naam par hai.",
              "The number is {phone}, and it is in my own name."),
            V("{d1} से पहले भी {phone} मेरे ही नाम पर चल रहा था।",
              "{d1} se pehle bhi {phone} mere hi naam par chal raha tha.",
              "Even before {d1}, {phone} was running in my own name."),
        ),
        L(
            V("{d1} के बिल में {calls} ऐसी कॉल दिख रही हैं जो {time} के आसपास की हैं।",
              "{d1} ke bill mein {calls} aisi call dikh rahi hain jo {time} ke aaspaas ki hain.",
              "The bill for {d1} shows {calls} calls made around {time}."),
            V("संख्या {calls} की नहीं, सॉरी, {d2} तक {calls} ही हैं, पर एक भी मेरी नहीं है।",
              "Sankhya {calls} ki nahin, sorry, {d2} tak {calls} hi hain, par ek bhi meri nahin hai.",
              "The number is not {calls} — sorry, up to {d2} it is {calls} — but not one of them is mine."),
        ),
        OPT(
            V("{d1} की रात मैं सो {g_raha} {g_tha}, उस वक़्त कोई कॉल नहीं की।",
              "{d1} ki raat main so {g_raha} {g_tha}, us waqt koi call nahin ki.",
              "On the night of {d1} I was asleep; I made no calls at that time."),
            V("{shop} वालों ने भी {d2} को कहा कि उन्हें इसी नंबर से कॉल आई थी।",
              "{shop} waalon ne bhi {d2} ko kaha ki unhein isi number se call aayi thi.",
              "{shop} also said on {d2} that they had a call from this very number."),
        ),
        L(
            V("मैंने अपना फ़ोन किसी को नहीं दिया, न सिम कहीं खोई है।",
              "Maine apna phone kisi ko nahin diya, na SIM kahin khoyi hai.",
              "I have not given my phone to anyone, nor have I lost the SIM anywhere."),
            V("न {phone} किसी और के पास है, न मैंने कोई डुप्लिकेट सिम ली है।",
              "Na {phone} kisi aur ke paas hai, na maine koi duplicate SIM li hai.",
              "{phone} is not with anyone else, and I have not taken any duplicate SIM."),
        ),
        OPT(
            V("{d2} को कस्टमर केयर पर शिकायत की थी, नंबर {cno} मिला।",
              "{d2} ko customer care par shikaayat ki thi, number {cno} mila.",
              "I complained to customer care on {d2} and got number {cno}."),
            V("शिकायत {cno} पर कहा गया था कि जाँच हो रही है।",
              "Shikaayat {cno} par kaha gaya tha ki jaanch ho rahi hai.",
              "On complaint {cno} I was told an investigation was going on."),
        ),
        OPT(
            V("{company} से भी फ़ोन आया था कि आपके नंबर से परेशान किया जा रहा है।",
              "{company} se bhi phone aaya tha ki aapke number se pareshaan kiya ja raha hai.",
              "A call came from {company} too, saying someone was being harassed from my number."),
            V("मुझे डर है कि कहीं मेरे नाम पर कोई केस न बन जाए।",
              "Mujhe dar hai ki kahin mere naam par koi case na ban jaaye.",
              "I am afraid a case may be registered in my name over this."),
        ),
        OPT(
            V("मुझे {calls} कॉल का पूरा ब्यौरा चाहिए, तारीख़ और समय के साथ।",
              "Mujhe {calls} call ka poora byora chaahiye, taareekh aur samay ke saath.",
              "I want a full record of those {calls} calls, with dates and times."),
            V("अगर ज़रूरत हो तो मैं {alt} पर भी उपलब्ध {g_rahunga}।",
              "Agar zaroorat ho to main {alt} par bhi uplabdh {g_rahunga}.",
              "If needed, I will also be available on {alt}."),
        ),
        L(
            V("अगर {days} दिन में जाँच पूरी नहीं हुई, तो मैं पुलिस में रिपोर्ट {g_dunga}।",
              "Agar {days} din mein jaanch poori nahin hui, to main police mein report {g_dunga}.",
              "If the investigation is not completed within {days} days, I will report it to the police."),
            V("{days} दिन में {cno} पर जाँच कीजिए, वरना मुझे आगे जाना पड़ेगा।",
              "{days} din mein {cno} par jaanch kijiye, warna mujhe aage jaana padega.",
              "Please investigate under {cno} within {days} days, otherwise I will take it further."),
        ),
        L(
            V("कृपया {alt} पर बता दीजिए कि जाँच में क्या निकला।",
              "Kripya {alt} par bata dijiye ki jaanch mein kya nikla.",
              "Please tell me on {alt} what the investigation found."),
            V("{cno} की रिपोर्ट लिखित में {alt} पर भेज दीजिए।",
              "{cno} ki report likhit mein {alt} par bhej dijiye.",
              "Please send the report on {cno} in writing to {alt}."),
        ),
    ],
)


SCENARIOS = [sc_dth, sc_sim_block, sc_otp, sc_app_sub, sc_router, sc_misuse]
