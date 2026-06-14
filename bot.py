import os
import json
import random
import asyncio
from telegram import Update, Poll
from telegram.ext import (
    Application, CommandHandler, PollAnswerHandler,
    ContextTypes, ChatMemberHandler
)

TOKEN = os.environ.get("BOT_TOKEN", "")

# ===================== SAVOLLAR =====================
QUESTIONS = [
  {"q":"Filosofiya sóziniń kelip shıġıwı (etimologiyası) qaysı juwapta durıs kórsetilgen?","opts":["Grek tilinen alınġan «danalıqtı súyemen» mánisin bildiredi","Fors tilinen alınġan «táliymat» mánisini bildiredi","Arab tilinen alınġan «aqıl» mánisini bildiredi","Latın tilinen alınġan «bilim» mánisin bildiredi"],"ans":0},
  {"q":"Dúnyaġa kóz-qaras — bul:","opts":["Insaniyattıń tariyxıy rawajlanıw nızamları","Insandı qorshap turġan dúnya hám onıń onda tutqan ornına bolġan kózqaraslar jıyıntıġı","Materiyanıń keńislik hám waqıt sheńberindegi háreket forması","Filosofiyanıń logika hám etika menen baylanısı"],"ans":1},
  {"q":"Sheksiz hám mángi jasaytuġın barlıq álemdi ańlatadı:","opts":["Materiya","Keńislik","Bolmıs","Waqıt"],"ans":2},
  {"q":"Ózin qorshaġan dúnyanı sezgiler járdeminde sezimlik qabıl etiw — bul:","opts":["Dúnyanı qabıl etiw","Dúnyanı seziw","Dúnyanı túsiniw","Ratsionallıq biliw"],"ans":1},
  {"q":"Bolmıs túsinigine qarama-qarsı túsinik:","opts":["Keńislik","Waqıt","Bolımsızlıq","Háreket"],"ans":2},
  {"q":"Haqıyqatqa sáykes keletuġın hám tiykarlanġan isenim — bul:","opts":["Intuiciya","Tájiriybe","Bilim","Sezimlik qabıl etiw"],"ans":2},
  {"q":"Biliw iskerliginiń deregi — bul:","opts":["Obiekt","Haqıyqat","Subiekt","Tájiriybe"],"ans":2},
  {"q":"Subiekttiń biliw iskerligine qaratılġan nárse yáki qubılıs — bul:","opts":["Subiekt","Obiekt","Intuiciya","Tájiriybe"],"ans":1},
  {"q":"«Logika» atamasınıń kelip shıġıwı qaysı variant durıs kórsetilgen?","opts":["Latınsha «nızam», «tártipler»","Arabsha «aqıl», «pikir»","Grekshe «pikir», «sóz», «aqıl», «nızamlıq»","Farssha «ilim», «táliymat»"],"ans":2},
  {"q":"Logika pániniń úyreniw ob'ekti — bul:","opts":["Bolmıs","Bilim","Oylaw","Sezimler"],"ans":2},
  {"q":"Predmet hám qubılıslardıń mánis-mazmunın túsiniw neniń járdeminde ámelge asırıladı?","opts":["Sezgilar arqalı","Intuiciya arqalı","Oylaw arqalı","Tájiriybe arqalı"],"ans":2},
  {"q":"«Málim bir predmet haqqında aytilgan ayni bir pikir ayni bir waqıtta óz-ózine teńdur» — bul qaysi nızam?","opts":["Qarsılaspaw nızamı","Birdeylik nızamı","Jetkilikli tiykar nızamı","Úshinshisin jibermew nızamı"],"ans":1},
  {"q":"Bir waqıttıń ózinde bir predmetke eki qarama-qarsı ózgesheliktiń tiyisli bolmawı — bul:","opts":["Birdeylik nızamı","Jetkilikli tiykar nızamı","Qarsılaspaw nızamı","Úshinshisin jibermew nızamı"],"ans":2},
  {"q":"Predmet hám onıń belgileri arasındaġı baylanıstı maqullaw yamasa biykarlaw túrinde sáwlelendiretuġın oylaw forması — bul:","opts":["Túsinik","Pikir (Húkim)","Juwmaq shıġarıw","Analogiya"],"ans":1},
  {"q":"Ulıwma bilimnen dara bilimge ótiw — bul:","opts":["Indukciya","Analogiya","Dedukciya","Sintez"],"ans":2},
  {"q":"Ádep-ikramlılıq haqqındaġı danıshpanlar úgitleri:","opts":["Bilim, haqıyqat hám erkinlik","Jaqsılıq, ádillik hám adamǵa húrmet","Erkinlik, teńlik hám biradarlik","Güzallik, tazalıq hám ádillik"],"ans":1},
  {"q":"«Estetika» termini neni ańlatadı?","opts":["Grekshe «sezimler ilimi»","«aisthetikos» — grekshe «seziwshi, sezimlik qabıllawǵa jatiwshi»","Latınsha «gózzallıq» degen mánini bildiredi","Arabsha «kórkem óner» mánisini bildiredi"],"ans":1},
  {"q":"Predmetlerdi kórkem konstrukciyalaw; predmetlik ortalıqtıń estetikalıq kelbetin joybarlastırıw — bul:","opts":["Reklama","Estetikalıq tárbiya","Dizayn","Kórkem óner"],"ans":2},
  {"q":"«Dizayn» termini qaysı tilden alınġan?","opts":["Fransuz","Nemis","Ispan","Inglis"],"ans":3},
  {"q":"«Korrupciyaġa qarsı gúres haqqındaġı» Ózbekstan Respublikası nızamı qashan qabıl etilgen?","opts":["2015-jıl 1-yanvar","2019-jıl 3-mart","2017-jıl 3-yanvar","2020-jıl 7-aprel"],"ans":2},
  {"q":"Korrupciya — bul:","opts":["Para alıw","Para beriw","Shaxstıń óz lawazımınan jeke mápler gózlep nızamǵa qayshı payda alıwı","Mápler soqlıġısıwı"],"ans":2},
  {"q":"BMSh «Korrupciyaġa qarsı Konvenciyası» qashan qabıl etilgen?","opts":["2001-jılı 15-sentyabr","2005-jılı 10-dekabr","2003-jılı 31-oktyabr","2000-jılı 24-oktyabr"],"ans":2},
  {"q":"Lawazımlı shaxstıń para alıwı qanday ataladi?","opts":["Korrupciya","Para beriw","Para alıs-beriste dáldálshılıq","Para alıw"],"ans":3},
  {"q":"Bolmıs haqqındaġı táliymat — bul:","opts":["Gnoseologiya","Aksiologiya","Ontologiya","Sociallıq filosofiya"],"ans":2},
  {"q":"Biliw haqqındaġı táliymat — bul:","opts":["Ontologiya","Gnoseologiya","Aksiologiya","Antropologiya"],"ans":1},
  {"q":"Materiyanıń jasaw usılı — bul:","opts":["Keńislik","Waqıt","Háreket","Rawajlanıw"],"ans":2},
  {"q":"Adamnan ġárezsiz jasaytuġın obektiv reallıqtı ańlatadı:","opts":["Bolmıs","Keńislik","Waqıt","Materiya"],"ans":3},
  {"q":"Seziw organları arqalı alınġan bilim — bul:","opts":["Ratsionallıq biliw","Intuiciya","Sezimlik biliw","Empirik tájiriybe"],"ans":2},
  {"q":"Biliw teoriyasınıń eń baslı kategoriyası:","opts":["Intuiciya","Haqıyqat","Bilim","Sezimlik tájiriybe"],"ans":1},
  {"q":"Sezimlik biliw formaları:","opts":["Túsinik, húkim, juwmaq","Sezgi, qabıl etiw, elesletiw","Indukciya, dedukciya, analogiya","Tezis, argument, demonstraciya"],"ans":1},
  {"q":"Ulıwma maqullawshı hám ulıwma biykarlawshı pikirler:","opts":["Ápiwayı pikirler","Quramalı pikirler","Kategoriyalıq pikirler","Modal pikirler"],"ans":2},
  {"q":"Dara bilimnen ulıwma bilimge logikalıq ótiw:","opts":["Dedukciya","Analogiya","Sintez","Indukciya"],"ans":3},
  {"q":"Dálil túsinigi qanday elementlerden ibarat?","opts":["Tezis, húkim, juwmaq","Argument, maqset, natiyje","Tezis, argument, demonstraciya","Indukciya, dedukciya, analogiya"],"ans":2},
  {"q":"Shınlıġı dálilleniwi lazım bolġan pikir:","opts":["Argument","Demonstraciya","Tezis","Juwmaq"],"ans":2},
  {"q":"Tezis benen argumentler ortasındaġı logikalıq baylanıs:","opts":["Tezis","Argument","Juwmaq","Demonstraciya"],"ans":3},
  {"q":"Gózzallıqtı emocional bahalaw — bul:","opts":["Estetikalıq qabıllaw","Estetikalıq talġam","Estetikalıq sezimler","Estetikalıq ideallar"],"ans":2},
  {"q":"Tábiyattaġı, insandaġı, iskusstvodaġı gózzallıq haqqında shaxsiy elesletiwler — bul:","opts":["Estetikalıq sezimler","Estetikalıq talġam","Estetikalıq qabıllaw","Estetikalıq ideallar"],"ans":3},
  {"q":"Reklama — bul:","opts":["Sociallıq tiptegi gumanitar iskerlik","Marketinglik tiptegi kommunikativlik","Kommunikativ tiptegi kommerciyalıq óner","Estetikalıq tiptegi ijadiy iskerlik"],"ans":2},
  {"q":"Hár qıylı mámleketler ekonomikası, mádeniyatı ortasındaġı óz-ara tásir hám baylanıslardıń kúsheyiwi — bul:","opts":["Modernizaciya","Liberallasıw","Globallasıw","Integraciya"],"ans":2},
  {"q":"«Korrupciyaġa qarsı gúres haqqındaġı» nızam neshe bap hám statyadan ibarat?","opts":["4 bap, 28 statya","5 bap, 30 statya","7 bap, 40 statya","6 bap, 34 statya"],"ans":3},
  {"q":"Para alıw yamasa beriw jónindegi shártlesiwge erisiwge qaratılġan iskerlik — bul:","opts":["Korrupciya","Para alıw","Para beriw","Para alıs-beriste dáldálshılıq qılıw"],"ans":3},
  {"q":"Ulıwma bolatuġın ózgeris — bul:","opts":["Keńislik","Waqıt","Háreket","Rawajlanıw"],"ans":2},
  {"q":"Materiyanıń tiykarġı ómir súriw formaları:","opts":["Háreket hám rawajlanıw","Materiya hám sana","Keńislik hám waqıt","Bolmıs hám bolımsızlıq"],"ans":2},
  {"q":"Rawajlanıw qalay júz beredi degen sorawġa juwap beredi:","opts":["Sebep–natiye","Ontologiya","Dialektika","Rawajlanıw nızamları"],"ans":2},
  {"q":"Bul sóz «qorġaw» degendi bildiredi:","opts":["Germenevtika","Sxolastika","Apologiya","Metafizika"],"ans":2},
  {"q":"«Etika» atamasın ilimge kirgizgen alım:","opts":["Platon","Sokrat","Pifagor","Aristotel"],"ans":3},
  {"q":"Insan haqqındaġı táliymat — bul:","opts":["Aksiologiya","Ontologiya","Antropologiya","Sociallıq filosofiya"],"ans":2},
  {"q":"Qadriyatlar haqqında táliymat — bul:","opts":["Ontologiya","Antropologiya","Aksiologiya","Gnoseologiya"],"ans":2},
  {"q":"Jámiyet haqqında táliymat — bul:","opts":["Aksiologiya","Antropologiya","Ontologiya","Sociallıq filosofiya"],"ans":3},
  {"q":"Filosofiya sózin dáslepki márte qaysı áyyemgi grek alımı qollanġan?","opts":["Sokrat","Platon","Pifagor","Aristotel"],"ans":2},
  {"q":"Agnostitsizm degen ne?","opts":["Dúnyanı tolıq bilip bolıw múmkin dep táliymatı","Materiyanı tiykar dep qarıwshı táliymat","Dúnyanı biliw múmkinliginiń sheklengenligin yamasa biykarlawshı táliymat","Sezimler arqalı dúnyanı bilip bolıwǵa isenetuġın táliymat"],"ans":2},
  {"q":"Dúnyanıń geliosentrik sistemasınıń tiykarın salıwshı:","opts":["Galileo Galiley","Tyxo Brage","Ioxannes Kepler","Nikolay Kopernik"],"ans":3},
  {"q":"«Ózińdi óziń bil!» degen hikmetli sóz kimge tiyisli?","opts":["Platon","Aristotel","Pifagor","Sokrat"],"ans":3},
  {"q":"«Utopiya» shıġarmasınıń avtorı kim?","opts":["Frensis Bekon","Tomas Kampanella","Nikoló Makiavelli","Tomas Mor"],"ans":3},
  {"q":"Úsh din wákilleri ushın muqaddes bolġan jerdiń atı:","opts":["Makka","Madina","Quddus","Rim"],"ans":2},
  {"q":"Islam dininiń tiykarları neshew?","opts":["3","4","5","6"],"ans":2},
  {"q":"Keńpeyillik mánisini beriwshi sóz:","opts":["Liberalizm","Demokratiya","Tolerantlıq","Humanizm"],"ans":2},
  {"q":"Mongol basqınshılarına qarsı gúresip qaytıs bolġan tariqat tiykarın salıwshısı:","opts":["Bahauddin Naqshband","Ahmad Yassaviy","Abdulxaliq G'ijduvoniy","Najmiddin Kubro"],"ans":3},
  {"q":"«Dil bayoru-dast bakor» súreni qaysı tariqatqa tiyisli?","opts":["Yassaviya","Kubraviya","Qadiyriya","Naqshbandiya"],"ans":3},
  {"q":"Ádep-ikramlılıq, meditaciya, danalıq qaysı din táliymatları esaplanadı?","opts":["Xristianlik","Zardushtiylik","Iudaizm","Buddizm"],"ans":3},
  {"q":"Martin Lyuter kim?","opts":["Ispan diniy reformatorı","Italiyalıq diniy lider","Fransuz protestant reformatorı","Protestant Reformasın bastap bergen Germaniyalıq diniy reformator"],"ans":3},
  {"q":"Zardushtiylikte bala tárbiyası qaysı baġdarlarda ámelge asırılġan?","opts":["Iman, ibádet hám ixlas","Bilim, miynet hám mádeniyat","Jaqsı pikir, jaqsı sóz hám jaqsı is-háreket","Tárbiya, bilim hám táliymat"],"ans":2},
  {"q":"Gózzallıq haqqındaġı táliymat — bul:","opts":["Etika","Logika","Aksiologiya","Estetika"],"ans":3},
  {"q":"Oylaw nızamları hám formaları haqqındaġı táliymat — bul:","opts":["Ontologiya","Gnoseologiya","Aksiologiya","Logika"],"ans":3},
  {"q":"Ratsionallıq dálillewsiz tikkeley qaraw usılında shınlıqqa erisiw uqıplılıġın ańlatadı:","opts":["Tájiriybe","Sezimlik biliw","Intuiciya","Refleksiya"],"ans":2},
  {"q":"Predmettiń birde-bir sırtqı belgisin sáwlelendiriwshi obraz:","opts":["Qabıl etiw","Elesletiw","Intuiciya","Seziw"],"ans":3},
  {"q":"Predmetler uqsas bóleklerine tiykarlanıp juwmaq shıġarıw — bul:","opts":["Indukciya","Dedukciya","Analogiya","Sintez"],"ans":2},
  {"q":"Tezistiń shınlıġın dálilew ushın keltirilgen pikirler:","opts":["Demonstraciya","Tezis","Argument","Juwmaq"],"ans":2},
  {"q":"Insanda kúndelik turmısta hám iskusstvoda gózzallıqtı rawajlandırıw — bul:","opts":["Estetikalıq talġam","Estetikalıq sezimler","Estetikalıq tárbiya","Estetikalıq qabıllaw"],"ans":2},
  {"q":"Dizayn qanday máshqalalar sheshedi?","opts":["Texnikaviy-ekonomikalıq","Sociallıq-estetikalıq","Sociallıq-texnikalıq","Gumanitar-kommunikativ"],"ans":2},
  {"q":"Reklama tuwralı ilim ne dep ataladı?","opts":["Marketologiya","Mediyalogiya","Kommunikologiya","Advertologiya"],"ans":3},
  {"q":"«Pazıl adamlar qalası» shıġarmasınıń avtorı kim?","opts":["Ibn Sino","Beruniy","Al-Xorazmiy","Al-Farabi"],"ans":3},
  {"q":"Barlıqtı úyrenetuġın filosofiyanıń bólimi:","opts":["Gnoseologiya","Aksiologiya","Ontologiya","Antropologiya"],"ans":2},
  {"q":"Áyyemgi grek filosofiyasında atomlar teoriyasınıń tiykarın salıwshı:","opts":["Aristotel","Platon","Sokrat","Demokrit"],"ans":3},
  {"q":"Xorezm Mamun akademiyasınıń eń ulli tábiyattanıwshı alımı:","opts":["Al-Farabi","Ibn Sino","Al-Xorazmiy","Abu Rayxan al-Beruniy"],"ans":3},
  {"q":"Filosofiyanıń baslı teması — bul:","opts":["«insan — jámiyet» sisteması","«materiya — sana» sisteması","«dúnya — insan» sisteması","«bilim — haqıyqat» sisteması"],"ans":2},
  {"q":"Grekshe «usıl, jol» degen mánini bildiredi:","opts":["Logika","Dialektika","Metod","Metodologiya"],"ans":2},
  {"q":"«Estetika» termini ilmiy aylanısqa kim kirgizgen?","opts":["Aristotel","Platon","Immanuel Kant","Aleksandr Gotlib Baumgarten"],"ans":3},
  {"q":"Grekshe «bilim, ilim» hám «táliymat» degen mánini bildiredi:","opts":["Ontologiya","Aksiologiya","Gnoseologiya","Epistemologiya"],"ans":2},
  {"q":"Arabsha «jámlengen», «birlesken» degen mánini ańlatadı:","opts":["Mámleket","Birlik","Jámiyet","Xalıq"],"ans":2},
  {"q":"Ózbekstan Respublikasınıń BMSh Korrupciyaġa qarsı Konvenciyasına qosılıwı haqqındaġı nızamı qashan qabıl etilgen?","opts":["2005-jıl 15-mart","2010-jıl 1-yanvar","2008-jıl 7-iyul","2003-jıl 31-oktyabr"],"ans":2},
  {"q":"Eń áyyemgi dáslepki dúnyaqaras forması:","opts":["Din","Filosofiya","Mitologiya","Ilim"],"ans":2},
  {"q":"Eń quramalı háreket forması:","opts":["Mexanikalıq","Biologiyalıq","Kimyaviy","Jámiyetlik"],"ans":3},
  {"q":"Sufizm táliymatınıń Oraylıq Aziyadaġı tariqatları:","opts":["Hanafiylik, Shafiylik, Malikiylik","Naqshbandiylik, Yassaviylik, Kubraviylik","Ismaiylik, Qadiyriylik, Suhraverdiylik","Muridizm, Salafizm, Vahabizm"],"ans":1},
]

