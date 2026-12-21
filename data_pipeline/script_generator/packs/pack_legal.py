# Legal errands: court dates, legal notices, affidavits, succession, rent disputes.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_court(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 60)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        lawyer=S.person(rng), opponent=S.person(rng),
        fee=rupees(rng.choice([3000, 5000, 8000, 12000])),
        case=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        years=small(rng.randrange(2, 9)),
        dates=small(rng.choice([6, 9, 14, 20])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_court = Scenario(
    "court_date", "Asking a lawyer about the next hearing in a long case",
    ["names", "times", "amounts", "numbers", "negation", "condition"],
    b_court,
    [
        L(
            V("{greet}, {name} {g_bol}, मुक़दमे की तारीख़ के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, mukadme ki taareekh ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about the hearing date."),
            V("{greet}, मैं {name} {g_bol} {locality} से, केस {case} मेरा है।",
              "{greet}, main {name} {g_bol} {locality} se, case {case} mera hai.",
              "{greet}, this is {name} from {locality}; case {case} is mine."),
            V("{d1} को तारीख़ थी, पर मुझे ख़बर नहीं मिली।",
              "{d1} ko taareekh thi, par mujhe khabar nahin mili.",
              "There was a date on {d1}, but I was not informed."),
            V("{name} {g_bol}, {years} साल से यही मुक़दमा चल रहा है।",
              "{name} {g_bol}, {years} saal se yahi mukadma chal raha hai.",
              "This is {name}; this same case has been running for {years} years."),
        ),
        L(
            V("केस संख्या {case} है और {years} साल हो चुके हैं।",
              "Case sankhya {case} hai aur {years} saal ho chuke hain.",
              "The case number is {case} and {years} years have gone by."),
            V("अब तक {dates} तारीख़ें पड़ चुकी हैं, कुछ आगे नहीं बढ़ा।",
              "Ab tak {dates} taareekhen pad chuki hain, kuch aage nahin badha.",
              "So far {dates} dates have been given and nothing has moved forward."),
        ),
        L(
            V("{lawyer} साहब ने कहा था कि {d2} को अगली तारीख़ है।",
              "{lawyer} saahab ne kaha tha ki {d2} ko agli taareekh hai.",
              "{lawyer} had said the next date is on {d2}."),
            V("{opponent} की तरफ़ से हर बार समय माँग लिया जाता है।",
              "{opponent} ki taraf se har baar samay maang liya jaata hai.",
              "Time is sought every single time from {opponent}'s side."),
        ),
        OPT(
            V("हर तारीख़ पर {city} आना पड़ता है, पूरा दिन चला जाता है।",
              "Har taareekh par {city} aana padta hai, poora din chala jaata hai.",
              "I have to come to {city} for every date, and a whole day goes."),
            V("मज़दूरी का नुक़सान अलग से होता है।",
              "Mazdoori ka nuksaan alag se hota hai.",
              "The loss of a day's wage is on top of that."),
        ),
        L(
            V("मैंने न कभी तारीख़ छोड़ी, न कोई काग़ज़ देर से दिया।",
              "Maine na kabhi taareekh chhodi, na koi kaagaz der se diya.",
              "I have never missed a date, and never filed a paper late."),
            V("{case} में जो भी माँगा गया, मैंने समय पर दे दिया।",
              "{case} mein jo bhi maanga gaya, maine samay par de diya.",
              "Whatever was asked for in {case}, I gave on time."),
        ),
        OPT(
            V("{fee} भी हर पेशी पर {g_deta} आ {g_raha} हूँ।",
              "{fee} bhi har peshi par {g_deta} aa {g_raha} hoon.",
              "I have been paying {fee} at every hearing as well."),
            V("इतने साल में यह रक़म काफ़ी बड़ी हो चुकी है।",
              "Itne saal mein yah rakam kaafi badi ho chuki hai.",
              "Over so many years this has added up to a large sum."),
        ),
        OPT(
            V("{time} तक अदालत में रहना पड़ता है, बुलाया बाद में जाता है।",
              "{time} tak adaalat mein rehna padta hai, bulaaya baad mein jaata hai.",
              "One has to stay at the court until {time}, and is called later."),
            V("अगर पहले बता दिया जाए तो चक्कर बच जाए।",
              "Agar pehle bata diya jaaye to chakkar bach jaaye.",
              "If I were told beforehand, a trip would be saved."),
        ),
        OPT(
            V("{opponent} से बाहर समझौता हो सकता है क्या?",
              "{opponent} se baahar samjhauta ho sakta hai kya?",
              "Could a settlement be reached with {opponent} outside court?"),
            V("अगर ऐसा हो जाए तो मैं तैयार हूँ, बहुत थक {g_chuka} हूँ।",
              "Agar aisa ho jaaye to main taiyaar hoon, bahut thak {g_chuka} hoon.",
              "If that can be done I am willing; I am very tired of it."),
        ),
        L(
            V("अगर {days} दिन में कुछ तय नहीं हुआ, तो मुझे सोचना पड़ेगा।",
              "Agar {days} din mein kuch tay nahin hua, to mujhe sochna padega.",
              "If nothing is settled within {days} days, I will have to think it over."),
            V("अगर {d2} को सुनवाई हो जाए, तो मैं समय पर पहुँच {g_jaunga}।",
              "Agar {d2} ko sunvaai ho jaaye, to main samay par pahunch {g_jaunga}.",
              "If the hearing happens on {d2}, I will reach on time."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {case} में अब क्या होगा।",
              "Kripya {phone} par bata dijiye ki {case} mein ab kya hoga.",
              "Please tell me on {phone} what will happen next in {case}."),
            V("तारीख़ पड़ते ही {phone} पर ख़बर कर दीजिए।",
              "Taareekh padte hi {phone} par khabar kar dijiye.",
              "As soon as a date is given, let me know on {phone}."),
        ),
    ])


def b_notice(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        lawyer=S.person(rng),
        amount=rupees(rng.choice([42000, 65000, 90000, 140000])),
        paid=rupees(rng.choice([15000, 25000, 40000])),
        ref=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([15, 21, 30])),
        months=small(rng.randrange(3, 14)), **g)


