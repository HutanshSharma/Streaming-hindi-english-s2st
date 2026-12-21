# Police counters: lost property, verification, online fraud, noise, towing.
#
# Several of these are a speaker narrating what happened rather than asking for
# something, which puts long past-tense stretches and times of day into the
# corpus where the other packs mostly have requests.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_lost_phone(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        gadget=S.pick(rng, E.GADGET),
        imei=S.numeric_code(rng, 10, [3, 3, 4], style=st),
        lost_phone=S.phone(rng, st), phone=S.phone(rng, st),
        price=rupees(rng.choice([9000, 14000, 22000, 31000])),
        d1=d1, d2=d2, bank=S.pick(rng, E.BANK),
        time=clock(rng.choice([4, 5, 6, 7]), rng.choice([0, 15, 30]), "shaam"),
        days=small(rng.choice([3, 5, 7, 10])), **g)


sc_lost_phone = Scenario(
    "lost_phone_report", "Reporting a phone lost in a market",
    ["places", "times", "amounts", "digits", "negation", "condition"],
    b_lost_phone,
    [
        L(
            V("{greet}, {name} {g_bol}, मेरा फ़ोन खो गया है, रिपोर्ट लिखवानी है।",
              "{greet}, {name} {g_bol}, mera phone kho gaya hai, report likhvaani hai.",
              "{greet}, this is {name}; my phone is lost and I need a report filed."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {d1} को फ़ोन गुम हो गया।",
              "{greet}, main {name} {g_bol} {locality} se, {d1} ko phone gum ho gaya.",
              "{greet}, this is {name} from {locality}; my phone went missing on {d1}."),
            V("{d1} को {time} के आसपास {locality} की भीड़ में फ़ोन गिर गया।",
              "{d1} ko {time} ke aaspaas {locality} ki bheed mein phone gir gaya.",
              "Around {time} on {d1} the phone was dropped in the crowd at {locality}."),
            V("{name} {g_bol}, खोए फ़ोन का नंबर {lost_phone} था।",
              "{name} {g_bol}, khoye phone ka number {lost_phone} tha.",
              "This is {name}; the number of the lost phone was {lost_phone}."),
        ),
        L(
            V("फ़ोन {gadget} का था और उसका आईएमईआई {imei} है।",
              "Phone {gadget} ka tha aur uska IMEI {imei} hai.",
              "The phone was a {gadget} and its IMEI is {imei}."),
            V("{imei} डिब्बे पर लिखा है, डिब्बा अब भी घर पर रखा है।",
              "{imei} dibbe par likha hai, dibba ab bhi ghar par rakha hai.",
              "{imei} is printed on the box, and the box is still at home."),
        ),
        L(
            V("{lost_phone} अब बंद आ रहा है, {d1} शाम से ही बंद है।",
              "{lost_phone} ab band aa raha hai, {d1} shaam se hi band hai.",
              "{lost_phone} is now switched off, and has been since the evening of {d1}."),
            V("फ़ोन {price} का था, पर असल दिक़्क़त उसमें रखे काग़ज़ों की है।",
              "Phone {price} ka tha, par asal dikkat usmein rakhe kaagazon ki hai.",
              "The phone cost {price}, but the real trouble is the papers kept in it."),
        ),
        OPT(
            V("{bank} का ऐप भी उसी फ़ोन में था, इसलिए डर लग रहा है।",
              "{bank} ka app bhi usi phone mein tha, isliye dar lag raha hai.",
              "The {bank} app was on that same phone, which is why I am worried."),
            V("{d2} को मैंने बैंक में जाकर खाता रुकवा {g_chuka} हूँ।",
              "{d2} ko maine bank mein jaakar khaata rukva {g_chuka} hoon.",
              "On {d2} I went to the bank and had the account stopped."),
        ),
        L(
            V("न किसी ने छीना, न कहीं टूटा, बस भीड़ में गिर गया।",
              "Na kisi ne chheena, na kahin toota, bas bheed mein gir gaya.",
              "Nobody snatched it and it did not break anywhere; it simply fell in the crowd."),
            V("{locality} में पूछताछ कर {g_chuka} हूँ, किसी को नहीं मिला।",
              "{locality} mein poochhtaachh kar {g_chuka} hoon, kisi ko nahin mila.",
              "I have asked around in {locality}, and nobody has found it."),
        ),
        OPT(
            V("{time} तक मैं {locality} में ही था, उसके बाद घर लौट आया।",
              "{time} tak main {locality} mein hi tha, uske baad ghar laut aaya.",
              "I was in {locality} until {time}, and then came home."),
            V("घर आकर देखा तो जेब ख़ाली थी, तभी पता चला।",
              "Ghar aakar dekha to jeb khaali thi, tabhi pata chala.",
              "When I got home my pocket was empty, and that is when I realised."),
        ),
        OPT(
            V("नया सिम {lost_phone} पर ही चाहिए, कंपनी रिपोर्ट माँग रही है।",
              "Naya SIM {lost_phone} par hi chaahiye, company report maang rahi hai.",
              "I need a new SIM on {lost_phone} itself, and the company is asking for a report."),
            V("बीमा के लिए भी यही रिपोर्ट {d2} तक जमा करनी है।",
              "Beeme ke liye bhi yahi report {d2} tak jama karni hai.",
              "The same report has to be submitted for the insurance by {d2} as well."),
        ),
        OPT(
            V("{imei} से फ़ोन ब्लॉक करवाया जा सकता है, ऐसा सुना है।",
              "{imei} se phone block karvaaya ja sakta hai, aisa suna hai.",
              "I hear the phone can be blocked using {imei}."),
            V("{price} का नुक़सान अलग है, पर फ़ोटो वापस नहीं आएँगी।",
              "{price} ka nuksaan alag hai, par photo waapas nahin aayengi.",
              "The loss of {price} is one thing, but the photographs will not come back."),
        ),
        L(
            V("अगर {days} दिन में रिपोर्ट नहीं मिली, तो सिम नहीं बन पाएगा।",
              "Agar {days} din mein report nahin mili, to SIM nahin ban paayega.",
              "If I do not get the report within {days} days, the SIM cannot be issued."),
            V("अगर {imei} पर कुछ पता चले तो {phone} पर ख़बर कर दीजिए।",
              "Agar {imei} par kuch pata chale to {phone} par khabar kar dijiye.",
              "If anything turns up on {imei}, please let me know on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि रिपोर्ट कब तक मिल जाएगी।",
              "Kripya {phone} par bata dijiye ki report kab tak mil jaayegi.",
              "Please tell me on {phone} by when I will get the report."),
            V("रिपोर्ट तैयार होते ही {phone} पर मैसेज भिजवा दीजिए।",
              "Report taiyaar hote hi {phone} par message bhijva dijiye.",
              "As soon as the report is ready, please have a message sent to {phone}."),
        ),
    ])