# ===================== BOT LOGIKASI =====================

# Guruh holati: {chat_id: {scores, current_q, active, poll_id}}
group_data = {}
# Poll tracking: {poll_id: {chat_id, q_index, correct_ans}}
active_polls = {}

def get_group(chat_id):
    if chat_id not in group_data:
        group_data[chat_id] = {
            "scores": {},
            "current_q": 0,
            "active": False,
            "questions": [],
            "poll_message_id": None,
        }
    return group_data[chat_id]

async def start_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🧠 *Filosofiya Quiz Boti*\n\n"
        "Buyruqlar:\n"
        "▶️ /quiz — Yangi musobaqa boshlash\n"
        "⏭ /next — Keyingi savol\n"
        "📊 /score — Natijalarni ko'rish\n"
        "⏹ /stop — Musobaqani to'xtatish",
        parse_mode="Markdown"
    )

async def quiz_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    g = get_group(chat_id)

    if g["active"]:
        await update.message.reply_text("⚠️ Musobaqa allaqachon boshlangan! /next — keyingi savol, /stop — to'xtatish.")
        return

    # Savollarni aralashtir
    qs = QUESTIONS.copy()
    random.shuffle(qs)
    g["questions"] = qs[:50]  # 50 ta savol
    g["current_q"] = 0
    g["scores"] = {}
    g["active"] = True

    await update.message.reply_text(
        f"🏆 *Musobaqa boshlandi!*\n\n"
        f"📝 Jami: {len(g['questions'])} ta savol\n"
        f"⏱ Har savol uchun 30 soniya\n\n"
        f"Birinchi savol yuborilmoqda...",
        parse_mode="Markdown"
    )
    await send_question(update, ctx, chat_id)

