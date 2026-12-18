"""FaFa 确定性词典（v2 规则引擎用）：概念 ↔ 9 种语言的词形。

* ``fa``   ：该概念对应的 FaFa v1 标准 token（可能是算符或义符/象符；可含空格表示多 token）
* ``pos``  ：词性：op / pron / n / v / adj / adv / aux
* ``forms``：语言 → 用 ``|`` 分隔的词形；**第一个**词形是译码时的输出词（display form）

词表是「受控核心词表」：覆盖官方 28 条样例与日常基础表达。词表之外的内容在规则引擎里
以 «原文» 原样保留，不臆造语义——这正是确定性翻译与模型翻译的边界。
"""
from __future__ import annotations

from typing import Dict, List, Tuple

LANGS: Tuple[str, ...] = ("zh", "en", "ja", "ko", "fr", "de", "es", "ru", "ar")

# (fa, pos, forms)
ENTRIES: List[Tuple[str, str, Dict[str, str]]] = [
    # ================= 算符层 =================
    ("¬", "op", {
        "zh": "不|没|未|无|勿|别", "en": "not|no|never",
        "ja": "ない|ません|ではない|じゃない", "ko": "않다|안|없다|아니다",
        "fr": "ne pas|pas|non|jamais", "de": "nicht|kein|nie",
        "es": "no|nunca", "ru": "не|нет", "ar": "لا|ليس|لم",
    }),
    ("∧", "op", {
        "zh": "和|与|及|跟|并且|而且", "en": "and", "ja": "と|や|そして",
        "ko": "그리고|와|과", "fr": "et", "de": "und", "es": "y",
        "ru": "и", "ar": "و",
    }),
    ("∨", "op", {
        "zh": "或|或者|还是", "en": "or", "ja": "か|または", "ko": "또는|아니면",
        "fr": "ou", "de": "oder", "es": "o", "ru": "или", "ar": "أو",
    }),
    ("@", "op", {
        "zh": "在|于", "en": "at|in|on", "ja": "に|で", "ko": "에|에서",
        "fr": "à|dans|sur", "de": "in|an|auf|bei", "es": "en|sobre",
        "ru": "в|на", "ar": "في|على",
    }),
    (":", "op", {
        "zh": "的|之", "en": "of", "ja": "の", "ko": "의",
        "fr": "de|du", "es": "de",
    }),
    ("∵", "op", {
        "zh": "因为|由于", "en": "because|since", "ja": "から|ので",
        "ko": "때문에", "fr": "parce que|car", "de": "weil|denn",
        "es": "porque", "ru": "потому что", "ar": "لأن|بسبب",
    }),
    ("∴", "op", {
        "zh": "所以|因此|于是", "en": "so|therefore|thus|hence",
        "ja": "だから|それで|ゆえに", "ko": "그래서|따라서", "fr": "donc",
        "de": "also|deshalb|daher", "es": "por eso|entonces",
        "ru": "поэтому", "ar": "لذلك",
    }),
    ("若", "op", {
        "zh": "如果|若|要是|假如", "en": "if", "ja": "もし|なら|たら",
        "ko": "만약|면", "fr": "si", "de": "wenn|falls", "es": "si",
        "ru": "если", "ar": "إذا|لو",
    }),
    ("虽", "op", {
        "zh": "虽然|虽", "en": "although|though", "ja": "けど|けれど",
        "ko": "비록|지만", "fr": "bien que|quoique", "de": "obwohl",
        "es": "aunque", "ru": "хотя", "ar": "مع أن",
    }),
    ("|", "op", {
        "zh": "但是|但|可是|不过", "en": "but|however", "ja": "しかし|でも",
        "ko": "하지만|그러나", "fr": "mais", "de": "aber", "es": "pero",
        "ru": "но", "ar": "لكن",
    }),
    ("请", "op", {
        "zh": "请", "en": "please", "ja": "ください|お願いします",
        "ko": "주세요|부탁합니다", "fr": "s'il vous plaît|s'il te plaît",
        "de": "bitte", "es": "por favor", "ru": "пожалуйста",
        "ar": "من فضلك|رجاء",
    }),
    ("亦", "op", {
        "zh": "也|亦", "en": "also|too", "ja": "も", "ko": "도",
        "fr": "aussi", "de": "auch", "es": "también", "ru": "тоже", "ar": "أيضا",
    }),
    ("=", "op", {
        "zh": "是", "en": "is|am|are|was|were", "ja": "です|である",
        "ko": "이다", "fr": "est", "de": "ist", "es": "es",
    }),

    # ================= 代词 =================
    ("吾", "pron", {
        "zh": "我|吾", "en": "i", "ja": "私|わたし|僕", "ko": "나|저",
        "fr": "je", "de": "ich", "es": "yo", "ru": "я", "ar": "أنا",
    }),
    ("汝", "pron", {
        "zh": "你|您|汝", "en": "you", "ja": "あなた|君", "ko": "너|당신",
        "fr": "tu|vous|te|toi", "de": "du|sie|dich|dir",
        "es": "tú|usted|te|ti", "ru": "ты|вы|тебя|вас", "ar": "أنت|إياك|ك",
    }),
    ("彼", "pron", {
        "zh": "他|她|它", "en": "he|she|it", "ja": "彼|彼女|それ",
        "ko": "그|그녀|그것", "fr": "il|elle", "de": "er|sie|es",
        "es": "él|ella", "ru": "он|она", "ar": "هو|هي",
    }),
    ("吾等", "pron", {
        "zh": "我们|咱们|吾等", "en": "we|us", "ja": "私たち|我々",
        "ko": "우리|저희", "fr": "nous", "de": "wir", "es": "nosotros",
        "ru": "мы", "ar": "نحن",
    }),
    ("汝等", "pron", {
        "zh": "你们", "en": "you all|you", "ja": "あなたたち", "ko": "너희|여러분",
        "fr": "vous", "de": "ihr", "es": "ustedes", "ru": "вы", "ar": "أنتم",
    }),
    ("彼等", "pron", {
        "zh": "他们|她们", "en": "they|them", "ja": "彼ら", "ko": "그들",
        "fr": "ils|elles", "de": "sie", "es": "ellos", "ru": "они", "ar": "هم",
    }),
    ("此", "pron", {
        "zh": "这|这个", "en": "this", "ja": "これ|この", "ko": "이것",
        "fr": "ceci", "de": "dies", "es": "esto", "ru": "это", "ar": "هذا",
    }),
    ("那", "pron", {
        "zh": "那|那个", "en": "that", "ja": "それ|その", "ko": "그것",
        "fr": "cela", "de": "das", "es": "eso", "ru": "то", "ar": "ذلك",
    }),
    ("何", "pron", {
        "zh": "什么", "en": "what", "ja": "何|なに", "ko": "무엇|뭐",
        "fr": "quoi", "de": "was", "es": "qué", "ru": "что", "ar": "ماذا",
    }),
    ("谁", "pron", {
        "zh": "谁", "en": "who", "ja": "誰|だれ", "ko": "누구",
        "fr": "qui", "de": "wer", "es": "quién", "ru": "кто", "ar": "من",
    }),
    ("哪", "pron", {
        "zh": "哪|哪里|哪儿", "en": "where", "ja": "どこ", "ko": "어디",
        "fr": "où", "de": "wo", "es": "dónde", "ru": "где", "ar": "أين",
    }),
    ("为何", "pron", {
        "zh": "为什么", "en": "why", "ja": "なぜ|どうして", "ko": "왜",
        "fr": "pourquoi", "de": "warum", "es": "por qué", "ru": "почему", "ar": "لماذا",
    }),
    ("怎", "pron", {
        "zh": "怎么|怎样|如何", "en": "how", "ja": "どう|どうやって",
        "ko": "어떻게", "fr": "comment", "de": "wie", "es": "cómo", "ru": "как", "ar": "كيف",
    }),
    ("多少", "pron", {
        "zh": "多少|几", "en": "how many|how much", "ja": "いくつ|いくら",
        "ko": "얼마", "fr": "combien", "de": "wie viel", "es": "cuánto",
        "ru": "сколько", "ar": "كم",
    }),

    # ================= 时间 / 数量 =================
    ("今", "n", {
        "zh": "今天|今日", "en": "today", "ja": "今日", "ko": "오늘",
        "fr": "aujourd'hui", "de": "heute", "es": "hoy", "ru": "сегодня", "ar": "اليوم",
    }),
    ("明", "n", {
        "zh": "明天|明日", "en": "tomorrow", "ja": "明日", "ko": "내일",
        "fr": "demain", "de": "morgen", "es": "mañana", "ru": "завтра", "ar": "غدا",
    }),
    ("昨", "n", {
        "zh": "昨天|昨日", "en": "yesterday", "ja": "昨日", "ko": "어제",
        "fr": "hier", "de": "gestern", "es": "ayer", "ru": "вчера", "ar": "أمس",
    }),
    ("来周", "n", {
        "zh": "下周|下星期|下礼拜", "en": "next week", "ja": "来週", "ko": "다음 주",
        "fr": "semaine prochaine", "de": "nächste Woche", "es": "próxima semana",
        "ru": "следующая неделя", "ar": "الأسبوع القادم",
    }),
    ("上周", "n", {
        "zh": "上周|上星期|上礼拜", "en": "last week", "ja": "先週", "ko": "지난 주",
        "fr": "semaine dernière", "de": "letzte Woche", "es": "semana pasada",
        "ru": "прошлая неделя", "ar": "الأسبوع الماضي",
    }),
    ("至", "prep", {
        "zh": "到|至|直到", "en": "to|until|till|by", "ja": "まで", "ko": "까지",
        "fr": "jusqu'à", "de": "bis", "es": "hasta", "ru": "до", "ar": "حتى",
    }),
    ("周", "n", {
        "zh": "周|星期|礼拜", "en": "week", "ja": "週|曜日", "ko": "주",
        "fr": "semaine", "de": "Woche", "es": "semana", "ru": "неделя", "ar": "أسبوع",
    }),
    ("月", "n", {
        "zh": "月|月份", "en": "month", "ja": "月", "ko": "달",
        "fr": "mois", "de": "Monat", "es": "mes", "ru": "месяц", "ar": "شهر",
    }),
    ("年", "n", {
        "zh": "年", "en": "year", "ja": "年", "ko": "해|년",
        "fr": "an|année", "de": "Jahr", "es": "año", "ru": "год", "ar": "سنة",
    }),
    ("时", "n", {
        "zh": "小时|时", "en": "hour", "ja": "時間|時", "ko": "시간",
        "fr": "heure", "de": "Stunde", "es": "hora", "ru": "час", "ar": "ساعة",
    }),
    ("分", "n", {
        "zh": "分钟|分", "en": "minute", "ja": "分", "ko": "분",
        "fr": "minute", "de": "Minute", "es": "minuto", "ru": "минута", "ar": "دقيقة",
    }),
    ("前", "n", {
        "zh": "前|之前|以前", "en": "before|ago", "ja": "前|までに", "ko": "전",
        "fr": "avant", "de": "vor", "es": "antes", "ru": "до|назад", "ar": "قبل",
    }),
    ("后", "n", {
        "zh": "后|之后|以后", "en": "after|later", "ja": "後|あと", "ko": "후",
        "fr": "après", "de": "nach", "es": "después", "ru": "после|через", "ar": "بعد",
    }),
    ("天", "n", {
        "zh": "天空|天", "en": "sky", "ja": "空", "ko": "하늘",
        "fr": "ciel", "de": "Himmel", "es": "cielo", "ru": "небо", "ar": "سماء",
    }),

    # ================= 名词 =================
    ("🐱", "n", {
        "zh": "猫|猫咪", "en": "cat", "ja": "猫|ねこ", "ko": "고양이",
        "fr": "chat", "de": "Katze", "es": "gato", "ru": "кот|кошка", "ar": "قطة",
    }),
    ("🐶", "n", {
        "zh": "狗|犬", "en": "dog", "ja": "犬|いぬ", "ko": "개",
        "fr": "chien", "de": "Hund", "es": "perro", "ru": "собака", "ar": "كلب",
    }),
    ("🦊", "n", {
        "zh": "狐狸|狐", "en": "fox", "ja": "狐|きつね", "ko": "여우",
        "fr": "renard", "de": "Fuchs", "es": "zorro", "ru": "лиса", "ar": "ثعلب",
    }),
    ("🐦", "n", {
        "zh": "鸟", "en": "bird", "ja": "鳥|とり", "ko": "새",
        "fr": "oiseau", "de": "Vogel", "es": "pájaro", "ru": "птица", "ar": "طائر",
    }),
    ("🪱", "n", {
        "zh": "虫|虫子|蠕虫", "en": "worm", "ja": "虫|みみず", "ko": "벌레|지렁이",
        "fr": "ver", "de": "Wurm", "es": "gusano", "ru": "червяк", "ar": "دودة",
    }),
    ("🚇", "n", {
        "zh": "地铁|地铁站", "en": "subway|metro|subway station",
        "ja": "地下鉄", "ko": "지하철|지하철역", "fr": "métro", "de": "U-Bahn",
        "es": "metro", "ru": "метро", "ar": "مترو",
    }),
    ("💡", "n", {
        "zh": "灯|灯光|电灯", "en": "light|lights|lamp", "ja": "電気|ライト",
        "ko": "불|조명", "fr": "lumière|lampe", "de": "Licht", "es": "luz",
        "ru": "свет|лампа", "ar": "ضوء|مصباح",
    }),
    ("📱", "n", {
        "zh": "手机", "en": "phone|smartphone|cellphone",
        "ja": "スマホ|携帯", "ko": "휴대폰|스마트폰", "fr": "téléphone",
        "de": "Handy", "es": "móvil|teléfono", "ru": "телефон", "ar": "هاتف",
    }),
    ("☕", "n", {
        "zh": "咖啡", "en": "coffee", "ja": "コーヒー", "ko": "커피",
        "fr": "café", "de": "Kaffee", "es": "café", "ru": "кофе", "ar": "قهوة",
    }),
    ("🌍", "n", {
        "zh": "世界|地球", "en": "world|earth", "ja": "世界", "ko": "세상|세계",
        "fr": "monde", "de": "Welt", "es": "mundo", "ru": "мир", "ar": "العالم",
    }),
    ("🍎", "n", {
        "zh": "苹果", "en": "apple", "ja": "りんご", "ko": "사과",
        "fr": "pomme", "de": "Apfel", "es": "manzana", "ru": "яблоко", "ar": "تفاحة",
    }),
    ("🍌", "n", {
        "zh": "香蕉", "en": "banana", "ja": "バナナ", "ko": "바나나",
        "fr": "banane", "de": "Banane", "es": "plátano", "ru": "банан", "ar": "موزة",
    }),
    ("垫", "n", {
        "zh": "垫子|垫", "en": "mat", "ja": "マット|敷物", "ko": "매트",
        "fr": "tapis", "de": "Matte", "es": "alfombra", "ru": "коврик", "ar": "بساط",
    }),
    ("雨", "n", {
        "zh": "雨|下雨", "en": "rain", "ja": "雨", "ko": "비",
        "fr": "pluie", "de": "Regen", "es": "lluvia", "ru": "дождь", "ar": "مطر",
    }),
    ("会", "n", {
        "zh": "会议|会", "en": "meeting", "ja": "会議", "ko": "회의",
        "fr": "réunion", "de": "Treffen", "es": "reunión", "ru": "встреча", "ar": "اجتماع",
    }),
    ("会议室", "n", {
        "zh": "会议室", "en": "meeting room|conference room", "ja": "会議室",
        "ko": "회의실", "fr": "salle de réunion", "de": "Konferenzraum",
        "es": "sala de reuniones", "ru": "переговорная", "ar": "قاعة الاجتماعات",
    }),
    ("报告", "n", {
        "zh": "报告|报告书", "en": "report", "ja": "報告書", "ko": "보고서",
        "fr": "rapport", "de": "Bericht", "es": "informe", "ru": "отчёт", "ar": "تقرير",
    }),
    ("项目", "n", {
        "zh": "项目", "en": "project", "ja": "プロジェクト", "ko": "프로젝트",
        "fr": "projet", "de": "Projekt", "es": "proyecto", "ru": "проект", "ar": "مشروع",
    }),
    ("进度", "n", {
        "zh": "进度", "en": "progress", "ja": "進捗", "ko": "진행",
        "fr": "avancement", "de": "Fortschritt", "es": "avance", "ru": "прогресс", "ar": "تقدم",
    }),
    ("模型", "n", {
        "zh": "模型", "en": "model", "ja": "モデル", "ko": "모델",
        "fr": "modèle", "de": "Modell", "es": "modelo", "ru": "модель", "ar": "نموذج",
    }),
    ("语", "n", {
        "zh": "语言|语", "en": "language", "ja": "言語", "ko": "언어",
        "fr": "langue", "de": "Sprache", "es": "idioma", "ru": "язык", "ar": "لغة",
    }),
    ("价", "n", {
        "zh": "价格|价钱|价", "en": "price", "ja": "価格", "ko": "가격",
        "fr": "prix", "de": "Preis", "es": "precio", "ru": "цена", "ar": "سعر",
    }),
    ("股市", "n", {
        "zh": "股市|股票市场", "en": "stock market", "ja": "株式市場",
        "ko": "주식 시장", "fr": "bourse", "de": "Börse", "es": "bolsa",
        "ru": "рынок акций", "ar": "سوق الأسهم",
    }),
    ("电", "n", {
        "zh": "电|电量|电池", "en": "battery|electricity", "ja": "電池|電気",
        "ko": "배터리|전기", "fr": "batterie", "de": "Akku", "es": "batería",
        "ru": "батарея", "ar": "بطارية",
    }),
    ("机", "n", {
        "zh": "机器|机", "en": "machine", "ja": "機械", "ko": "기계",
        "fr": "machine", "de": "Maschine", "es": "máquina", "ru": "машина", "ar": "آلة",
    }),
    ("人", "n", {
        "zh": "人", "en": "person|people", "ja": "人", "ko": "사람",
        "fr": "personne", "de": "Person", "es": "persona", "ru": "человек", "ar": "شخص",
    }),
    ("事", "n", {
        "zh": "事|事情", "en": "thing|matter", "ja": "事", "ko": "일",
        "fr": "chose", "de": "Sache", "es": "cosa", "ru": "дело", "ar": "شيء",
    }),
    ("书", "n", {
        "zh": "书|书本", "en": "book", "ja": "本|書籍", "ko": "책",
        "fr": "livre", "de": "Buch", "es": "libro", "ru": "книга", "ar": "كتاب",
    }),
    ("家", "n", {
        "zh": "家|家里", "en": "home|house", "ja": "家|うち", "ko": "집",
        "fr": "maison", "de": "Haus", "es": "casa", "ru": "дом", "ar": "منزل",
    }),
    ("车", "n", {
        "zh": "车|汽车", "en": "car", "ja": "車", "ko": "차",
        "fr": "voiture", "de": "Auto", "es": "coche", "ru": "машина", "ar": "سيارة",
    }),
    ("钱", "n", {
        "zh": "钱", "en": "money", "ja": "お金", "ko": "돈",
        "fr": "argent", "de": "Geld", "es": "dinero", "ru": "деньги", "ar": "مال",
    }),
    ("知", "n", {
        "zh": "知识|知", "en": "knowledge", "ja": "知識", "ko": "지식",
        "fr": "savoir", "de": "Wissen", "es": "conocimiento", "ru": "знание", "ar": "معرفة",
    }),
    ("力", "n", {
        "zh": "力量|力", "en": "power|strength", "ja": "力", "ko": "힘",
        "fr": "force", "de": "Macht", "es": "poder", "ru": "сила", "ar": "قوة",
    }),
    ("苦", "n", {
        "zh": "苦|痛苦|辛苦", "en": "pain|hardship", "ja": "苦痛|苦労", "ko": "고통",
        "fr": "peine|douleur", "de": "Schmerz|Mühe", "es": "dolor|esfuerzo",
        "ru": "боль|труд", "ar": "ألم|تعب",
    }),
    ("视频", "n", {
        "zh": "视频", "en": "video", "ja": "動画", "ko": "영상",
        "fr": "vidéo", "de": "Video", "es": "vídeo", "ru": "видео", "ar": "فيديو",
    }),
    ("文本", "n", {
        "zh": "文本|文字", "en": "text", "ja": "テキスト|文章", "ko": "텍스트|글",
        "fr": "texte", "de": "Text", "es": "texto", "ru": "текст", "ar": "نص",
    }),

    # ================= 动词 =================
    ("爱", "v", {
        "zh": "爱|喜欢", "en": "love|like|loves|loved",
        "ja": "愛する|愛している|好き|愛してる|好きだ",
        "ko": "사랑하다|사랑해|사랑합니다|사랑해요",
        "fr": "aimer|aime|aimes|aimons|aimez|aiment",
        "de": "lieben|liebe|liebst|liebt",
        "es": "amar|amo|amas|ama|amamos|aman|querer|quiero|quieres|quiere",
        "ru": "любить|люблю|любишь|любит|любим|любите|любят",
        "ar": "يحب|أحب|أحبك|تحب|يحبك",
    }),
    ("知", "v", {
        "zh": "知道|晓得|懂", "en": "know", "ja": "知る|分かる", "ko": "알다",
        "fr": "savoir", "de": "wissen", "es": "saber", "ru": "знать", "ar": "يعرف",
    }),
    ("思", "v", {
        "zh": "想|思考|认为|觉得", "en": "think", "ja": "思う|考える", "ko": "생각하다",
        "fr": "penser", "de": "denken", "es": "pensar", "ru": "думать", "ar": "يعتقد",
    }),
    ("言", "v", {
        "zh": "说|讲|说道", "en": "say|tell", "ja": "言う", "ko": "말하다",
        "fr": "dire", "de": "sagen", "es": "decir", "ru": "говорить", "ar": "يقول",
    }),
    ("问", "v", {
        "zh": "问|询问|请问", "en": "ask", "ja": "聞く|尋ねる", "ko": "묻다",
        "fr": "demander", "de": "fragen", "es": "preguntar", "ru": "спрашивать", "ar": "يسأل",
    }),
    ("往", "v", {
        "zh": "去|前往", "en": "go", "ja": "行く", "ko": "가다",
        "fr": "aller", "de": "gehen", "es": "ir", "ru": "идти|ехать", "ar": "يذهب",
    }),
    ("来", "v", {
        "zh": "来", "en": "come", "ja": "来る", "ko": "오다",
        "fr": "venir", "de": "kommen", "es": "venir", "ru": "приходить", "ar": "يأتي",
    }),
    ("食", "v", {
        "zh": "吃", "en": "eat", "ja": "食べる", "ko": "먹다",
        "fr": "manger", "de": "essen", "es": "comer", "ru": "есть", "ar": "يأكل",
    }),
    ("饮", "v", {
        "zh": "喝", "en": "drink", "ja": "飲む", "ko": "마시다",
        "fr": "boire", "de": "trinken", "es": "beber", "ru": "пить", "ar": "يشرب",
    }),
    ("观", "v", {
        "zh": "看|见|看见", "en": "see|look|watch", "ja": "見る|見える", "ko": "보다",
        "fr": "voir|regarder", "de": "sehen", "es": "ver", "ru": "видеть", "ar": "يرى",
    }),
    ("予", "v", {
        "zh": "给", "en": "give", "ja": "あげる|与える", "ko": "주다",
        "fr": "donner", "de": "geben", "es": "dar", "ru": "давать", "ar": "يعطي",
    }),
    ("发", "v", {
        "zh": "发|发送|寄|发布", "en": "send|release|publish", "ja": "送る|発表する",
        "ko": "보내다|발표하다", "fr": "envoyer|publier", "de": "senden|veröffentlichen",
        "es": "enviar|publicar", "ru": "посылать|выпускать", "ar": "يرسل|ينشر",
    }),
    ("购", "v", {
        "zh": "买|购买", "en": "buy", "ja": "買う", "ko": "사다",
        "fr": "acheter", "de": "kaufen", "es": "comprar", "ru": "покупать", "ar": "يشتري",
    }),
    ("卖", "v", {
        "zh": "卖", "en": "sell", "ja": "売る", "ko": "팔다",
        "fr": "vendre", "de": "verkaufen", "es": "vender", "ru": "продавать", "ar": "يبيع",
    }),
    ("议", "v", {
        "zh": "讨论|商量|商议", "en": "discuss", "ja": "議論する|話し合う",
        "ko": "논의하다|토론하다", "fr": "discuter", "de": "diskutieren|besprechen",
        "es": "discutir", "ru": "обсуждать", "ar": "يناقش",
    }),
    ("谢", "v", {
        "zh": "谢谢|感谢|谢", "en": "thank|thanks", "ja": "ありがとう|感謝する",
        "ko": "고맙다|감사하다", "fr": "merci|remercier", "de": "danke|danken",
        "es": "gracias|agradecer", "ru": "спасибо|благодарить", "ar": "شكرا|يشكر",
    }),
    ("关", "v", {
        "zh": "关|关闭|关掉", "en": "close|turn off", "ja": "消す|閉める",
        "ko": "끄다|닫다", "fr": "éteindre|fermer", "de": "ausschalten|schließen",
        "es": "apagar|cerrar", "ru": "выключать|закрывать", "ar": "يطفئ|يغلق",
    }),
    ("开", "v", {
        "zh": "开|打开|开启", "en": "open|turn on", "ja": "開ける|つける",
        "ko": "열다|켜다", "fr": "ouvrir|allumer", "de": "öffnen|einschalten",
        "es": "abrir|encender", "ru": "открывать|включать", "ar": "يفتح",
    }),
    ("延", "v", {
        "zh": "推迟|延期", "en": "postpone|delay", "ja": "延期する", "ko": "연기하다",
        "fr": "reporter", "de": "verschieben", "es": "aplazar", "ru": "переносить", "ar": "يؤجل",
    }),
    ("改", "v", {
        "zh": "改变|改|变化", "en": "change", "ja": "変える|変わる", "ko": "바꾸다|변하다",
        "fr": "changer", "de": "ändern", "es": "cambiar", "ru": "менять", "ar": "يغير",
    }),
    ("跃", "v", {
        "zh": "跳|跃|跳跃", "en": "jump", "ja": "跳ぶ", "ko": "뛰다|뛰어넘다",
        "fr": "sauter", "de": "springen", "es": "saltar", "ru": "прыгать", "ar": "يقفز",
    }),
    ("得", "v", {
        "zh": "得到|获得|得", "en": "get|obtain|gain", "ja": "得る|手に入れる",
        "ko": "얻다", "fr": "obtenir", "de": "bekommen", "es": "obtener",
        "ru": "получать", "ar": "يحصل",
    }),
    ("有", "v", {
        "zh": "有|拥有", "en": "have|has", "ja": "ある|持つ", "ko": "있다|가지다",
        "fr": "avoir", "de": "haben", "es": "tener", "ru": "иметь", "ar": "يملك",
    }),
    ("回", "v", {
        "zh": "回|返回", "en": "return|come back|go back", "ja": "戻る", "ko": "돌아가다|돌아오다",
        "fr": "revenir|retourner", "de": "zurückkehren", "es": "volver",
        "ru": "возвращаться", "ar": "يعود",
    }),
    ("回电", "v", {
        "zh": "回电|回电话", "en": "call back", "ja": "折り返し電話する",
        "ko": "다시 전화하다", "fr": "rappeler", "de": "zurückrufen",
        "es": "devolver la llamada", "ru": "перезвонить", "ar": "يعاود الاتصال",
    }),
    ("助", "v", {
        "zh": "帮助|帮", "en": "help", "ja": "手伝う|助ける", "ko": "돕다",
        "fr": "aider", "de": "helfen", "es": "ayudar", "ru": "помогать", "ar": "يساعد",
    }),
    ("试", "v", {
        "zh": "试|尝试", "en": "try", "ja": "試す", "ko": "시도하다",
        "fr": "essayer", "de": "versuchen", "es": "intentar", "ru": "пробовать", "ar": "يحاول",
    }),
    ("读", "v", {
        "zh": "读|阅读", "en": "read", "ja": "読む", "ko": "읽다",
        "fr": "lire", "de": "lesen", "es": "leer", "ru": "читать", "ar": "يقرأ",
    }),
    ("写", "v", {
        "zh": "写", "en": "write", "ja": "書く", "ko": "쓰다",
        "fr": "écrire", "de": "schreiben", "es": "escribir", "ru": "писать", "ar": "يكتب",
    }),
    ("学", "v", {
        "zh": "学习|学", "en": "learn|study", "ja": "学ぶ|勉強する", "ko": "배우다|공부하다",
        "fr": "apprendre|étudier", "de": "lernen|studieren", "es": "aprender|estudiar",
        "ru": "учиться|изучать", "ar": "يتعلم|يدرس",
    }),
    ("教", "v", {
        "zh": "教|教导", "en": "teach", "ja": "教える", "ko": "가르치다",
        "fr": "enseigner", "de": "lehren|unterrichten", "es": "enseñar",
        "ru": "преподавать|учить", "ar": "يعلم",
    }),
    ("等", "v", {
        "zh": "等|等待", "en": "wait", "ja": "待つ", "ko": "기다리다",
        "fr": "attendre", "de": "warten", "es": "esperar", "ru": "ждать", "ar": "ينتظر",
    }),
    ("找", "v", {
        "zh": "找|寻找", "en": "find|look for", "ja": "探す|見つける", "ko": "찾다",
        "fr": "chercher|trouver", "de": "suchen|finden", "es": "buscar|encontrar",
        "ru": "искать|находить", "ar": "يبحث|يجد",
    }),
    ("作", "v", {
        "zh": "做|作|工作", "en": "do|make|work", "ja": "する|作る|働く",
        "ko": "하다|만들다|일하다", "fr": "faire|travailler", "de": "machen|arbeiten",
        "es": "hacer|trabajar", "ru": "делать|работать", "ar": "يفعل|يعمل",
    }),
    ("变", "v", {
        "zh": "变化|变|变成", "en": "become|change", "ja": "なる|変わる", "ko": "되다|변하다",
        "fr": "devenir|changer", "de": "werden|ändern", "es": "volverse|cambiar",
        "ru": "становиться", "ar": "يصبح",
    }),
    ("解", "v", {
        "zh": "理解|解|明白", "en": "understand", "ja": "理解する|解く", "ko": "이해하다",
        "fr": "comprendre", "de": "verstehen", "es": "entender|comprender",
        "ru": "понимать", "ar": "يفهم",
    }),

    # ================= 形容词 / 副词 =================
    ("快", "adj", {
        "zh": "快|快速|敏捷", "en": "quick|fast", "ja": "速い|早い", "ko": "빠르다",
        "fr": "rapide", "de": "schnell", "es": "rápido", "ru": "быстрый", "ar": "سريع",
    }),
    ("懒", "adj", {
        "zh": "懒|懒惰", "en": "lazy", "ja": "怠け者|怠惰", "ko": "게으르다",
        "fr": "paresseux", "de": "faul", "es": "perezoso", "ru": "ленивый", "ar": "كسول",
    }),
    ("棕", "adj", {
        "zh": "棕色|棕|褐色", "en": "brown", "ja": "茶色", "ko": "갈색",
        "fr": "brun", "de": "braun", "es": "marrón", "ru": "коричневый", "ar": "بني",
    }),
    ("早", "adj", {
        "zh": "早|早起的|提早", "en": "early", "ja": "早い|早起き", "ko": "이른|일찍",
        "fr": "tôt|matinal", "de": "früh", "es": "temprano", "ru": "ранний", "ar": "مبكر",
    }),
    ("熟", "adj", {
        "zh": "熟|熟练", "en": "skilled|practiced", "ja": "熟練|慣れた", "ko": "능숙하다",
        "fr": "habile", "de": "geübt", "es": "hábil", "ru": "умелый", "ar": "ماهر",
    }),
    ("易", "adj", {
        "zh": "容易|易|简单", "en": "easy", "ja": "易しい|簡単", "ko": "쉽다",
        "fr": "facile", "de": "einfach", "es": "fácil", "ru": "простой", "ar": "سهل",
    }),
    ("难", "adj", {
        "zh": "难|困难", "en": "difficult|hard", "ja": "難しい|困難", "ko": "어렵다",
        "fr": "difficile", "de": "schwierig", "es": "difícil", "ru": "трудный", "ar": "صعب",
    }),
    ("新", "adj", {
        "zh": "新|新的", "en": "new", "ja": "新しい", "ko": "새롭다|새",
        "fr": "nouveau", "de": "neu", "es": "nuevo", "ru": "новый", "ar": "جديد",
    }),
    ("旧", "adj", {
        "zh": "旧|旧的|老", "en": "old", "ja": "古い", "ko": "오래되다|낡다",
        "fr": "ancien", "de": "alt", "es": "viejo", "ru": "старый", "ar": "قديم",
    }),
    ("好", "adj", {
        "zh": "好|好的|不错", "en": "good", "ja": "良い|いい", "ko": "좋다",
        "fr": "bon", "de": "gut", "es": "bueno", "ru": "хороший", "ar": "جيد",
    }),
    ("坏", "adj", {
        "zh": "坏|坏的", "en": "bad", "ja": "悪い", "ko": "나쁘다",
        "fr": "mauvais", "de": "schlecht", "es": "malo", "ru": "плохой", "ar": "سيئ",
    }),
    ("大", "adj", {
        "zh": "大|大的", "en": "big|large", "ja": "大きい", "ko": "크다",
        "fr": "grand", "de": "groß", "es": "grande", "ru": "большой", "ar": "كبير",
    }),
    ("小", "adj", {
        "zh": "小|小的", "en": "small|little", "ja": "小さい", "ko": "작다",
        "fr": "petit", "de": "klein", "es": "pequeño", "ru": "маленький", "ar": "صغير",
    }),
    ("多", "adj", {
        "zh": "多|很多|许多", "en": "many|much", "ja": "多い|たくさん", "ko": "많다",
        "fr": "beaucoup", "de": "viel", "es": "mucho", "ru": "много", "ar": "كثير",
    }),
    ("少", "adj", {
        "zh": "少|很少", "en": "few|little", "ja": "少ない", "ko": "적다",
        "fr": "peu", "de": "wenig", "es": "poco", "ru": "мало", "ar": "قليل",
    }),
    ("高", "adj", {
        "zh": "高|高的", "en": "tall|high", "ja": "高い", "ko": "높다",
        "fr": "haut", "de": "hoch", "es": "alto", "ru": "высокий", "ar": "عال",
    }),
    ("低", "adj", {
        "zh": "低|矮|低的", "en": "low", "ja": "低い", "ko": "낮다",
        "fr": "bas", "de": "niedrig", "es": "bajo", "ru": "низкий", "ar": "منخفض",
    }),
    ("贵", "adj", {
        "zh": "贵|昂贵", "en": "expensive", "ja": "高い|高価", "ko": "비싸다",
        "fr": "cher", "de": "teuer", "es": "caro", "ru": "дорогой", "ar": "غال",
    }),
    ("便宜", "adj", {
        "zh": "便宜|廉价", "en": "cheap", "ja": "安い", "ko": "싸다",
        "fr": "bon marché", "de": "billig", "es": "barato", "ru": "дешёвый", "ar": "رخيص",
    }),
    ("美", "adj", {
        "zh": "美|美丽|漂亮", "en": "beautiful", "ja": "美しい", "ko": "아름답다",
        "fr": "beau", "de": "schön", "es": "hermoso", "ru": "красивый", "ar": "جميل",
    }),
    ("冷", "adj", {
        "zh": "冷|寒冷", "en": "cold", "ja": "寒い|冷たい", "ko": "춥다|차갑다",
        "fr": "froid", "de": "kalt", "es": "frío", "ru": "холодный", "ar": "بارد",
    }),
    ("热", "adj", {
        "zh": "热|炎热", "en": "hot", "ja": "暑い|熱い", "ko": "덥다|뜨겁다",
        "fr": "chaud", "de": "heiß", "es": "caliente", "ru": "горячий", "ar": "حار",
    }),
    ("近", "adj", {
        "zh": "近|最近", "en": "near|nearest|close", "ja": "近い|一番近い", "ko": "가깝다",
        "fr": "proche", "de": "nah", "es": "cercano", "ru": "близкий", "ar": "قريب",
    }),
    ("远", "adj", {
        "zh": "远|遥远", "en": "far", "ja": "遠い", "ko": "멀다",
        "fr": "loin", "de": "weit", "es": "lejos", "ru": "далеко", "ar": "بعيد",
    }),
    ("蓝", "adj", {
        "zh": "蓝|蓝色", "en": "blue", "ja": "青い|青", "ko": "파랗다|파란",
        "fr": "bleu", "de": "blau", "es": "azul", "ru": "синий", "ar": "أزرق",
    }),
    ("红", "adj", {
        "zh": "红|红色", "en": "red", "ja": "赤い|赤", "ko": "빨갛다|빨간",
        "fr": "rouge", "de": "rot", "es": "rojo", "ru": "красный", "ar": "أحمر",
    }),
    ("真", "adj", {
        "zh": "真|真的", "en": "true|real", "ja": "本当", "ko": "진짜",
        "fr": "vrai", "de": "wahr", "es": "verdadero", "ru": "настоящий", "ar": "حقيقي",
    }),
    ("强", "adj", {
        "zh": "强|强大|强壮", "en": "strong", "ja": "強い", "ko": "강하다",
        "fr": "fort", "de": "stark", "es": "fuerte", "ru": "сильный", "ar": "قوي",
    }),
    ("最", "adv", {
        "zh": "最", "en": "most", "ja": "一番|最も", "ko": "가장|제일",
        "fr": "le plus", "de": "am meisten", "es": "más", "ru": "самый", "ar": "الأكثر",
    }),
    ("很", "adv", {
        "zh": "很|非常|甚", "en": "very|quite", "ja": "とても|非常に", "ko": "매우|아주",
        "fr": "très", "de": "sehr", "es": "muy", "ru": "очень", "ar": "جدا",
    }),
    ("更", "adv", {
        "zh": "更|更加", "en": "more|even more", "ja": "もっと|より", "ko": "더",
        "fr": "plus", "de": "mehr", "es": "más", "ru": "более", "ar": "أكثر",
    }),
    ("太", "adv", {
        "zh": "太|过于", "en": "too", "ja": "すぎる|あまりに", "ko": "너무",
        "fr": "trop", "de": "zu", "es": "demasiado", "ru": "слишком", "ar": "جدا",
    }),
    ("已", "adv", {
        "zh": "已经|已", "en": "already", "ja": "もう|既に", "ko": "이미",
        "fr": "déjà", "de": "schon", "es": "ya", "ru": "уже", "ar": "بالفعل",
    }),
    ("将", "aux", {
        "zh": "将|将要", "en": "will|going to|shall", "ja": "つもり|だろう",
        "ko": "할 것이다", "fr": "va|aller", "de": "werden", "es": "va a",
        "ru": "будет", "ar": "سوف",
    }),
    ("能", "aux", {
        "zh": "能|能够|可以", "en": "can|could|able to", "ja": "できる",
        "ko": "할 수 있다", "fr": "pouvoir", "de": "können", "es": "poder",
        "ru": "мочь", "ar": "يستطيع",
    }),
    ("要", "aux", {
        "zh": "要|想要|需要", "en": "want|need", "ja": "欲しい|たい", "ko": "원하다",
        "fr": "vouloir", "de": "wollen", "es": "querer", "ru": "хотеть", "ar": "يريد",
    }),
]

