# Education, third set: hostel mess, library dues, exam centres, placements, tuition.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_mess(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        dish=S.pick(rng, E.DISH),
        monthly=rupees(rng.choice([3200, 4500, 6000, 7500])),
        refund=rupees(rng.choice([900, 1500, 2400])),
        room=S.numeric_code(rng, 3, [3], style=st),
        days_away=small(rng.choice([8, 12, 18])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([5, 7, 10])), **g)


sc_mess = Scenario(
    "hostel_mess", "A mess bill charged for days a student was away",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_mess,
    [
        L(
            V("{greet}, {name} {g_bol}, मेस के बिल में गड़बड़ है।",
              "{greet}, {name} {g_bol}, mess ke bill mein gadbad hai.",
              "{greet}, this is {name}; there is an error in the mess bill."),
            V("{greet}, मैं {name} {g_bol} {school} से, कमरा {room} मेरा है।",
              "{greet}, main {name} {g_bol} {school} se, kamra {room} mera hai.",
              "{greet}, this is {name} from {school}; room {room} is mine."),
            V("{d1} से {days_away} दिन मैं छुट्टी पर था।",
              "{d1} se {days_away} din main chhutti par tha.",
              "From {d1} I was on leave for {days_away} days."),
            V("{name} {g_bol}, फिर भी पूरे महीने का {monthly} जोड़ा गया है।",
              "{name} {g_bol}, phir bhi poore maheene ka {monthly} joda gaya hai.",
              "This is {name}; and still the full month's {monthly} has been charged."),
        ),
        L(
            V("कमरा संख्या {room} है और बिल {ref} पर बना है।",
              "Kamra sankhya {room} hai aur bill {ref} par bana hai.",
              "The room number is {room} and the bill is made under {ref}."),
            V("महीने का {monthly} है, उसी में से कटौती बननी चाहिए।",
              "Maheene ka {monthly} hai, usi mein se katauti banni chaahiye.",
              "It is {monthly} a month, and the deduction should come out of that."),
        ),
        L(
            V("{days_away} दिन का हिसाब लगाएँ, तो क़रीब {refund} बनते हैं।",
              "{days_away} din ka hisaab lagaayen, to kareeb {refund} bante hain.",
              "Counting {days_away} days, it comes to about {refund}."),
            V("छुट्टी का आवेदन मैंने {d1} से पहले ही दे दिया था।",
              "Chhutti ka aavedan maine {d1} se pehle hi de diya tha.",
              "I had given the leave application before {d1} itself."),
        ),
        OPT(
            V("रजिस्टर में मेरी हाज़िरी उन दिनों की नहीं है।",
              "Register mein meri haazri un dinon ki nahin hai.",
              "The register shows no attendance for me on those days."),
            V("वार्डन साहब भी जानते हैं कि मैं घर गया था।",
              "Warden saahab bhi jaante hain ki main ghar gaya tha.",
              "The warden also knows I had gone home."),
        ),
        L(
            V("मैंने न कभी बिल देर से भरा, न कोई शिकायत की।",
              "Maine na kabhi bill der se bhara, na koi shikaayat ki.",
              "I have never paid a bill late, nor complained."),
            V("{ref} के अलावा मेरा कोई बकाया नहीं है।",
              "{ref} ke alaawa mera koi bakaaya nahin hai.",
              "I have nothing outstanding other than {ref}."),
        ),
        OPT(
            V("{dish} के दिन भी मैं यहाँ नहीं था।",
              "{dish} ke din bhi main yahaan nahin tha.",
              "I was not even here on the day they served {dish}."),
            V("यह बात मेस के रजिस्टर से साफ़ हो जाएगी।",
              "Yah baat mess ke register se saaf ho jaayegi.",
              "The mess register will make this clear."),
        ),
        OPT(
            V("{city} से आने-जाने का किराया भी अलग लगा था।",
              "{city} se aane-jaane ka kiraaya bhi alag laga tha.",
              "The fare to and from {city} was a separate expense too."),
            V("घर से पैसा माँगना अच्छा नहीं लगता।",
              "Ghar se paisa maangna achchha nahin lagta.",
              "Asking home for money does not feel right."),
        ),
        OPT(
            V("अगर {refund} अगले महीने में जुड़ जाए, तो भी चलेगा।",
              "Agar {refund} agle mahine mein jud jaaye, to bhi chalega.",
              "If {refund} is adjusted into next month, that will do as well."),
            V("नक़द वापस नहीं चाहिए, बस हिसाब सही हो।",
              "Nakad waapas nahin chaahiye, bas hisaab sahi ho.",
              "I do not want cash back; the account just needs to be right."),
        ),
        L(
            V("अगर {days} दिन में हिसाब ठीक नहीं हुआ, तो मैं वार्डन से कह {g_dunga}।",
              "Agar {days} din mein hisaab theek nahin hua, to main warden se keh {g_dunga}.",
              "If the account is not corrected within {days} days, I will speak to the warden."),
            V("अगर {refund} कट जाए, तो मैं बाक़ी {d2} को भर {g_dunga}।",
              "Agar {refund} kat jaaye, to main baaki {d2} ko bhar {g_dunga}.",
              "If {refund} is deducted, I will pay the rest on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हिसाब बना।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hisaab bana.",
              "Please tell me on {phone} what account has been worked out on {ref}."),
            V("सुधार होते ही {phone} पर ख़बर कर दीजिए।",
              "Sudhaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is corrected, let me know on {phone}."),
        ),
    ])