async def send_question(update, ctx, chat_id):
    g = get_group(chat_id)
    if not g["active"] or g["current_q"] >= len(g["questions"]):
        await finish_quiz(ctx, chat_id)
        return

    q = g["questions"][g["current_q"]]
    q_num = g["current_q"] + 1
    total = len(g["questions"])

    msg = await ctx.bot.send_poll(
        chat_id=chat_id,
        question=f"❓ {q_num}/{total} — {q['q']}",
        options=q["opts"],
        type=Poll.QUIZ,
        correct_option_id=q["ans"],
        is_anonymous=False,
        open_period=30,
        explanation=f"✅ To'g'ri jawap: {q['opts'][q['ans']]}"
    )

    # Poll ni tracking qilamiz
    active_polls[msg.poll.id] = {
        "chat_id": chat_id,
        "q_index": g["current_q"],
        "correct_ans": q["ans"],
    }
    g["poll_message_id"] = msg.message_id

    # 32 soniyadan keyin keyingi savolga o'tamiz
    await asyncio.sleep(32)
    if g["active"] and g["current_q"] == q_num - 1:
        g["current_q"] += 1
        await send_question(update, ctx, chat_id)

async def next_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    g = get_group(chat_id)
    if not g["active"]:
        await update.message.reply_text("⚠️ Musobaqa boshlanmagan. /quiz — boshlash uchun.")
        return
    g["current_q"] += 1
    await send_question(update, ctx, chat_id)