sc_notice = Scenario(
    "legal_notice", "Answering a legal notice over a disputed amount",
    ["amounts", "organisations", "names", "digits", "negation", "self-correction"],
    b_notice,
    [
        L(
            V("{greet}, {name} {g_bol}, एक क़ानूनी नोटिस मिला है।",
              "{greet}, {name} {g_bol}, ek kaanooni notice mila hai.",
              "{greet}, this is {name}; I have received a legal notice."),
            V("{greet}, मैं {name} {g_bol} {city} से, नोटिस {ref} के बारे में।",
              "{greet}, main {name} {g_bol} {city} se, notice {ref} ke baare mein.",
              "{greet}, this is {name} from {city}, about notice {ref}."),
            V("{d1} को नोटिस आया था, उसमें {amount} माँगे गए हैं।",
              "{d1} ko notice aaya tha, usmein {amount} maange gaye hain.",
              "The notice came on {d1}, and {amount} is demanded in it."),
            V("{name} {g_bol}, यह रक़म मेरे हिसाब से बनती ही नहीं।",
              "{name} {g_bol}, yah rakam mere hisaab se banti hi nahin.",
              "This is {name}; by my reckoning this amount is simply not due."),
        ),
        L(
            V("नोटिस संख्या {ref} है और {amount} की माँग है।",
              "Notice sankhya {ref} hai aur {amount} ki maang hai.",
              "The notice number is {ref} and the demand is for {amount}."),
            V("{company} के साथ {months} महीने पहले काम ख़त्म हो चुका था।",
              "{company} ke saath {months} mahine pehle kaam khatm ho chuka tha.",
              "Work with {company} had finished {months} months ago."),
        ),
        L(
            V("{paid} मैं पहले ही दे {g_chuka} हूँ, रसीद मेरे पास है।",
              "{paid} main pehle hi de {g_chuka} hoon, raseed mere paas hai.",
              "I have already paid {paid}, and I have the receipt."),
            V("{paid} दिए थे, नहीं, सॉरी, उससे थोड़े ज़्यादा दिए थे।",
              "{paid} diye the, nahin, sorry, usse thode zyaada diye the.",
              "I had paid {paid} — no, sorry, I had paid a little more than that."),
        ),
        OPT(
            V("{lawyer} साहब को काग़ज़ दिखा {g_chuka} हूँ।",
              "{lawyer} saahab ko kaagaz dikha {g_chuka} hoon.",
              "I have shown the papers to {lawyer}."),
            V("उनका कहना है कि जवाब {d2} तक भेजना ज़रूरी है।",
              "Unka kehna hai ki jawaab {d2} tak bhejna zaroori hai.",
              "He says a reply must be sent by {d2}."),
        ),
        L(
            V("मैंने न कोई शर्त तोड़ी, न कभी भुगतान रोका।",
              "Maine na koi shart todi, na kabhi bhugtaan roka.",
              "I broke no condition, and never withheld payment."),
            V("{ref} में जिस काम का ज़िक्र है, वह पूरा हो चुका था।",
              "{ref} mein jis kaam ka zikr hai, wah poora ho chuka tha.",
              "The work mentioned in {ref} had been completed."),
        ),
        OPT(
            V("{company} ने ख़ुद {d1} से पहले कोई शिकायत नहीं की थी।",
              "{company} ne khud {d1} se pehle koi shikaayat nahin ki thi.",
              "{company} itself had made no complaint before {d1}."),
            V("अब अचानक इतनी बड़ी रक़म माँगना समझ नहीं आता।",
              "Ab achaanak itni badi rakam maangna samajh nahin aata.",
              "Demanding so large a sum suddenly now makes no sense."),
        ),
        OPT(
            V("सारे ईमेल और रसीदें मेरे पास सुरक्षित हैं।",
              "Saare email aur raseeden mere paas surakshit hain.",
              "All the emails and receipts are safe with me."),
            V("ज़रूरत पड़े तो {phone} पर भेज {g_sakta}।",
              "Zaroorat pade to {phone} par bhej {g_sakta}.",
              "If needed, I can send them to {phone}."),
        ),
        OPT(
            V("अगर कुछ बनता भी है, तो {amount} तो किसी हाल में नहीं।",
              "Agar kuch banta bhi hai, to {amount} to kisi haal mein nahin.",
              "Even if something is due, it certainly is not {amount}."),
            V("बैठकर हिसाब कर लें, तो बात साफ़ हो जाएगी।",
              "Baithkar hisaab kar len, to baat saaf ho jaayegi.",
              "If we sit and go through the accounts, it will become clear."),
        ),
        L(
            V("अगर {days} दिन में बात नहीं बनी, तो मैं जवाब भिजवा {g_dunga}।",
              "Agar {days} din mein baat nahin bani, to main jawaab bhijva {g_dunga}.",
              "If this is not sorted within {days} days, I will send a formal reply."),
            V("अगर हिसाब सामने रख दिया जाए, तो जो बनेगा मैं दे {g_dunga}।",
              "Agar hisaab saamne rakh diya jaaye, to jo banega main de {g_dunga}.",
              "If the accounts are put before me, I will pay whatever is due."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर आगे क्या करना है।",
              "Kripya {phone} par bata dijiye ki {ref} par aage kya karna hai.",
              "Please tell me on {phone} what is to be done next about {ref}."),
            V("कुछ तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Kuch tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once something is settled, let me know on {phone}."),
        ),
    ])