def b_examcentre(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, city=S.pick(rng, E.CITY), other=S.pick(rng, E.CITY),
        village=S.pick(rng, E.VILLAGE), school=S.pick(rng, E.SCHOOL),
        fee=rupees(rng.choice([600, 1000, 1500])),
        roll=S.numeric_code(rng, 8, [4, 4], style=st),
        km=small(rng.choice([80, 140, 220, 320])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([9, 10]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([5, 7, 10])), **g)


sc_examcentre = Scenario(
    "exam_centre", "An examination centre allotted hundreds of kilometres away",
    ["places", "numbers", "times", "digits", "negation", "condition"],
    b_examcentre,
    [
        L(
            V("{greet}, {name} {g_bol}, परीक्षा केंद्र बदलवाना है।",
              "{greet}, {name} {g_bol}, pareeksha kendra badalvaana hai.",
              "{greet}, this is {name}; I need an examination centre changed."),
            V("{greet}, मैं {name} {g_bol} {village} से, रोल नंबर {roll} है।",
              "{greet}, main {name} {g_bol} {village} se, roll number {roll} hai.",
              "{greet}, this is {name} from {village}; the roll number is {roll}."),
            V("{d1} को परीक्षा है, केंद्र {other} में मिला है।",
              "{d1} ko pareeksha hai, kendra {other} mein mila hai.",
              "The examination is on {d1}, and the centre allotted is in {other}."),
            V("{name} {g_bol}, वहाँ तक {km} किलोमीटर पड़ता है।",
              "{name} {g_bol}, wahaan tak {km} kilometre padta hai.",
              "This is {name}; that is {km} kilometres away."),
        ),
        L(
            V("रोल नंबर {roll} है और परीक्षा {d1} को {time} से है।",
              "Roll number {roll} hai aur pareeksha {d1} ko {time} se hai.",
              "The roll number is {roll} and the examination is at {time} on {d1}."),
            V("फ़ॉर्म में मैंने {city} चुना था, {other} नहीं।",
              "Form mein maine {city} chuna tha, {other} nahin.",
              "On the form I chose {city}, not {other}."),
        ),
        L(
            V("{time} की परीक्षा के लिए रात में ही निकलना पड़ेगा।",
              "{time} ki pareeksha ke liye raat mein hi nikalna padega.",
              "For an examination at {time}, I would have to leave at night."),
            V("{village} से {other} तक सीधी बस भी नहीं है।",
              "{village} se {other} tak seedhi bus bhi nahin hai.",
              "There is not even a direct bus from {village} to {other}."),
        ),
        OPT(
            V("{school} से पढ़ाई की है, सारे काग़ज़ {city} के हैं।",
              "{school} se padhaai ki hai, saare kaagaz {city} ke hain.",
              "I studied at {school}, and all my papers are from {city}."),
            V("फिर केंद्र इतनी दूर क्यों दिया गया, समझ नहीं आया।",
              "Phir kendra itni door kyon diya gaya, samajh nahin aaya.",
              "Why a centre so far away was given, I do not understand."),
        ),
        L(
            V("{roll} पर कोई शिकायत दर्ज नहीं है, न कोई रोक है।",
              "{roll} par koi shikaayat darj nahin hai, na koi rok hai.",
              "No complaint is recorded on {roll}, and there is no bar."),
            V("{fee} भी समय पर जमा कर {g_chuka} हूँ।",
              "{fee} bhi samay par jama kar {g_chuka} hoon.",
              "I have paid the {fee} on time as well."),
        ),
        OPT(
            V("रहने का इंतज़ाम भी वहाँ नहीं है, जान-पहचान नहीं है।",
              "Rehne ka intazaam bhi wahaan nahin hai, jaan-pehchaan nahin hai.",
              "There is no place to stay there either; I know nobody."),
            V("एक रात का ख़र्च भी भारी पड़ेगा।",
              "Ek raat ka kharch bhi bhaari padega.",
              "Even one night's expense would be heavy."),
        ),
        OPT(
            V("{city} में भी केंद्र हैं, वहीं कहीं दे दीजिए।",
              "{city} mein bhi kendra hain, wahin kahin de dijiye.",
              "There are centres in {city} too; give me one of those."),
            V("{km} किलोमीटर की जगह बीस किलोमीटर रह जाएगा।",
              "{km} kilometre ki jagah bees kilometre reh jaayega.",
              "Instead of {km} kilometres it would be twenty."),
        ),
        OPT(
            V("अगर बदलना संभव न हो, तो समय ही आगे कर दीजिए।",
              "Agar badalna sambhav na ho, to samay hi aage kar dijiye.",
              "If changing it is not possible, at least push the time later."),
            V("{time} की जगह दोपहर का हो, तो पहुँच {g_jaunga}।",
              "{time} ki jagah dopahar ka ho, to pahunch {g_jaunga}.",
              "If it were the afternoon instead of {time}, I could get there."),
        ),
        L(
            V("अगर {days} दिन में केंद्र नहीं बदला, तो परीक्षा छूट जाएगी।",
              "Agar {days} din mein kendra nahin badla, to pareeksha chhoot jaayegi.",
              "If the centre is not changed within {days} days, the examination will be missed."),
            V("अगर {city} में मिल जाए, तो मैं {d2} को ही काग़ज़ दे {g_dunga}।",
              "Agar {city} mein mil jaaye, to main {d2} ko hi kaagaz de {g_dunga}.",
              "If I get one in {city}, I will submit the papers on {d2} itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {roll} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {roll} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done on {roll}."),
            V("बदलाव होते ही {phone} पर ख़बर कर दीजिए।",
              "Badlaav hote hi {phone} par khabar kar dijiye.",
              "As soon as a change is made, let me know on {phone}."),
        ),
    ])


def b_placement(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY), job=S.pick(rng, E.JOB_TITLE),
        salary=rupees(rng.choice([280000, 420000, 560000, 720000])),
        fee=rupees(rng.choice([3000, 5000, 8000])),
        roll=S.numeric_code(rng, 8, [4, 4], style=st),
        marks=small(rng.randrange(62, 88)),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_placement = Scenario(
    "placement_offer", "An offer letter promised at a campus drive and never sent",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_placement,
    [
        L(
            V("{greet}, {name} {g_bol}, नियुक्ति पत्र के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, niyukti patra ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about an offer letter."),
            V("{greet}, मैं {name} {g_bol} {school} से, रोल नंबर {roll} है।",
              "{greet}, main {name} {g_bol} {school} se, roll number {roll} hai.",
              "{greet}, this is {name} from {school}; the roll number is {roll}."),
            V("{d1} को {company} का चयन हुआ था।",
              "{d1} ko {company} ka chayan hua tha.",
              "I was selected by {company} on {d1}."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, पत्र नहीं आया।",
              "{name} {g_bol}, {weeks} hafte ho gaye, patra nahin aaya.",
              "This is {name}; {weeks} weeks have passed and no letter has come."),
        ),
        L(
            V("रोल नंबर {roll} है और {company} में चयन हुआ था।",
              "Roll number {roll} hai aur {company} mein chayan hua tha.",
              "The roll number is {roll} and the selection was with {company}."),
            V("वेतन {salary} सालाना बताया गया था।",
              "Vetan {salary} saalaana bataaya gaya tha.",
              "The salary quoted was {salary} a year."),
        ),
        L(
            V("{job} के पद के लिए चुना गया था, यही बताया गया था।",
              "{job} ke pad ke liye chuna gaya tha, yahi bataaya gaya tha.",
              "I was selected for the post of {job}; that is what I was told."),
            V("अंतिम वर्ष में {marks} प्रतिशत हैं, सब काग़ज़ तैयार हैं।",
              "Antim varsh mein {marks} pratishat hain, sab kaagaz taiyaar hain.",
              "I have {marks} per cent in the final year, and all papers are ready."),
        ),
        OPT(
            V("{city} में कमरा भी देख {g_chuka} हूँ।",
              "{city} mein kamra bhi dekh {g_chuka} hoon.",
              "I have even looked at a room in {city}."),
            V("{d2} से काम शुरू होना था, अब कुछ पता नहीं।",
              "{d2} se kaam shuru hona tha, ab kuch pata nahin.",
              "Work was to start from {d2}, and now nothing is known."),
        ),
        L(
            V("मैंने न कहीं और आवेदन किया, न कोई दूसरा प्रस्ताव लिया।",
              "Maine na kahin aur aavedan kiya, na koi doosra prastaav liya.",
              "I have not applied anywhere else, nor taken another offer."),
            V("{roll} पर कोई बकाया नहीं है, सब शुल्क चुका {g_chuka} हूँ।",
              "{roll} par koi bakaaya nahin hai, sab shulk chuka {g_chuka} hoon.",
              "Nothing is outstanding on {roll}; I have paid all the fees."),
        ),
        OPT(
            V("{school} के प्रकोष्ठ से भी पूछ {g_chuka} हूँ।",
              "{school} ke prakoshth se bhi poochh {g_chuka} hoon.",
              "I have asked the cell at {school} as well."),
            V("वे कहते हैं कि कंपनी से ही पूछना होगा।",
              "We kehte hain ki company se hi poochhna hoga.",
              "They say it has to be asked of the company."),
        ),
        OPT(
            V("{fee} भी प्रकोष्ठ को दे {g_chuka} हूँ।",
              "{fee} bhi prakoshth ko de {g_chuka} hoon.",
              "I have paid the {fee} to the cell as well."),
            V("घर में सब इंतज़ार कर रहे हैं, जवाब देना मुश्किल हो गया है।",
              "Ghar mein sab intazaar kar rahe hain, jawaab dena mushkil ho gaya hai.",
              "Everyone at home is waiting, and it has become hard to answer them."),
        ),
        OPT(
            V("अगर {salary} से कम भी हो, तो मुझे मंज़ूर है।",
              "Agar {salary} se kam bhi ho, to mujhe manzoor hai.",
              "Even if it is less than {salary}, that is acceptable to me."),
            V("बस पत्र आ जाए, तो आगे की योजना बन जाए।",
              "Bas patra aa jaaye, to aage ki yojana ban jaaye.",
              "If only the letter comes, I can plan ahead."),
        ),
        L(
            V("अगर {days} दिन में पत्र नहीं आया, तो मैं कहीं और देख {g_lunga}।",
              "Agar {days} din mein patra nahin aaya, to main kahin aur dekh {g_lunga}.",
              "If the letter does not come within {days} days, I will look elsewhere."),
            V("अगर {d2} तक आ जाए, तो मैं समय पर पहुँच {g_jaunga}।",
              "Agar {d2} tak aa jaaye, to main samay par pahunch {g_jaunga}.",
              "If it comes by {d2}, I will reach on time."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {roll} पर क्या स्थिति है।",
              "Kripya {phone} par bata dijiye ki {roll} par kya sthiti hai.",
              "Please tell me on {phone} what the position is on {roll}."),
            V("पत्र भेजते ही {phone} पर ख़बर कर दीजिए।",
              "Patra bhejte hi {phone} par khabar kar dijiye.",
              "As soon as the letter is sent, let me know on {phone}."),
        ),
    ])


def b_tuition(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), locality=S.pick(rng, E.LOCALITY),
        child=S.person(rng), subject=S.pick(rng, E.DEPARTMENT),
        monthly=rupees(rng.choice([1800, 2500, 3500, 5000])),
        cls=small(rng.randrange(6, 12)),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([4, 5, 6]), rng.choice([0, 30]), "shaam"),
        hours=small(rng.choice([1, 2])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_tuition = Scenario(
    "home_tuition", "Arranging a home tutor and fixing the hours",
    ["times", "amounts", "numbers", "names", "negation", "condition"],
    b_tuition,
    [
        L(
            V("{greet}, {name} {g_bol}, बच्चे के लिए ट्यूशन चाहिए।",
              "{greet}, {name} {g_bol}, bachche ke liye tuition chaahiye.",
              "{greet}, this is {name}; I need tuition for my child."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {child} कक्षा {cls} में है।",
              "{greet}, main {name} {g_bol} {locality} se, {child} kaksha {cls} mein hai.",
              "{greet}, this is {name} from {locality}; {child} is in class {cls}."),
            V("{subject} में कमज़ोर है, उसी के लिए चाहिए।",
              "{subject} mein kamzor hai, usi ke liye chaahiye.",
              "She is weak in {subject}, and it is for that."),
            V("{name} {g_bol}, {d1} से शुरू करवाना {g_chahta}।",
              "{name} {g_bol}, {d1} se shuru karvaana {g_chahta}.",
              "This is {name}; I want to start from {d1}."),
        ),
        L(
            V("कक्षा {cls} की {subject} पढ़ानी है, हफ़्ते में चार दिन।",
              "Kaksha {cls} ki {subject} padhaani hai, hafte mein chaar din.",
              "Class {cls} {subject} has to be taught, four days a week."),
            V("महीने का {monthly} सुना है, यही सही है?",
              "Maheene ka {monthly} suna hai, yahi sahi hai?",
              "I hear it is {monthly} a month; is that right?"),
        ),
        L(
            V("{child} {school} से {time} तक लौट आती है।",
              "{child} {school} se {time} tak laut aati hai.",
              "{child} gets back from {school} by {time}."),
            V("उसके बाद {hours} घंटे का समय ठीक रहेगा।",
              "Uske baad {hours} ghante ka samay theek rahega.",
              "After that, {hours} hours would suit."),
        ),
        OPT(
            V("घर पर ही पढ़ाना होगा, {locality} में ही है।",
              "Ghar par hi padhaana hoga, {locality} mein hi hai.",
              "It will have to be taught at home, right in {locality}."),
            V("कमरा अलग है, कोई परेशानी नहीं होगी।",
              "Kamra alag hai, koi pareshaani nahin hogi.",
              "There is a separate room, so there will be no trouble."),
        ),
        L(
            V("न किसी और विषय की ज़रूरत है, न ज़्यादा दिन चाहिए।",
              "Na kisi aur vishay ki zaroorat hai, na zyaada din chaahiye.",
              "No other subject is needed, and no more days."),
            V("सिर्फ़ {subject} पर ध्यान देना है, और कुछ नहीं।",
              "Sirf {subject} par dhyaan dena hai, aur kuch nahin.",
              "Only {subject} needs attention, nothing else."),
        ),
        OPT(
            V("परीक्षा {d2} से शुरू हो रही है, समय कम है।",
              "Pareeksha {d2} se shuru ho rahi hai, samay kam hai.",
              "The examinations start from {d2}, so there is little time."),
            V("उससे पहले जितना हो सके, करवा लेना है।",
              "Usse pehle jitna ho sake, karva lena hai.",
              "As much as possible should be covered before then."),
        ),
        OPT(
            V("{monthly} हर महीने पहली तारीख़ को दे {g_dunga}।",
              "{monthly} har mahine pehli taareekh ko de {g_dunga}.",
              "I will pay {monthly} on the first of every month."),
            V("किताबें और कॉपियाँ हम ही ले आएँगे।",
              "Kitaaben aur copiyaan hum hi le aayenge.",
              "We will arrange the books and notebooks ourselves."),
        ),
        OPT(
            V("अगर {time} का समय न बने, तो सुबह भी चल जाएगा।",
              "Agar {time} ka samay na bane, to subah bhi chal jaayega.",
              "If {time} does not work, the morning would do as well."),
            V("छुट्टी के दिन दो घंटे भी हो सकते हैं।",
              "Chhutti ke din do ghante bhi ho sakte hain.",
              "On a holiday it could even be two hours."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं मिला, तो {d2} से पहले कुछ नहीं हो पाएगा।",
              "Agar {days} din mein koi nahin mila, to {d2} se pehle kuch nahin ho paayega.",
              "If nobody is found within {days} days, nothing will get done before {d2}."),
            V("अगर {d1} से कोई आ सके, तो मैं {monthly} पहले ही दे {g_dunga}।",
              "Agar {d1} se koi aa sake, to main {monthly} pehle hi de {g_dunga}.",
              "If somebody can come from {d1}, I will pay {monthly} in advance."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कोई मिला या नहीं।",
              "Kripya {phone} par bata dijiye ki koi mila ya nahin.",
              "Please tell me on {phone} whether anybody has been found."),
            V("नाम तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Naam tay hote hi {phone} par khabar kar dijiye.",
              "As soon as a name is settled, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_mess, sc_examcentre, sc_placement, sc_tuition]