def b_verification(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        old=S.pick(rng, E.LOCALITY), apartment=S.pick(rng, E.APARTMENT),
        file=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        months=small(rng.randrange(3, 14)),
        days=small(rng.choice([7, 10, 15, 21])),
        relation=S.pick(rng, E.RELATION_M), **g)


sc_verification = Scenario(
    "police_verification", "Police verification for a passport, at a new address",
    ["places", "documents", "times", "digits", "negation", "condition"],
    b_verification,
    [
        L(
            V("{greet}, {name} {g_bol}, पासपोर्ट की पुलिस जाँच को लेकर पूछना है।",
              "{greet}, {name} {g_bol}, passport ki police jaanch ko lekar poochhna hai.",
              "{greet}, this is {name}; I want to ask about the police verification for a passport."),
            V("{greet}, मैं {name} {g_bol} {apartment}, {locality} से बोल रहा।",
              "{greet}, main {name} {g_bol} {apartment}, {locality} se bol raha.",
              "{greet}, this is {name} from {apartment} in {locality}."),
            V("फ़ाइल नंबर {file} है, जाँच {d1} से अटकी पड़ी है।",
              "File number {file} hai, jaanch {d1} se atki padi hai.",
              "The file number is {file}, and the verification has been stuck since {d1}."),
            V("{name} {g_bol}, {months} महीने से {locality} में रह {g_raha} हूँ।",
              "{name} {g_bol}, {months} mahine se {locality} mein reh {g_raha} hoon.",
              "This is {name}; I have been living in {locality} for {months} months."),
        ),
        L(
            V("फ़ाइल {file} पर पता {locality} का दर्ज है, वही सही है।",
              "File {file} par pata {locality} ka darj hai, wahi sahi hai.",
              "The address recorded on file {file} is {locality}, and that is the correct one."),
            V("{file} में पुराना पता {old} भी लिखा है, वहाँ अब नहीं रहता।",
              "{file} mein puraana pata {old} bhi likha hai, wahaan ab nahin rehta.",
              "The old address {old} is also written on {file}; I no longer live there."),
        ),
        L(
            V("{old} से {locality} मैं {d1} को ही शिफ़्ट हो {g_chuka} हूँ।",
              "{old} se {locality} main {d1} ko hi shift ho {g_chuka} hoon.",
              "I shifted from {old} to {locality} on {d1} itself."),
            V("{apartment} का किरायानामा और बिजली बिल, दोनों तैयार रखे हैं।",
              "{apartment} ka kiraayanaama aur bijli bill, donon taiyaar rakhe hain.",
              "The rent agreement and the electricity bill for {apartment} are both ready."),
        ),
        OPT(
            V("{d2} को कोई आया था, पर मैं दफ़्तर में {g_tha}।",
              "{d2} ko koi aaya tha, par main daftar mein {g_tha}.",
              "Somebody came on {d2}, but I was at the office."),
            V("{time} के बाद मैं हमेशा घर पर मिल {g_jaunga}।",
              "{time} ke baad main hamesha ghar par mil {g_jaunga}.",
              "After {time} I will always be found at home."),
        ),
        L(
            V("{file} पर न कोई मामला दर्ज है, न कभी कोई शिकायत हुई।",
              "{file} par na koi maamla darj hai, na kabhi koi shikaayat hui.",
              "There is no case registered on {file}, and there has never been any complaint."),
            V("मैंने {old} में भी कभी कोई दिक़्क़त नहीं की, वहाँ पूछ लीजिए।",
              "Maine {old} mein bhi kabhi koi dikkat nahin ki, wahaan poochh lijiye.",
              "I never caused any trouble in {old} either; you may ask there."),
        ),
        OPT(
            V("{locality} के दो पड़ोसी गवाही देने को तैयार हैं।",
              "{locality} ke do padosi gawaahi dene ko taiyaar hain.",
              "Two neighbours in {locality} are ready to vouch for me."),
            V("मेरे {relation} भी इसी {apartment} में रहते हैं।",
              "Mere {relation} bhi isi {apartment} mein rehte hain.",
              "My {relation} lives in this same {apartment} too."),
        ),
        OPT(
            V("{city} से बाहर नौकरी लगी है, पासपोर्ट जल्दी चाहिए।",
              "{city} se baahar naukri lagi hai, passport jaldi chaahiye.",
              "I have got a job outside {city}, so I need the passport quickly."),
            V("{d2} तक काग़ज़ नहीं पहुँचे तो जाने का मौक़ा निकल जाएगा।",
              "{d2} tak kaagaz nahin pahunche to jaane ka mauka nikal jaayega.",
              "If the papers do not reach by {d2}, the chance to go will be gone."),
        ),
        OPT(
            V("अगर थाने आना हो तो {phone} पर बता दीजिए, आ {g_jaunga}।",
              "Agar thaane aana ho to {phone} par bata dijiye, aa {g_jaunga}.",
              "If I need to come to the station, tell me on {phone} and I will come."),
            V("{file} की कॉपी भी साथ ले {g_jaunga}, अगर ज़रूरत पड़े।",
              "{file} ki copy bhi saath le {g_jaunga}, agar zaroorat pade.",
              "I will bring a copy of {file} as well, if it is needed."),
        ),
        L(
            V("अगर {days} दिन में जाँच नहीं हुई, तो आवेदन रद्द हो जाएगा।",
              "Agar {days} din mein jaanch nahin hui, to aavedan radd ho jaayega.",
              "If the verification is not done within {days} days, the application will lapse."),
            V("अगर {file} पर कोई काग़ज़ चाहिए तो {phone} पर बता दीजिए।",
              "Agar {file} par koi kaagaz chaahiye to {phone} par bata dijiye.",
              "If any paper is needed for {file}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {file} की जाँच कब होगी।",
              "Kripya {phone} par bata dijiye ki {file} ki jaanch kab hogi.",
              "Please tell me on {phone} when the verification for {file} will happen."),
            V("जाँच पूरी होते ही {phone} पर ख़बर कर दीजिए।",
              "Jaanch poori hote hi {phone} par khabar kar dijiye.",
              "As soon as the verification is complete, let me know on {phone}."),
        ),
    ])