def b_succession(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 20, 80)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), city=S.pick(rng, E.CITY),
        village=S.pick(rng, E.VILLAGE), relation=S.pick(rng, E.RELATION_M),
        amount=S.lakh_amount(rng, 3, 20)[0],
        fee=rupees(rng.choice([2000, 4000, 7000])),
        app=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        acct=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 18)),
        days=small(rng.choice([15, 21, 30])), **g)


sc_succession = Scenario(
    "succession_certificate", "A succession certificate needed to release a deposit",
    ["amounts", "organisations", "names", "digits", "negation", "condition"],
    b_succession,
    [
        L(
            V("{greet}, {name} {g_bol}, उत्तराधिकार प्रमाणपत्र के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, uttaraadhikaar pramaanpatra ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about a succession certificate."),
            V("{greet}, मैं {name} {g_bol} {village} से, आवेदन {app} है।",
              "{greet}, main {name} {g_bol} {village} se, aavedan {app} hai.",
              "{greet}, this is {name} from {village}; the application is {app}."),
            V("{d1} को आवेदन किया था, {months} महीने हो गए।",
              "{d1} ko aavedan kiya tha, {months} mahine ho gaye.",
              "I applied on {d1}, and {months} months have passed."),
            V("{name} {g_bol}, मेरे {relation} के बाद खाता रुका पड़ा है।",
              "{name} {g_bol}, mere {relation} ke baad khaata ruka pada hai.",
              "This is {name}; since my {relation} passed away, the account is frozen."),
        ),
        L(
            V("आवेदन संख्या {app} है और {fee} जमा हो चुके हैं।",
              "Aavedan sankhya {app} hai aur {fee} jama ho chuke hain.",
              "The application number is {app} and {fee} has been paid."),
            V("{bank} में खाता {acct} है, उसमें {amount} जमा हैं।",
              "{bank} mein khaata {acct} hai, usmein {amount} jama hain.",
              "The account {acct} is with {bank}, and {amount} is deposited in it."),
        ),
        L(
            V("{bank} कहता है कि बिना प्रमाणपत्र के पैसा नहीं मिलेगा।",
              "{bank} kehta hai ki bina pramaanpatra ke paisa nahin milega.",
              "{bank} says the money cannot be released without the certificate."),
            V("घर का ख़र्च अब उसी रक़म पर टिका हुआ है।",
              "Ghar ka kharch ab usi rakam par tika hua hai.",
              "The household expenses now depend on that very amount."),
        ),
        OPT(
            V("परिवार में कोई विवाद नहीं है, सब सहमत हैं।",
              "Parivaar mein koi vivaad nahin hai, sab sehmat hain.",
              "There is no dispute in the family; everyone agrees."),
            V("सबके दस्तख़त {app} के साथ लगा {g_chuka} हूँ।",
              "Sabke dastakhat {app} ke saath laga {g_chuka} hoon.",
              "I have attached everyone's signatures with {app}."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न किसी ने आपत्ति दी है।",
              "{app} mein na koi kaagaz kam hai, na kisi ne aapatti di hai.",
              "On {app} no paper is missing, and nobody has objected."),
            V("मैंने {acct} के अलावा कोई और दावा नहीं किया।",
              "Maine {acct} ke alaawa koi aur daava nahin kiya.",
              "I have made no claim other than on {acct}."),
        ),
        OPT(
            V("{city} की अदालत में हर बार तारीख़ आगे बढ़ जाती है।",
              "{city} ki adaalat mein har baar taareekh aage badh jaati hai.",
              "At the court in {city} the date keeps being pushed forward."),
            V("आने-जाने में ही बहुत ख़र्च हो चुका है।",
              "Aane-jaane mein hi bahut kharch ho chuka hai.",
              "A great deal has already been spent just travelling."),
        ),
        OPT(
            V("मृत्यु प्रमाणपत्र और वारिस की सूची, दोनों लगी हुई हैं।",
              "Mrityu pramaanpatra aur waaris ki soochi, donon lagi hui hain.",
              "Both the death certificate and the list of heirs are attached."),
            V("{bank} से भी एक पत्र लगवा {g_chuka} हूँ।",
              "{bank} se bhi ek patra lagva {g_chuka} hoon.",
              "I have also had a letter attached from {bank}."),
        ),
        OPT(
            V("{amount} में से कुछ हिस्सा भी मिल जाए तो राहत होगी।",
              "{amount} mein se kuch hissa bhi mil jaaye to raahat hogi.",
              "Even a part of {amount} would be a relief."),
            V("बच्चों की फ़ीस {d2} तक भरनी है।",
              "Bachchon ki fees {d2} tak bharni hai.",
              "The children's fees have to be paid by {d2}."),
        ),
        L(
            V("अगर {days} दिन में प्रमाणपत्र नहीं मिला, तो घर चलाना मुश्किल हो जाएगा।",
              "Agar {days} din mein pramaanpatra nahin mila, to ghar chalaana mushkil ho jaayega.",
              "If the certificate does not come within {days} days, running the house will become hard."),
            V("अगर {app} पर कुछ और चाहिए, तो {phone} पर बता दीजिए।",
              "Agar {app} par kuch aur chaahiye, to {phone} par bata dijiye.",
              "If anything more is needed for {app}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} कहाँ तक पहुँची।",
              "Kripya {phone} par bata dijiye ki {app} kahaan tak pahunchi.",
              "Please tell me on {phone} how far {app} has got."),
            V("प्रमाणपत्र बनते ही {phone} पर ख़बर कर दीजिए।",
              "Pramaanpatra bante hi {phone} par khabar kar dijiye.",
              "As soon as the certificate is made, let me know on {phone}."),
        ),
    ])