# ---------------------------------------------------------------------------
# 译码时的算符显示词（缺省用该算符概念 forms[lang] 的第一词形）
# ---------------------------------------------------------------------------
OP_DISPLAY: Dict[str, Dict[str, str]] = {
    "¬": {"zh": "不", "en": "not", "ja": "ない", "ko": "않다", "fr": "ne pas", "de": "nicht", "es": "no", "ru": "не", "ar": "لا"},
    "∧": {"zh": "和", "en": "and", "ja": "と", "ko": "그리고", "fr": "et", "de": "und", "es": "y", "ru": "и", "ar": "و"},
    "∨": {"zh": "或", "en": "or", "ja": "か", "ko": "또는", "fr": "ou", "de": "oder", "es": "o", "ru": "или", "ar": "أو"},
    "@": {"zh": "在", "en": "at", "ja": "で", "ko": "에서", "fr": "à", "de": "in", "es": "en", "ru": "в", "ar": "في"},
    ":": {"zh": "的", "en": "of", "ja": "の", "ko": "의", "fr": "de", "de": "von", "es": "de", "ru": "—", "ar": "—"},
    "∵": {"zh": "因为", "en": "because", "ja": "から", "ko": "때문에", "fr": "parce que", "de": "weil", "es": "porque", "ru": "потому что", "ar": "لأن"},
    "∴": {"zh": "所以", "en": "so", "ja": "だから", "ko": "그래서", "fr": "donc", "de": "also", "es": "por eso", "ru": "поэтому", "ar": "لذلك"},
    "若": {"zh": "如果", "en": "if", "ja": "もし", "ko": "만약", "fr": "si", "de": "wenn", "es": "si", "ru": "если", "ar": "إذا"},
    "虽": {"zh": "虽然", "en": "although", "ja": "けれど", "ko": "비록", "fr": "bien que", "de": "obwohl", "es": "aunque", "ru": "хотя", "ar": "مع أن"},
    "|": {"zh": "但", "en": "but", "ja": "しかし", "ko": "하지만", "fr": "mais", "de": "aber", "es": "pero", "ru": "но", "ar": "لكن"},
    "请": {"zh": "请", "en": "please", "ja": "ください", "ko": "주세요", "fr": "s'il vous plaît", "de": "bitte", "es": "por favor", "ru": "пожалуйста", "ar": "من فضلك"},
    "亦": {"zh": "也", "en": "also", "ja": "も", "ko": "도", "fr": "aussi", "de": "auch", "es": "también", "ru": "тоже", "ar": "أيضا"},
    "=": {"zh": "是", "en": "is", "ja": "です", "ko": "이다", "fr": "est", "de": "ist", "es": "es", "ru": "это", "ar": "هو"},
    "→": {"zh": "", "en": "", "ja": "", "ko": "", "fr": "", "de": "", "es": "", "ru": "", "ar": ""},
    "←": {"zh": "被", "en": "by", "ja": "に", "ko": "에", "fr": "par", "de": "von", "es": "por", "ru": "—", "ar": "بواسطة"},
    "∈": {"zh": "在", "en": "in", "ja": "に", "ko": "에", "fr": "dans", "de": "in", "es": "en", "ru": "в", "ar": "في"},
    "?": {"zh": "？", "en": "?", "ja": "？", "ko": "?", "fr": " ?", "de": "?", "es": "?", "ru": "?", "ar": "؟"},
    "!": {"zh": "！", "en": "!", "ja": "！", "ko": "!", "fr": " !", "de": "!", "es": "!", "ru": "!", "ar": "!"},
    "~": {"zh": "约", "en": "about", "ja": "約", "ko": "약", "fr": "environ", "de": "etwa", "es": "aproximadamente", "ru": "около", "ar": "حوالي"},
    "≻": {"zh": "更胜", "en": "more than", "ja": "より", "ko": "보다", "fr": "plus que", "de": "mehr als", "es": "más que", "ru": "больше", "ar": "أكثر"},
    "<": {"zh": "不如", "en": "less than", "ja": "より少ない", "ko": "보다 적다", "fr": "moins que", "de": "weniger als", "es": "menos que", "ru": "меньше", "ar": "أقل"},
    ">": {"zh": "更胜", "en": "more than", "ja": "より", "ko": "보다", "fr": "plus que", "de": "mehr als", "es": "más que", "ru": "больше", "ar": "أكثر"},
    "↑": {"zh": "升", "en": "up", "ja": "上昇", "ko": "상승", "fr": "hausse", "de": "steigt", "es": "sube", "ru": "рост", "ar": "ارتفاع"},
    "↓": {"zh": "降", "en": "down", "ja": "下落", "ko": "하락", "fr": "baisse", "de": "fällt", "es": "baja", "ru": "падение", "ar": "انخفاض"},
    "#": {"zh": "数", "en": "number", "ja": "数", "ko": "수", "fr": "nombre", "de": "Anzahl", "es": "número", "ru": "число", "ar": "عدد"},
}