def b_fraud(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 1, 10)
    amt = rng.choice([8500, 14000, 27000, 46000])
    return dict(
        name=name, bank=S.pick(rng, E.BANK), city=S.pick(rng, E.CITY),
        amount=rupees(amt), wrong=rupees(amt - rng.choice([500, 1000, 2000])),
        acct=S.numeric_code(rng, 8, [4, 4], style=st),
        caller=S.phone(rng, st), phone=S.phone(rng, st),
        d1=d1, d2=d2, ref=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        time=clock(rng.choice([12, 1, 2, 3]), rng.choice([0, 15, 30]), "dopahar"),
        days=small(rng.choice([2, 3, 5, 7])), **g)


sc_fraud = Scenario(
    "online_fraud", "Reporting money taken from an account by a caller",
    ["amounts", "times", "digits", "organisations", "negation", "self-correction"],
    b_fraud,
    [
        L(
            V("{greet}, {name} {g_bol}, मेरे खाते से पैसे निकल गए हैं।",
              "{greet}, {name} {g_bol}, mere khaate se paise nikal gaye hain.",
              "{greet}, this is {name}; money has gone out of my account."),
            V("{greet}, मैं {name} {g_bol}, {d1} को {amount} का धोखा हो गया।",
              "{greet}, main {name} {g_bol}, {d1} ko {amount} ka dhokha ho gaya.",
              "{greet}, this is {name}; on {d1} I was cheated of {amount}."),
            V("{d1} को {time} पर एक कॉल आई और {amount} कट गए।",
              "{d1} ko {time} par ek call aayi aur {amount} kat gaye.",
              "A call came at {time} on {d1}, and {amount} was taken."),
            V("{name} {g_bol}, {bank} का खाता है, नंबर {acct} है।",
              "{name} {g_bol}, {bank} ka khaata hai, number {acct} hai.",
              "This is {name}; the account is with {bank}, and the number is {acct}."),
        ),
        L(
            V("खाता {acct} से {amount} गए हैं, यह {bank} ने बताया।",
              "Khaata {acct} se {amount} gaye hain, yah {bank} ne bataaya.",
              "{amount} has gone from account {acct}; {bank} told me so."),
            V("{wrong} कटे थे, नहीं, सॉरी, कुल {amount} निकले हैं।",
              "{wrong} kate the, nahin, sorry, kul {amount} nikle hain.",
              "{wrong} was taken — no, sorry, {amount} has gone in all."),
        ),
        L(
            V("कॉल {caller} से आई थी, उसने ख़ुद को {bank} का बताया।",
              "Call {caller} se aayi thi, usne khud ko {bank} ka bataaya.",
              "The call came from {caller}, and he said he was from {bank}."),
            V("{caller} वाले ने कहा कि खाता बंद हो रहा है, घबरा {g_gaya}।",
              "{caller} waale ne kaha ki khaata band ho raha hai, ghabra {g_gaya}.",
              "The man on {caller} said the account was being closed, and I panicked."),
        ),
        OPT(
            V("{d2} को मैंने {bank} की शाखा में भी शिकायत दे दी थी।",
              "{d2} ko maine {bank} ki shaakha mein bhi shikaayat de di thi.",
              "On {d2} I gave a complaint at the {bank} branch as well."),
            V("उन्होंने शिकायत संख्या {ref} दी, पर पैसा वापस नहीं आया।",
              "Unhone shikaayat sankhya {ref} di, par paisa waapas nahin aaya.",
              "They gave me complaint number {ref}, but the money has not come back."),
        ),
        L(
            V("मैंने न कोई पिन बताया, न {acct} का पासवर्ड किसी को दिया।",
              "Maine na koi PIN bataaya, na {acct} ka password kisi ko diya.",
              "I did not tell anyone a PIN, and I gave nobody the password for {acct}."),
            V("{caller} को मैं जानता ही नहीं, पहले कभी बात नहीं हुई।",
              "{caller} ko main jaanta hi nahin, pehle kabhi baat nahin hui.",
              "I do not know {caller} at all; we had never spoken before."),
        ),
        OPT(
            V("उसने एक लिंक भेजा था, उसी पर दबाते ही {amount} चले गए।",
              "Usne ek link bheja tha, usi par dabaate hi {amount} chale gaye.",
              "He had sent a link, and the moment I tapped it {amount} went."),
            V("मैसेज में {bank} का नाम लिखा था, इसलिए शक नहीं हुआ।",
              "Message mein {bank} ka naam likha tha, isliye shak nahin hua.",
              "The message carried the name of {bank}, so I did not suspect anything."),
        ),
        OPT(
            V("{time} के बाद से फ़ोन पर कोई और कॉल नहीं आई।",
              "{time} ke baad se phone par koi aur call nahin aayi.",
              "No other call has come to the phone since {time}."),
            V("{caller} अब बंद बता रहा है, कई बार मिला {g_chuka} हूँ।",
              "{caller} ab band bata raha hai, kai baar mila {g_chuka} hoon.",
              "{caller} now shows as switched off; I have tried it several times."),
        ),
        OPT(
            V("{amount} मेरी महीने भर की कमाई है, घर चलाना मुश्किल हो गया।",
              "{amount} meri maheene bhar ki kamaai hai, ghar chalaana mushkil ho gaya.",
              "{amount} is a whole month's earnings for me, and running the house has become hard."),
            V("{bank} कहता है कि पुलिस रिपोर्ट के बिना कुछ नहीं होगा।",
              "{bank} kehta hai ki police report ke bina kuch nahin hoga.",
              "{bank} says nothing can be done without a police report."),
        ),
        L(
            V("अगर {days} दिन में शिकायत दर्ज नहीं हुई, तो पैसा वापस नहीं मिलेगा।",
              "Agar {days} din mein shikaayat darj nahin hui, to paisa waapas nahin milega.",
              "If the complaint is not registered within {days} days, the money will not come back."),
            V("अगर {caller} का पता चल जाए, तो {amount} रुक सकते हैं।",
              "Agar {caller} ka pata chal jaaye, to {amount} ruk sakte hain.",
              "If {caller} can be traced, {amount} may still be stopped."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या कार्रवाई हुई।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kaarvaai hui.",
              "Please tell me on {phone} what action has been taken on {ref}."),
            V("रिपोर्ट दर्ज होते ही {phone} पर उसकी कॉपी भिजवा दीजिए।",
              "Report darj hote hi {phone} par uski copy bhijva dijiye.",
              "As soon as the report is registered, please have a copy sent to {phone}."),
        ),
    ])