def b_rentcase(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        owner=S.person(rng), city=S.pick(rng, E.CITY),
        rent=rupees(rng.choice([9000, 13000, 18000, 25000])),
        deposit=rupees(rng.choice([27000, 39000, 54000])),
        hike=rupees(rng.choice([2000, 3000, 5000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.randrange(2, 9)),
        days=small(rng.choice([15, 21, 30])), **g)


sc_rentcase = Scenario(
    "rent_dispute", "A landlord raising rent mid-agreement",
    ["amounts", "names", "places", "numbers", "negation", "condition"],
    b_rentcase,
    [
        L(
            V("{greet}, {name} {g_bol}, किराए को लेकर सलाह चाहिए।",
              "{greet}, {name} {g_bol}, kiraaye ko lekar salaah chaahiye.",
              "{greet}, this is {name}; I need advice about rent."),
            V("{greet}, मैं {name} {g_bol} {apartment} में किराए पर {g_rehta} हूँ।",
              "{greet}, main {name} {g_bol} {apartment} mein kiraaye par {g_rehta} hoon.",
              "{greet}, this is {name}; I live on rent in {apartment}."),
            V("मकान मालिक {owner} ने {d1} से किराया बढ़ा दिया है।",
              "Makaan maalik {owner} ne {d1} se kiraaya badha diya hai.",
              "The landlord {owner} has raised the rent from {d1}."),
            V("{name} {g_bol}, {years} साल से यहीं रह {g_raha} हूँ।",
              "{name} {g_bol}, {years} saal se yahin reh {g_raha} hoon.",
              "This is {name}; I have been living here for {years} years."),
        ),
        L(
            V("अभी किराया {rent} है, अब {hike} और माँगा जा रहा है।",
              "Abhi kiraaya {rent} hai, ab {hike} aur maanga ja raha hai.",
              "The rent is {rent} now, and {hike} more is being demanded."),
            V("करारनामा {ref} है, उसमें बढ़ोतरी की कोई बात नहीं थी।",
              "Karaarnaama {ref} hai, usmein badhotari ki koi baat nahin thi.",
              "The agreement is {ref}, and it said nothing about an increase."),
        ),
        L(
            V("{deposit} जमानत के तौर पर पहले ही जमा है।",
              "{deposit} zamaanat ke taur par pehle hi jama hai.",
              "{deposit} is already lying as a security deposit."),
            V("{owner} कहते हैं कि न बढ़ाया तो मकान ख़ाली करना होगा।",
              "{owner} kehte hain ki na badhaaya to makaan khaali karna hoga.",
              "{owner} says that if it is not raised, the house must be vacated."),
        ),
        OPT(
            V("बच्चों का स्कूल {locality} में ही है, बदलना मुश्किल होगा।",
              "Bachchon ka school {locality} mein hi hai, badalna mushkil hoga.",
              "The children's school is right in {locality}, so moving would be hard."),
            V("{d2} तक कुछ तय हो जाए तो बेहतर रहेगा।",
              "{d2} tak kuch tay ho jaaye to behtar rahega.",
              "It would be better if something is settled by {d2}."),
        ),
        L(
            V("मैंने न कभी किराया रोका, न मकान को कोई नुक़सान पहुँचाया।",
              "Maine na kabhi kiraaya roka, na makaan ko koi nuksaan pahunchaaya.",
              "I have never withheld rent, nor damaged the house."),
            V("{ref} की सारी शर्तें मैंने पूरी की हैं।",
              "{ref} ki saari sharten maine poori ki hain.",
              "I have met every condition of {ref}."),
        ),
        OPT(
            V("{rent} पहले ही {locality} के हिसाब से कम नहीं है।",
              "{rent} pehle hi {locality} ke hisaab se kam nahin hai.",
              "{rent} is already not low for {locality}."),
            V("{hike} मिलाकर तो हमसे सँभलेगा ही नहीं।",
              "{hike} milaakar to humse sambhalega hi nahin.",
              "With {hike} added, we simply will not manage."),
        ),
        OPT(
            V("{owner} से बात करने की कोशिश की, वे सुनते नहीं।",
              "{owner} se baat karne ki koshish ki, we sunte nahin.",
              "I have tried talking to {owner}, and he does not listen."),
            V("लिखित में कुछ देने को भी तैयार नहीं हैं।",
              "Likhit mein kuch dene ko bhi taiyaar nahin hain.",
              "He is not willing to give anything in writing either."),
        ),
        OPT(
            V("अगर थोड़ी बढ़ोतरी हो, तो मैं मान {g_jaunga}।",
              "Agar thodi badhotari ho, to main maan {g_jaunga}.",
              "If the increase is small, I will accept it."),
            V("पर {deposit} वापस किए बिना निकालना ठीक नहीं।",
              "Par {deposit} waapas kiye bina nikaalna theek nahin.",
              "But turning me out without returning {deposit} is not right."),
        ),
        L(
            V("अगर {days} दिन में बात नहीं बनी, तो मुझे क़ानूनी सलाह लेनी पड़ेगी।",
              "Agar {days} din mein baat nahin bani, to mujhe kaanooni salaah leni padegi.",
              "If this is not settled within {days} days, I will have to take legal advice."),
            V("अगर {ref} की अवधि तक किराया वही रहे, तो कोई विवाद नहीं रहेगा।",
              "Agar {ref} ki avadhi tak kiraaya wahi rahe, to koi vivaad nahin rahega.",
              "If the rent stays the same for the term of {ref}, there will be no dispute."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि मेरा हक़ क्या बनता है।",
              "Kripya {phone} par bata dijiye ki mera haq kya banta hai.",
              "Please tell me on {phone} what my rights are."),
            V("कुछ सलाह हो तो {phone} पर बता दीजिए।",
              "Kuch salaah ho to {phone} par bata dijiye.",
              "If you have any advice, tell me on {phone}."),
        ),
    ])


SCENARIOS = [sc_court, sc_notice, sc_succession, sc_rentcase]