async def poll_answer_handler(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    answer = update.poll_answer
    poll_id = answer.poll_id
    user = answer.user

    if poll_id not in active_polls:
        return

    poll_info = active_polls[poll_id]
    chat_id = poll_info["chat_id"]
    correct = poll_info["correct_ans"]
    g = get_group(chat_id)

    user_id = user.id
    name = user.first_name
    if user.last_name:
        name += f" {user.last_name}"

    if user_id not in g["scores"]:
        g["scores"][user_id] = {"name": name, "correct": 0, "wrong": 0}

    if answer.option_ids and answer.option_ids[0] == correct:
        g["scores"][user_id]["correct"] += 1
    else:
        g["scores"][user_id]["wrong"] += 1

async def score_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    g = get_group(chat_id)

    if not g["scores"]:
        await update.message.reply_text("📊 Hali hech kim javob bermagan.")
        return

    sorted_scores = sorted(
        g["scores"].values(),
        key=lambda x: x["correct"],
        reverse=True
    )

    medals = ["🥇", "🥈", "🥉"]
    text = "📊 *Joriy natijalar:*\n\n"
    for i, s in enumerate(sorted_scores):
        medal = medals[i] if i < 3 else f"{i+1}."
        text += f"{medal} {s['name']}: ✅ {s['correct']} | ❌ {s['wrong']}\n"

    q_done = g["current_q"]
    total = len(g["questions"]) if g["questions"] else 50
    text += f"\n📝 Savol: {q_done}/{total}"

    await update.message.reply_text(text, parse_mode="Markdown")

async def stop_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    g = get_group(chat_id)
    g["active"] = False
    await finish_quiz(ctx, chat_id, forced=True)

async def finish_quiz(ctx, chat_id, forced=False):
    g = get_group(chat_id)
    g["active"] = False

    if not g["scores"]:
        await ctx.bot.send_message(chat_id, "🏁 Musobaqa tugadi! Hech kim qatnashmadi.")
        return

    sorted_scores = sorted(
        g["scores"].values(),
        key=lambda x: x["correct"],
        reverse=True
    )

    medals = ["🥇", "🥈", "🥉"]
    text = "🏁 *Musobaqa yakunlandi!*\n\n"
    text += "🏆 *Yakuniy natijalar:*\n\n"
    for i, s in enumerate(sorted_scores):
        medal = medals[i] if i < 3 else f"{i+1}."
        total_ans = s['correct'] + s['wrong']
        pct = round(s['correct'] / total_ans * 100) if total_ans > 0 else 0
        text += f"{medal} {s['name']}: ✅ {s['correct']} to'g'ri ({pct}%)\n"

    if forced:
        text += "\n⏹ Musobaqa to'xtatildi."
    else:
        text += "\n\n🎉 Barcha savollar tugadi! Qayta boshlash uchun /quiz"

    await ctx.bot.send_message(chat_id, text, parse_mode="Markdown")

def main():
    if not TOKEN:
        print("❌ BOT_TOKEN topilmadi! .env faylini tekshiring.")
        return

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("quiz", quiz_cmd))
    app.add_handler(CommandHandler("next", next_cmd))
    app.add_handler(CommandHandler("score", score_cmd))
    app.add_handler(CommandHandler("stop", stop_cmd))
    app.add_handler(PollAnswerHandler(poll_answer_handler))

    print("✅ Bot ishga tushdi!")
    app.run_polling()

if __name__ == "__main__":
    main()