def b_noise(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY),
        apartment=S.pick(rng, E.APARTMENT), city=S.pick(rng, E.CITY),
        neighbour=S.person(rng), phone=S.phone(rng, st),
        ref=S.numeric_code(rng, 8, [4, 4], style=st), d1=d1, d2=d2,
        time=clock(rng.choice([11, 12, 1]), rng.choice([0, 30]), "raat"),
        hours=small(rng.randrange(2, 7)),
        houses=small(rng.randrange(3, 9)),
        nights=small(rng.randrange(3, 15)),
        days=small(rng.choice([2, 3, 5])),
        relation=S.pick(rng, E.RELATION_F), **g)


sc_noise = Scenario(
    "noise_complaint", "Loudspeakers running past midnight in a lane",
    ["places", "times", "numbers", "digits", "negation", "condition"],
    b_noise,
    [
        L(
            V("{greet}, {name} {g_bol} {locality} से, रात के शोर की शिकायत है।",
              "{greet}, {name} {g_bol} {locality} se, raat ke shor ki shikaayat hai.",
              "{greet}, this is {name} from {locality}; I have a complaint about noise at night."),
            V("{greet}, मैं {name} {g_bol}, {apartment} में {g_rehta} हूँ, नींद नहीं आ रही।",
              "{greet}, main {name} {g_bol}, {apartment} mein {g_rehta} hoon, neend nahin aa rahi.",
              "{greet}, this is {name}; I live in {apartment} and cannot sleep."),
            V("{nights} रात से {locality} में लाउडस्पीकर बज रहे हैं।",
              "{nights} raat se {locality} mein loudspeaker baj rahe hain.",
              "For {nights} nights now loudspeakers have been playing in {locality}."),
            V("{name} {g_bol}, कल {time} तक आवाज़ चलती रही।",
              "{name} {g_bol}, kal {time} tak aawaaz chalti rahi.",
              "This is {name}; yesterday the noise went on until {time}."),
        ),
        L(
            V("{apartment} के ठीक सामने यह सब चल रहा है, {locality} में।",
              "{apartment} ke theek saamne yah sab chal raha hai, {locality} mein.",
              "All this is going on right opposite {apartment}, in {locality}."),
            V("{d1} से रोज़ रात {time} तक यही हाल है।",
              "{d1} se roz raat {time} tak yahi haal hai.",
              "Since {d1} it has been like this every night until {time}."),
        ),
        L(
            V("रोज़ क़रीब {hours} घंटे तक आवाज़ पूरी तेज़ रहती है।",
              "Roz kareeb {hours} ghante tak aawaaz poori tez rehti hai.",
              "The sound stays at full volume for about {hours} hours every day."),
            V("{neighbour} से कहा भी, पर उन्होंने आवाज़ कम नहीं की।",
              "{neighbour} se kaha bhi, par unhone aawaaz kam nahin ki.",
              "I did speak to {neighbour}, but they did not lower the volume."),
        ),
        OPT(
            V("घर में मेरी {relation} बीमार हैं, उन्हें आराम चाहिए।",
              "Ghar mein meri {relation} beemaar hain, unhen aaraam chaahiye.",
              "My {relation} at home is unwell and needs rest."),
            V("बच्चों की परीक्षा {d2} से शुरू हो रही है, पढ़ाई नहीं हो पा रही।",
              "Bachchon ki pareeksha {d2} se shuru ho rahi hai, padhaai nahin ho pa rahi.",
              "The children's exams start on {d2}, and they cannot study."),
        ),
        L(
            V("{locality} में किसी ने कोई अनुमति नहीं ली, यह मुझे पता है।",
              "{locality} mein kisi ne koi anumati nahin li, yah mujhe pata hai.",
              "Nobody in {locality} has taken any permission; I know that much."),
            V("मुझे {neighbour} से कोई झगड़ा नहीं, बस रात में चैन चाहिए।",
              "Mujhe {neighbour} se koi jhagda nahin, bas raat mein chain chaahiye.",
              "I have no quarrel with {neighbour}; I only want some peace at night."),
        ),
        OPT(
            V("{d2} को भी एक बार फ़ोन किया था, कोई नहीं आया।",
              "{d2} ko bhi ek baar phone kiya tha, koi nahin aaya.",
              "I rang once on {d2} as well, and nobody came."),
            V("गली के {houses} और घर भी यही कह रहे हैं।",
              "Gali ke {houses} aur ghar bhi yahi keh rahe hain.",
              "{houses} other houses in the lane are saying the same thing."),
        ),
        OPT(
            V("{time} के बाद तो आवाज़ और तेज़ कर दी जाती है।",
              "{time} ke baad to aawaaz aur tez kar di jaati hai.",
              "After {time} the volume is actually turned up further."),
            V("{apartment} की खिड़कियाँ बंद करने पर भी सुनाई देता है।",
              "{apartment} ki khidkiyaan band karne par bhi sunaai deta hai.",
              "Even with the windows of {apartment} shut, it can be heard."),
        ),
        OPT(
            V("{city} में इसके लिए समय तय है, ऐसा मैंने पढ़ा है।",
              "{city} mein iske liye samay tay hai, aisa maine padha hai.",
              "I have read that there is a fixed time limit for this in {city}."),
            V("अगर गाड़ी भेज दी जाए तो {locality} में सब शांत हो जाएगा।",
              "Agar gaadi bhej di jaaye to {locality} mein sab shaant ho jaayega.",
              "If a van is sent, everything in {locality} will quieten down."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो लिखित शिकायत दे {g_dunga}।",
              "Agar {days} din mein kuch nahin hua, to likhit shikaayat de {g_dunga}.",
              "If nothing happens within {days} days, I will give a written complaint."),
            V("अगर {time} के बाद आवाज़ बंद हो जाए, तो किसी को दिक़्क़त नहीं।",
              "Agar {time} ke baad aawaaz band ho jaaye, to kisi ko dikkat nahin.",
              "If the noise stops after {time}, nobody will have any trouble."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि शिकायत {ref} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki shikaayat {ref} par kya hua.",
              "Please tell me on {phone} what has happened with complaint {ref}."),
            V("गाड़ी भेजने से पहले {phone} पर एक कॉल कर दीजिए।",
              "Gaadi bhejne se pehle {phone} par ek call kar dijiye.",
              "Before sending a van, please give me a call on {phone}."),
        ),
    ])