#: 英文属格代词（用于 `:` 前的代词 → my/your/...）
EN_POSSESSIVE: Dict[str, str] = {
    "吾": "my", "汝": "your", "彼": "his", "吾等": "our", "汝等": "your",
    "彼等": "their", "此": "this", "那": "that",
}

#: 译码输出的目标语言结束标点
FINAL_PUNCT: Dict[str, str] = {
    "zh": "。", "en": ".", "ja": "。", "ko": ".", "fr": ".", "de": ".",
    "es": ".", "ru": ".", "ar": ".",
}

#: 不需要翻译的英文停用词（编码时直接丢弃）
EN_STOPWORDS = frozenset({
    "a", "an", "the", "to", "of", "and", "or", "in", "on", "at",
})

#: 中文虚词（编码时丢弃 / 特判）
ZH_SKIP = frozenset("着了呢吧啊呀嘛哦哈的地得")
ZH_PARTICLES_QUESTION = frozenset("吗")


def build_indexes():
    """返回 (surface_to_fa: {lang: {form: fa}}, display: {lang: {fa: word}}, pos_of: {fa: pos})."""
    surface: Dict[str, Dict[str, str]] = {l: {} for l in LANGS}
    display: Dict[str, Dict[str, str]] = {l: {} for l in LANGS}
    pos_of: Dict[str, str] = {}
    for fa, pos, forms in ENTRIES:
        pos_of.setdefault(fa, pos)
        for l, s in forms.items():
            if l not in surface or not s:
                continue
            parts = [p.strip() for p in s.split("|") if p.strip()]
            if not parts:
                continue
            # 先放 display（第一词形最高优先）
            for p in reversed(parts):
                surface[l][p.lower() if l in ("en", "fr", "de", "es", "ru") else p] = fa
            display[l].setdefault(fa, parts[0])
    return surface, display, pos_of


SURFACE, DISPLAY, POS_OF = build_indexes()