def b_towed(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 1, 8)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        reg=S.vehicle_reg(rng, st),
        fine=rupees(rng.choice([600, 900, 1200])),
        extra=rupees(rng.choice([200, 300, 500])),
        d1=d1, d2=d2, slip=S.numeric_code(rng, 8, [4, 4], style=st),
        time=clock(rng.choice([12, 1, 2, 3]), rng.choice([0, 15, 30]), "dopahar"),
        phone=S.phone(rng, st), hours=small(rng.randrange(2, 8)),
        mins=small(rng.choice([5, 10, 15, 20])),
        days=small(rng.choice([2, 3, 5])),
        hospital=S.pick(rng, E.HOSPITAL), **g)


sc_towed = Scenario(
    "vehicle_towed", "A vehicle towed from a spot that was not marked",
    ["places", "times", "amounts", "digits", "negation", "self-correction"],
    b_towed,
    [
        L(
            V("{greet}, {name} {g_bol}, मेरी गाड़ी उठा ली गई है।",
              "{greet}, {name} {g_bol}, meri gaadi utha li gayi hai.",
              "{greet}, this is {name}; my vehicle has been towed away."),
            V("{greet}, मैं {name} {g_bol}, गाड़ी {reg} {locality} से उठाई गई।",
              "{greet}, main {name} {g_bol}, gaadi {reg} {locality} se uthaai gayi.",
              "{greet}, this is {name}; vehicle {reg} was lifted from {locality}."),
            V("{d1} को {time} पर गाड़ी वहाँ से ग़ायब मिली।",
              "{d1} ko {time} par gaadi wahaan se gaayab mili.",
              "At {time} on {d1} I found the vehicle gone from there."),
            V("{name} {g_bol}, पर्ची {slip} पर {fine} माँगे जा रहे हैं।",
              "{name} {g_bol}, parchi {slip} par {fine} maange ja rahe hain.",
              "This is {name}; {fine} is being demanded on slip {slip}."),
        ),
        L(
            V("गाड़ी का नंबर {reg} है और पर्ची {slip} काटी गई है।",
              "Gaadi ka number {reg} hai aur parchi {slip} kaati gayi hai.",
              "The vehicle number is {reg} and slip {slip} has been issued."),
            V("{slip} पर {fine} लिखे हैं, ऊपर से {extra} और माँगे गए।",
              "{slip} par {fine} likhe hain, oopar se {extra} aur maange gaye.",
              "{fine} is written on {slip}, and {extra} more was demanded on top."),
        ),
        L(
            V("{locality} में वहाँ कोई बोर्ड नहीं लगा था, यही कहना है।",
              "{locality} mein wahaan koi board nahin laga tha, yahi kehna hai.",
              "There was no board put up there in {locality}; that is my point."),
            V("{extra} देने को कहा गया, नहीं, सॉरी, {fine} के ऊपर वह अलग था।",
              "{extra} dene ko kaha gaya, nahin, sorry, {fine} ke oopar wah alag tha.",
              "I was asked to pay {extra} — no, sorry, that was separate, on top of {fine}."),
        ),
        OPT(
            V("मैं {hospital} में दवा लेने गया {g_tha}, मुश्किल से {mins} मिनट लगे।",
              "Main {hospital} mein dawa lene gaya {g_tha}, mushkil se {mins} minute lage.",
              "I had gone to {hospital} to pick up medicine; it barely took {mins} minutes."),
            V("लौटकर देखा तो {reg} वहाँ थी ही नहीं, कोई पर्ची भी नहीं मिली।",
              "Lautkar dekha to {reg} wahaan thi hi nahin, koi parchi bhi nahin mili.",
              "When I came back {reg} was not there, and no slip had been left either."),
        ),
        L(
            V("{reg} पर न कोई पुराना चालान है, न कभी गाड़ी उठी है।",
              "{reg} par na koi puraana chaalaan hai, na kabhi gaadi uthi hai.",
              "There is no old challan on {reg}, and the vehicle has never been towed before."),
            V("मैंने रास्ता नहीं रोका था, {locality} में और गाड़ियाँ भी खड़ी थीं।",
              "Maine raasta nahin roka tha, {locality} mein aur gaadiyaan bhi khadi theen.",
              "I had not blocked the road; other vehicles were parked in {locality} too."),
        ),
        OPT(
            V("बाक़ी गाड़ियाँ वहीं खड़ी रहीं, सिर्फ़ {reg} ही उठाई गई।",
              "Baaki gaadiyaan wahin khadi raheen, sirf {reg} hi uthaai gayi.",
              "The other vehicles stayed where they were; only {reg} was lifted."),
            V("{time} पर वहाँ कोई कर्मचारी भी मौजूद नहीं था।",
              "{time} par wahaan koi karmchaari bhi maujood nahin tha.",
              "At {time} there was no official present there either."),
        ),
        OPT(
            V("{d2} को यार्ड गया तो {hours} घंटे इंतज़ार करवाया गया।",
              "{d2} ko yard gaya to {hours} ghante intazaar karvaaya gaya.",
              "When I went to the yard on {d2}, I was made to wait {hours} hours."),
            V("वहाँ {slip} की रसीद माँगी तो कोई देने को तैयार नहीं हुआ।",
              "Wahaan {slip} ki raseed maangi to koi dene ko taiyaar nahin hua.",
              "When I asked there for a receipt for {slip}, nobody was willing to give one."),
        ),
        OPT(
            V("{fine} भरने से इनकार नहीं है, पर रसीद तो मिलनी चाहिए।",
              "{fine} bharne se inkaar nahin hai, par raseed to milni chaahiye.",
              "I am not refusing to pay {fine}, but a receipt ought to be given."),
            V("{extra} किस बात के थे, यह कोई बताने को तैयार नहीं।",
              "{extra} kis baat ke the, yah koi bataane ko taiyaar nahin.",
              "Nobody is willing to say what the {extra} was for."),
        ),
        L(
            V("अगर {days} दिन में रसीद नहीं मिली, तो मैं ऊपर शिकायत कर {g_dunga}।",
              "Agar {days} din mein raseed nahin mili, to main oopar shikaayat kar {g_dunga}.",
              "If I do not get a receipt within {days} days, I will complain higher up."),
            V("अगर {slip} ग़लत कटी है, तो {fine} वापस होने चाहिए।",
              "Agar {slip} galat kati hai, to {fine} waapas hone chaahiye.",
              "If {slip} was wrongly issued, {fine} should be refunded."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {slip} का क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {slip} ka kya hua.",
              "Please tell me on {phone} what has happened with {slip}."),
            V("जाँच हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Jaanch ho jaaye to {phone} par khabar kar dijiye.",
              "Once the inquiry is done, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_lost_phone, sc_verification, sc_fraud, sc_noise, sc_towed]
